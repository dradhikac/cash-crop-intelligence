"""Unit tests for offline historical coverage audit."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from kccpi.coverage_audit import GROUP_COLUMNS, OUTPUT_COLUMNS, audit_historical_coverage

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
WEEKLY_FIXTURE_PATH = REPOSITORY_ROOT / "tests" / "fixtures" / "synthetic_weekly_prices.csv"


def _build_synthetic_daily_fixture() -> pd.DataFrame:
    """Create the deterministic synthetic daily fixture defined for Step 33 verification."""
    series_a_dates = [
        "2025-01-06",
        "2025-01-06",
        "2025-01-08",
        "2025-01-13",
        "2025-01-15",
        "2025-01-27",
        "2025-02-03",
        "2025-02-05",
    ]
    series_b_dates = [
        "2025-01-06",
        "2025-01-20",
        "2025-01-27",
    ]
    series_c_dates = [
        "2025-01-07",
        "2025-01-14",
        "2025-01-21",
        "2025-01-28",
    ]

    rows: list[dict[str, object]] = []
    for idx, obs_date in enumerate(series_a_dates):
        rows.append(
            {
                "state": "Karnataka",
                "district": "Synthetic District A",
                "market": "Synthetic Market A",
                "commodity": "Cotton",
                "variety": "Variety A",
                "observation_date": obs_date,
                "modal_price": 7100 + idx * 10,
            }
        )
    for idx, obs_date in enumerate(series_b_dates):
        rows.append(
            {
                "state": "Karnataka",
                "district": "Synthetic District A",
                "market": "Synthetic Market A",
                "commodity": "Cotton",
                "variety": "Variety B",
                "observation_date": obs_date,
                "modal_price": 6900 + idx * 10,
            }
        )
    for idx, obs_date in enumerate(series_c_dates):
        rows.append(
            {
                "state": "Karnataka",
                "district": "Synthetic District B",
                "market": "Synthetic Market B",
                "commodity": "Groundnut",
                "variety": "Variety C",
                "observation_date": obs_date,
                "modal_price": 6200 + idx * 10,
            }
        )
    return pd.DataFrame(rows)


def _make_observations(rows: list[dict[str, object]]) -> pd.DataFrame:
    """Create a small synthetic daily DataFrame with sensible defaults."""
    normalized: list[dict[str, object]] = []
    for row in rows:
        normalized.append(
            {
                "state": row.get("state", "Karnataka"),
                "district": row.get("district", "Synthetic District A"),
                "market": row.get("market", "Synthetic Market A"),
                "commodity": row.get("commodity", "Cotton"),
                "variety": row.get("variety", "Variety A"),
                "observation_date": row.get("observation_date", "2025-01-06"),
                "modal_price": row.get("modal_price", 7000),
            }
        )
    return pd.DataFrame(normalized)


def _assert_output_invariants(result: pd.DataFrame) -> None:
    """Verify structural and mathematical invariants across every output row."""
    assert list(result.columns) == list(OUTPUT_COLUMNS)
    assert list(result.index) == list(range(len(result)))

    for _, row in result.iterrows():
        assert row["raw_row_count"] >= 0
        assert row["observed_days"] >= 0
        assert row["active_weeks"] >= 0
        assert row["expected_weeks"] >= 1
        assert row["missing_weeks"] >= 0
        assert row["duplicate_count"] >= 0
        assert row["variety_count"] >= 0

        assert 0 <= row["active_weeks"] <= row["expected_weeks"]
        assert row["missing_weeks"] == row["expected_weeks"] - row["active_weeks"]
        assert row["observed_days"] <= row["raw_row_count"]
        assert row["duplicate_count"] == row["raw_row_count"] - row["observed_days"]

        assert 0.0 <= row["missing_week_pct"] <= 100.0
        assert 0.0 <= row["weekly_coverage_pct"] <= 100.0
        assert row["missing_week_pct"] + row["weekly_coverage_pct"] == pytest.approx(100.0)
        assert not np.isinf(row["missing_week_pct"])
        assert not np.isinf(row["weekly_coverage_pct"])

        if row["raw_row_count"] == 0:
            assert pd.isna(row["duplicate_rate_pct"])
            assert pd.isna(row["first_date"])
            assert pd.isna(row["last_date"])
            assert pd.isna(row["calendar_span_days"])
        else:
            assert 0.0 <= row["duplicate_rate_pct"] <= 100.0
            assert not np.isinf(row["duplicate_rate_pct"])
            assert row["calendar_span_days"] >= 1


def test_series_span_synthetic_daily_fixture_metrics() -> None:
    # Arrange
    observations = _build_synthetic_daily_fixture()
    expected = pd.DataFrame(
        {
            "state": ["Karnataka", "Karnataka", "Karnataka"],
            "district": [
                "Synthetic District A",
                "Synthetic District A",
                "Synthetic District B",
            ],
            "market": [
                "Synthetic Market A",
                "Synthetic Market A",
                "Synthetic Market B",
            ],
            "commodity": ["Cotton", "Cotton", "Groundnut"],
            "variety": ["Variety A", "Variety B", "Variety C"],
            "audit_window_start": pd.to_datetime(["2025-01-06", "2025-01-06", "2025-01-07"]),
            "audit_window_end": pd.to_datetime(["2025-02-05", "2025-01-27", "2025-01-28"]),
            "first_date": pd.to_datetime(["2025-01-06", "2025-01-06", "2025-01-07"]),
            "last_date": pd.to_datetime(["2025-02-05", "2025-01-27", "2025-01-28"]),
            "calendar_span_days": pd.Series([31, 22, 22], dtype="Int64"),
            "raw_row_count": np.array([8, 3, 4], dtype="int64"),
            "observed_days": np.array([7, 3, 4], dtype="int64"),
            "active_weeks": np.array([4, 3, 4], dtype="int64"),
            "expected_weeks": np.array([5, 4, 4], dtype="int64"),
            "missing_weeks": np.array([1, 1, 0], dtype="int64"),
            "missing_week_pct": np.array([20.0, 25.0, 0.0], dtype="float64"),
            "weekly_coverage_pct": np.array([80.0, 75.0, 100.0], dtype="float64"),
            "duplicate_count": np.array([1, 0, 0], dtype="int64"),
            "duplicate_rate_pct": np.array([12.5, 0.0, 0.0], dtype="float64"),
            "variety_count": np.array([2, 2, 1], dtype="int64"),
        },
        columns=list(OUTPUT_COLUMNS),
    )

    # Act
    actual = audit_historical_coverage(observations)

    # Assert
    pd.testing.assert_frame_equal(actual, expected)
    _assert_output_invariants(actual)


def test_fixed_window_synthetic_daily_fixture_metrics() -> None:
    # Arrange
    observations = _build_synthetic_daily_fixture()
    expected = pd.DataFrame(
        {
            "state": ["Karnataka", "Karnataka", "Karnataka"],
            "district": [
                "Synthetic District A",
                "Synthetic District A",
                "Synthetic District B",
            ],
            "market": [
                "Synthetic Market A",
                "Synthetic Market A",
                "Synthetic Market B",
            ],
            "commodity": ["Cotton", "Cotton", "Groundnut"],
            "variety": ["Variety A", "Variety B", "Variety C"],
            "audit_window_start": pd.to_datetime(["2025-01-06", "2025-01-06", "2025-01-06"]),
            "audit_window_end": pd.to_datetime(["2025-02-16", "2025-02-16", "2025-02-16"]),
            "first_date": pd.to_datetime(["2025-01-06", "2025-01-06", "2025-01-07"]),
            "last_date": pd.to_datetime(["2025-02-05", "2025-01-27", "2025-01-28"]),
            "calendar_span_days": pd.Series([31, 22, 22], dtype="Int64"),
            "raw_row_count": np.array([8, 3, 4], dtype="int64"),
            "observed_days": np.array([7, 3, 4], dtype="int64"),
            "active_weeks": np.array([4, 3, 4], dtype="int64"),
            "expected_weeks": np.array([6, 6, 6], dtype="int64"),
            "missing_weeks": np.array([2, 3, 2], dtype="int64"),
            "missing_week_pct": np.array(
                [100.0 * 2 / 6, 50.0, 100.0 * 2 / 6],
                dtype="float64",
            ),
            "weekly_coverage_pct": np.array(
                [100.0 * 4 / 6, 50.0, 100.0 * 4 / 6],
                dtype="float64",
            ),
            "duplicate_count": np.array([1, 0, 0], dtype="int64"),
            "duplicate_rate_pct": np.array([12.5, 0.0, 0.0], dtype="float64"),
            "variety_count": np.array([2, 2, 1], dtype="int64"),
        },
        columns=list(OUTPUT_COLUMNS),
    )

    # Act
    actual = audit_historical_coverage(
        observations,
        window_start="2025-01-06",
        window_end="2025-02-16",
    )

    # Assert
    pd.testing.assert_frame_equal(actual, expected)
    assert actual.loc[0, "weekly_coverage_pct"] == pytest.approx(66.6666667, rel=1e-6)
    assert actual.loc[0, "missing_week_pct"] == pytest.approx(33.3333333, rel=1e-6)
    assert actual.loc[2, "weekly_coverage_pct"] == pytest.approx(66.6666667, rel=1e-6)
    _assert_output_invariants(actual)


def test_existing_synthetic_weekly_fixture_presence_only() -> None:
    """Verify weekly slot presence on synthetic_weekly_prices.csv.

    Note: synthetic_weekly_prices.csv stores already aggregated weekly rows; its
    observed_days count reflects weekly fixture dates rather than daily reporting
    coverage.
    """
    # Arrange
    weekly_fixture = pd.read_csv(WEEKLY_FIXTURE_PATH, parse_dates=["week_start"])

    # Act
    actual = audit_historical_coverage(weekly_fixture, date_column="week_start")

    # Assert
    assert len(actual) == 3
    by_commodity = actual.set_index("commodity")
    assert by_commodity.loc["Cotton", "active_weeks"] == 6
    assert by_commodity.loc["Cotton", "expected_weeks"] == 6
    assert by_commodity.loc["Cotton", "missing_weeks"] == 0
    assert by_commodity.loc["Cotton", "weekly_coverage_pct"] == pytest.approx(100.0)

    assert by_commodity.loc["Groundnut", "active_weeks"] == 5
    assert by_commodity.loc["Groundnut", "expected_weeks"] == 6
    assert by_commodity.loc["Groundnut", "missing_weeks"] == 1
    assert by_commodity.loc["Groundnut", "weekly_coverage_pct"] == pytest.approx(
        83.3333333,
        rel=1e-6,
    )

    assert by_commodity.loc["Dry Chilli", "active_weeks"] == 6
    assert by_commodity.loc["Dry Chilli", "expected_weeks"] == 6
    assert by_commodity.loc["Dry Chilli", "missing_weeks"] == 0
    assert by_commodity.loc["Dry Chilli", "weekly_coverage_pct"] == pytest.approx(100.0)
    _assert_output_invariants(actual)


@pytest.mark.parametrize(
    ("dates", "expected_active", "expected_expected", "expected_span"),
    [
        (["2025-01-06", "2025-01-12"], 1, 1, 7),  # Monday and Sunday of same week
        (["2025-01-12", "2025-01-13"], 2, 2, 2),  # Sunday then next Monday
        (["2025-01-06", "2025-01-20"], 2, 3, 15),  # Internal missing week
        (["2025-01-27", "2025-02-02"], 1, 1, 7),  # Month boundary within one Monday-Sunday week
        (["2024-12-30", "2025-01-05"], 1, 1, 7),  # Year boundary within one Monday-Sunday week
        (["2024-02-26", "2024-02-29", "2024-03-03"], 1, 1, 7),  # Leap year week
        (["2024-02-29", "2024-03-04"], 2, 2, 5),  # Leap day across week boundary
        (["2025-01-08"], 1, 1, 1),  # Single observation
    ],
)
def test_calendar_week_boundary_behaviour(
    dates: list[str],
    expected_active: int,
    expected_expected: int,
    expected_span: int,
) -> None:
    # Arrange
    observations = _make_observations([{"observation_date": d} for d in dates])

    # Act
    actual = audit_historical_coverage(observations)

    # Assert
    row = actual.iloc[0]
    assert row["active_weeks"] == expected_active
    assert row["expected_weeks"] == expected_expected
    assert row["calendar_span_days"] == expected_span
    _assert_output_invariants(actual)


def test_fixed_window_leading_trailing_and_partial_boundary_weeks() -> None:
    # Arrange: Wed 2025-01-08 to Tue 2025-01-28 touches 4 Monday-Sunday weeks
    # (Jan 6, Jan 13, Jan 20, Jan 27). Observations only appear in Jan 13 and Jan 20.
    observations = _make_observations(
        [
            {"observation_date": "2025-01-15"},
            {"observation_date": "2025-01-22"},
        ]
    )

    # Act
    actual = audit_historical_coverage(
        observations,
        window_start="2025-01-08",
        window_end="2025-01-28",
    )

    # Assert
    row = actual.iloc[0]
    assert row["active_weeks"] == 2
    assert row["expected_weeks"] == 4
    assert row["missing_weeks"] == 2
    assert row["weekly_coverage_pct"] == pytest.approx(50.0)
    assert row["missing_week_pct"] == pytest.approx(50.0)
    _assert_output_invariants(actual)


def test_duplicate_daily_keys_behaviour() -> None:
    # Arrange
    observations = _make_observations(
        [
            {"observation_date": "2025-01-06", "modal_price": 7000},
            {"observation_date": "2025-01-06", "modal_price": 7150},
            {"observation_date": "2025-01-07", "modal_price": 7100},
            {"observation_date": "2025-01-07", "modal_price": 7120},
            {"observation_date": "2025-01-07", "modal_price": 7140},
        ]
    )

    # Act
    actual = audit_historical_coverage(observations)

    # Assert: 1 excess duplicate on Jan 6 + 2 excess duplicates on Jan 7 = 3 duplicates out of 5 rows
    row = actual.iloc[0]
    assert row["raw_row_count"] == 5
    assert row["observed_days"] == 2
    assert row["active_weeks"] == 1
    assert row["expected_weeks"] == 1
    assert row["duplicate_count"] == 3
    assert row["duplicate_rate_pct"] == pytest.approx(60.0)
    assert row["variety_count"] == 1
    _assert_output_invariants(actual)


def test_series_isolation_across_district_commodity_and_variety() -> None:
    # Arrange: same market name in two districts, two commodities, two varieties
    observations = _make_observations(
        [
            {
                "district": "District A",
                "market": "Shared Market",
                "commodity": "Cotton",
                "variety": "Var 1",
                "observation_date": "2025-01-06",
            },
            {
                "district": "District A",
                "market": "Shared Market",
                "commodity": "Cotton",
                "variety": "Var 2",
                "observation_date": "2025-01-06",
            },
            {
                "district": "District A",
                "market": "Shared Market",
                "commodity": "Groundnut",
                "variety": "Var 1",
                "observation_date": "2025-01-06",
            },
            {
                "district": "District B",
                "market": "Shared Market",
                "commodity": "Cotton",
                "variety": "Var 1",
                "observation_date": "2025-01-06",
            },
            {
                "district": "District B",
                "market": "Shared Market",
                "commodity": "Cotton",
                "variety": "Var 1",
                "observation_date": "2025-01-20",
            },
        ]
    )

    # Act
    actual = audit_historical_coverage(observations)

    # Assert
    assert len(actual) == 4
    indexed = actual.set_index(["district", "market", "commodity", "variety"])
    assert indexed.loc[("District A", "Shared Market", "Cotton", "Var 1"), "expected_weeks"] == 1
    assert indexed.loc[("District A", "Shared Market", "Cotton", "Var 1"), "variety_count"] == 2
    assert indexed.loc[("District A", "Shared Market", "Cotton", "Var 2"), "variety_count"] == 2
    assert indexed.loc[("District A", "Shared Market", "Groundnut", "Var 1"), "variety_count"] == 1
    assert indexed.loc[("District B", "Shared Market", "Cotton", "Var 1"), "expected_weeks"] == 3
    assert indexed.loc[("District B", "Shared Market", "Cotton", "Var 1"), "missing_weeks"] == 1
    assert indexed.loc[("District B", "Shared Market", "Cotton", "Var 1"), "variety_count"] == 1

    # Adding observations only to District B does not change District A metrics
    extra = pd.concat(
        [
            observations,
            _make_observations(
                [
                    {
                        "district": "District B",
                        "market": "Shared Market",
                        "commodity": "Cotton",
                        "variety": "Var 1",
                        "observation_date": "2025-02-03",
                    }
                ]
            ),
        ],
        ignore_index=True,
    )
    updated = audit_historical_coverage(extra).set_index(["district", "market", "commodity", "variety"])
    assert updated.loc[("District A", "Shared Market", "Cotton", "Var 1"), "expected_weeks"] == 1
    assert updated.loc[("District B", "Shared Market", "Cotton", "Var 1"), "expected_weeks"] == 5
    _assert_output_invariants(actual)


def test_fixed_window_excludes_outside_and_retains_zero_observation_series() -> None:
    # Arrange
    observations = _make_observations(
        [
            {"variety": "Var Active", "observation_date": "2025-01-05"},  # Before window
            {"variety": "Var Active", "observation_date": "2025-01-13"},  # Inside window
            {"variety": "Var Active", "observation_date": "2025-01-27"},  # After window
            {"variety": "Var Outside", "observation_date": "2025-01-01"},  # Only before window
            {
                "district": "District B",
                "market": "Market B",
                "commodity": "Groundnut",
                "variety": "Var Isolated",
                "observation_date": "2025-02-01",  # Only after window
            },
        ]
    )

    # Act
    actual = audit_historical_coverage(
        observations,
        window_start="2025-01-06",
        window_end="2025-01-19",
    )

    # Assert
    assert len(actual) == 3
    indexed = actual.set_index(["district", "variety"])

    active_row = indexed.loc[("Synthetic District A", "Var Active")]
    assert active_row["raw_row_count"] == 1
    assert active_row["observed_days"] == 1
    assert active_row["active_weeks"] == 1
    assert active_row["expected_weeks"] == 2
    assert active_row["variety_count"] == 1

    # Sibling variety in District A has 0 observations in window, but Var Active is in-window
    outside_sibling = indexed.loc[("Synthetic District A", "Var Outside")]
    assert pd.isna(outside_sibling["first_date"])
    assert pd.isna(outside_sibling["last_date"])
    assert pd.isna(outside_sibling["calendar_span_days"])
    assert outside_sibling["raw_row_count"] == 0
    assert outside_sibling["observed_days"] == 0
    assert outside_sibling["active_weeks"] == 0
    assert outside_sibling["expected_weeks"] == 2
    assert outside_sibling["missing_weeks"] == 2
    assert outside_sibling["missing_week_pct"] == pytest.approx(100.0)
    assert outside_sibling["weekly_coverage_pct"] == pytest.approx(0.0)
    assert outside_sibling["duplicate_count"] == 0
    assert pd.isna(outside_sibling["duplicate_rate_pct"])
    assert outside_sibling["variety_count"] == 1

    # Parent group in District B has zero in-window observations across all varieties
    isolated_zero = indexed.loc[("District B", "Var Isolated")]
    assert isolated_zero["variety_count"] == 0
    assert pd.isna(isolated_zero["first_date"])
    assert pd.isna(isolated_zero["duplicate_rate_pct"])
    _assert_output_invariants(actual)


def test_validation_rejects_non_dataframe_and_schema_errors() -> None:
    with pytest.raises(TypeError, match="DataFrame"):
        audit_historical_coverage([{"state": "Karnataka"}])  # type: ignore[arg-type]

    missing_col_df = _make_observations([{}]).drop(columns=["variety"])
    with pytest.raises(ValueError, match="missing required columns.*variety"):
        audit_historical_coverage(missing_col_df)

    missing_date_col_df = _make_observations([{}])
    with pytest.raises(ValueError, match="missing required columns.*trade_date"):
        audit_historical_coverage(missing_date_col_df, date_column="trade_date")

    dup_cols_df = pd.DataFrame(
        [["Karnataka", "D", "M", "Cotton", "V", "2025-01-06", "2025-01-07"]],
        columns=[
            "state",
            "district",
            "market",
            "commodity",
            "variety",
            "observation_date",
            "observation_date",
        ],
    )
    with pytest.raises(ValueError, match="duplicate column names"):
        audit_historical_coverage(dup_cols_df)

    with pytest.raises(TypeError, match="date_column"):
        audit_historical_coverage(_make_observations([{}]), date_column=123)  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="date_column"):
        audit_historical_coverage(_make_observations([{}]), date_column="   ")


@pytest.mark.parametrize(
    "bad_date",
    [
        None,
        np.nan,
        pd.NaT,
        "2025-02-29",  # Non-leap year
        "2025-13-01",
        "not-a-date",
        "01/02/2025",  # Ambiguous DD/MM vs MM/DD
        "06-01-2025",  # Ambiguous
        "2025/01/06",
        "2025-01-06T14:30:00",  # Non-midnight ISO string
        "2025-01-06T00:00:00+05:30",  # Timezone-aware ISO string
        "2025-01-06T00:00:00Z",  # Timezone-aware UTC ISO string
        datetime(2025, 1, 6, 9, 0, 0),  # Non-midnight datetime
        datetime(2025, 1, 6, 0, 0, 0, tzinfo=timezone.utc),  # Tz-aware datetime
        pd.Timestamp("2025-01-06 00:00:00", tz=ZoneInfo("Asia/Kolkata")),
    ],
)
def test_validation_rejects_invalid_and_ambiguous_dates(bad_date: object) -> None:
    df = _make_observations([{"observation_date": bad_date}])
    with pytest.raises(ValueError):
        audit_historical_coverage(df)


def test_validation_rejects_tz_aware_and_non_midnight_datetime_series() -> None:
    tz_series_df = _make_observations([{}])
    tz_series_df["observation_date"] = pd.to_datetime(["2025-01-06"]).tz_localize("Asia/Kolkata")
    with pytest.raises(ValueError, match="timezone-naive"):
        audit_historical_coverage(tz_series_df)

    non_midnight_series_df = _make_observations([{}])
    non_midnight_series_df["observation_date"] = pd.to_datetime(["2025-01-06 08:30:00"])
    with pytest.raises(ValueError, match="midnight"):
        audit_historical_coverage(non_midnight_series_df)


@pytest.mark.parametrize("column", list(GROUP_COLUMNS))
def test_validation_rejects_null_empty_and_non_string_group_values(column: str) -> None:
    null_df = _make_observations([{column: None}])
    with pytest.raises(ValueError, match=column):
        audit_historical_coverage(null_df)

    empty_df = _make_observations([{column: "   "}])
    with pytest.raises(ValueError, match=column):
        audit_historical_coverage(empty_df)

    non_str_df = _make_observations([{column: 42}])
    with pytest.raises(TypeError, match=column):
        audit_historical_coverage(non_str_df)


def test_validation_rejects_invalid_window_boundaries() -> None:
    df = _make_observations([{}])

    with pytest.raises(ValueError, match="both be supplied"):
        audit_historical_coverage(df, window_start="2025-01-06")

    with pytest.raises(ValueError, match="both be supplied"):
        audit_historical_coverage(df, window_end="2025-01-12")

    with pytest.raises(ValueError, match="must not be later"):
        audit_historical_coverage(df, window_start="2025-01-13", window_end="2025-01-06")

    with pytest.raises(ValueError):
        audit_historical_coverage(df, window_start="01/06/2025", window_end="2025-01-12")

    with pytest.raises(ValueError, match="timezone-naive"):
        audit_historical_coverage(
            df,
            window_start=pd.Timestamp("2025-01-06", tz="Asia/Kolkata"),
            window_end="2025-01-12",
        )

    with pytest.raises(ValueError, match="midnight"):
        audit_historical_coverage(
            df,
            window_start=datetime(2025, 1, 6, 12, 0),
            window_end="2025-01-12",
        )

    with pytest.raises(TypeError):
        audit_historical_coverage(
            df,
            window_start=True,  # type: ignore[arg-type]
            window_end="2025-01-12",
        )


def test_empty_valid_and_empty_invalid_dataframes() -> None:
    # Empty valid DataFrame matches canonical output schema and dtypes of non-empty result
    empty_valid = pd.DataFrame(columns=[*GROUP_COLUMNS, "observation_date"])
    empty_result = audit_historical_coverage(empty_valid)
    non_empty_result = audit_historical_coverage(_build_synthetic_daily_fixture())

    assert empty_result.empty
    assert list(empty_result.columns) == list(OUTPUT_COLUMNS)
    pd.testing.assert_frame_equal(empty_result, non_empty_result.iloc[0:0].copy())

    # Empty invalid DataFrame still fails schema validation
    empty_missing = pd.DataFrame(columns=["state", "district"])
    with pytest.raises(ValueError, match="missing required columns"):
        audit_historical_coverage(empty_missing)


def test_determinism_immutability_and_date_type_compatibility() -> None:
    # Arrange
    fixture = _build_synthetic_daily_fixture()
    snapshot = fixture.copy(deep=True)

    shuffled = fixture.sample(frac=1.0, random_state=7).copy()
    shuffled.index = pd.Index([f"row_{i}" for i in range(len(shuffled))])
    shuffled = shuffled.rename(columns={"observation_date": "trade_date"})
    shuffled["trade_date"] = [date.fromisoformat(str(d)) for d in shuffled["trade_date"]]

    # Act
    first_run = audit_historical_coverage(fixture)
    second_run = audit_historical_coverage(fixture)
    shuffled_run = audit_historical_coverage(
        shuffled,
        date_column="trade_date",
        window_start=date(2025, 1, 6),
        window_end=date(2025, 2, 16),
    )
    fixed_run = audit_historical_coverage(
        fixture,
        window_start="2025-01-06",
        window_end="2025-02-16",
    )

    # Assert
    pd.testing.assert_frame_equal(fixture, snapshot)
    pd.testing.assert_frame_equal(first_run, second_run)
    pd.testing.assert_frame_equal(shuffled_run, fixed_run)
