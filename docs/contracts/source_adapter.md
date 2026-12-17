Contract: KCCPI Source Adapter Contract
Version: 1.0.0
Status: IMPLEMENTED — REAL SOURCE ADAPTERS PENDING

# KCCPI Source Adapter Contract

## 1. Contract Metadata

- **Package**: `kccpi.sources` (`src/kccpi/sources/__init__.py`, `src/kccpi/sources/base.py`)
- **Contract version**: `1.0.0`
- **Status**: `IMPLEMENTED — REAL SOURCE ADAPTERS PENDING`
- **Dependencies**: Python 3.11 standard library (`dataclasses`, `datetime`, `enum`, `hashlib`, `hmac`, `os`, `pathlib`, `re`, `stat`, `typing`, `urllib.parse`), `pandas`, and `kccpi.raw_storage`.

## 2. Purpose and Responsibilities

All external KCCPI sources (mandi prices, market arrivals, weather, MSP, agricultural statistics) must share one deterministic acquisition and parsing boundary before canonical validation:

| Component | Responsibility | Excluded responsibilities |
|---|---|---|
| **Source adapter** (`SourceAdapter`) | `source_id`, `supported_modes`, explicit `retrieve()` / `load_local()`, source-specific `parse(snapshot)` | Raw snapshot hashing, manifest creation, canonical units, alias mapping, feature engineering |
| **Shared orchestration** (`ingest_source`) | Validate modes/metadata, enforce `max_payload_bytes`, invoke `store_raw_snapshot` & `verify_raw_snapshot`, enforce snapshot-before-parse, validate parsed outputs | HTTP client retries, canonical validation |
| **Raw storage** (`kccpi.raw_storage`) | Immutable exact-byte persistence, `SHA-256`, `manifest.json` (`v1.0.0`), overwrite protection, integrity verification | Parsing or source semantics |
| **Canonical validation** *(future)* | Canonical fields, unit conversions, geographic/crop/variety/grade resolution, duplicate resolution, point-in-time `available_at` | Raw acquisition |

## 3. Acquisition Modes

`AcquisitionMode(StrEnum)` defines exactly two explicit pathways:

- `AcquisitionMode.NETWORK = "NETWORK"` — bounded retrieval from verified official APIs/endpoints.
- `AcquisitionMode.LOCAL_EXPORT = "LOCAL_EXPORT"` — verified loading of manually downloaded local exports.

No implicit fallback occurs between modes: missing local exports never trigger network downloads, and failing network requests never substitute local exports.

## 4. Public Interface

- **Protocol**: `SourceAdapter` (`@runtime_checkable` `Protocol`)
- **Enum**: `AcquisitionMode`
- **Requests & Results**: `NetworkRequest`, `LocalExportRequest`, `AcquiredPayload`, `ParsedSourceData`, `SourceIngestionResult`
- **Shared Functions**:
  - `load_verified_local_export(*, source_id, request, file_extension, content_type=None, max_payload_bytes) -> AcquiredPayload`
  - `ingest_source(*, adapter, request, raw_root, max_payload_bytes) -> SourceIngestionResult`
- **Exceptions**: `SourceAdapterError` base -> `UnsupportedAcquisitionModeError`, `SourceAcquisitionError` (`LocalExportVerificationError`), `SourceParsingError` (carries `snapshot: RawSnapshot | None`), `SourceContractError`.

## 5. Request and Result Contracts

- **`NetworkRequest`**: Optional `start_date: date | None` and `end_date: date | None` (must both be supplied or both omitted; `start_date <= end_date`; calendar `date` only, not `datetime`). Stores zero API keys or auth headers.
- **`LocalExportRequest`**: Required `path: Path`, `provenance_uri: str` (sanitised, non-secret), `expected_sha256: str` (64 hex chars, normalised lowercase), timezone-aware `retrieved_at: datetime` (normalised UTC), and non-empty single-line `provenance_reference: str`.
- **`AcquiredPayload`**: Holds exact `payload: bytes` (`field(repr=False)`), verified `source_id`, `acquisition_mode`, UTC `retrieved_at`, sanitised `provenance_uri`, validated `file_extension`, optional `content_type`, and optional `provenance_reference`.
- **`ParsedSourceData`**: Holds `source_id`, `records: pd.DataFrame` (frozen wrapper; callers must treat underlying DataFrame safely without unnecessary copies), `source_snapshot_id`, `snapshot_hash`, and `warnings: tuple[str, ...]`.
- **`SourceIngestionResult`**: Bundles `source_id`, `acquisition_mode`, `snapshot: RawSnapshot`, `parsed: ParsedSourceData`, and `record_count` property.

## 6. Acquisition Lifecycle

```text
Request (NetworkRequest | LocalExportRequest)
        -> Validate adapter capabilities & acquisition mode
        -> retrieve() or load_local() -> validate AcquiredPayload & size limit
        -> store_raw_snapshot() -> verify_raw_snapshot() [pre-parse gate]
        -> adapter.parse(snapshot) -> validate ParsedSourceData
        -> verify_raw_snapshot() [post-parse check] -> SourceIngestionResult
```

## 7. Verified Local Export Requirements

`load_verified_local_export()` requires an explicit `max_payload_bytes` ceiling, checks regular-file safety (rejecting missing paths, directories, and symlinks/reparse points), streams bounded chunks cleanly without reading oversized files into memory, compares computed `SHA-256` against `expected_sha256` via constant-time `hmac.compare_digest`, and leaves original exports untouched. A matching `SHA-256` never proves official origin by itself; callers must supply verified `provenance_uri`, recorded `retrieved_at` (never guessed from file mtime), and `provenance_reference`.

## 8. Raw Snapshot Integration

`ingest_source()` delegates persistence exclusively to `store_raw_snapshot()` and `verify_raw_snapshot()` (`kccpi.raw_storage`, manifest `v1.0.0`). Note that `LocalExportRequest.provenance_reference` is retained on `AcquiredPayload` without modifying the `v1.0.0` `manifest.json` schema. When `adapter.parse(snapshot)` raises an exception, `ingest_source()` preserves the verified raw snapshot and raises `SourceParsingError(..., snapshot=snapshot)`.

## 9. Source Parsing Responsibilities

`parse(snapshot: RawSnapshot)` reads bytes solely from `snapshot.payload_path`, preserves original source column names and row semantics (plus any warnings or record locators), performs zero network calls or snapshot edits, and defers canonical mapping, unit normalisation, duplicate resolution, and feature engineering downstream.

## 10. Temporal and Provenance Requirements

Adapters must preserve `retrieved_at` truthfully without inventing `published_at`, `first_seen_at`, or historical `available_at` latency assumptions. Reused retries retain existing raw manifests cleanly.

## 11. Error Handling

Unsupported modes fail prior to acquisition (`UnsupportedAcquisitionModeError`); local size/file/checksum errors raise `LocalExportVerificationError`; oversized or failed acquisitions raise `SourceAcquisitionError`; adapter contract mismatches raise `SourceContractError`; parsing errors raise `SourceParsingError` with preserved `.snapshot`; raw storage failures propagate `RawSnapshotError` subclasses (`SnapshotConflictError`, `SnapshotIntegrityError`) before `parse()` runs.

## 12. Security Requirements

Requests never carry credentials or API keys; `provenance_uri` rejects embedded user/password credentials, sensitive query keys (`api_key`, `token`, `secret`, etc.), and sensitive fragments without echoing rejected values in exception messages; `AcquiredPayload.__repr__` omits raw payload bytes; raw archives are never auto-decompressed. Note that input validation does not cryptographically authenticate upstream providers.

## 13. CPU and Memory Limitations

The abstraction relies strictly on the Python standard library and `pandas` with bounded single-process file reads. Because `AcquiredPayload` holds complete `bytes` in memory, future adapters retrieving large responses must enforce response-size bounds during HTTP streaming rather than relying solely on post-retrieval validation.

## 14. Adding a Future Source Adapter

Complete offline example using `TemporaryDirectory` and synthetic bytes:

```python
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from kccpi.raw_storage import RawSnapshot
from kccpi.sources import (
    AcquiredPayload,
    AcquisitionMode,
    LocalExportRequest,
    NetworkRequest,
    ParsedSourceData,
    ingest_source,
)


class SyntheticExampleAdapter:
    @property
    def source_id(self) -> str:
        return "synthetic_example_source"

    @property
    def supported_modes(self) -> frozenset[AcquisitionMode]:
        return frozenset({AcquisitionMode.NETWORK})

    def retrieve(self, request: NetworkRequest) -> AcquiredPayload:
        return AcquiredPayload(
            source_id=self.source_id,
            acquisition_mode=AcquisitionMode.NETWORK,
            payload=b"Market,Modal Price\nSynthetic Mandi,7200\n",
            retrieved_at=datetime(2025, 1, 6, 10, 30, tzinfo=timezone.utc),
            provenance_uri="https://example.invalid/prices",
            file_extension="csv",
            content_type="text/csv",
        )

    def load_local(self, request: LocalExportRequest) -> AcquiredPayload:
        raise NotImplementedError("NETWORK-only adapter")

    def parse(self, snapshot: RawSnapshot) -> ParsedSourceData:
        frame = pd.read_csv(StringIO(snapshot.payload_path.read_text(encoding="utf-8")))
        return ParsedSourceData(
            source_id=self.source_id,
            records=frame,
            source_snapshot_id=snapshot.source_snapshot_id,
            snapshot_hash=snapshot.snapshot_hash,
        )


with TemporaryDirectory() as directory:
    result = ingest_source(
        adapter=SyntheticExampleAdapter(),
        request=NetworkRequest(),
        raw_root=Path(directory),
        max_payload_bytes=1024 * 1024,
    )
    print(result.source_id, result.record_count, result.snapshot.snapshot_hash[:12])
```

## 15. Testing Requirements

All contract behaviours are verified offline in `tests/unit/test_source_adapter.py` using fake adapters, `tmp_path`, deterministic `monkeypatch` failure injections, and `kccpi.raw_storage`.

## 16. Outstanding Implementation

- Shared bounded HTTP client (`requests` + `tenacity` retry/rate-limit policy).
- Concrete adapters (`agmarknet_mandi_prices`, `data_gov_in_mandi_prices`, weather, MSP, arrivals, statistics).
- Source-specific schema validation, canonical transformations (`docs/contracts/canonical_daily_price.md`), and CLI `ingest` command integration.
