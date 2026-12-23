"""Immutable raw source-snapshot persistence and integrity verification."""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Final
from urllib.parse import parse_qsl, urlsplit, urlunsplit

MANIFEST_VERSION: Final[str] = "1.0.0"
HASH_ALGORITHM: Final[str] = "SHA-256"
VERIFY_CHUNK_SIZE_BYTES: Final[int] = 1024 * 1024  # 1 MiB

ALLOWED_FILE_EXTENSIONS: Final[frozenset[str]] = frozenset(
    {"csv", "json", "jsonl", "xml", "xlsx", "zip", "gz", "txt", "bin", "parquet"}
)

REQUIRED_MANIFEST_FIELDS: Final[frozenset[str]] = frozenset(
    {
        "manifest_version",
        "source_id",
        "source_snapshot_id",
        "retrieved_at",
        "provenance_uri",
        "snapshot_hash",
        "snapshot_hash_algorithm",
        "byte_count",
        "payload_filename",
        "file_extension",
        "content_type",
    }
)

_SOURCE_ID_RE: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_]{0,127}$")
_SHA256_HEX_RE: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{64}$")
_UTC_TIMESTAMP_ISO_RE: Final[re.Pattern[str]] = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{6})?Z$"
)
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


class RawSnapshotError(Exception):
    """Base exception for immutable raw snapshot storage errors."""


class SnapshotConflictError(RawSnapshotError):
    """Raised when an existing or incomplete snapshot conflicts with a new write."""


class SnapshotIntegrityError(RawSnapshotError):
    """Raised when an existing stored snapshot fails integrity validation."""


@dataclass(frozen=True, slots=True)
class RawSnapshot:
    """Metadata describing a stored or reused immutable raw source snapshot."""

    source_id: str
    source_snapshot_id: str
    snapshot_hash: str
    snapshot_dir: Path
    payload_path: Path
    manifest_path: Path
    retrieved_at: datetime
    byte_count: int
    reused_existing: bool


def _is_reparse_or_symlink(path: Path) -> bool:
    """Return True if an existing path is a symlink or Windows reparse/junction point."""
    if path.is_symlink():
        return True
    try:
        st = os.lstat(path)
    except OSError:
        return False
    attrs = getattr(st, "st_file_attributes", 0)
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return bool(reparse_flag and (attrs & reparse_flag))


def _validate_raw_root(raw_root: Path) -> Path:
    """Validate the target raw storage root directory without following symlinks."""
    if not isinstance(raw_root, Path):
        raise TypeError("raw_root must be a pathlib.Path.")
    if os.path.lexists(raw_root):
        if _is_reparse_or_symlink(raw_root):
            raise RawSnapshotError("raw_root must not be a symbolic link or reparse point.")
        if not raw_root.is_dir():
            raise RawSnapshotError("raw_root exists and is not a directory.")
    return raw_root.resolve()


def _validate_source_id(source_id: str) -> str:
    """Validate a safe, lowercase source identifier with no path traversal semantics."""
    if not isinstance(source_id, str):
        raise TypeError("source_id must be a string.")
    if not _SOURCE_ID_RE.fullmatch(source_id):
        raise ValueError(
            "source_id must match ^[a-z][a-z0-9_]{0,127}$ without path separators or traversal."
        )
    return source_id


def _validate_file_extension(file_extension: str) -> str:
    """Validate a safe canonical file extension from the supported allowlist."""
    if not isinstance(file_extension, str):
        raise TypeError("file_extension must be a string.")
    if file_extension not in ALLOWED_FILE_EXTENSIONS:
        raise ValueError(
            "file_extension must be one of: " + ", ".join(sorted(ALLOWED_FILE_EXTENSIONS)) + "."
        )
    return file_extension


def _validate_content_type(content_type: str | None) -> str | None:
    """Validate optional declared MIME content type without newlines or invalid syntax."""
    if content_type is None:
        return None
    if not isinstance(content_type, str):
        raise TypeError("content_type must be a string or None.")
    stripped = content_type.strip()
    if not stripped or not _CONTENT_TYPE_RE.fullmatch(stripped):
        raise ValueError("content_type must be a valid MIME media type string.")
    return stripped


def _validate_retrieved_at(retrieved_at: datetime) -> datetime:
    """Validate timezone-aware retrieval timestamp and convert it cleanly to UTC."""
    if not isinstance(retrieved_at, datetime):
        raise TypeError("retrieved_at must be a timezone-aware datetime.")
    if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
        raise ValueError("retrieved_at must be timezone-aware; naive timestamps are rejected.")
    return retrieved_at.astimezone(timezone.utc)


def _sanitise_provenance_uri(provenance_uri: str) -> str:
    """Validate provenance URI and strip query/fragment while rejecting credentials."""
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


def _ensure_safe_containment(candidate: Path, resolved_root: Path) -> None:
    """Verify candidate contains no symlinks/reparse points and resolves inside resolved_root."""
    rel = candidate.resolve(strict=False).relative_to(resolved_root)
    if str(rel) == ".":
        return
    current = resolved_root
    for part in rel.parts:
        current = current / part
        if os.path.lexists(current) and _is_reparse_or_symlink(current):
            raise RawSnapshotError(
                f"Unsafe symbolic link or reparse point encountered inside raw storage: {current.name}"
            )


def _format_utc_timestamp(retrieved_utc: datetime) -> tuple[str, str]:
    """Return compact directory timestamp and canonical ISO 8601 UTC string."""
    compact = retrieved_utc.strftime("%Y%m%dT%H%M%S%fZ")
    iso = retrieved_utc.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    return compact, iso


def _hash_file_chunked(path: Path) -> tuple[int, str]:
    """Compute exact byte size and SHA-256 hex digest using bounded chunked reads."""
    digest = hashlib.sha256()
    total_bytes = 0
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(VERIFY_CHUNK_SIZE_BYTES)
            if not chunk:
                break
            total_bytes += len(chunk)
            digest.update(chunk)
    return total_bytes, digest.hexdigest()


def _parse_manifest_dict(manifest_path: Path) -> dict[str, Any]:
    """Read and parse manifest JSON, raising SnapshotIntegrityError on corruption."""
    try:
        raw_text = manifest_path.read_text(encoding="utf-8")
        parsed = json.loads(raw_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SnapshotIntegrityError(f"Malformed or unreadable manifest: {manifest_path.name}") from exc

    if not isinstance(parsed, dict):
        raise SnapshotIntegrityError("Manifest root JSON value must be an object.")
    return parsed


def _validate_manifest_and_payload(snapshot_dir: Path) -> dict[str, Any]:
    """Validate snapshot directory, manifest fields, containment, and payload checksum."""
    if not isinstance(snapshot_dir, Path):
        raise TypeError("snapshot_dir must be a pathlib.Path.")

    if not os.path.lexists(snapshot_dir) or _is_reparse_or_symlink(snapshot_dir):
        raise SnapshotIntegrityError("Snapshot directory is missing or unsafe.")
    if not snapshot_dir.is_dir():
        raise SnapshotIntegrityError("Snapshot path is not a directory.")

    resolved_snapshot_dir = snapshot_dir.resolve()
    manifest_path = resolved_snapshot_dir / "manifest.json"
    if not os.path.lexists(manifest_path) or _is_reparse_or_symlink(manifest_path):
        raise SnapshotIntegrityError("Manifest file is missing or unsafe.")
    if not manifest_path.is_file():
        raise SnapshotIntegrityError("Manifest path is not a regular file.")

    manifest = _parse_manifest_dict(manifest_path)
    if set(manifest.keys()) != REQUIRED_MANIFEST_FIELDS:
        raise SnapshotIntegrityError("Manifest fields do not match canonical schema.")

    if manifest["manifest_version"] != MANIFEST_VERSION:
        raise SnapshotIntegrityError("Unsupported manifest_version.")
    if manifest["snapshot_hash_algorithm"] != HASH_ALGORITHM:
        raise SnapshotIntegrityError("Unsupported snapshot_hash_algorithm.")

    source_id = manifest["source_id"]
    if not isinstance(source_id, str) or not _SOURCE_ID_RE.fullmatch(source_id):
        raise SnapshotIntegrityError("Invalid manifest source_id.")

    snapshot_hash = manifest["snapshot_hash"]
    if not isinstance(snapshot_hash, str) or not _SHA256_HEX_RE.fullmatch(snapshot_hash):
        raise SnapshotIntegrityError("Invalid manifest snapshot_hash.")

    retrieved_at_str = manifest["retrieved_at"]
    if not isinstance(retrieved_at_str, str) or not _UTC_TIMESTAMP_ISO_RE.fullmatch(retrieved_at_str):
        raise SnapshotIntegrityError("Invalid manifest retrieved_at timestamp.")
    try:
        parsed_dt = datetime.fromisoformat(retrieved_at_str[:-1] + "+00:00")
    except ValueError as exc:
        raise SnapshotIntegrityError("Unparseable manifest retrieved_at timestamp.") from exc
    utc_dt = parsed_dt.astimezone(timezone.utc)
    compact_ts, _ = _format_utc_timestamp(utc_dt)

    expected_snapshot_id = f"{source_id}_{compact_ts}_{snapshot_hash}"
    if manifest["source_snapshot_id"] != expected_snapshot_id:
        raise SnapshotIntegrityError("Manifest source_snapshot_id fails consistency check.")

    if snapshot_dir.name != f"{compact_ts}_{snapshot_hash}":
        raise SnapshotIntegrityError("Snapshot directory name does not match manifest identity.")

    provenance_uri = manifest["provenance_uri"]
    try:
        sanitised = _sanitise_provenance_uri(provenance_uri)
    except (TypeError, ValueError) as exc:
        raise SnapshotIntegrityError("Invalid manifest provenance_uri.") from exc
    if sanitised != provenance_uri:
        raise SnapshotIntegrityError("Manifest provenance_uri is not properly sanitised.")

    file_extension = manifest["file_extension"]
    if not isinstance(file_extension, str) or file_extension not in ALLOWED_FILE_EXTENSIONS:
        raise SnapshotIntegrityError("Invalid manifest file_extension.")

    payload_filename = manifest["payload_filename"]
    if not isinstance(payload_filename, str) or payload_filename != f"payload.{file_extension}":
        raise SnapshotIntegrityError("Unsafe or non-canonical manifest payload_filename.")

    byte_count = manifest["byte_count"]
    if isinstance(byte_count, bool) or not isinstance(byte_count, int) or byte_count < 0:
        raise SnapshotIntegrityError("Invalid manifest byte_count.")

    try:
        _validate_content_type(manifest["content_type"])
    except (TypeError, ValueError) as exc:
        raise SnapshotIntegrityError("Invalid manifest content_type.") from exc

    payload_path = snapshot_dir / payload_filename
    if not os.path.lexists(payload_path) or _is_reparse_or_symlink(payload_path):
        raise SnapshotIntegrityError("Payload file is missing or unsafe.")
    if not payload_path.is_file():
        raise SnapshotIntegrityError("Payload path is not a regular file.")

    try:
        payload_path.resolve().relative_to(resolved_snapshot_dir)
    except ValueError as exc:
        raise SnapshotIntegrityError("Payload path escapes snapshot directory.") from exc

    try:
        actual_bytes, actual_hash = _hash_file_chunked(payload_path)
    except OSError as exc:
        raise SnapshotIntegrityError("Failed reading stored payload during verification.") from exc

    if actual_bytes != byte_count or actual_hash != snapshot_hash:
        raise SnapshotIntegrityError("Stored payload size or SHA-256 digest does not match manifest.")

    return manifest


def verify_raw_snapshot(snapshot_dir: Path) -> bool:
    """Verify integrity, manifest schema, containment, and SHA-256 checksum of a snapshot.

    Args:
        snapshot_dir: Directory containing an immutable raw snapshot and ``manifest.json``.

    Returns:
        ``True`` if every schema, path-safety, size, and SHA-256 check passes;
        ``False`` for expected missing, malformed, unsafe, or corrupted snapshot states.
    """
    try:
        _validate_manifest_and_payload(snapshot_dir)
        return True
    except (TypeError, RawSnapshotError):
        return False


def _handle_existing_snapshot(
    snapshot_dir: Path,
    expected_manifest: dict[str, Any],
    retrieved_utc: datetime,
) -> RawSnapshot:
    """Verify an existing snapshot destination for safe reuse or raise conflict/integrity error."""
    if not snapshot_dir.is_dir() or _is_reparse_or_symlink(snapshot_dir):
        raise SnapshotConflictError("Snapshot destination exists and is not a safe directory.")

    manifest_path = snapshot_dir / "manifest.json"
    if not os.path.lexists(manifest_path):
        raise SnapshotConflictError(
            "Incomplete snapshot directory already exists without manifest.json."
        )

    existing_manifest = _validate_manifest_and_payload(snapshot_dir)

    metadata_keys = ("provenance_uri", "file_extension", "content_type")
    if any(existing_manifest[key] != expected_manifest[key] for key in metadata_keys):
        raise SnapshotConflictError(
            "Existing snapshot metadata conflicts with requested provenance, extension, or content type."
        )

    payload_path = snapshot_dir / existing_manifest["payload_filename"]
    return RawSnapshot(
        source_id=existing_manifest["source_id"],
        source_snapshot_id=existing_manifest["source_snapshot_id"],
        snapshot_hash=existing_manifest["snapshot_hash"],
        snapshot_dir=snapshot_dir,
        payload_path=payload_path,
        manifest_path=manifest_path,
        retrieved_at=retrieved_utc,
        byte_count=existing_manifest["byte_count"],
        reused_existing=True,
    )


def _ensure_directory_tree(day_dir: Path, resolved_root: Path) -> None:
    """Create parent storage directories safely while rejecting files or symlinks."""
    rel = day_dir.resolve(strict=False).relative_to(resolved_root)
    if not os.path.lexists(resolved_root):
        resolved_root.mkdir(parents=True, exist_ok=True)
    current = resolved_root
    for part in rel.parts:
        current = current / part
        if os.path.lexists(current):
            if _is_reparse_or_symlink(current):
                raise RawSnapshotError(f"Unsafe symbolic link or reparse point at {current.name}.")
            if not current.is_dir():
                raise RawSnapshotError(f"Expected directory but found regular file at {current.name}.")
        else:
            current.mkdir(exist_ok=True)


def store_raw_snapshot(
    *,
    raw_root: Path,
    source_id: str,
    payload: bytes,
    retrieved_at: datetime,
    provenance_uri: str,
    file_extension: str,
    content_type: str | None = None,
) -> RawSnapshot:
    """Persist exact source bytes and adjacent provenance manifest immutably.

    Args:
        raw_root: Root directory for raw snapshot namespaces.
        source_id: Validated lowercase source identifier from the source register.
        payload: Exact raw bytes to preserve without parsing or reserialisation.
        retrieved_at: Timezone-aware acquisition timestamp (converted to UTC).
        provenance_uri: Non-empty official source reference without credentials.
        file_extension: Safe lowercase extension from ``ALLOWED_FILE_EXTENSIONS``.
        content_type: Optional declared MIME type.

    Returns:
        ``RawSnapshot`` describing the newly published or verified-reused snapshot.

    Raises:
        TypeError: For invalid argument types (non-bytes payload, non-Path root, etc.).
        ValueError: For invalid identifiers, naive timestamps, unsafe URIs, or extensions.
        SnapshotConflictError: If destination exists with incomplete state or conflicting metadata.
        SnapshotIntegrityError: If an existing snapshot fails checksum or manifest validation.
        RawSnapshotError: For symlink/traversal safety violations or staged write failures.
    """
    resolved_root = _validate_raw_root(raw_root)
    valid_source_id = _validate_source_id(source_id)
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes.")
    retrieved_utc = _validate_retrieved_at(retrieved_at)
    sanitised_uri = _sanitise_provenance_uri(provenance_uri)
    valid_ext = _validate_file_extension(file_extension)
    valid_content_type = _validate_content_type(content_type)

    snapshot_hash = hashlib.sha256(payload).hexdigest()
    byte_count = len(payload)
    compact_ts, iso_ts = _format_utc_timestamp(retrieved_utc)
    source_snapshot_id = f"{valid_source_id}_{compact_ts}_{snapshot_hash}"
    payload_filename = f"payload.{valid_ext}"

    manifest: dict[str, Any] = {
        "manifest_version": MANIFEST_VERSION,
        "source_id": valid_source_id,
        "source_snapshot_id": source_snapshot_id,
        "retrieved_at": iso_ts,
        "provenance_uri": sanitised_uri,
        "snapshot_hash": snapshot_hash,
        "snapshot_hash_algorithm": HASH_ALGORITHM,
        "byte_count": byte_count,
        "payload_filename": payload_filename,
        "file_extension": valid_ext,
        "content_type": valid_content_type,
    }

    day_dir = (
        resolved_root
        / valid_source_id
        / f"{retrieved_utc.year:04d}"
        / f"{retrieved_utc.month:02d}"
        / f"{retrieved_utc.day:02d}"
    )
    snapshot_dir = day_dir / f"{compact_ts}_{snapshot_hash}"

    _ensure_safe_containment(snapshot_dir, resolved_root)
    if os.path.lexists(snapshot_dir):
        return _handle_existing_snapshot(snapshot_dir, manifest, retrieved_utc)

    _ensure_directory_tree(day_dir, resolved_root)

    manifest_text = json.dumps(manifest, sort_keys=True, indent=2, allow_nan=False) + "\n"
    manifest_bytes = manifest_text.encode("utf-8")

    staging_dir = Path(tempfile.mkdtemp(prefix=f".staging_{compact_ts}_", dir=day_dir))
    try:
        staged_payload = staging_dir / payload_filename
        with staged_payload.open("wb") as payload_handle:
            payload_handle.write(payload)
            payload_handle.flush()
            os.fsync(payload_handle.fileno())

        staged_bytes, staged_hash = _hash_file_chunked(staged_payload)
        if staged_bytes != byte_count or staged_hash != snapshot_hash:
            raise RawSnapshotError("Staged payload integrity check failed before publication.")

        staged_manifest = staging_dir / "manifest.json"
        with staged_manifest.open("wb") as manifest_handle:
            manifest_handle.write(manifest_bytes)
            manifest_handle.flush()
            os.fsync(manifest_handle.fileno())

        try:
            if os.path.lexists(snapshot_dir):
                raise FileExistsError("Destination snapshot directory already exists.")
            os.rename(staging_dir, snapshot_dir)
        except OSError as exc:
            if isinstance(exc, FileExistsError) or exc.errno in (
                errno.EEXIST,
                errno.ENOTEMPTY,
                errno.EACCES,
            ):
                if os.path.lexists(snapshot_dir):
                    return _handle_existing_snapshot(snapshot_dir, manifest, retrieved_utc)
            raise RawSnapshotError("Failed to publish raw snapshot atomically.") from exc
    finally:
        if os.path.lexists(staging_dir):
            shutil.rmtree(staging_dir, ignore_errors=True)

    return RawSnapshot(
        source_id=valid_source_id,
        source_snapshot_id=source_snapshot_id,
        snapshot_hash=snapshot_hash,
        snapshot_dir=snapshot_dir,
        payload_path=snapshot_dir / payload_filename,
        manifest_path=snapshot_dir / "manifest.json",
        retrieved_at=retrieved_utc,
        byte_count=byte_count,
        reused_existing=False,
    )
