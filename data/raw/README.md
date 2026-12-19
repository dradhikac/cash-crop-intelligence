# Raw Data

## Purpose
This directory stores original agricultural market, weather, and auxiliary source payloads along with acquisition metadata (such as ingestion timestamps and dataset fingerprints).

## Permitted Contents
- Unmodified source downloads, snapshots, and raw acquisition metadata files generated locally.

## Restrictions
- Preserve raw datasets as immutable snapshots without destructive modification.
- Actual raw datasets and generated manifests must not be committed to Git (contents under `data/raw/*`, except this README, are ignored by `.gitignore`).

## Immutable Raw Snapshot Storage Architecture

Processed pipelines persist raw bytes through `src/kccpi/raw_storage.py` (`store_raw_snapshot` and `verify_raw_snapshot`) before any parsing, cleaning, unit conversion, or validation occurs.

### Directory Layout

```text
data/raw/
└── <source_id>/
    └── <YYYY>/
        └── <MM>/
            └── <DD>/
                └── <UTC-YYYYMMDDTHHMMSSffffffZ>_<sha256>/
                    ├── payload.<ext>
                    └── manifest.json
```

### Design Guarantees & Boundaries

- **Source Identifiers**: Strictly lowercase identifiers matching `^[a-z][a-z0-9_]{0,127}$` prevent path traversal, OS separators, or cross-source namespace collisions.
- **Exact Byte Preservation**: Supplied `bytes` are hashed (`SHA-256`, `64` lowercase hex chars) and written verbatim—preserving BOMs, encodings, CRLF/LF endings, whitespace, binary payloads, and empty responses.
- **Content vs. Acquisition Identity**: `snapshot_hash` identifies payload bytes, whereas `source_snapshot_id` (`<source_id>_<UTC-ts>_<sha256>`) distinguishes repeated retrievals over time.
- **JSON Manifest (`v1.0.0`)**: Records `manifest_version`, `source_id`, `source_snapshot_id`, UTC `retrieved_at`, credential-sanitised `provenance_uri` (query/fragment stripped; secrets rejected), `snapshot_hash`, `snapshot_hash_algorithm`, `byte_count`, `payload_filename`, `file_extension`, and optional `content_type`. Retrieval time does not imply historical source `published_at` or forecasting `available_at`.
- **No-Clobber Overwrite Protection & Concurrency**: Snapshots are staged in a temporary directory, verified on disk, published atomically without overwriting completed destinations, and fail safely on incomplete destinations or conflicting metadata (`SnapshotConflictError`, `SnapshotIntegrityError`). Repeated identical acquisitions verify existing integrity and return `reused_existing=True`.
- **Integrity Verification (`verify_raw_snapshot`)**: Validates manifest fields, identity consistency, symlink/reparse safety, directory containment, byte count, and SHA-256 checksum via bounded `1 MiB` chunked reads without mutating files. Note that SHA-256 protects against accidental corruption, not malicious simultaneous alteration of both payload and manifest; immutability is enforced by the storage API rather than OS write-once flags.
- **CPU / Memory Scope**: Uses Python's standard library only; `store_raw_snapshot` expects the caller's payload `bytes` to fit comfortably in memory.

### Synthetic Usage Example

```python
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from kccpi.raw_storage import store_raw_snapshot, verify_raw_snapshot

payload = b"commodity,modal_price\nSynthetic Crop,7200\n"

with TemporaryDirectory() as directory:
    snapshot = store_raw_snapshot(
        raw_root=Path(directory),
        source_id="synthetic_test_source",
        payload=payload,
        retrieved_at=datetime(2025, 1, 6, 10, 30, tzinfo=timezone.utc),
        provenance_uri="https://example.invalid/prices",
        file_extension="csv",
        content_type="text/csv",
    )

    assert verify_raw_snapshot(snapshot.snapshot_dir)
    print(snapshot.snapshot_hash)
```
