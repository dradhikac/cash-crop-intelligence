"""Offline historical coverage audit for market-crop-variety price series."""

from __future__ import annotations

import math
import re
from datetime import date, datetime
from typing import Final

import numpy as np
import pandas as pd

GROUP_COLUMNS: Final[tuple[str, ...]] = (
    "state",
    "district",
    "market",
    "commodity",
    "variety",
)

MARKET_CROP_COLUMNS: Final[tuple[str, ...]] = (
    "state",
    "district",
    "market",
    "commodity",
)

OUTPUT_COLUMNS: Final[tuple[str, ...]] = (
    "state",
    "district",
    "market",
    "commodity",
    "variety",
    "audit_window_start",
    "audit_window_end",
    "first_date",
    "last_date",
    "calendar_span_days",
    "raw_row_count",
    "observed_days",
    "active_weeks",
    "expected_weeks",
    "missing_weeks",
    "missing_week_pct",
    "weekly_coverage_pct",
    "duplicate_count",
    "duplicate_rate_pct",
    "variety_count",
)

_ISO_DATE_RE: Final[re.Pattern[str]] = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ISO_DATETIME_RE: Final[re.Pattern[str]] = re.compile(
    r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?$"
)


_DATE_DTYPE: Final[str] = "datetime64[us]"


def _empty_result() -> pd.DataFrame:
    """Build an empty audit result with the canonical output schema and dtypes."""
    return pd.DataFrame(
        {
            "state": pd.Series(dtype="str"),
            "district": pd.Series(dtype="str"),
            "market": pd.Series(dtype="str"),
            "commodity": pd.Series(dtype="str"),
            "variety": pd.Series(dtype="str"),
            "audit_window_start": pd.Series(dtype=_DATE_DTYPE),
            "audit_window_end": pd.Series(dtype=_DATE_DTYPE),
            "first_date": pd.Series(dtype=_DATE_DTYPE),
            "last_date": pd.Series(dtype=_DATE_DTYPE),
            "calendar_span_days": pd.Series(dtype="Int64"),
            "raw_row_count": pd.Series(dtype="int64"),
            "observed_days": pd.Series(dtype="int64"),
            "active_weeks": pd.Series(dtype="int64"),
            "expected_weeks": pd.Series(dtype="int64"),
            "missing_weeks": pd.Series(dtype="int64"),
            "missing_week_pct": pd.Series(dtype="float64"),
            "weekly_coverage_pct": pd.Series(dtype="float64"),
            "duplicate_count": pd.Series(dtype="int64"),
            "duplicate_rate_pct": pd.Series(dtype="float64"),
            "variety_count": pd.Series(dtype="int64"),
        },
        columns=list(OUTPUT_COLUMNS),
    )


def _is_scalar_null(value: object) -> bool:
    """Return True if scalar value represents a missing/null value."""
    if value is None or value is pd.NA or value is pd.NaT:
        return True
    if isinstance(value, float):
        return math.isnan(value)
    if isinstance(value, np.floating):
        return bool(np.isnan(value))
    if isinstance(value, np.datetime64):
        return bool(np.isnat(value))
    return False


def _parse_calendar_date(value: object, *, field_name: str) -> date:
    """Parse an unambiguous calendar date or naive midnight timestamp."""
    if _is_scalar_null(value):
        raise ValueError(f"{field_name} must not contain null values.")

    if isinstance(value, bool):
        raise TypeError(f"{field_name} must be a calendar date or ISO date string, not bool.")

    if isinstance(value, pd.Timestamp):
        if value.tzinfo is not None:
            raise ValueError(
                f"{field_name} must be timezone-naive; timezone-aware timestamps are not supported."
            )
        if (value.hour, value.minute, value.second, value.microsecond, value.nanosecond) != (
            0,
            0,
            0,
            0,
            0,
        ):
            raise ValueError(
                f"{field_name} must represent a midnight calendar date without a time-of-day offset."
            )
        return value.date()

    if isinstance(value, datetime):
        if value.tzinfo is not None:
            raise ValueError(
                f"{field_name} must be timezone-naive; timezone-aware timestamps are not supported."
            )
        if (value.hour, value.minute, value.second, value.microsecond) != (0, 0, 0, 0):
            raise ValueError(
                f"{field_name} must represent a midnight calendar date without a time-of-day offset."
            )
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, np.datetime64):
        ts = pd.Timestamp(value)
        if (ts.hour, ts.minute, ts.second, ts.microsecond, ts.nanosecond) != (0, 0, 0, 0, 0):
            raise ValueError(
                f"{field_name} must represent a midnight calendar date without a time-of-day offset."
            )
        return ts.date()

    if isinstance(value, str):
        if _ISO_DATE_RE.fullmatch(value):
            try:
                return date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError(f"{field_name} contains an invalid ISO calendar date.") from exc

        if _ISO_DATETIME_RE.fullmatch(value):
            normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
            try:
                dt = datetime.fromisoformat(normalized)
            except ValueError as exc:
                raise ValueError(f"{field_name} contains an invalid ISO datetime.") from exc
            if dt.tzinfo is not None:
                raise ValueError(
                    f"{field_name} must be timezone-naive; timezone-aware timestamps are not supported."
                )
            if (dt.hour, dt.minute, dt.second, dt.microsecond) != (0, 0, 0, 0):
                raise ValueError(
                    f"{field_name} must represent a midnight calendar date without a time-of-day offset."
                )
            return dt.date()

        raise ValueError(
            f"{field_name} must use unambiguous ISO YYYY-MM-DD format; non-ISO or ambiguous date strings are rejected."
        )

    raise TypeError(
        f"{field_name} must be an ISO date string, datetime.date, or naive midnight timestamp."
    )


def _validate_window_bounds(
    window_start: str | date | None,
    window_end: str | date | None,
) -> tuple[pd.Timestamp | None, pd.Timestamp | None]:
    """Validate optional audit-window boundaries."""
    if (window_start is None) != (window_end is None):
        raise ValueError("window_start and window_end must both be supplied or both be omitted.")

    if window_start is None and window_end is None:
        return None, None

    parsed_start = _parse_calendar_date(window_start, field_name="window_start")
    parsed_end = _parse_calendar_date(window_end, field_name="window_end")

    if parsed_start > parsed_end:
        raise ValueError(
            f"window_start ({parsed_start.isoformat()}) must not be later than "
            f"window_end ({parsed_end.isoformat()})."
        )

    return pd.Timestamp(parsed_start), pd.Timestamp(parsed_end)


def _validate_group_columns(observations: pd.DataFrame) -> None:
    """Validate that grouping columns contain only non-null, non-empty strings."""
    for column in GROUP_COLUMNS:
        series = observations[column]
        if series.isna().any():
            raise ValueError(f"Grouping column '{column}' must not contain null values.")

        if series.empty:
            if pd.api.types.is_numeric_dtype(series.dtype) or pd.api.types.is_bool_dtype(series.dtype):
                raise TypeError(f"Grouping column '{column}' must contain string values.")
            continue

        if not isinstance(series.dtype, pd.StringDtype):
            if not series.map(lambda value: isinstance(value, str)).all():
                raise TypeError(f"Grouping column '{column}' must contain only non-empty strings.")

        if (series.str.strip() == "").any():
            raise ValueError(f"Grouping column '{column}' must not contain empty strings.")


def _parse_observation_dates(series: pd.Series, *, date_column: str) -> pd.Series:
    """Validate and normalise observation dates into naive midnight datetime64[us]."""
    if isinstance(series.dtype, pd.DatetimeTZDtype):
        raise ValueError(
            f"Column '{date_column}' must be timezone-naive; timezone-aware timestamps are not supported."
        )

    if pd.api.types.is_datetime64_any_dtype(series.dtype):
        if series.isna().any():
            raise ValueError(f"Column '{date_column}' must not contain null values.")
        normalized = series.dt.normalize()
        if (normalized != series).any():
            raise ValueError(
                f"Column '{date_column}' must represent midnight calendar dates without time-of-day offsets."
            )
        return normalized.astype(_DATE_DTYPE)

    if series.empty:
        if pd.api.types.is_numeric_dtype(series.dtype) or pd.api.types.is_bool_dtype(series.dtype):
            raise TypeError(
                f"Column '{date_column}' must contain valid ISO date strings or date values."
            )
        return pd.Series(dtype=_DATE_DTYPE, index=series.index)

    if series.isna().any():
        raise ValueError(f"Column '{date_column}' must not contain null values.")

    if (
        isinstance(series.dtype, pd.StringDtype)
        or series.map(lambda value: isinstance(value, str)).all()
    ):
        as_str = series.astype("string")
        if as_str.str.fullmatch(_ISO_DATE_RE.pattern).all():
            try:
                parsed = pd.to_datetime(as_str, format="%Y-%m-%d", errors="raise")
            except ValueError as exc:
                raise ValueError(
                    f"Column '{date_column}' contains invalid calendar date values."
                ) from exc
            return parsed.astype(_DATE_DTYPE)

    parsed_dates = series.map(
        lambda value: pd.Timestamp(_parse_calendar_date(value, field_name=date_column))
    )
    return pd.to_datetime(parsed_dates, errors="raise").astype(_DATE_DTYPE)


def audit_historical_coverage(
    observations: pd.DataFrame,
    *,
    date_column: str = "observation_date",
    window_start: str | date | None = None,
    window_end: str | date | None = None,
) -> pd.DataFrame:
    """Calculate historical daily and weekly coverage for each price series.

    Each output row represents one distinct ``(state, district, market, commodity,
    variety)`` series. Calendar weeks run Monday through Sunday under Karnataka's
    ``Asia/Kolkata`` calendar convention without requiring an explicit closure
    calendar.

    Audit modes:
        - **Series-span mode** (``window_start`` and ``window_end`` omitted):
          Computes metrics across each series' own ``[first_date, last_date]``
          span. This measures internal historical continuity and does not penalise
          missing leading or trailing history outside the observed span.
        - **Fixed-window mode** (both ``window_start`` and ``window_end`` provided):
          Applies the same inclusive calendar-date window to every input series,
          counting every Monday-Sunday week intersecting the window (including
          partial boundary weeks) and retaining series with zero observations
          inside the window.

    Metric definitions:
        - ``first_date`` / ``last_date``: Minimum and maximum observation dates
          inside the audit window (``NaT`` when zero in-window observations exist).
        - ``calendar_span_days``: Inclusive calendar days between ``first_date``
          and ``last_date`` (``(last_date - first_date).days + 1``; ``<NA>`` when
          no in-window observations exist).
        - ``raw_row_count``: Total input records inside the audit window.
        - ``observed_days``: Count of distinct observation dates inside the audit
          window; same-day duplicates do not increase this count.
        - ``active_weeks``: Count of distinct Monday-based weeks with at least one
          in-window observation. An active week indicates observation presence
          only, not target eligibility (for example, minimum two days per week).
        - ``expected_weeks``: Count of Monday-based calendar weeks intersecting
          ``[audit_window_start, audit_window_end]``.
        - ``missing_weeks``: ``expected_weeks - active_weeks``.
        - ``missing_week_pct``: ``100 * missing_weeks / expected_weeks``.
        - ``weekly_coverage_pct``: ``100 * active_weeks / expected_weeks``.
        - ``duplicate_count``: Excess records sharing the same
          ``(state, district, market, commodity, variety, date)`` daily key
          (``raw_row_count - observed_days``). This measures provisional daily-key
          repetition and does not resolve or delete records.
        - ``duplicate_rate_pct``: ``100 * duplicate_count / raw_row_count``
          (``NaN`` when ``raw_row_count == 0``).
        - ``variety_count``: Distinct varieties observed for the parent
          ``(state, district, market, commodity)`` group (across all rows in
          series-span mode, or across in-window rows in fixed-window mode).

    Args:
        observations: Input DataFrame containing the five grouping identity
            columns and ``date_column``. Not modified in place.
        date_column: Name of the observation date column (default
            ``"observation_date"``).
        window_start: Optional inclusive fixed-window start date (ISO
            ``YYYY-MM-DD`` string, ``datetime.date``, or naive midnight timestamp).
        window_end: Optional inclusive fixed-window end date. Must be supplied if
            and only if ``window_start`` is supplied.

    Returns:
        DataFrame with ``OUTPUT_COLUMNS`` sorted deterministically by
        ``GROUP_COLUMNS`` with a reset 0-based index. Undefined metrics use
        null-compatible values (``NaT``, ``pd.NA``, or ``NaN``).

    Raises:
        TypeError: If ``observations`` is not a DataFrame, ``date_column`` is not
            a string, or grouping/date values have invalid types.
        ValueError: If columns are duplicated or missing, grouping values are
            null/empty, dates are null/invalid/ambiguous/non-midnight/tz-aware,
            or audit-window boundaries are mismatched or inverted.
    """
    if not isinstance(observations, pd.DataFrame):
        raise TypeError("observations must be a pandas DataFrame.")

    if not isinstance(date_column, str):
        raise TypeError("date_column must be a string.")
    if date_column.strip() == "":
        raise ValueError("date_column must be a non-empty string.")

    if observations.columns.has_duplicates:
        raise ValueError("Input DataFrame must not contain duplicate column names.")

    required_columns = [*GROUP_COLUMNS, date_column]
    missing_columns = [col for col in required_columns if col not in observations.columns]
    if missing_columns:
        raise ValueError(
            "Input DataFrame is missing required columns: " + ", ".join(missing_columns) + "."
        )

    window_start_ts, window_end_ts = _validate_window_bounds(window_start, window_end)
    _validate_group_columns(observations)
    parsed_dates = _parse_observation_dates(observations[date_column], date_column=date_column)

    if observations.empty:
        return _empty_result()

    working = observations.loc[:, list(GROUP_COLUMNS)].copy()
    working["_obs_date"] = parsed_dates

    fixed_window = window_start_ts is not None and window_end_ts is not None
    if fixed_window:
        in_window = working.loc[
            (working["_obs_date"] >= window_start_ts) & (working["_obs_date"] <= window_end_ts)
        ].copy()
    else:
        in_window = working

    if in_window.empty:
        result = (
            working.loc[:, list(GROUP_COLUMNS)]
            .drop_duplicates()
            .sort_values(list(GROUP_COLUMNS), kind="mergesort")
            .reset_index(drop=True)
        )
        result["first_date"] = pd.NaT
        result["last_date"] = pd.NaT
        result["raw_row_count"] = np.int64(0)
        result["observed_days"] = np.int64(0)
        result["active_weeks"] = np.int64(0)
    else:
        in_window["_week_monday"] = in_window["_obs_date"] - pd.to_timedelta(
            in_window["_obs_date"].dt.day_of_week,
            unit="D",
        )
        grouped = in_window.groupby(list(GROUP_COLUMNS), sort=False, as_index=False).agg(
            first_date=("_obs_date", "min"),
            last_date=("_obs_date", "max"),
            raw_row_count=("_obs_date", "size"),
            observed_days=("_obs_date", "nunique"),
            active_weeks=("_week_monday", "nunique"),
        )

        if fixed_window:
            all_series = (
                working.loc[:, list(GROUP_COLUMNS)]
                .drop_duplicates()
                .sort_values(list(GROUP_COLUMNS), kind="mergesort")
                .reset_index(drop=True)
            )
            result = all_series.merge(grouped, on=list(GROUP_COLUMNS), how="left")
        else:
            result = grouped

    if fixed_window:
        result["audit_window_start"] = window_start_ts
        result["audit_window_end"] = window_end_ts
    else:
        result["audit_window_start"] = result["first_date"]
        result["audit_window_end"] = result["last_date"]

    result["audit_window_start"] = pd.to_datetime(result["audit_window_start"]).astype(_DATE_DTYPE)
    result["audit_window_end"] = pd.to_datetime(result["audit_window_end"]).astype(_DATE_DTYPE)
    result["first_date"] = pd.to_datetime(result["first_date"]).astype(_DATE_DTYPE)
    result["last_date"] = pd.to_datetime(result["last_date"]).astype(_DATE_DTYPE)

    result["raw_row_count"] = result["raw_row_count"].fillna(0).astype("int64")
    result["observed_days"] = result["observed_days"].fillna(0).astype("int64")
    result["active_weeks"] = result["active_weeks"].fillna(0).astype("int64")

    result["calendar_span_days"] = (
        (result["last_date"] - result["first_date"]).dt.days.add(1).astype("Int64")
    )

    first_expected_monday = result["audit_window_start"] - pd.to_timedelta(
        result["audit_window_start"].dt.day_of_week,
        unit="D",
    )
    last_expected_monday = result["audit_window_end"] - pd.to_timedelta(
        result["audit_window_end"].dt.day_of_week,
        unit="D",
    )
    result["expected_weeks"] = (
        ((last_expected_monday - first_expected_monday).dt.days // 7) + 1
    ).astype("int64")

    result["missing_weeks"] = (result["expected_weeks"] - result["active_weeks"]).astype("int64")
    result["missing_week_pct"] = (100.0 * result["missing_weeks"] / result["expected_weeks"]).astype(
        "float64"
    )
    result["weekly_coverage_pct"] = (100.0 * result["active_weeks"] / result["expected_weeks"]).astype(
        "float64"
    )

    result["duplicate_count"] = (result["raw_row_count"] - result["observed_days"]).astype("int64")
    result["duplicate_rate_pct"] = pd.Series(
        np.where(
            result["raw_row_count"] > 0,
            100.0 * result["duplicate_count"] / result["raw_row_count"],
            np.nan,
        ),
        index=result.index,
        dtype="float64",
    )

    if in_window.empty:
        result["variety_count"] = np.int64(0)
    else:
        variety_counts = (
            in_window.groupby(list(MARKET_CROP_COLUMNS), sort=False, as_index=False)["variety"]
            .nunique()
            .rename(columns={"variety": "variety_count"})
        )
        result = result.merge(variety_counts, on=list(MARKET_CROP_COLUMNS), how="left")
        result["variety_count"] = result["variety_count"].fillna(0).astype("int64")

    for column in GROUP_COLUMNS:
        result[column] = result[column].astype("str")

    result = (
        result.loc[:, list(OUTPUT_COLUMNS)]
        .sort_values(list(GROUP_COLUMNS), kind="mergesort")
        .reset_index(drop=True)
    )
    return result
