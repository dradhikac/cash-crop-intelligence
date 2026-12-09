"""Unit tests for the offline official price CSV source-audit runner."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from kccpi.source_audit import REPORT_COLUMNS, compute_file_sha256, run_source_audit


def _write_agmarknet_csv(
    path: Path,
    rows: list[str],
    *,
    include_banner: bool = True,
    header: str = (
        "State/UT,District,Market,Commodity Group,Commodity,Variety,Grade,"
        "Min Price,Max Price,Modal Price,Price Unit,Price Date"
    ),
) -> Path:
    """Write a small deterministic AGMARKNET-shaped CSV under tmp_path."""
    lines: list[str] = []
    if include_banner:
        lines.append(",,,,,,Daily Price Report-06-01-2025 to 26-01-2025 for Karnataka,,,,,")
    lines.append(header)
    lines.extend(rows)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _sample_rows() -> list[str]:
    return [
        'Karnataka,District A,Market A,Fibre Crops,Cotton,Variety A,FAQ,"7,000.00","7,200.00","7,100.00",Rs./Quintal,06-01-2025',
        'Karnataka,District A,Market A,Fibre Crops,Cotton,Variety A,Local,"7,050.00","7,250.00","7,150.00",Rs./Quintal,06-01-2025',
        'Karnataka,District A,Market A,Fibre Crops,Cotton,Variety A,FAQ,"7,100.00","7,300.00","7,200.00",Rs./Quintal,13-01-2025',
        'Maharashtra,District X,Market X,Fibre Crops,Cotton,Variety X,FAQ,"7,000.00","7,100.00","7,050.00",Rs./Quintal,06-01-2025',
    ]


def test_run_source_audit_fixed_window_success_and_diagnostics(tmp_path: Path) -> None:
    # Arrange
    input_csv = _write_agmarknet_csv(tmp_path / "agmarknet_sample.csv", _sample_rows())
    output_csv = tmp_path / "reports" / "coverage_audit.csv"
    before_sha = compute_file_sha256(input_csv)

    # Act
    summary = run_source_audit(
        input_path=input_csv,
        output_path=output_csv,
        window_start="2025-01-06",
        window_end="2025-01-26",
    )

    # Assert summary & immutability
    assert compute_file_sha256(input_csv) == before_sha
    assert summary.raw_record_count == 4
    assert summary.karnataka_record_count == 3
    assert summary.excluded_non_karnataka_count == 1
    assert summary.audited_series_count == 1
    assert summary.distinct_commodities == 1
    assert summary.distinct_markets == 1
    assert summary.distinct_districts == 1
    assert summary.audit_mode == "FIXED_WINDOW"
    assert summary.banner_window_start == "2025-01-06"
    assert summary.banner_window_end == "2025-01-26"
    assert summary.report_unchanged is False

    # Assert CSV output schema and metrics
    report = pd.read_csv(output_csv)
    assert list(report.columns) == list(REPORT_COLUMNS)
    assert len(report) == 1
    row = report.iloc[0]
    assert row["state"] == "Karnataka"
    assert row["raw_row_count"] == 3
    assert row["observed_days"] == 2
    assert row["duplicate_count"] == 1
    assert row["duplicate_rate_pct"] == pytest.approx(100.0 / 3.0)
    assert row["active_weeks"] == 2
    assert row["expected_weeks"] == 3
    assert row["missing_weeks"] == 1
    assert row["weekly_coverage_pct"] == pytest.approx(200.0 / 3.0)
    assert row["series_span_expected_weeks"] == 2
    assert row["history_calendar_weeks"] == 2
    assert row["series_span_weekly_coverage_pct"] == pytest.approx(100.0)
    assert row["audit_mode"] == "FIXED_WINDOW"
    assert row["coverage_screen_status"] == "COVERAGE_SCREEN_FAIL"


def test_run_source_audit_series_span_only_and_headerless_banner(tmp_path: Path) -> None:
    # Arrange
    input_csv = _write_agmarknet_csv(
        tmp_path / "clean_header.csv",
        _sample_rows()[:3],
        include_banner=False,
    )
    output_csv = tmp_path / "series_span.csv"

    # Act
    summary = run_source_audit(input_path=input_csv, output_path=output_csv)

    # Assert
    assert summary.audit_mode == "SERIES_SPAN_ONLY"
    assert summary.banner_window_start is None
    report = pd.read_csv(output_csv)
    assert report.loc[0, "audit_mode"] == "SERIES_SPAN_ONLY"
    assert report.loc[0, "coverage_screen_status"] == "COVERAGE_SCREEN_BLOCKED"
    assert report.loc[0, "weekly_coverage_pct"] == pytest.approx(100.0)


def test_run_source_audit_idempotent_rerun_and_conflict_protection(tmp_path: Path) -> None:
    # Arrange
    input_csv = _write_agmarknet_csv(tmp_path / "sample.csv", _sample_rows())
    output_csv = tmp_path / "coverage_audit.csv"

    first = run_source_audit(
        input_path=input_csv,
        output_path=output_csv,
        window_start="2025-01-06",
        window_end="2025-01-26",
    )
    rerun = run_source_audit(
        input_path=input_csv,
        output_path=output_csv,
        window_start="2025-01-06",
        window_end="2025-01-26",
    )
    assert rerun.report_unchanged is True
    assert rerun.output_sha256 == first.output_sha256

    existing_bytes = output_csv.read_bytes()

    # Different window produces different provenance -> refuse overwrite and preserve existing file
    with pytest.raises(FileExistsError, match="different content"):
        run_source_audit(
            input_path=input_csv,
            output_path=output_csv,
            window_start="2025-01-06",
            window_end="2025-02-02",
        )
    assert output_csv.read_bytes() == existing_bytes


def test_run_source_audit_validation_errors_leave_no_partial_output(tmp_path: Path) -> None:
    missing_output = tmp_path / "nested_uncreated" / "out.csv"

    with pytest.raises(FileNotFoundError):
        run_source_audit(input_path=tmp_path / "missing.csv", output_path=missing_output)
    assert not missing_output.parent.exists()

    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        run_source_audit(input_path=empty_csv, output_path=missing_output)
    assert not missing_output.parent.exists()

    bad_ext = tmp_path / "export.xlsx"
    bad_ext.write_text("dummy", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported input format"):
        run_source_audit(input_path=bad_ext, output_path=missing_output)

    no_rows_csv = _write_agmarknet_csv(tmp_path / "header_only.csv", [], include_banner=False)
    with pytest.raises(ValueError, match="no data rows"):
        run_source_audit(input_path=no_rows_csv, output_path=missing_output)

    dup_header_csv = _write_agmarknet_csv(
        tmp_path / "dup_header.csv",
        ["Karnataka,D,M,Fibre,Cotton,V,FAQ,100,200,150,Rs./Quintal,06-01-2025,06-01-2025"],
        include_banner=False,
        header=(
            "State/UT,District,Market,Commodity Group,Commodity,Variety,Grade,"
            "Min Price,Max Price,Modal Price,Price Unit,Price Date,Price Date"
        ),
    )
    with pytest.raises(ValueError, match="duplicate header"):
        run_source_audit(input_path=dup_header_csv, output_path=missing_output)

    missing_col_csv = _write_agmarknet_csv(
        tmp_path / "missing_col.csv",
        ["Karnataka,D,M,Cotton,06-01-2025"],
        include_banner=False,
        header="State/UT,District,Market,Commodity,Price Date",
    )
    with pytest.raises(ValueError, match="missing required source columns.*Variety"):
        run_source_audit(input_path=missing_col_csv, output_path=missing_output)


@pytest.mark.parametrize(
    ("row", "error_pattern"),
    [
        (
            "Maharashtra,D,M,Fibre Crops,Cotton,V,FAQ,7000,7200,7100,Rs./Quintal,06-01-2025",
            "no Karnataka",
        ),
        (
            "Karnataka,,M,Fibre Crops,Cotton,V,FAQ,7000,7200,7100,Rs./Quintal,06-01-2025",
            "District",
        ),
        (
            "Karnataka,D,M,Fibre Crops,Cotton,,FAQ,7000,7200,7100,Rs./Quintal,06-01-2025",
            "Variety",
        ),
        (
            "Karnataka,D,M,Fibre Crops,Cotton,V,FAQ,7000,7200,7100,Rs./Quintal,2025-01-06",
            "DD-MM-YYYY",
        ),
        (
            "Karnataka,D,M,Fibre Crops,Cotton,V,FAQ,7000,7200,7100,Rs./Quintal,31-02-2025",
            "invalid 'Price Date'",
        ),
    ],
)
def test_run_source_audit_rejects_bad_rows_and_never_creates_output(
    tmp_path: Path,
    row: str,
    error_pattern: str,
) -> None:
    input_csv = _write_agmarknet_csv(tmp_path / "bad_row.csv", [row], include_banner=False)
    output_csv = tmp_path / "should_not_exist" / "out.csv"

    with pytest.raises(ValueError, match=error_pattern):
        run_source_audit(input_path=input_csv, output_path=output_csv)

    assert not output_csv.exists()
    assert not output_csv.parent.exists()


def test_run_source_audit_protects_input_raw_and_window_bounds(tmp_path: Path) -> None:
    input_csv = _write_agmarknet_csv(tmp_path / "valid.csv", _sample_rows()[:1])
    raw_target = tmp_path / "data" / "raw" / "audit.csv"
    out_ok = tmp_path / "out.csv"

    with pytest.raises(ValueError, match="same file"):
        run_source_audit(input_path=input_csv, output_path=input_csv)

    with pytest.raises(ValueError, match="dataset storage"):
        run_source_audit(input_path=input_csv, output_path=raw_target)

    with pytest.raises(ValueError, match="both be supplied"):
        run_source_audit(input_path=input_csv, output_path=out_ok, window_start="2025-01-06")

    with pytest.raises(ValueError, match="must not be later"):
        run_source_audit(
            input_path=input_csv,
            output_path=out_ok,
            window_start="2025-02-01",
            window_end="2025-01-01",
        )
    assert not out_ok.exists()
