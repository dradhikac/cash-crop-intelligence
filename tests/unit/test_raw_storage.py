"""Unit tests for immutable raw source snapshot storage and integrity verification."""

from __future__ import annotations

import hashlib
import json
import os
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

import kccpi.raw_storage as raw_storage
from kccpi.raw_storage import (
    HASH_ALGORITHM,
    MANIFEST_VERSION,
    RawSnapshotError,
    SnapshotConflictError,
    SnapshotIntegrityError,
    store_raw_snapshot,
    verify_raw_snapshot,
)


def _utc(
    year: int = 2025,
    month: int = 1,
    day: int = 6,
    hour: int = 10,
    minute: int = 30,
    second: int = 15,
    microsecond: int = 123456,
) -> datetime:
    return datetime(year, month, day, hour, minute, second, microsecond, tzinfo=timezone.utc)


def test_store_raw_snapshot_creates_expected_layout_and_manifest(tmp_path: Path) -> None:
    payload = b"commodity,modal_price\nGroundnut,6400\n"
    expected_hash = hashlib.sha256(payload).hexdigest()
    retrieved_at = _utc()

    snapshot = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=retrieved_at,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
        content_type="text/csv",
    )

    expected_dir = (
        tmp_path
        / "agmarknet_mandi_prices"
        / "2025"
        / "01"
        / "06"
        / f"20250106T103015123456Z_{expected_hash}"
    )
    assert snapshot.source_id == "agmarknet_mandi_prices"
    assert snapshot.snapshot_hash == expected_hash
    assert (
        snapshot.source_snapshot_id == f"agmarknet_mandi_prices_20250106T103015123456Z_{expected_hash}"
    )
    assert snapshot.snapshot_dir == expected_dir.resolve()
    assert snapshot.payload_path == snapshot.snapshot_dir / "payload.csv"
    assert snapshot.manifest_path == snapshot.snapshot_dir / "manifest.json"
    assert snapshot.retrieved_at == retrieved_at
    assert snapshot.byte_count == len(payload)
    assert snapshot.reused_existing is False

    assert snapshot.payload_path.read_bytes() == payload
    raw_manifest = snapshot.manifest_path.read_text(encoding="utf-8")
    assert raw_manifest.endswith("\n")
    manifest = json.loads(raw_manifest)
    assert manifest == {
        "manifest_version": MANIFEST_VERSION,
        "source_id": "agmarknet_mandi_prices",
        "source_snapshot_id": snapshot.source_snapshot_id,
        "retrieved_at": "2025-01-06T10:30:15.123456Z",
        "provenance_uri": "https://example.invalid/prices",
        "snapshot_hash": expected_hash,
        "snapshot_hash_algorithm": HASH_ALGORITHM,
        "byte_count": len(payload),
        "payload_filename": "payload.csv",
        "file_extension": "csv",
        "content_type": "text/csv",
    }
    assert verify_raw_snapshot(snapshot.snapshot_dir) is True


@pytest.mark.parametrize(
    ("payload", "extension"),
    [
        (b"col1,col2\nKarnataka,7200\n", "csv"),
        (b'{\n  "records":   [ 1,  2, 3 ]\n}\n', "json"),
        (b"a,b\r\n1,2\r\n", "csv"),  # CRLF preserved verbatim
        (b"\xef\xbb\xbfState,Price\r\nKarnataka,7100\r\n", "csv"),  # UTF-8 BOM preserved
        (bytes(range(256)), "bin"),  # Arbitrary binary bytes preserved
        (b"", "txt"),  # Empty byte payload allowed cleanly
    ],
)
def test_exact_byte_preservation_across_payload_types(
    tmp_path: Path,
    payload: bytes,
    extension: str,
) -> None:
    snapshot = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="synthetic_source",
        payload=payload,
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/export",
        file_extension=extension,
    )

    assert snapshot.byte_count == len(payload)
    assert snapshot.snapshot_hash == hashlib.sha256(payload).hexdigest()
    assert len(snapshot.snapshot_hash) == 64
    assert snapshot.payload_path.read_bytes() == payload
    assert verify_raw_snapshot(snapshot.snapshot_dir) is True


def test_repeated_content_scenarios(tmp_path: Path) -> None:
    payload = b"price,date\n7200,2025-01-06\n"
    ts1 = _utc(hour=10)
    ts2 = _utc(hour=12)

    # Scenario A: identical source, timestamp, bytes, metadata -> reused_existing=True
    first = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=ts1,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
        content_type="text/csv",
    )
    manifest_before = first.manifest_path.read_bytes()
    payload_before = first.payload_path.read_bytes()

    retry = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=ts1,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
        content_type="text/csv",
    )
    assert retry.reused_existing is True
    assert retry.snapshot_dir == first.snapshot_dir
    assert retry.source_snapshot_id == first.source_snapshot_id
    assert first.manifest_path.read_bytes() == manifest_before
    assert first.payload_path.read_bytes() == payload_before

    # Scenario B: same source & bytes, different timestamp -> distinct acquisition snapshot
    later = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=ts2,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )
    assert later.reused_existing is False
    assert later.snapshot_hash == first.snapshot_hash
    assert later.snapshot_dir != first.snapshot_dir
    assert later.source_snapshot_id != first.source_snapshot_id

    # Scenario C: same source & timestamp, different bytes -> distinct snapshot
    different_bytes = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=b"price,date\n7300,2025-01-06\n",
        retrieved_at=ts1,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )
    assert different_bytes.snapshot_hash != first.snapshot_hash
    assert different_bytes.snapshot_dir != first.snapshot_dir

    # Scenario D: different source, identical bytes & timestamp -> isolated namespace
    other_source = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="data_gov_in_mandi_prices",
        payload=payload,
        retrieved_at=ts1,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
        content_type="text/csv",
    )
    assert other_source.snapshot_hash == first.snapshot_hash
    assert other_source.snapshot_dir != first.snapshot_dir
    assert other_source.source_snapshot_id != first.source_snapshot_id


def test_overwrite_protection_conflicting_metadata_corrupt_and_incomplete(tmp_path: Path) -> None:
    payload = b"synthetic,data\n1,2\n"
    base = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/v1",
        file_extension="csv",
        content_type="text/csv",
    )
    original_manifest = base.manifest_path.read_bytes()
    original_payload = base.payload_path.read_bytes()

    # Scenario E: different provenance, extension, or content type -> SnapshotConflictError
    with pytest.raises(SnapshotConflictError, match="conflicts"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/v2",
            file_extension="csv",
            content_type="text/csv",
        )
    with pytest.raises(SnapshotConflictError, match="conflicts"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/v1",
            file_extension="txt",
            content_type="text/csv",
        )
    with pytest.raises(SnapshotConflictError, match="conflicts"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/v1",
            file_extension="csv",
            content_type="application/octet-stream",
        )
    assert base.manifest_path.read_bytes() == original_manifest
    assert base.payload_path.read_bytes() == original_payload

    # Scenario F1: corrupted payload -> SnapshotIntegrityError, never repaired
    base.payload_path.write_bytes(b"corrupted!")
    with pytest.raises(SnapshotIntegrityError):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/v1",
            file_extension="csv",
            content_type="text/csv",
        )
    assert base.payload_path.read_bytes() == b"corrupted!"

    # Scenario F2: corrupted manifest -> SnapshotIntegrityError, never replaced
    base.manifest_path.write_text("{malformed", encoding="utf-8")
    with pytest.raises(SnapshotIntegrityError):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/v1",
            file_extension="csv",
            content_type="text/csv",
        )
    assert base.manifest_path.read_text(encoding="utf-8") == "{malformed"

    # Scenario G: pre-existing incomplete destination without manifest -> SnapshotConflictError
    ts2 = _utc(day=7)
    digest = hashlib.sha256(payload).hexdigest()
    incomplete_dir = (
        tmp_path / "agmarknet_mandi_prices" / "2025" / "01" / "07" / (f"20250107T103015123456Z_{digest}")
    )
    incomplete_dir.mkdir(parents=True)
    partial_file = incomplete_dir / "payload.csv"
    partial_file.write_bytes(payload)

    with pytest.raises(SnapshotConflictError, match="Incomplete"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=ts2,
            provenance_uri="https://example.invalid/v1",
            file_extension="csv",
            content_type="text/csv",
        )
    assert partial_file.read_bytes() == payload
    assert not (incomplete_dir / "manifest.json").exists()


@pytest.mark.parametrize(
    "bad_source_id",
    [
        "",
        "InvalidUpper",
        "1starts_with_digit",
        "../outside",
        "../../secrets",
        "source/name",
        "source\\name",
        "C:\\outside",
        ".",
        "..",
        "bad-hyphen",
        "a" * 129,
    ],
)
def test_validation_rejects_invalid_and_traversal_source_ids(
    tmp_path: Path,
    bad_source_id: str,
) -> None:
    with pytest.raises(ValueError):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id=bad_source_id,
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )


@pytest.mark.parametrize(
    "bad_ext",
    [
        "",
        ".csv",
        "CSV",
        "csv/../evil",
        "a/b",
        "a\\b",
        "C:\\evil",
        "exe",
        "sh",
    ],
)
def test_validation_rejects_invalid_file_extensions(tmp_path: Path, bad_ext: str) -> None:
    with pytest.raises(ValueError):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension=bad_ext,
        )


def test_validation_rejects_bad_types_naive_ts_and_secret_provenance(tmp_path: Path) -> None:
    with pytest.raises(TypeError, match="raw_root"):
        store_raw_snapshot(
            raw_root=str(tmp_path),  # type: ignore[arg-type]
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )

    with pytest.raises(TypeError, match="bytes"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload="not-bytes",  # type: ignore[arg-type]
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )

    with pytest.raises(ValueError, match="timezone-aware"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=datetime(2025, 1, 6, 10, 30),  # naive
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )

    for bad_uri in ("", "   ", "ftp://example.invalid/prices", "/local/file/path"):
        with pytest.raises(ValueError):
            store_raw_snapshot(
                raw_root=tmp_path,
                source_id="valid_source",
                payload=b"x",
                retrieved_at=_utc(),
                provenance_uri=bad_uri,
                file_extension="csv",
            )

    secret_token = "SUPER_SECRET_KEY_98765"
    for secret_uri in (
        f"https://user:{secret_token}@example.invalid/prices",
        f"https://example.invalid/prices?api_key={secret_token}&crop=cotton",
        f"https://example.invalid/prices#token={secret_token}",
    ):
        with pytest.raises(ValueError) as exc_info:
            store_raw_snapshot(
                raw_root=tmp_path,
                source_id="valid_source",
                payload=b"x",
                retrieved_at=_utc(),
                provenance_uri=secret_uri,
                file_extension="csv",
            )
        assert secret_token not in str(exc_info.value)

    # Benign query/fragment stripped deterministically
    clean = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="valid_source",
        payload=b"x",
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/prices?crop=groundnut#top",
        file_extension="csv",
    )
    assert json.loads(clean.manifest_path.read_text())["provenance_uri"] == (
        "https://example.invalid/prices"
    )

    for bad_ct in ("", "not-a-mime", "text/csv\nEvil: header"):
        with pytest.raises(ValueError, match="content_type"):
            store_raw_snapshot(
                raw_root=tmp_path,
                source_id="valid_source",
                payload=b"x",
                retrieved_at=_utc(),
                provenance_uri="https://example.invalid/prices",
                file_extension="csv",
                content_type=bad_ct,
            )


def test_timestamp_conversion_microseconds_and_utc_date_boundary(tmp_path: Path) -> None:
    payload = b"price\n7000\n"
    ist = ZoneInfo("Asia/Kolkata")
    # 2025-01-07 01:15:30.654321 +05:30 == 2025-01-06 19:45:30.654321 UTC (previous calendar day!)
    ist_ts = datetime(2025, 1, 7, 1, 15, 30, 654321, tzinfo=ist)
    utc_ts = datetime(2025, 1, 6, 19, 45, 30, 654321, tzinfo=timezone.utc)

    from_ist = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=ist_ts,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )
    from_utc = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=payload,
        retrieved_at=utc_ts,
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )

    assert from_ist.retrieved_at == utc_ts
    assert from_ist.snapshot_dir.parts[-4:-1] == ("2025", "01", "06")
    assert from_ist.snapshot_dir.name.startswith("20250106T194530654321Z_")
    assert from_utc.reused_existing is True
    assert from_utc.source_snapshot_id == from_ist.source_snapshot_id


def test_verify_raw_snapshot_rejects_all_tampered_and_corrupted_states(tmp_path: Path) -> None:
    def _create_isolated(subdir: str) -> raw_storage.RawSnapshot:
        return store_raw_snapshot(
            raw_root=tmp_path / subdir,
            source_id="agmarknet_mandi_prices",
            payload=b"a,b\n1,2\n",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )

    assert verify_raw_snapshot(tmp_path / "does_not_exist") is False

    # Missing payload
    s1 = _create_isolated("case1")
    s1.payload_path.unlink()
    assert verify_raw_snapshot(s1.snapshot_dir) is False

    # Missing manifest
    s2 = _create_isolated("case2")
    s2.manifest_path.unlink()
    assert verify_raw_snapshot(s2.snapshot_dir) is False

    # Malformed JSON
    s3 = _create_isolated("case3")
    s3.manifest_path.write_text("{bad-json", encoding="utf-8")
    assert verify_raw_snapshot(s3.snapshot_dir) is False

    # Incorrect byte_count
    s4 = _create_isolated("case4")
    m4 = json.loads(s4.manifest_path.read_text(encoding="utf-8"))
    m4["byte_count"] = 999
    s4.manifest_path.write_text(json.dumps(m4), encoding="utf-8")
    assert verify_raw_snapshot(s4.snapshot_dir) is False

    # Incorrect SHA-256 hash
    s5 = _create_isolated("case5")
    s5.payload_path.write_bytes(b"a,b\n1,3\n")
    assert verify_raw_snapshot(s5.snapshot_dir) is False

    # Unsupported manifest version
    s6 = _create_isolated("case6")
    m6 = json.loads(s6.manifest_path.read_text(encoding="utf-8"))
    m6["manifest_version"] = "9.9.9"
    s6.manifest_path.write_text(json.dumps(m6), encoding="utf-8")
    assert verify_raw_snapshot(s6.snapshot_dir) is False

    # Unsafe payload_filename
    s7 = _create_isolated("case7")
    m7 = json.loads(s7.manifest_path.read_text(encoding="utf-8"))
    m7["payload_filename"] = "../../outside.csv"
    s7.manifest_path.write_text(json.dumps(m7), encoding="utf-8")
    assert verify_raw_snapshot(s7.snapshot_dir) is False

    # Tampered source_snapshot_id
    s8 = _create_isolated("case8")
    m8 = json.loads(s8.manifest_path.read_text(encoding="utf-8"))
    m8["source_snapshot_id"] = "tampered_id"
    s8.manifest_path.write_text(json.dumps(m8), encoding="utf-8")
    assert verify_raw_snapshot(s8.snapshot_dir) is False


def test_verify_and_store_reject_symlink_payload_when_supported(tmp_path: Path) -> None:
    snap = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=b"price\n7200\n",
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )
    outside = tmp_path / "outside.csv"
    outside.write_bytes(b"price\n7200\n")
    snap.payload_path.unlink()

    try:
        os.symlink(outside, snap.payload_path)
    except OSError as exc:
        pytest.skip(f"OS does not permit unprivileged symlinks: {exc}")

    assert verify_raw_snapshot(snap.snapshot_dir) is False


def test_simulated_write_and_publication_failures_clean_staging(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = b"price\n7100\n"
    day_dir = tmp_path / "agmarknet_mandi_prices" / "2025" / "01" / "06"

    # Simulated payload hashing failure (simulating write/read failure mid-stage)
    def _fail_hash(_path: Path) -> tuple[int, str]:
        raise OSError("Simulated disk write error")

    monkeypatch.setattr(raw_storage, "_hash_file_chunked", _fail_hash)
    with pytest.raises(OSError, match="Simulated disk write error"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )
    assert list(day_dir.iterdir()) == []
    monkeypatch.undo()

    # Simulated manifest write / json dumps failure
    def _fail_json(*_args: object, **_kwargs: object) -> str:
        raise OSError("Simulated manifest encoding failure")

    monkeypatch.setattr(raw_storage.json, "dumps", _fail_json)
    with pytest.raises(OSError, match="Simulated manifest encoding failure"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )
    assert list(day_dir.iterdir()) == []
    monkeypatch.undo()

    # Simulated atomic rename publication failure
    def _fail_rename(_src: object, _dst: object) -> None:
        raise OSError(5, "Simulated publication rename failure")

    monkeypatch.setattr(raw_storage.os, "rename", _fail_rename)
    with pytest.raises(RawSnapshotError, match="publish"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="agmarknet_mandi_prices",
            payload=payload,
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )
    assert list(day_dir.iterdir()) == []


def test_concurrent_identical_and_conflicting_publication(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = b"commodity,price\nGroundnut,6400\n"
    real_rename = os.rename
    barrier_identical = threading.Barrier(2)

    def _synchronized_rename(src: Path | str, dst: Path | str) -> None:
        barrier_identical.wait(timeout=5)
        real_rename(src, dst)

    monkeypatch.setattr(raw_storage.os, "rename", _synchronized_rename)

    results: list[raw_storage.RawSnapshot] = []
    errors: list[Exception] = []

    def _worker_identical(root: Path) -> None:
        try:
            snap = store_raw_snapshot(
                raw_root=root,
                source_id="agmarknet_mandi_prices",
                payload=payload,
                retrieved_at=_utc(),
                provenance_uri="https://example.invalid/prices",
                file_extension="csv",
                content_type="text/csv",
            )
            results.append(snap)
        except Exception as exc:  # pragma: no cover - asserted empty below
            errors.append(exc)

    root_identical = tmp_path / "identical"
    t1 = threading.Thread(target=_worker_identical, args=(root_identical,))
    t2 = threading.Thread(target=_worker_identical, args=(root_identical,))
    t1.start()
    t2.start()
    t1.join(timeout=10)
    t2.join(timeout=10)

    assert not errors
    assert len(results) == 2
    assert sorted(r.reused_existing for r in results) == [False, True]
    assert verify_raw_snapshot(results[0].snapshot_dir) is True

    # Conflicting concurrent writers with different metadata -> 1 succeeds, 1 raises SnapshotConflictError
    barrier_conflict = threading.Barrier(2)

    def _synchronized_conflict_rename(src: Path | str, dst: Path | str) -> None:
        barrier_conflict.wait(timeout=5)
        real_rename(src, dst)

    monkeypatch.setattr(raw_storage.os, "rename", _synchronized_conflict_rename)
    root_conflict = tmp_path / "conflict"
    c_results: list[raw_storage.RawSnapshot] = []
    c_errors: list[Exception] = []

    def _worker_conflict(uri: str) -> None:
        try:
            c_results.append(
                store_raw_snapshot(
                    raw_root=root_conflict,
                    source_id="agmarknet_mandi_prices",
                    payload=payload,
                    retrieved_at=_utc() + timedelta(seconds=1),
                    provenance_uri=uri,
                    file_extension="csv",
                )
            )
        except Exception as exc:
            c_errors.append(exc)

    c1 = threading.Thread(target=_worker_conflict, args=("https://example.invalid/a",))
    c2 = threading.Thread(target=_worker_conflict, args=("https://example.invalid/b",))
    c1.start()
    c2.start()
    c1.join(timeout=10)
    c2.join(timeout=10)

    assert len(c_results) == 1
    assert len(c_errors) == 1
    assert isinstance(c_errors[0], SnapshotConflictError)
    assert verify_raw_snapshot(c_results[0].snapshot_dir) is True


def test_store_raw_snapshot_rejects_type_and_parent_path_conflicts(tmp_path: Path) -> None:
    regular_file = tmp_path / "file_not_dir"
    regular_file.write_text("x", encoding="utf-8")

    with pytest.raises(RawSnapshotError, match="not a directory"):
        store_raw_snapshot(
            raw_root=regular_file,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )

    source_as_file = tmp_path / "valid_source"
    source_as_file.write_text("blocking-file", encoding="utf-8")
    with pytest.raises(RawSnapshotError, match="regular file"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )

    with pytest.raises(TypeError, match="source_id"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id=123,  # type: ignore[arg-type]
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )
    with pytest.raises(TypeError, match="file_extension"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension=123,  # type: ignore[arg-type]
        )
    with pytest.raises(TypeError, match="content_type"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
            content_type=123,  # type: ignore[arg-type]
        )
    with pytest.raises(TypeError, match="retrieved_at"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at="2025-01-06T10:30:00Z",  # type: ignore[arg-type]
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
        )
    with pytest.raises(TypeError, match="provenance_uri"):
        store_raw_snapshot(
            raw_root=tmp_path,
            source_id="valid_source",
            payload=b"x",
            retrieved_at=_utc(),
            provenance_uri=123,  # type: ignore[arg-type]
            file_extension="csv",
        )


def test_verify_raw_snapshot_rejects_additional_manifest_and_dir_defects(tmp_path: Path) -> None:
    assert verify_raw_snapshot("not-a-path") is False  # type: ignore[arg-type]

    file_target = tmp_path / "regular_file"
    file_target.write_text("x", encoding="utf-8")
    assert verify_raw_snapshot(file_target) is False

    base = store_raw_snapshot(
        raw_root=tmp_path,
        source_id="agmarknet_mandi_prices",
        payload=b"a,b\n1,2\n",
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
        content_type="text/csv",
    )
    valid_manifest = json.loads(base.manifest_path.read_text(encoding="utf-8"))

    # Non-dict manifest root JSON
    base.manifest_path.write_text('["not", "an", "object"]', encoding="utf-8")
    assert verify_raw_snapshot(base.snapshot_dir) is False

    # Missing required field
    missing_field = dict(valid_manifest)
    missing_field.pop("content_type")
    base.manifest_path.write_text(json.dumps(missing_field), encoding="utf-8")
    assert verify_raw_snapshot(base.snapshot_dir) is False

    # Invalid individual manifest fields
    tamper_cases: list[dict[str, object]] = [
        {"snapshot_hash_algorithm": "MD5"},
        {"source_id": "INVALID"},
        {"snapshot_hash": "short"},
        {"retrieved_at": "2025-01-06T10:30:00"},
        {"provenance_uri": "https://example.invalid/prices?extra=1"},
        {"file_extension": "exe"},
        {"byte_count": -1},
        {"byte_count": True},
        {"content_type": "invalid"},
    ]
    for patch in tamper_cases:
        tampered = dict(valid_manifest)
        tampered.update(patch)
        base.manifest_path.write_text(json.dumps(tampered), encoding="utf-8")
        assert verify_raw_snapshot(base.snapshot_dir) is False

    # Restore valid manifest and test renamed directory mismatch
    base.manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
    assert verify_raw_snapshot(base.snapshot_dir) is True
    renamed_dir = base.snapshot_dir.parent / "20250106T103015123456Z_renamed"
    base.snapshot_dir.rename(renamed_dir)
    assert verify_raw_snapshot(renamed_dir) is False

    # Payload path is a directory instead of a regular file
    dir_snap = store_raw_snapshot(
        raw_root=tmp_path / "dir_payload",
        source_id="agmarknet_mandi_prices",
        payload=b"a,b\n1,2\n",
        retrieved_at=_utc(),
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
    )
    dir_snap.payload_path.unlink()
    dir_snap.payload_path.mkdir()
    assert verify_raw_snapshot(dir_snap.snapshot_dir) is False
