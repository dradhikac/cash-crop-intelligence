"""SourceAdapter protocol, request/result contracts, and shared acquisition orchestration."""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import stat
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Final, Protocol, runtime_checkable
from urllib.parse import parse_qsl, urlsplit, urlunsplit

import pandas as pd

from kccpi.raw_storage import (
    ALLOWED_FILE_EXTENSIONS,
    RawSnapshot,
    SnapshotIntegrityError,
    store_raw_snapshot,
    verify_raw_snapshot,
)

_SOURCE_ID_RE: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_]{0,127}$")
_SHA256_ANYCASE_RE: Final[re.Pattern[str]] = re.compile(r"^[0-9a-fA-F]{64}$")
_SHA256_LOWER_RE: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{64}$")
_CONTENT_TYPE_RE: Final[re.Pattern[str]] = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9!#$&^_.+-]{0,63}/[A-Za-z0-9][A-Za-z0-9!#$&^_.+-]{0,63}"
    r"(?:\s*;\s*[A-Za-z0-9_-]+=[^\r\n;]+)*$"
)
_SENSITIVE_QUERY_KEYS: Final[frozenset[str]] = frozenset(
    {
        "api_key",
        "apikey",
        "api-key",
        "key",
        "token",
        "access_token",
        "auth",
        "authorization",
        "secret",
        "password",
        "passwd",
        "pwd",
        "signature",
        "sig",
        "x-amz-signature",
        "x-amz-security-token",
        "x-amz-credential",
        "credential",
        "session",
        "sessionid",
    }
)
_SENSITIVE_FRAGMENT_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:api[_-]?key|token|secret|password|passwd|auth|signature|credential)=",
    re.IGNORECASE,
)
_READ_CHUNK_BYTES: Final[int] = 65536


class SourceAdapterError(Exception):
    """Base exception for source adapter acquisition and parsing failures."""


class UnsupportedAcquisitionModeError(SourceAdapterError):
    """Raised when an adapter does not support the requested acquisition mode."""


class SourceAcquisitionError(SourceAdapterError):
    """Raised when network retrieval or local export loading fails."""


class LocalExportVerificationError(SourceAcquisitionError):
    """Raised when local export integrity, provenance, or size verification fails."""


class SourceParsingError(SourceAdapterError):
    """Raised when parsing a preserved raw snapshot fails."""

    def __init__(self, message: str, *, snapshot: RawSnapshot | None = None) -> None:
        super().__init__(message)
        self.snapshot = snapshot


class SourceContractError(SourceAdapterError):
    """Raised when an adapter violates SourceAdapter contract invariants."""


class AcquisitionMode(StrEnum):
    """Explicit acquisition pathways supported by KCCPI source adapters."""

    NETWORK = "NETWORK"
    LOCAL_EXPORT = "LOCAL_EXPORT"


def _validate_source_id(source_id: object) -> str:
    if not isinstance(source_id, str):
        raise TypeError("source_id must be a string.")
    if not _SOURCE_ID_RE.fullmatch(source_id):
        raise ValueError("source_id must match ^[a-z][a-z0-9_]{0,127}$ cleanly.")
    return source_id


def _validate_file_extension(file_extension: object) -> str:
    if not isinstance(file_extension, str):
        raise TypeError("file_extension must be a string.")
    if file_extension not in ALLOWED_FILE_EXTENSIONS:
        raise ValueError(
            "file_extension must be one of: " + ", ".join(sorted(ALLOWED_FILE_EXTENSIONS)) + "."
        )
    return file_extension


def _validate_content_type(content_type: object) -> str | None:
    if content_type is None:
        return None
    if not isinstance(content_type, str):
        raise TypeError("content_type must be a string or None.")
    stripped = content_type.strip()
    if not stripped or not _CONTENT_TYPE_RE.fullmatch(stripped):
        raise ValueError("content_type must be a valid MIME media type string.")
    return stripped


def _validate_utc_timestamp(value: object, *, field_name: str = "retrieved_at") -> datetime:
    if not isinstance(value, datetime):
        raise TypeError(f"{field_name} must be a timezone-aware datetime.")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware; naive timestamps are rejected.")
    return value.astimezone(timezone.utc)


def _sanitise_provenance_uri(provenance_uri: object) -> str:
    if not isinstance(provenance_uri, str):
        raise TypeError("provenance_uri must be a string.")
    stripped = provenance_uri.strip()
    if not stripped or any(ch.isspace() for ch in stripped):
        raise ValueError("provenance_uri must be a non-empty URI without whitespace.")

    parsed = urlsplit(stripped)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https", "source"):
        raise ValueError("provenance_uri must use an approved scheme (http, https, or source).")
    if not parsed.netloc:
        raise ValueError("provenance_uri must include a valid host or authority component.")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("provenance_uri must not contain embedded user credentials.")

    if parsed.query:
        for param_name, _ in parse_qsl(parsed.query, keep_blank_values=True):
            lowered = param_name.strip().lower()
            if lowered in _SENSITIVE_QUERY_KEYS or any(
                marker in lowered for marker in ("token", "secret", "password", "apikey", "api_key")
            ):
                raise ValueError("provenance_uri must not contain credential-bearing parameters.")

    if parsed.fragment and _SENSITIVE_FRAGMENT_RE.search(parsed.fragment):
        raise ValueError("provenance_uri must not contain credential-bearing fragments.")

    return urlunsplit((scheme, parsed.netloc.lower(), parsed.path, "", ""))


def _validate_single_line_text(value: object, *, field_name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")
    stripped = value.strip()
    if not stripped or any(ch in stripped for ch in ("\r", "\n")):
        raise ValueError(f"{field_name} must be a non-empty single-line string.")
    return stripped


def _is_reparse_or_symlink(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        st = os.lstat(path)
    except OSError:
        return False
    attrs = getattr(st, "st_file_attributes", 0)
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return bool(reparse_flag and (attrs & reparse_flag))


def _validate_max_payload_bytes(max_payload_bytes: object) -> int:
    if isinstance(max_payload_bytes, bool) or not isinstance(max_payload_bytes, int):
        raise TypeError("max_payload_bytes must be a positive integer.")
    if max_payload_bytes <= 0:
        raise ValueError("max_payload_bytes must be strictly positive.")
    return max_payload_bytes


@dataclass(frozen=True, slots=True)
class NetworkRequest:
    """Request parameters for bounded official network source retrieval.

    Both ``start_date`` and ``end_date`` must either be supplied together or both omitted.
    """

    start_date: date | None = None
    end_date: date | None = None

    def __post_init__(self) -> None:
        if (self.start_date is None) != (self.end_date is None):
            raise ValueError("start_date and end_date must both be supplied or both be omitted.")
        if self.start_date is not None and self.end_date is not None:
            if isinstance(self.start_date, datetime) or not isinstance(self.start_date, date):
                raise TypeError("start_date must be a calendar date (not datetime).")
            if isinstance(self.end_date, datetime) or not isinstance(self.end_date, date):
                raise TypeError("end_date must be a calendar date (not datetime).")
            if self.start_date > self.end_date:
                raise ValueError("start_date must not be later than end_date.")


@dataclass(frozen=True, slots=True)
class LocalExportRequest:
    """Validated request metadata for loading a manually downloaded official local export."""

    path: Path
    provenance_uri: str
    expected_sha256: str
    retrieved_at: datetime
    provenance_reference: str

    def __post_init__(self) -> None:
        if not isinstance(self.path, Path):
            raise TypeError("path must be a pathlib.Path.")
        sanitised_uri = _sanitise_provenance_uri(self.provenance_uri)
        object.__setattr__(self, "provenance_uri", sanitised_uri)

        if not isinstance(self.expected_sha256, str):
            raise TypeError("expected_sha256 must be a string.")
        stripped_hash = self.expected_sha256.strip()
        if not _SHA256_ANYCASE_RE.fullmatch(stripped_hash):
            raise ValueError("expected_sha256 must contain exactly 64 hexadecimal characters.")
        object.__setattr__(self, "expected_sha256", stripped_hash.lower())

        retrieved_utc = _validate_utc_timestamp(self.retrieved_at, field_name="retrieved_at")
        object.__setattr__(self, "retrieved_at", retrieved_utc)

        valid_ref = _validate_single_line_text(
            self.provenance_reference,
            field_name="provenance_reference",
        )
        object.__setattr__(self, "provenance_reference", valid_ref)


@dataclass(frozen=True, slots=True)
class AcquiredPayload:
    """Exact source bytes paired with verified acquisition metadata.

    Raw payload bytes are excluded from ``repr`` to avoid exposing large or sensitive data in logs.
    """

    source_id: str
    acquisition_mode: AcquisitionMode
    payload: bytes = field(repr=False)
    retrieved_at: datetime
    provenance_uri: str
    file_extension: str
    content_type: str | None = None
    provenance_reference: str | None = None

    def __post_init__(self) -> None:
        _validate_source_id(self.source_id)
        if not isinstance(self.acquisition_mode, AcquisitionMode):
            raise TypeError("acquisition_mode must be an AcquisitionMode.")
        if not isinstance(self.payload, bytes):
            raise TypeError("payload must be bytes.")
        utc_ts = _validate_utc_timestamp(self.retrieved_at, field_name="retrieved_at")
        object.__setattr__(self, "retrieved_at", utc_ts)
        sanitised_uri = _sanitise_provenance_uri(self.provenance_uri)
        object.__setattr__(self, "provenance_uri", sanitised_uri)
        _validate_file_extension(self.file_extension)
        valid_ct = _validate_content_type(self.content_type)
        object.__setattr__(self, "content_type", valid_ct)
        if self.provenance_reference is not None:
            valid_ref = _validate_single_line_text(
                self.provenance_reference,
                field_name="provenance_reference",
            )
            object.__setattr__(self, "provenance_reference", valid_ref)


@dataclass(frozen=True, slots=True)
class ParsedSourceData:
    """Source-level parsed DataFrame linked to its immutable raw snapshot.

    Note: The dataclass wrapper is frozen, while the underlying ``pandas.DataFrame``
    remains mutable in Python; consumers must treat ``records`` as read-only or copy before editing.
    """

    source_id: str
    records: pd.DataFrame
    source_snapshot_id: str
    snapshot_hash: str
    warnings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _validate_source_id(self.source_id)
        if not isinstance(self.records, pd.DataFrame):
            raise TypeError("records must be a pandas.DataFrame.")
        _validate_single_line_text(self.source_snapshot_id, field_name="source_snapshot_id")
        if not isinstance(self.snapshot_hash, str) or not _SHA256_LOWER_RE.fullmatch(self.snapshot_hash):
            raise ValueError("snapshot_hash must contain 64 lowercase hexadecimal characters.")
        if not isinstance(self.warnings, tuple) or not all(
            isinstance(item, str) and item.strip() != "" for item in self.warnings
        ):
            raise TypeError("warnings must be a tuple of non-empty strings.")


@dataclass(frozen=True, slots=True)
class SourceIngestionResult:
    """Complete result of snapshot-first acquisition, verification, and parsing."""

    source_id: str
    acquisition_mode: AcquisitionMode
    snapshot: RawSnapshot
    parsed: ParsedSourceData

    @property
    def record_count(self) -> int:
        """Return number of parsed source records."""
        return len(self.parsed.records)


@runtime_checkable
class SourceAdapter(Protocol):
    """Structural protocol implemented by all KCCPI external data source adapters."""

    @property
    def source_id(self) -> str:
        """Return stable source identifier matching config/source_register.yaml."""
        ...

    @property
    def supported_modes(self) -> frozenset[AcquisitionMode]:
        """Return non-empty set of explicitly supported acquisition modes."""
        ...

    def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
        """Retrieve raw bytes and metadata via an approved network mechanism."""
        ...

    def load_local(self, request: LocalExportRequest) -> AcquiredPayload:
        """Load and verify raw bytes from a documented official local export."""
        ...

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        """Parse preserved bytes directly from the verified immutable snapshot on disk."""
        ...


def load_verified_local_export(
    *,
    source_id: str,
    request: LocalExportRequest,
    file_extension: str,
    content_type: str | None = None,
    max_payload_bytes: int,
) -> AcquiredPayload:
    """Load an untouched local official export using bounded reads and SHA-256 verification.

    Args:
        source_id: Expected lowercase source identifier.
        request: Validated ``LocalExportRequest`` with path, provenance, and SHA-256.
        file_extension: Expected safe file extension from ``ALLOWED_FILE_EXTENSIONS``.
        content_type: Optional declared MIME media type.
        max_payload_bytes: Explicit caller-supplied positive read size ceiling in bytes.

    Returns:
        ``AcquiredPayload`` containing the exact verified bytes and acquisition metadata.

    Raises:
        TypeError: If arguments have invalid types.
        ValueError: If source metadata or file extension validation fails.
        LocalExportVerificationError: If file is missing, unsafe, oversized, or hash-mismatched.
    """
    valid_source_id = _validate_source_id(source_id)
    if not isinstance(request, LocalExportRequest):
        raise TypeError("request must be a LocalExportRequest.")
    valid_ext = _validate_file_extension(file_extension)
    valid_ct = _validate_content_type(content_type)
    limit_bytes = _validate_max_payload_bytes(max_payload_bytes)

    export_path = request.path
    if not os.path.lexists(export_path):
        raise LocalExportVerificationError(f"Local export file does not exist: {export_path.name}.")
    if _is_reparse_or_symlink(export_path):
        raise LocalExportVerificationError(
            "Local export path must not be a symbolic link or reparse point."
        )
    if not export_path.is_file():
        raise LocalExportVerificationError("Local export path must refer to a regular file.")

    chunks: list[bytes] = []
    total_read = 0
    digest = hashlib.sha256()

    try:
        with export_path.open("rb") as handle:
            while True:
                remaining = limit_bytes - total_read
                chunk = handle.read(min(_READ_CHUNK_BYTES, remaining + 1))
                if not chunk:
                    break
                total_read += len(chunk)
                if total_read > limit_bytes:
                    raise LocalExportVerificationError(
                        f"Local export exceeds maximum allowed payload size ({limit_bytes} bytes)."
                    )
                digest.update(chunk)
                chunks.append(chunk)
    except LocalExportVerificationError:
        raise
    except OSError as exc:
        raise LocalExportVerificationError("Failed reading local export file.") from exc

    payload = b"".join(chunks)
    actual_sha256 = digest.hexdigest()
    if not hmac.compare_digest(actual_sha256, request.expected_sha256):
        raise LocalExportVerificationError(
            "Local export SHA-256 fingerprint does not match expected_sha256."
        )

    return AcquiredPayload(
        source_id=valid_source_id,
        acquisition_mode=AcquisitionMode.LOCAL_EXPORT,
        payload=payload,
        retrieved_at=request.retrieved_at,
        provenance_uri=request.provenance_uri,
        file_extension=valid_ext,
        content_type=valid_ct,
        provenance_reference=request.provenance_reference,
    )


def _validate_adapter(adapter: SourceAdapter) -> tuple[str, frozenset[AcquisitionMode]]:
    """Validate adapter source_id and supported_modes contract attributes."""
    try:
        source_id = _validate_source_id(adapter.source_id)
    except (AttributeError, TypeError, ValueError) as exc:
        raise SourceContractError("Adapter must expose a valid lowercase source_id.") from exc

    try:
        modes = adapter.supported_modes
    except AttributeError as exc:
        raise SourceContractError("Adapter must expose supported_modes.") from exc

    if (
        not isinstance(modes, (frozenset, set))
        or not modes
        or not all(isinstance(mode, AcquisitionMode) for mode in modes)
    ):
        raise SourceContractError(
            "Adapter supported_modes must be a non-empty set/frozenset of AcquisitionMode."
        )
    return source_id, frozenset(modes)


def _validate_acquired_payload(
    *,
    acquired: object,
    adapter_source_id: str,
    requested_mode: AcquisitionMode,
    request: NetworkRequest | LocalExportRequest,
    max_payload_bytes: int,
) -> AcquiredPayload:
    """Validate AcquiredPayload consistency against adapter, request, and size ceiling."""
    if not isinstance(acquired, AcquiredPayload):
        raise SourceContractError("Adapter acquisition must return an AcquiredPayload.")
    if acquired.source_id != adapter_source_id:
        raise SourceContractError("AcquiredPayload.source_id does not match adapter.source_id.")
    if acquired.acquisition_mode != requested_mode:
        raise SourceContractError(
            "AcquiredPayload.acquisition_mode does not match requested acquisition mode."
        )
    if len(acquired.payload) > max_payload_bytes:
        raise SourceAcquisitionError(
            f"Acquired payload exceeds maximum allowed size ({max_payload_bytes} bytes)."
        )

    if isinstance(request, LocalExportRequest):
        actual_sha256 = hashlib.sha256(acquired.payload).hexdigest()
        if not hmac.compare_digest(actual_sha256, request.expected_sha256):
            raise LocalExportVerificationError(
                "Local export payload SHA-256 does not match request.expected_sha256."
            )
        if acquired.retrieved_at != request.retrieved_at:
            raise SourceContractError("Local export retrieved_at does not match request.retrieved_at.")
        if acquired.provenance_uri != request.provenance_uri:
            raise SourceContractError(
                "Local export provenance_uri does not match request.provenance_uri."
            )

    return acquired


def _validate_parsed_result(
    *,
    parsed: object,
    adapter_source_id: str,
    snapshot: RawSnapshot,
) -> ParsedSourceData:
    """Validate ParsedSourceData against adapter identity and immutable snapshot."""
    if not isinstance(parsed, ParsedSourceData):
        raise SourceContractError("Adapter parse() must return a ParsedSourceData instance.")
    if parsed.source_id != adapter_source_id:
        raise SourceContractError("ParsedSourceData.source_id does not match adapter.source_id.")
    if parsed.source_snapshot_id != snapshot.source_snapshot_id:
        raise SourceContractError(
            "ParsedSourceData.source_snapshot_id does not match stored RawSnapshot."
        )
    if parsed.snapshot_hash != snapshot.snapshot_hash:
        raise SourceContractError("ParsedSourceData.snapshot_hash does not match stored RawSnapshot.")
    return parsed


def ingest_source(
    *,
    adapter: SourceAdapter,
    request: NetworkRequest | LocalExportRequest,
    raw_root: Path,
    max_payload_bytes: int,
) -> SourceIngestionResult:
    """Execute the complete snapshot-before-parse source ingestion lifecycle.

    Sequence:
        1. Validate request type, size limit, and adapter capabilities.
        2. Acquire source bytes explicitly via ``retrieve`` or ``load_local``.
        3. Validate acquisition metadata, size ceiling, and local export fingerprint.
        4. Persist immutable raw snapshot via ``store_raw_snapshot``.
        5. Verify stored snapshot integrity before parsing.
        6. Invoke ``adapter.parse(snapshot)``; preserve snapshot on parse failures.
        7. Validate parsed metadata consistency and verify snapshot remained unmodified.

    Args:
        adapter: Concrete adapter implementing ``SourceAdapter``.
        request: Either ``NetworkRequest`` or ``LocalExportRequest``.
        raw_root: Root directory for immutable raw snapshot storage.
        max_payload_bytes: Positive byte limit enforced on acquired payloads.

    Returns:
        ``SourceIngestionResult`` containing verified ``RawSnapshot`` and ``ParsedSourceData``.

    Raises:
        TypeError: For invalid ``raw_root``, ``request``, or ``max_payload_bytes`` types.
        ValueError: For non-positive ``max_payload_bytes``.
        UnsupportedAcquisitionModeError: If adapter rejects the requested mode.
        SourceAcquisitionError / LocalExportVerificationError: On acquisition failures.
        RawSnapshotError: If raw snapshot storage or pre/post verification fails.
        SourceParsingError: If parsing fails (with preserved ``snapshot`` attached).
        SourceContractError: If adapter returns malformed or inconsistent contract objects.
    """
    if not isinstance(raw_root, Path):
        raise TypeError("raw_root must be a pathlib.Path.")
    limit_bytes = _validate_max_payload_bytes(max_payload_bytes)

    if isinstance(request, NetworkRequest):
        mode = AcquisitionMode.NETWORK
    elif isinstance(request, LocalExportRequest):
        mode = AcquisitionMode.LOCAL_EXPORT
    else:
        raise TypeError("request must be a NetworkRequest or LocalExportRequest.")

    adapter_source_id, supported_modes = _validate_adapter(adapter)
    if mode not in supported_modes:
        raise UnsupportedAcquisitionModeError(
            f"Adapter '{adapter_source_id}' does not support acquisition mode '{mode.value}'."
        )

    try:
        if mode is AcquisitionMode.NETWORK:
            assert isinstance(request, NetworkRequest)
            raw_acquired = adapter.retrieve(request)
        else:
            assert isinstance(request, LocalExportRequest)
            raw_acquired = adapter.load_local(request)
    except SourceAdapterError:
        raise
    except Exception as exc:
        raise SourceAcquisitionError(
            f"Adapter '{adapter_source_id}' failed during {mode.value} acquisition."
        ) from exc

    acquired = _validate_acquired_payload(
        acquired=raw_acquired,
        adapter_source_id=adapter_source_id,
        requested_mode=mode,
        request=request,
        max_payload_bytes=limit_bytes,
    )

    snapshot = store_raw_snapshot(
        raw_root=raw_root,
        source_id=acquired.source_id,
        payload=acquired.payload,
        retrieved_at=acquired.retrieved_at,
        provenance_uri=acquired.provenance_uri,
        file_extension=acquired.file_extension,
        content_type=acquired.content_type,
    )

    if not verify_raw_snapshot(snapshot.snapshot_dir):
        raise SnapshotIntegrityError("Stored raw snapshot failed integrity verification before parsing.")

    try:
        raw_parsed = adapter.parse(snapshot)
    except SourceParsingError as exc:
        if exc.snapshot is None:
            raise SourceParsingError(str(exc), snapshot=snapshot) from exc
        raise
    except Exception as exc:
        raise SourceParsingError(
            f"Adapter '{adapter_source_id}' failed while parsing snapshot '{snapshot.source_snapshot_id}'.",
            snapshot=snapshot,
        ) from exc

    parsed = _validate_parsed_result(
        parsed=raw_parsed,
        adapter_source_id=adapter_source_id,
        snapshot=snapshot,
    )

    if not verify_raw_snapshot(snapshot.snapshot_dir):
        raise SnapshotIntegrityError("Stored raw snapshot failed integrity verification after parsing.")

    return SourceIngestionResult(
        source_id=adapter_source_id,
        acquisition_mode=mode,
        snapshot=snapshot,
        parsed=parsed,
    )
