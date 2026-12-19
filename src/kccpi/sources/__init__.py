"""Reusable source-adapter contracts, local-export loading, and snapshot-first ingestion."""

from __future__ import annotations

from kccpi.sources.base import (
    AcquiredPayload,
    AcquisitionMode,
    LocalExportRequest,
    LocalExportVerificationError,
    NetworkRequest,
    ParsedSourceData,
    SourceAcquisitionError,
    SourceAdapter,
    SourceAdapterError,
    SourceContractError,
    SourceIngestionResult,
    SourceParsingError,
    UnsupportedAcquisitionModeError,
    ingest_source,
    load_verified_local_export,
)

__all__ = [
    "AcquiredPayload",
    "AcquisitionMode",
    "LocalExportRequest",
    "LocalExportVerificationError",
    "NetworkRequest",
    "ParsedSourceData",
    "SourceAcquisitionError",
    "SourceAdapter",
    "SourceAdapterError",
    "SourceContractError",
    "SourceIngestionResult",
    "SourceParsingError",
    "UnsupportedAcquisitionModeError",
    "ingest_source",
    "load_verified_local_export",
]
