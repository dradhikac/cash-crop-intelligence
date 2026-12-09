"""Offline source-audit runner for official Karnataka agricultural price CSV exports."""

from __future__ import annotations

import csv
import hashlib
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pandas as pd

from kccpi.coverage_audit import GROUP_COLUMNS, OUTPUT_COLUMNS, audit_historical_coverage

AGMARKNET_REQUIRED_SOURCE_COLUMNS: Final[tuple[str, ...]] = (
    "State/UT",
    "District",
    "Market",
    "Commodity",
    "Variety",
    "Price Date",
)

AGMARKNET_COLUMN_MAP: Final[dict[str, str]] = {
    "State/UT": "state",
    "District": "district",
    "Market": "market",
    "Commodity": "commodity",
    "Variety": "variety",
    "Price Date": "observation_date",
}

DIAGNOSTIC_COLUMNS: Final[tuple[str, ...]] = (
    "history_calendar_weeks",
    "series_span_active_weeks",
    "series_span_expected_weeks",
    "series_span_weekly_coverage_pct",
    "series_span_missing_week_pct",
    "audit_mode",
    "coverage_screen_status",
)

REPORT_COLUMNS: Final[tuple[str, ...]] = (*OUTPUT_COLUMNS, *DIAGNOSTIC_COLUMNS)

MIN_HISTORY_WEEKS: Final[int] = 104
MIN_WEEKLY_COVERAGE_PCT: Final[float] = 80.0

_AGMARKNET_BANNER_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*,*Daily Price Report-(\d{2}-\d{2}-\d{4}) to (\d{2}-\d{2}-\d{4}) for ([^,\r\n]+),*\s*$"
)
_DD_MM_YYYY_RE: Final[re.Pattern[str]] = re.compile(r"^\d{2}-\d{2}-\d{4}$")

_PROTECTED_REPO_SUBTREES: Final[tuple[str, ...]] = (
    "data",
    "src",
    "tests",
    "docs",
    "config",
    "scripts",
    ".git",
)


@dataclass(frozen=True)
class SourceAuditSummary:
    """Concise execution summary for an offline source-audit run."""

    input_path: Path
    output_path: Path
    input_sha256: str
    output_sha256: str
    raw_record_count: int
    karnataka_record_count: int
    excluded_non_karnataka_count: int
    audited_series_count: int
    distinct_commodities: int
    distinct_markets: int
    distinct_districts: int
    audit_mode: str
    window_start: str | None
    window_end: str | None
    banner_window_start: str | None
    banner_window_end: str | None
    report_unchanged: bool


def compute_file_sha256(path: Path) -> str:
    """Compute the SHA-256 hex digest of a local file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_paths(input_path: Path, output_path: Path) -> tuple[Path, Path]:
    """Validate input/output paths against existence, format, and raw-protection rules."""
    resolved_input = input_path.resolve()
    resolved_output = output_path.resolve()

    if not input_path.exists() or not input_path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {input_path}")

    if input_path.suffix.lower() != ".csv":
        raise ValueError(
            f"Unsupported input format '{input_path.suffix or '(none)'}'; only .csv is supported."
        )

    if input_path.stat().st_size == 0:
        raise ValueError(f"Input file is empty: {input_path}")

    if output_path.suffix.lower() != ".csv":
        raise ValueError(
            f"Unsupported output format '{output_path.suffix or '(none)'}'; only .csv is supported."
        )

    if resolved_input == resolved_output:
        raise ValueError("Input and output paths must not refer to the same file.")

    repo_root = Path(__file__).resolve().parents[2]
    for protected in _PROTECTED_REPO_SUBTREES:
        protected_root = (repo_root / protected).resolve()
        if resolved_output == protected_root or protected_root in resolved_output.parents:
            raise ValueError(
                f"Output path must not target protected directory '{protected}': {output_path}"
            )

    if "data" in output_path.parts:
        data_idx = output_path.parts.index("data")
        if data_idx + 1 < len(output_path.parts) and output_path.parts[data_idx + 1] in (
            "raw",
            "interim",
            "processed",
        ):
            raise ValueError(f"Output path must not overwrite dataset storage: {output_path}")

    return resolved_input, resolved_output


def _inspect_csv_structure(input_path: Path) -> tuple[int, list[str], str | None, str | None]:
    """Inspect the first CSV lines for AGMARKNET banner metadata and duplicate headers."""
    with input_path.open("r", encoding="utf-8-sig", newline="") as handle:
        first_line = handle.readline()
        if not first_line or not first_line.strip():
            raise ValueError(f"Input file has no readable header: {input_path}")

        banner_match = _AGMARKNET_BANNER_RE.match(first_line.rstrip("\r\n"))
        if banner_match is not None:
            banner_start = pd.to_datetime(banner_match.group(1), format="%d-%m-%Y").strftime("%Y-%m-%d")
            banner_end = pd.to_datetime(banner_match.group(2), format="%d-%m-%Y").strftime("%Y-%m-%d")
            header_line = handle.readline()
            if not header_line or not header_line.strip():
                raise ValueError(f"Input file is missing header row after banner: {input_path}")
            skiprows = 1
        else:
            banner_start = None
            banner_end = None
            header_line = first_line
            skiprows = 0

    header_columns = next(csv.reader([header_line]))
    if len(header_columns) != len(set(header_columns)):
        raise ValueError("Input CSV contains duplicate header column names.")

    return skiprows, header_columns, banner_start, banner_end


def _load_and_map_agmarknet_csv(
    input_path: Path,
) -> tuple[pd.DataFrame, int, int, int, str | None, str | None]:
    """Read an official AGMARKNET CSV export and map it to coverage-audit inputs."""
    skiprows, header_columns, banner_start, banner_end = _inspect_csv_structure(input_path)

    missing_columns = [
        column for column in AGMARKNET_REQUIRED_SOURCE_COLUMNS if column not in header_columns
    ]
    if missing_columns:
        raise ValueError(
            "Input CSV is missing required source columns: " + ", ".join(missing_columns) + "."
        )

    raw_df = pd.read_csv(input_path, skiprows=skiprows, dtype=str, keep_default_na=True)
    if raw_df.empty:
        raise ValueError(f"Input CSV contains no data rows: {input_path}")

    raw_record_count = len(raw_df)
    state_series = raw_df["State/UT"]
    if state_series.isna().any() or (state_series.astype(str).str.strip() == "").any():
        raise ValueError("Input CSV contains null or empty 'State/UT' values.")

    state_clean = state_series.astype(str).str.strip()
    karnataka_mask = state_clean == "Karnataka"
    karnataka_df = raw_df.loc[karnataka_mask].copy()
    karnataka_record_count = len(karnataka_df)
    excluded_non_karnataka_count = raw_record_count - karnataka_record_count

    if karnataka_record_count == 0:
        raise ValueError("Input CSV contains no Karnataka observations.")

    for src_col in ("District", "Market", "Commodity", "Variety"):
        series = karnataka_df[src_col]
        if series.isna().any() or (series.astype(str).str.strip() == "").any():
            raise ValueError(f"Karnataka observations contain null or empty '{src_col}' values.")

    date_series = karnataka_df["Price Date"]
    if date_series.isna().any():
        raise ValueError("Karnataka observations contain null 'Price Date' values.")

    date_strings = date_series.astype(str).str.strip()
    if not date_strings.str.fullmatch(_DD_MM_YYYY_RE.pattern).all():
        raise ValueError(
            "Karnataka observations contain 'Price Date' values not matching verified DD-MM-YYYY format."
        )

    try:
        parsed_dates = pd.to_datetime(date_strings, format="%d-%m-%Y", errors="raise")
    except ValueError as exc:
        raise ValueError("Karnataka observations contain invalid 'Price Date' calendar dates.") from exc

    mapped = pd.DataFrame(
        {
            "state": state_clean.loc[karnataka_mask].reset_index(drop=True),
            "district": karnataka_df["District"].astype(str).str.strip().reset_index(drop=True),
            "market": karnataka_df["Market"].astype(str).str.strip().reset_index(drop=True),
            "commodity": karnataka_df["Commodity"].astype(str).str.strip().reset_index(drop=True),
            "variety": karnataka_df["Variety"].astype(str).str.strip().reset_index(drop=True),
            "observation_date": parsed_dates.dt.strftime("%Y-%m-%d").reset_index(drop=True),
        }
    )

    return (
        mapped,
        raw_record_count,
        karnataka_record_count,
        excluded_non_karnataka_count,
        banner_start,
        banner_end,
    )


def _format_report_dates(report: pd.DataFrame) -> pd.DataFrame:
    """Format date columns as unambiguous ISO YYYY-MM-DD strings for CSV output."""
    formatted = report.copy()
    for col in ("audit_window_start", "audit_window_end", "first_date", "last_date"):
        formatted[col] = formatted[col].dt.strftime("%Y-%m-%d").fillna("")
    return formatted


def _write_csv_atomically(csv_bytes: bytes, output_path: Path) -> bool:
    """Write CSV bytes atomically, returning True if identical file already existed."""
    if output_path.exists():
        existing_bytes = output_path.read_bytes()
        if existing_bytes == csv_bytes:
            return True
        raise FileExistsError(
            f"Refusing to overwrite existing report with different content: {output_path}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=output_path.parent,
            prefix=".tmp_coverage_audit_",
            suffix=".csv",
            delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            tmp_file.write(csv_bytes)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_path, output_path)
        return False
    except BaseException:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def run_source_audit(
    *,
    input_path: Path,
    output_path: Path,
    window_start: str | None = None,
    window_end: str | None = None,
) -> SourceAuditSummary:
    """Execute the historical coverage audit against a local official CSV price export."""
    if (window_start is None) != (window_end is None):
        raise ValueError("--window-start and --window-end must both be supplied or both be omitted.")

    _validate_paths(input_path, output_path)
    input_sha256_before = compute_file_sha256(input_path)

    (
        mapped_df,
        raw_record_count,
        karnataka_record_count,
        excluded_non_karnataka_count,
        banner_start,
        banner_end,
    ) = _load_and_map_agmarknet_csv(input_path)

    series_span_result = audit_historical_coverage(mapped_df)
    diagnostic_span = series_span_result.loc[
        :,
        [*GROUP_COLUMNS, "active_weeks", "expected_weeks", "weekly_coverage_pct", "missing_week_pct"],
    ].rename(
        columns={
            "active_weeks": "series_span_active_weeks",
            "expected_weeks": "series_span_expected_weeks",
            "weekly_coverage_pct": "series_span_weekly_coverage_pct",
            "missing_week_pct": "series_span_missing_week_pct",
        }
    )
    diagnostic_span["history_calendar_weeks"] = diagnostic_span["series_span_expected_weeks"]

    if window_start is not None and window_end is not None:
        audit_mode = "FIXED_WINDOW"
        primary_result = audit_historical_coverage(
            mapped_df,
            window_start=window_start,
            window_end=window_end,
        )
        merged = primary_result.merge(diagnostic_span, on=list(GROUP_COLUMNS), how="left")
        merged["audit_mode"] = audit_mode
        pass_mask = (
            (merged["history_calendar_weeks"] >= MIN_HISTORY_WEEKS)
            & (merged["expected_weeks"] >= MIN_HISTORY_WEEKS)
            & (merged["weekly_coverage_pct"] >= MIN_WEEKLY_COVERAGE_PCT)
        )
        merged["coverage_screen_status"] = pass_mask.map(
            {True: "COVERAGE_SCREEN_PASS", False: "COVERAGE_SCREEN_FAIL"}
        )
    else:
        audit_mode = "SERIES_SPAN_ONLY"
        merged = series_span_result.merge(diagnostic_span, on=list(GROUP_COLUMNS), how="left")
        merged["audit_mode"] = audit_mode
        merged["coverage_screen_status"] = "COVERAGE_SCREEN_BLOCKED"

    report_df = merged.loc[:, list(REPORT_COLUMNS)]
    csv_text = _format_report_dates(report_df).to_csv(index=False, lineterminator="\n")
    csv_bytes = csv_text.encode("utf-8")

    report_unchanged = _write_csv_atomically(csv_bytes, output_path)
    output_sha256 = compute_file_sha256(output_path)

    input_sha256_after = compute_file_sha256(input_path)
    if input_sha256_before != input_sha256_after:
        raise RuntimeError("Raw input checksum changed unexpectedly during source audit.")

    distinct_markets = int(report_df.loc[:, ["state", "district", "market"]].drop_duplicates().shape[0])
    distinct_districts = int(report_df.loc[:, ["state", "district"]].drop_duplicates().shape[0])
    distinct_commodities = int(report_df["commodity"].nunique())

    return SourceAuditSummary(
        input_path=input_path,
        output_path=output_path,
        input_sha256=input_sha256_before,
        output_sha256=output_sha256,
        raw_record_count=raw_record_count,
        karnataka_record_count=karnataka_record_count,
        excluded_non_karnataka_count=excluded_non_karnataka_count,
        audited_series_count=len(report_df),
        distinct_commodities=distinct_commodities,
        distinct_markets=distinct_markets,
        distinct_districts=distinct_districts,
        audit_mode=audit_mode,
        window_start=window_start,
        window_end=window_end,
        banner_window_start=banner_start,
        banner_window_end=banner_end,
        report_unchanged=report_unchanged,
    )
