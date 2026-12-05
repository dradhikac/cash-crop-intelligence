# Synthetic Test Fixtures

## Purpose
This directory stores small, deterministic, synthetic test datasets used to verify KCCPI data validation, feature engineering, forecasting contract rules, and application workflows without external network access.

## Permitted Contents
- Small synthetic CSV, Parquet, or JSON fixtures designed for unit, integration, and end-to-end tests.
- Approved synthetic fixtures may be committed to Git.

## Restrictions
- Do not store real historical agricultural datasets here.
- Do not store credentials, API keys, secrets, or personally identifiable information.

## Synthetic Weekly Price Fixture

- **Filename**: `tests/fixtures/synthetic_weekly_prices.csv`
- **Purpose**: Provide a small, deterministic, fictional weekly price dataset for testing CSV ingestion, DataFrame loading, date parsing, series identification, chronological ordering, weekly calendar construction, missing-week detection, group isolation, lag features, rolling-window features, forecast target alignment, price-change calculations, and baseline forecasting.
- **Format**: UTF-8 encoded CSV with header row and 17 data rows (no unnamed index column).
- **Frequency and Calendar**: Weekly frequency using Monday-based calendar weeks (`2025-01-06` through `2025-02-10`, 6 expected calendar weeks).
- **Price Unit**: Indian Rupees per quintal (`INR/quintal`). `modal_price` represents an already aggregated synthetic weekly median of daily modal prices, not an individual daily observation.
- **Data Origin**: Entirely synthetic and deterministic; uses fictional districts, markets, varieties, and price values with recognisable crop categories (`Cotton`, `Groundnut`, `Dry Chilli`) for testing examples only (not final pilot crop selections).
- **Expected Observation Counts**: 18 expected complete series-week observations across 3 series and 6 weeks; 17 actual observed rows.
- **Deliberate Missing Week**: Observation for `SYN002` (`Groundnut`) at `week_start = 2025-01-20` is intentionally omitted. Missing observations are never replaced with `0`, interpolated, or forward/backward-filled; future calendar-alignment logic must reconstruct this missing calendar slot without inventing an observed price so lag and rolling-window tests validate true calendar spacing.

### Column Definitions

| Column | Intended Type | Description |
|---|---|---|
| `series_id` | String | Stable synthetic series identifier (`SYN001`–`SYN003`) |
| `state` | String | State label (`Karnataka`) |
| `district` | String | Fictional district identifier |
| `market` | String | Fictional market identifier |
| `commodity` | String | Crop category (testing example only) |
| `variety` | String | Fictional variety identifier |
| `week_start` | Date | Monday (`YYYY-MM-DD`) starting the observation week |
| `modal_price` | Numeric | Synthetic weekly median modal price |
| `price_unit` | String | Canonical price unit (`INR/quintal`) |

### Expected Series Summary

| Series | Commodity | Expected weeks | Observed weeks | Missing weeks |
|---|---|---:|---:|---:|
| SYN001 | Cotton | 6 | 6 | 0 |
| SYN002 | Groundnut | 6 | 5 | 1 |
| SYN003 | Dry Chilli | 6 | 6 | 0 |
| Total | All series | 18 | 17 | 1 |

### Deliberately Designed Behaviours

- `SYN001` includes increasing, decreasing, and unchanged prices (`7100 -> 7200 -> 7150 -> 7300 -> 7300 -> 7400`).
- `SYN002` includes a missing calendar week (`2025-01-20`) and varying prices (`6200 -> 6100 -> [missing] -> 6400 -> 6300 -> 6500`).
- `SYN003` includes a higher price scale and a generally decreasing pattern (`14500 -> 14200 -> 14000 -> 14300 -> 14100 -> 13900`).
- All series share the same 6-week expected Monday calendar.
- The dataset is sorted by `series_id` and `week_start`.
- No duplicate series-week observations exist.
- All recorded prices are positive.

## Loading Example

The following example assumes execution from the repository root:

```python
from pathlib import Path

import pandas as pd


fixture_path = Path(
    "tests/fixtures/synthetic_weekly_prices.csv"
)

prices = pd.read_csv(
    fixture_path,
    parse_dates=["week_start"],
)

print(prices.head())
print(prices.shape)
```

Expected shape:

```text
(17, 9)
```

## Fixture Maintenance Policy

- All tracked fixtures must remain small.
- Fixtures must contain synthetic or explicitly approved non-sensitive test data.
- Real source datasets must not be committed.
- Fixture changes must be intentional and reviewed.
- Expected test results must be independently justified.
- Deliberate edge cases must not be removed merely to make tests pass.
- Synthetic fixtures must remain deterministic.
- Fixtures must not contain credentials or personal information.

## Limitations

This synthetic fixture:

- Is entirely fictional.
- Does not contain actual agricultural market observations.
- Does not establish agricultural price trends.
- Does not establish real forecasting accuracy.
- Does not satisfy the project's real-data coverage requirements.
- Does not contain daily observations or verified availability timestamps.
- Cannot independently validate daily-to-weekly aggregation or point-in-time source availability.
- Is not suitable for production model training.
- Must not be displayed as real market data.
