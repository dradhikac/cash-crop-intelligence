"""Unit tests for SourceAdapter protocol, local-export loading, and snapshot-first ingestion."""

from __future__ import annotations

import hashlib
import subprocess
import sys
from datetime import date, datetime, timezone
from io import StringIO
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import kccpi.sources.base as source_base
from kccpi.raw_storage import (
    RawSnapshot,
    SnapshotConflictError,
    SnapshotIntegrityError,
    verify_raw_snapshot,
)
from kccpi.sources import (
    AcquiredPayload,
    AcquisitionMode,
    LocalExportRequest,
    LocalExportVerificationError,
    NetworkRequest,
    ParsedSourceData,
    SourceAcquisitionError,
    SourceAdapter,
    SourceContractError,
    SourceIngestionResult,
    SourceParsingError,
    UnsupportedAcquisitionModeError,
    ingest_source,
    load_verified_local_export,
)


def _utc(hour: int = 10) -> datetime:
    return datetime(2025, 1, 6, hour, 30, 0, tzinfo=timezone.utc)


def _parse_csv_snapshot(source_id: str, snapshot: RawSnapshot) -> ParsedSourceData:
    text = snapshot.payload_path.read_text(encoding="utf-8")
    frame = pd.read_csv(StringIO(text))
    return ParsedSourceData(
        source_id=source_id,
        records=frame,
        source_snapshot_id=snapshot.source_snapshot_id,
        snapshot_hash=snapshot.snapshot_hash,
        warnings=("synthetic_parse_note",),
    )


class FakeNetworkAdapter:
    """Fake network-only adapter returning deterministic synthetic bytes."""

    def __init__(
        self, *, payload: bytes = b"market,price\nMarket A,7200\n", events: list[str] | None = None
    ) -> None:
        self._payload = payload
        self.events = events if events is not None else []
        self.parse_called = False

    @property
    def source_id(self) -> str:
        return "synthetic_net_source"

    @property
    def supported_modes(self) -> frozenset[AcquisitionMode]:
        return frozenset({AcquisitionMode.NETWORK})

    def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
        self.events.append("retrieve")
        return AcquiredPayload(
            source_id=self.source_id,
            acquisition_mode=AcquisitionMode.NETWORK,
            payload=self._payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/api/prices",
            file_extension="csv",
            content_type="text/csv",
        )

    def load_local(self, request: LocalExportRequest) -> AcquiredPayload:
        self.events.append("load_local")
        raise UnsupportedAcquisitionModeError("Network-only adapter")

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        self.parse_called = True
        self.events.append("parse")
        return _parse_csv_snapshot(self.source_id, snapshot)


class FakeLocalExportAdapter:
    """Fake local-export-only adapter using shared load_verified_local_export."""

    def __init__(self, *, max_payload_bytes: int = 1024 * 1024) -> None:
        self._max_payload_bytes = max_payload_bytes
        self.retrieve_called = False

    @property
    def source_id(self) -> str:
        return "synthetic_local_source"

    @property
    def supported_modes(self) -> frozenset[AcquisitionMode]:
        return frozenset({AcquisitionMode.LOCAL_EXPORT})

    def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
        self.retrieve_called = True
        raise UnsupportedAcquisitionModeError("Local-only adapter")

    def load_local(self, request: LocalExportRequest) -> AcquiredPayload:
        return load_verified_local_export(
            source_id=self.source_id,
            request=request,
            file_extension="csv",
            content_type="text/csv",
            max_payload_bytes=self._max_payload_bytes,
        )

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        return _parse_csv_snapshot(self.source_id, snapshot)


class FakeDualModeAdapter:
    """Fake dual-mode adapter supporting both NETWORK and LOCAL_EXPORT."""

    def __init__(self, *, max_payload_bytes: int = 1024 * 1024) -> None:
        self._max_payload_bytes = max_payload_bytes

    @property
    def source_id(self) -> str:
        return "synthetic_dual_source"

    @property
    def supported_modes(self) -> frozenset[AcquisitionMode]:
        return frozenset({AcquisitionMode.NETWORK, AcquisitionMode.LOCAL_EXPORT})

    def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
        return AcquiredPayload(
            source_id=self.source_id,
            acquisition_mode=AcquisitionMode.NETWORK,
            payload=b"market,price\nNet Market,7100\n",
            retrieved_at=_utc(hour=11),
            provenance_uri="https://example.invalid/dual",
            file_extension="csv",
            content_type="text/csv",
        )

    def load_local(self, request: LocalExportRequest) -> AcquiredPayload:
        return load_verified_local_export(
            source_id=self.source_id,
            request=request,
            file_extension="csv",
            content_type="text/csv",
            max_payload_bytes=self._max_payload_bytes,
        )

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        return _parse_csv_snapshot(self.source_id, snapshot)


class FailingParserAdapter(FakeNetworkAdapter):
    """Fake adapter whose parser raises an error after snapshot creation."""

    def __init__(self, *, custom_error: Exception | None = None) -> None:
        super().__init__()
        self._custom_error = custom_error

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        self.parse_called = True
        if self._custom_error is not None:
            raise self._custom_error
        raise ValueError("Malformed synthetic CSV column layout")


class MutatingParserAdapter(FakeNetworkAdapter):
    """Fake defective adapter that tampers with the snapshot payload during parsing."""

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        snapshot.payload_path.write_bytes(b"tampered,data\n0,0\n")
        return ParsedSourceData(
            source_id=self.source_id,
            records=pd.DataFrame({"tampered": [0]}),
            source_snapshot_id=snapshot.source_snapshot_id,
            snapshot_hash=snapshot.snapshot_hash,
        )


def test_protocol_compliance_and_mode_enforcement(tmp_path: Path) -> None:
    net_adapter = FakeNetworkAdapter()
    local_adapter = FakeLocalExportAdapter()
    dual_adapter = FakeDualModeAdapter()

    assert isinstance(net_adapter, SourceAdapter)
    assert isinstance(local_adapter, SourceAdapter)
    assert isinstance(dual_adapter, SourceAdapter)

    sample_file = tmp_path / "export.csv"
    sample_bytes = b"market,price\nLocal Market,6500\n"
    sample_file.write_bytes(sample_bytes)
    local_req = LocalExportRequest(
        path=sample_file,
        provenance_uri="https://example.invalid/export",
        expected_sha256=hashlib.sha256(sample_bytes).hexdigest(),
        retrieved_at=_utc(),
        provenance_reference="Synthetic audit export batch 1",
    )

    # Network-only rejects LocalExportRequest before calling load_local
    with pytest.raises(UnsupportedAcquisitionModeError):
        ingest_source(
            adapter=net_adapter,
            request=local_req,
            raw_root=tmp_path / "raw",
            max_payload_bytes=1024,
        )
    assert net_adapter.events == []

    # Local-only rejects NetworkRequest before calling retrieve
    with pytest.raises(UnsupportedAcquisitionModeError):
        ingest_source(
            adapter=local_adapter,
            request=NetworkRequest(),
            raw_root=tmp_path / "raw",
            max_payload_bytes=1024,
        )
    assert local_adapter.retrieve_called is False

    # Dual-mode handles both cleanly
    net_res = ingest_source(
        adapter=dual_adapter,
        request=NetworkRequest(start_date=date(2025, 1, 1), end_date=date(2025, 1, 6)),
        raw_root=tmp_path / "raw",
        max_payload_bytes=1024,
    )
    local_res = ingest_source(
        adapter=dual_adapter,
        request=local_req,
        raw_root=tmp_path / "raw",
        max_payload_bytes=1024,
    )
    assert net_res.acquisition_mode is AcquisitionMode.NETWORK
    assert local_res.acquisition_mode is AcquisitionMode.LOCAL_EXPORT
    assert isinstance(net_res, SourceIngestionResult)

    # Invalid request type rejected
    with pytest.raises(TypeError, match="request"):
        ingest_source(
            adapter=dual_adapter,
            request="bad-request",  # type: ignore[arg-type]
            raw_root=tmp_path / "raw",
            max_payload_bytes=1024,
        )


def test_network_acquisition_lifecycle_and_snapshot_before_parse(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[str] = []
    adapter = FakeNetworkAdapter(events=events)
    real_store = source_base.store_raw_snapshot
    real_verify = source_base.verify_raw_snapshot

    def _spy_store(**kwargs: object) -> RawSnapshot:
        events.append("store")
        return real_store(**kwargs)  # type: ignore[arg-type]

    def _spy_verify(snapshot_dir: Path) -> bool:
        events.append("verify")
        return real_verify(snapshot_dir)

    monkeypatch.setattr(source_base, "store_raw_snapshot", _spy_store)
    monkeypatch.setattr(source_base, "verify_raw_snapshot", _spy_verify)

    result = ingest_source(
        adapter=adapter,
        request=NetworkRequest(),
        raw_root=tmp_path / "raw",
        max_payload_bytes=4096,
    )

    # Strict snapshot-before-parse order: retrieve -> store -> verify -> parse -> post-parse verify
    assert events == ["retrieve", "store", "verify", "parse", "verify"]
    assert result.source_id == "synthetic_net_source"
    assert result.snapshot.snapshot_hash == hashlib.sha256(b"market,price\nMarket A,7200\n").hexdigest()
    assert result.parsed.source_id == "synthetic_net_source"
    assert result.parsed.snapshot_hash == result.snapshot.snapshot_hash
    assert result.record_count == 1
    assert result.parsed.warnings == ("synthetic_parse_note",)
    assert verify_raw_snapshot(result.snapshot.snapshot_dir) is True


def test_local_export_loading_and_validation(tmp_path: Path) -> None:
    export_file = tmp_path / "manual_export.csv"
    payload = b"\xef\xbb\xbfmarket,price\r\nMarket B,6300\r\n"
    export_file.write_bytes(payload)
    digest_upper = hashlib.sha256(payload).hexdigest().upper()
    ist_ts = datetime(2025, 1, 6, 16, 0, 0, tzinfo=ZoneInfo("Asia/Kolkata"))

    req = LocalExportRequest(
        path=export_file,
        provenance_uri="https://example.invalid/manual?ignored=query",
        expected_sha256=digest_upper,
        retrieved_at=ist_ts,
        provenance_reference="Manual download record REF-01",
    )
    assert req.expected_sha256 == digest_upper.lower()
    assert req.provenance_uri == "https://example.invalid/manual"
    assert req.retrieved_at == ist_ts.astimezone(timezone.utc)

    adapter = FakeLocalExportAdapter(max_payload_bytes=len(payload))
    res = ingest_source(
        adapter=adapter,
        request=req,
        raw_root=tmp_path / "raw",
        max_payload_bytes=len(payload),
    )
    assert res.snapshot.payload_path.read_bytes() == payload
    assert export_file.read_bytes() == payload
    assert adapter.retrieve_called is False

    # Missing file
    with pytest.raises(LocalExportVerificationError, match="does not exist"):
        load_verified_local_export(
            source_id="synthetic_local_source",
            request=LocalExportRequest(
                path=tmp_path / "missing.csv",
                provenance_uri="https://example.invalid/m",
                expected_sha256=digest_upper,
                retrieved_at=ist_ts,
                provenance_reference="REF-02",
            ),
            file_extension="csv",
            max_payload_bytes=1024,
        )

    # Directory rejection
    with pytest.raises(LocalExportVerificationError, match="regular file"):
        load_verified_local_export(
            source_id="synthetic_local_source",
            request=LocalExportRequest(
                path=tmp_path,
                provenance_uri="https://example.invalid/m",
                expected_sha256=digest_upper,
                retrieved_at=ist_ts,
                provenance_reference="REF-03",
            ),
            file_extension="csv",
            max_payload_bytes=1024,
        )

    # Fingerprint mismatch
    wrong_hash = "0" * 64
    with pytest.raises(LocalExportVerificationError, match="SHA-256"):
        load_verified_local_export(
            source_id="synthetic_local_source",
            request=LocalExportRequest(
                path=export_file,
                provenance_uri="https://example.invalid/m",
                expected_sha256=wrong_hash,
                retrieved_at=ist_ts,
                provenance_reference="REF-04",
            ),
            file_extension="csv",
            max_payload_bytes=1024,
        )

    # Oversized local export rejected without loading full payload
    with pytest.raises(LocalExportVerificationError, match="exceeds maximum"):
        load_verified_local_export(
            source_id="synthetic_local_source",
            request=req,
            file_extension="csv",
            max_payload_bytes=len(payload) - 1,
        )
    assert export_file.read_bytes() == payload


def test_snapshot_integration_retry_failure_and_preserve_on_parse_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_root = tmp_path / "raw"
    adapter = FakeNetworkAdapter()

    first = ingest_source(
        adapter=adapter,
        request=NetworkRequest(),
        raw_root=raw_root,
        max_payload_bytes=4096,
    )
    retry = ingest_source(
        adapter=adapter,
        request=NetworkRequest(),
        raw_root=raw_root,
        max_payload_bytes=4096,
    )
    assert first.snapshot.reused_existing is False
    assert retry.snapshot.reused_existing is True
    assert retry.snapshot.source_snapshot_id == first.snapshot.source_snapshot_id

    # Snapshot storage failure prevents parse()
    spy_adapter = FakeNetworkAdapter()

    def _fail_store(**_kwargs: object) -> RawSnapshot:
        raise SnapshotConflictError("Simulated storage conflict")

    monkeypatch.setattr(source_base, "store_raw_snapshot", _fail_store)
    with pytest.raises(SnapshotConflictError):
        ingest_source(
            adapter=spy_adapter,
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=4096,
        )
    assert spy_adapter.parse_called is False
    monkeypatch.undo()

    # Pre-parse corrupted snapshot prevents parse()
    spy_corrupt = FakeNetworkAdapter()
    monkeypatch.setattr(source_base, "verify_raw_snapshot", lambda _dir: False)
    with pytest.raises(SnapshotIntegrityError, match="before parsing"):
        ingest_source(
            adapter=spy_corrupt,
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=4096,
        )
    assert spy_corrupt.parse_called is False
    monkeypatch.undo()

    # Parser failure preserves valid snapshot and attaches snapshot reference cleanly
    failing_parser = FailingParserAdapter()
    fail_root = tmp_path / "fail_parse_raw"
    with pytest.raises(SourceParsingError) as exc_info:
        ingest_source(
            adapter=failing_parser,
            request=NetworkRequest(),
            raw_root=fail_root,
            max_payload_bytes=4096,
        )
    preserved = exc_info.value.snapshot
    assert preserved is not None
    assert verify_raw_snapshot(preserved.snapshot_dir) is True

    # Parser tampering with snapshot triggers post-parse integrity error
    mutating_adapter = MutatingParserAdapter()
    with pytest.raises(SnapshotIntegrityError, match="after parsing"):
        ingest_source(
            adapter=mutating_adapter,
            request=NetworkRequest(),
            raw_root=tmp_path / "mutated_raw",
            max_payload_bytes=4096,
        )


def test_contract_validation_rejects_mismatched_and_invalid_adapter_outputs(tmp_path: Path) -> None:
    class _CustomAdapter(FakeNetworkAdapter):
        def __init__(
            self,
            *,
            override_acquired: object | None = None,
            override_parsed: object | None = None,
        ) -> None:
            super().__init__()
            self._override_acquired = override_acquired
            self._override_parsed = override_parsed

        def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
            if self._override_acquired is not None:
                return self._override_acquired  # type: ignore[return-value]
            return super().retrieve(request)

        def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
            if self._override_parsed is not None:
                return self._override_parsed  # type: ignore[return-value]
            return super().parse(snapshot)

    valid_payload = b"market,price\nM,100\n"
    raw_root = tmp_path / "raw"

    # Non-AcquiredPayload return
    with pytest.raises(SourceContractError, match="AcquiredPayload"):
        ingest_source(
            adapter=_CustomAdapter(override_acquired="not-acquired"),
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=1024,
        )

    # source_id mismatch
    with pytest.raises(SourceContractError, match="source_id"):
        ingest_source(
            adapter=_CustomAdapter(
                override_acquired=AcquiredPayload(
                    source_id="different_source",
                    acquisition_mode=AcquisitionMode.NETWORK,
                    payload=valid_payload,
                    retrieved_at=_utc(),
                    provenance_uri="https://example.invalid/x",
                    file_extension="csv",
                )
            ),
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=1024,
        )

    # acquisition_mode mismatch
    with pytest.raises(SourceContractError, match="acquisition_mode"):
        ingest_source(
            adapter=_CustomAdapter(
                override_acquired=AcquiredPayload(
                    source_id="synthetic_net_source",
                    acquisition_mode=AcquisitionMode.LOCAL_EXPORT,
                    payload=valid_payload,
                    retrieved_at=_utc(),
                    provenance_uri="https://example.invalid/x",
                    file_extension="csv",
                )
            ),
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=1024,
        )

    # Oversized network payload
    with pytest.raises(SourceAcquisitionError, match="exceeds maximum"):
        ingest_source(
            adapter=FakeNetworkAdapter(payload=b"x" * 20),
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=10,
        )

    # Parsed container/metadata mismatches
    snap = ingest_source(
        adapter=FakeNetworkAdapter(),
        request=NetworkRequest(),
        raw_root=raw_root,
        max_payload_bytes=4096,
    ).snapshot

    for bad_parsed in (
        "not-parsed-data",
        ParsedSourceData(
            source_id="other_source",
            records=pd.DataFrame(),
            source_snapshot_id=snap.source_snapshot_id,
            snapshot_hash=snap.snapshot_hash,
        ),
        ParsedSourceData(
            source_id="synthetic_net_source",
            records=pd.DataFrame(),
            source_snapshot_id="wrong_snapshot_id",
            snapshot_hash=snap.snapshot_hash,
        ),
        ParsedSourceData(
            source_id="synthetic_net_source",
            records=pd.DataFrame(),
            source_snapshot_id=snap.source_snapshot_id,
            snapshot_hash="0" * 64,
        ),
    ):
        with pytest.raises(SourceContractError):
            ingest_source(
                adapter=_CustomAdapter(override_parsed=bad_parsed),
                request=NetworkRequest(),
                raw_root=raw_root,
                max_payload_bytes=4096,
            )


def test_request_security_repr_and_import_isolation(tmp_path: Path) -> None:
    # NetworkRequest date validation
    with pytest.raises(ValueError, match="both be supplied"):
        NetworkRequest(start_date=date(2025, 1, 1))
    with pytest.raises(ValueError, match="must not be later"):
        NetworkRequest(start_date=date(2025, 1, 10), end_date=date(2025, 1, 1))
    with pytest.raises(TypeError, match="calendar date"):
        NetworkRequest(start_date=datetime(2025, 1, 1), end_date=date(2025, 1, 2))

    # LocalExportRequest validation & secret protection
    secret = "SECRET_TOKEN_XYZ_999"
    for bad_uri in (
        "",
        f"https://user:{secret}@example.invalid/prices",
        f"https://example.invalid/prices?api_key={secret}",
        f"https://example.invalid/prices#token={secret}",
    ):
        with pytest.raises(ValueError) as exc_info:
            LocalExportRequest(
                path=tmp_path / "f.csv",
                provenance_uri=bad_uri,
                expected_sha256="a" * 64,
                retrieved_at=_utc(),
                provenance_reference="REF",
            )
        assert secret not in str(exc_info.value)

    with pytest.raises(ValueError, match="64 hexadecimal"):
        LocalExportRequest(
            path=tmp_path / "f.csv",
            provenance_uri="https://example.invalid/prices",
            expected_sha256="short",
            retrieved_at=_utc(),
            provenance_reference="REF",
        )
    with pytest.raises(ValueError, match="timezone-aware"):
        LocalExportRequest(
            path=tmp_path / "f.csv",
            provenance_uri="https://example.invalid/prices",
            expected_sha256="a" * 64,
            retrieved_at=datetime(2025, 1, 6, 10, 30),
            provenance_reference="REF",
        )
    with pytest.raises(ValueError, match="provenance_reference"):
        LocalExportRequest(
            path=tmp_path / "f.csv",
            provenance_uri="https://example.invalid/prices",
            expected_sha256="a" * 64,
            retrieved_at=_utc(),
            provenance_reference="   ",
        )

    # Raw payload excluded from repr
    sentinel = b"UNIQUE_RAW_BYTES_DO_NOT_REPR"
    acquired = AcquiredPayload(
        source_id="synthetic_source",
        acquisition_mode=AcquisitionMode.NETWORK,
        payload=sentinel,
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )
    assert sentinel.decode("ascii") not in repr(acquired)

    # Import creates no directories in cwd
    probe_dir = tmp_path / "clean_cwd"
    probe_dir.mkdir()
    proc = subprocess.run(
        [sys.executable, "-c", "import kccpi.sources"],
        cwd=probe_dir,
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )
    assert proc.returncode == 0, proc.stderr
    assert list(probe_dir.iterdir()) == []


def test_validation_guards_for_metadata_and_dataclasses(tmp_path: Path) -> None:
    valid_sha = "a" * 64
    valid_uri = "https://example.invalid/prices"

    # source_id, file_extension, content_type, provenance_uri, timestamps, and limits
    for bad_source_id, exc_type in ((123, TypeError), ("../bad", ValueError)):
        with pytest.raises(exc_type):
            AcquiredPayload(
                source_id=bad_source_id,  # type: ignore[arg-type]
                acquisition_mode=AcquisitionMode.NETWORK,
                payload=b"x",
                retrieved_at=_utc(),
                provenance_uri=valid_uri,
                file_extension="csv",
            )

    for bad_ext, exc_type in ((99, TypeError), ("exe", ValueError)):
        with pytest.raises(exc_type):
            AcquiredPayload(
                source_id="synthetic_source",
                acquisition_mode=AcquisitionMode.NETWORK,
                payload=b"x",
                retrieved_at=_utc(),
                provenance_uri=valid_uri,
                file_extension=bad_ext,  # type: ignore[arg-type]
            )

    for bad_ct, exc_type in ((123, TypeError), ("not a mime type", ValueError)):
        with pytest.raises(exc_type):
            AcquiredPayload(
                source_id="synthetic_source",
                acquisition_mode=AcquisitionMode.NETWORK,
                payload=b"x",
                retrieved_at=_utc(),
                provenance_uri=valid_uri,
                file_extension="csv",
                content_type=bad_ct,  # type: ignore[arg-type]
            )

    for bad_uri, exc_type in (
        (123, TypeError),
        ("ftp://example.invalid/prices", ValueError),
        ("https:///missing-host", ValueError),
    ):
        with pytest.raises(exc_type):
            LocalExportRequest(
                path=tmp_path / "f.csv",
                provenance_uri=bad_uri,  # type: ignore[arg-type]
                expected_sha256=valid_sha,
                retrieved_at=_utc(),
                provenance_reference="REF",
            )

    with pytest.raises(TypeError, match="timezone-aware"):
        AcquiredPayload(
            source_id="synthetic_source",
            acquisition_mode=AcquisitionMode.NETWORK,
            payload=b"x",
            retrieved_at="2025-01-06T10:30:00Z",  # type: ignore[arg-type]
            provenance_uri=valid_uri,
            file_extension="csv",
        )
    with pytest.raises(TypeError, match="AcquisitionMode"):
        AcquiredPayload(
            source_id="synthetic_source",
            acquisition_mode="NETWORK",  # type: ignore[arg-type]
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri=valid_uri,
            file_extension="csv",
        )
    with pytest.raises(TypeError, match="bytes"):
        AcquiredPayload(
            source_id="synthetic_source",
            acquisition_mode=AcquisitionMode.NETWORK,
            payload="not-bytes",  # type: ignore[arg-type]
            retrieved_at=_utc(),
            provenance_uri=valid_uri,
            file_extension="csv",
        )

    # NetworkRequest, LocalExportRequest, and ParsedSourceData type/value checks
    with pytest.raises(TypeError, match="end_date"):
        NetworkRequest(start_date=date(2025, 1, 1), end_date=datetime(2025, 1, 2))
    with pytest.raises(TypeError, match="pathlib.Path"):
        LocalExportRequest(
            path="not-a-path",  # type: ignore[arg-type]
            provenance_uri=valid_uri,
            expected_sha256=valid_sha,
            retrieved_at=_utc(),
            provenance_reference="REF",
        )
    with pytest.raises(TypeError, match="expected_sha256"):
        LocalExportRequest(
            path=tmp_path / "f.csv",
            provenance_uri=valid_uri,
            expected_sha256=123,  # type: ignore[arg-type]
            retrieved_at=_utc(),
            provenance_reference="REF",
        )
    with pytest.raises(TypeError, match="provenance_reference"):
        LocalExportRequest(
            path=tmp_path / "f.csv",
            provenance_uri=valid_uri,
            expected_sha256=valid_sha,
            retrieved_at=_utc(),
            provenance_reference=123,  # type: ignore[arg-type]
        )

    with pytest.raises(TypeError, match="DataFrame"):
        ParsedSourceData(
            source_id="synthetic_source",
            records=[{"a": 1}],  # type: ignore[arg-type]
            source_snapshot_id="snap_1",
            snapshot_hash=valid_sha,
        )
    with pytest.raises(ValueError, match="64 lowercase"):
        ParsedSourceData(
            source_id="synthetic_source",
            records=pd.DataFrame(),
            source_snapshot_id="snap_1",
            snapshot_hash="A" * 64,
        )
    with pytest.raises(TypeError, match="warnings"):
        ParsedSourceData(
            source_id="synthetic_source",
            records=pd.DataFrame(),
            source_snapshot_id="snap_1",
            snapshot_hash=valid_sha,
            warnings=("",),
        )

    # load_verified_local_export argument guards
    req = LocalExportRequest(
        path=tmp_path / "missing.csv",
        provenance_uri=valid_uri,
        expected_sha256=valid_sha,
        retrieved_at=_utc(),
        provenance_reference="REF",
    )
    with pytest.raises(TypeError, match="LocalExportRequest"):
        load_verified_local_export(
            source_id="synthetic_source",
            request="bad",  # type: ignore[arg-type]
            file_extension="csv",
            max_payload_bytes=1024,
        )
    for bad_limit, exc_type in ((True, TypeError), (0, ValueError)):
        with pytest.raises(exc_type):
            load_verified_local_export(
                source_id="synthetic_source",
                request=req,
                file_extension="csv",
                max_payload_bytes=bad_limit,
            )


def test_orchestration_error_guards_and_adapter_contract_failures(tmp_path: Path) -> None:
    raw_root = tmp_path / "raw"
    adapter = FakeNetworkAdapter()

    with pytest.raises(TypeError, match="raw_root"):
        ingest_source(
            adapter=adapter,
            request=NetworkRequest(),
            raw_root="not-a-path",  # type: ignore[arg-type]
            max_payload_bytes=1024,
        )
    with pytest.raises(TypeError, match="NetworkRequest or LocalExportRequest"):
        ingest_source(
            adapter=adapter,
            request="bad-request",  # type: ignore[arg-type]
            raw_root=raw_root,
            max_payload_bytes=1024,
        )

    # Missing or invalid adapter contract attributes
    class _MissingId:
        supported_modes = frozenset({AcquisitionMode.NETWORK})

    class _MissingModes:
        source_id = "synthetic_source"

    class _BadModes:
        source_id = "synthetic_source"
        supported_modes = frozenset()

    for bad_adapter in (_MissingId(), _MissingModes(), _BadModes()):
        with pytest.raises(SourceContractError):
            ingest_source(
                adapter=bad_adapter,  # type: ignore[arg-type]
                request=NetworkRequest(),
                raw_root=raw_root,
                max_payload_bytes=1024,
            )

    # Unexpected acquisition error & SourceParsingError without snapshot get wrapped cleanly
    class _CrashingRetrieveAdapter(FakeNetworkAdapter):
        def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
            raise RuntimeError("boom")

    with pytest.raises(SourceAcquisitionError, match="failed during NETWORK"):
        ingest_source(
            adapter=_CrashingRetrieveAdapter(),
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=1024,
        )

    class _ParsingErrorNoSnapshotAdapter(FakeNetworkAdapter):
        def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
            raise SourceParsingError("bad format")

    with pytest.raises(SourceParsingError, match="bad format") as exc_info:
        ingest_source(
            adapter=_ParsingErrorNoSnapshotAdapter(),
            request=NetworkRequest(),
            raw_root=raw_root,
            max_payload_bytes=1024,
        )
    assert exc_info.value.snapshot is not None
    assert verify_raw_snapshot(exc_info.value.snapshot.snapshot_dir)

    # LocalExportRequest adapter tampering checks in _validate_acquired_payload
    export_file = tmp_path / "export.csv"
    export_bytes = b"market,price\nMarket A,7100\n"
    export_file.write_bytes(export_bytes)
    export_sha = hashlib.sha256(export_bytes).hexdigest()
    local_req = LocalExportRequest(
        path=export_file,
        provenance_uri="https://example.invalid/export.csv",
        expected_sha256=export_sha,
        retrieved_at=_utc(10),
        provenance_reference="Audit log #1",
    )

    class _TamperedLocalAdapter:
        def __init__(self, override: AcquiredPayload) -> None:
            self._override = override

        @property
        def source_id(self) -> str:
            return "synthetic_local_source"

        @property
        def supported_modes(self) -> frozenset[AcquisitionMode]:
            return frozenset({AcquisitionMode.LOCAL_EXPORT})

        def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
            raise UnsupportedAcquisitionModeError("local only")

        def load_local(self, request: LocalExportRequest) -> AcquiredPayload:
            return self._override

        def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
            return _parse_csv_snapshot(self.source_id, snapshot)

    with pytest.raises(LocalExportVerificationError, match="SHA-256"):
        ingest_source(
            adapter=_TamperedLocalAdapter(
                AcquiredPayload(
                    source_id="synthetic_local_source",
                    acquisition_mode=AcquisitionMode.LOCAL_EXPORT,
                    payload=b"tampered",
                    retrieved_at=_utc(10),
                    provenance_uri="https://example.invalid/export.csv",
                    file_extension="csv",
                    provenance_reference="Audit log #1",
                )
            ),
            request=local_req,
            raw_root=raw_root,
            max_payload_bytes=4096,
        )

    with pytest.raises(SourceContractError, match="retrieved_at"):
        ingest_source(
            adapter=_TamperedLocalAdapter(
                AcquiredPayload(
                    source_id="synthetic_local_source",
                    acquisition_mode=AcquisitionMode.LOCAL_EXPORT,
                    payload=export_bytes,
                    retrieved_at=_utc(11),
                    provenance_uri="https://example.invalid/export.csv",
                    file_extension="csv",
                    provenance_reference="Audit log #1",
                )
            ),
            request=local_req,
            raw_root=raw_root,
            max_payload_bytes=4096,
        )

    with pytest.raises(SourceContractError, match="provenance_uri"):
        ingest_source(
            adapter=_TamperedLocalAdapter(
                AcquiredPayload(
                    source_id="synthetic_local_source",
                    acquisition_mode=AcquisitionMode.LOCAL_EXPORT,
                    payload=export_bytes,
                    retrieved_at=_utc(10),
                    provenance_uri="https://example.invalid/other.csv",
                    file_extension="csv",
                    provenance_reference="Audit log #1",
                )
            ),
            request=local_req,
            raw_root=raw_root,
            max_payload_bytes=4096,
        )
