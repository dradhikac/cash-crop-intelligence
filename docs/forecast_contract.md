# KCCPI — Forecast Semantics and Target Contract

## 1. Document Information

| Attribute | Value |
|---|---|
| Project | Karnataka Cash Crop Price Intelligence (KCCPI) |
| Document | Forecast Semantics and Target Contract |
| Contract Version | 1.0.0 |
| Status | Defined — Pending Data Validation |
| Project Phase | ML Problem Formulation |
| Primary ML Task | Supervised Regression |
| Forecast Horizon | One calendar week ahead |
| Forecast Frequency | Weekly |
| Time Zone | Asia/Kolkata |
| Canonical Price Unit | INR per quintal |
| Execution Environment | CPU-only |

## 2. Purpose

This document establishes the authoritative definition of the KCCPI forecasting problem.

It defines:

- What the system predicts.
- The granularity of a forecast.
- How daily observations become weekly prices.
- How supervised learning labels are constructed.
- When forecasts are issued.
- Which information is available at prediction time.
- How delayed, missing and corrected observations are handled.
- How temporal leakage is prevented.
- How training, evaluation and inference remain consistent.

All future data pipelines, feature engineering components, machine learning models, evaluation procedures, API responses and dashboard components must comply with this contract.

Any change to forecast semantics must be explicitly documented and versioned.

## 3. Business Question

Given historical agricultural market information available at a defined forecast cutoff, what is the estimated median daily modal mandi price for a particular cash crop variety in a particular Karnataka market during the next calendar week?

The system provides an estimate of a future weekly market price statistic.

It does not predict the exact price of an individual agricultural transaction.

## 4. Machine Learning Problem Definition

The primary forecasting task is supervised regression.

### 4.1 Model Input

The model receives a feature vector representing information available at the forecast cutoff.

Potential features include:

- Historical modal prices.
- Lagged weekly prices.
- Rolling price statistics.
- Historical volatility.
- Market arrivals.
- Seasonal indicators.
- Rainfall observations.
- Temperature observations.
- Related market information.
- Other documented explanatory variables.

Every feature must satisfy the point-in-time availability requirements defined in this contract.

### 4.2 Model Output

The primary output is a numerical estimate of the target week's median observed daily modal price.

The output unit is INR per quintal.

The model may additionally provide:

- A calibrated prediction interval.
- An estimated price change.
- A derived price direction.
- A reliability indicator.
- A forecast output state.
- Relevant warnings.

These additional outputs do not replace the primary regression target.

## 5. Forecast Granularity

Each forecast belongs to one canonical market-crop-variety series.

The complete series identity consists of:

| Field | Description |
|---|---|
| state_id | Canonical state identifier |
| district_id | Canonical district identifier |
| market_id | Canonical agricultural market identifier |
| commodity_id | Canonical crop or commodity identifier |
| variety_id | Canonical commodity variety identifier |

The logical series key is:

`(state_id, district_id, market_id, commodity_id, variety_id)`

KCCPI initially restricts the geographical scope to Karnataka.

Canonical identifiers must be used instead of relying exclusively on raw source names.

Different markets, commodities and varieties must not be combined into the same series unless an explicit, validated aggregation contract is introduced.

A missing variety must not automatically be mapped to a known variety.

An explicitly defined unspecified-variety identifier may be used only when supported by documented source semantics.

## 6. Canonical Daily Price Observation

The basic input to weekly price aggregation is a validated daily modal price observation.

A canonical daily observation must contain or be traceable to:

| Field | Description |
|---|---|
| series_id | Canonical series identifier |
| observation_date | Local market observation date |
| modal_price | Validated modal price |
| price_unit | Canonical price unit |
| source_id | Source identifier |
| source_record_id | Source record identifier, where available |
| published_at | Source publication timestamp, where available |
| first_seen_at | Earliest recorded system observation timestamp |
| available_at | Effective information availability timestamp |
| availability_basis | Evidence or assumption used to determine availability |
| ingested_at | Data ingestion timestamp |
| revision_id | Record revision identifier, where available |

The physical database schema may use different field names, provided that the required semantics are preserved.

### 6.1 Meaning of Modal Price

Modal price refers to the daily modal price reported by the agricultural market data source.

KCCPI shall not independently calculate a transaction-level statistical mode unless transaction-level data and a separate validated methodology are available.

The following values must not be treated as interchangeable:

- Minimum price.
- Maximum price.
- Modal price.
- Mean price.
- Retail price.
- Farm-gate price.
- Minimum Support Price.

The forecasting target specifically uses the reported daily modal price.

### 6.2 Price Unit

All accepted daily modal prices must be normalised to INR per quintal.

One quintal equals 100 kilograms.

Examples:

| Original Unit | Original Price | Canonical Price |
|---|---:|---:|
| INR/kg | 62 | 6,200 INR/quintal |
| INR/quintal | 6,200 | 6,200 INR/quintal |
| INR/metric tonne | 62,000 | 6,200 INR/quintal |

Unit conversion must be based on verified source metadata.

Unknown or ambiguous units must be quarantined rather than guessed.

### 6.3 Daily Observation Uniqueness

There must be at most one accepted daily modal price per canonical series and observation date in a given point-in-time dataset snapshot.

Exact duplicate records shall be collapsed.

For verified revisions of the same observation, the latest eligible revision available at the relevant cutoff shall be selected.

Conflicting records without a reliable revision order must be quarantined.

Multiple distinct grades, market sessions or price types must not be averaged together merely to create a unique daily value.

A documented authoritative source policy shall determine which source supplies prices for each series.

Records from different sources must not be silently combined or double-counted.

## 7. Calendar Week Definition

KCCPI uses calendar weeks in the Asia/Kolkata time zone.

A calendar week:

- Starts on Monday at 00:00:00 local time.
- Ends immediately before the following Monday at 00:00:00 local time.
- Contains seven calendar dates.

Weekly intervals shall be represented as half-open intervals:

`[week_start, week_end_exclusive)`

The week start date is the canonical weekly identifier.

A week may cross a month boundary or a year boundary.

Weeks must not be grouped using calendar month boundaries or arbitrary seven-day observation windows.

ISO week numbers may be displayed for convenience but must not be used without their corresponding ISO week year.

## 8. Weekly Price Definition

The weekly observed price is the arithmetic median of all accepted daily modal prices for one canonical series within one calendar week.

Each accepted observation date contributes exactly one daily price.

The weekly statistic is not:

- The mean daily modal price.
- The final reported price of the week.
- The median of minimum and maximum prices.
- The most frequently occurring daily price.
- A transaction-volume-weighted price.
- A seven-day forward-filled price.

### 8.1 Median Calculation

For an odd number of valid daily prices, the median is the middle value after sorting.

For an even number of valid daily prices, the median is the arithmetic mean of the two middle values.

The calculation shall use validated canonical prices without intermediate display rounding.

Rounding for presentation must not alter the stored training label.

### 8.2 Example: Odd Number of Observations

| Observation Date | Daily Modal Price |
|---|---:|
| Monday | 6,000 |
| Tuesday | 6,200 |
| Wednesday | 6,100 |
| Thursday | 6,400 |
| Friday | 6,300 |

Sorted prices:

`[6000, 6100, 6200, 6300, 6400]`

Weekly median:

`6200 INR/quintal`

### 8.3 Example: Even Number of Observations

| Observation Date | Daily Modal Price |
|---|---:|
| Monday | 6,000 |
| Tuesday | 6,200 |
| Thursday | 6,400 |
| Saturday | 6,600 |

Sorted prices:

`[6000, 6200, 6400, 6600]`

Weekly median:

`(6200 + 6400) / 2 = 6300 INR/quintal`

Missing observation dates are not inserted into the median calculation.

## 9. Mathematical Target Definition

Let:

- `s` represent one canonical market-crop-variety series.
- `w` represent the forecast origin's calendar week.
- `D(s, w+1)` represent the accepted daily observation dates in the next calendar week.
- `p(s, d)` represent the canonical daily modal price for series `s` on date `d`.

The supervised learning target is:

`y(s, w+1) = median({p(s, d) : d belongs to D(s, w+1)})`

If the set of accepted daily observations is empty, the target is missing.

The model estimates this target using information available at the forecast cutoff.

The target must not be shifted to the next available observation week when the intended target week contains no observations.

## 10. Forecast Origin

The forecast origin is the scheduled timestamp associated with a weekly prediction.

It identifies when the forecasting decision is made.

The initial scheduling convention is:

- Forecast origin day: Sunday.
- Forecast origin time: 18:00:00.
- Time zone: Asia/Kolkata.
- Forecast frequency: once per calendar week.

The target period is the calendar week immediately following the calendar week containing the forecast origin.

This schedule is an initial engineering decision and must be reviewed against verified market reporting behaviour.

Any revised schedule requires a versioned contract change.

## 11. Definition of as_of

The `as_of` timestamp represents the maximum information cutoff permitted when constructing a forecast.

No source information that became available after `as_of` may influence that forecast.

For the initial scheduled forecasting workflow:

`as_of = forecast_origin`

The forecast origin and information cutoff are stored separately to preserve their distinct meanings.

All operational timestamps must be timezone-aware.

Timestamps may be stored internally in UTC, provided that calendar calculations and user-facing dates use Asia/Kolkata.

### 11.1 Forecast Generation and Issuance

The following timestamps must be distinguished:

| Timestamp | Meaning |
|---|---|
| forecast_origin | Scheduled forecasting decision time |
| as_of | Latest permitted information cutoff |
| generated_at | Actual time the forecast was computed |
| issued_at | Actual time the forecast was released |
| target_week_start | Beginning of the forecast target period |
| target_week_end_exclusive | End boundary of the forecast target period |

For a live full-week forecast:

- The information cutoff must not be later than the forecast origin under the initial scheduling policy.
- Forecast generation must use only eligible information.
- The forecast must be released before the target week begins.
- Actual generation and issuance timestamps must be recorded truthfully.

A forecast generated after the target week begins must not be represented as a live full-week-ahead forecast.

Historical backtesting may simulate an earlier forecast origin, but simulated predictions must be distinguishable from genuinely issued historical forecasts.

## 12. Forecast Horizon

The primary forecast horizon is one calendar week ahead relative to the forecast origin week.

The horizon is represented as:

`horizon_weeks = 1`

This does not mean:

- Exactly 168 hours after forecast generation.
- The next seven available market observations.
- The next non-missing week.
- The price seven days after the latest reported observation.

It means the next Monday-to-Sunday calendar week following the origin week.

### 12.1 Forecast Example

| Field | Example |
|---|---|
| Forecast origin | Sunday, 4 January 2026, 18:00 IST |
| as_of | 4 January 2026, 18:00 IST |
| Origin week start | 29 December 2025 |
| Target week start | 5 January 2026 |
| Target week last date | 11 January 2026 |
| Target week end exclusive | 12 January 2026, 00:00 IST |
| Horizon | 1 calendar week |

The forecast estimates the median daily modal price observed from 5 January through 11 January 2026.

## 13. Completed Week Feature Policy

At the Sunday forecast cutoff, the calendar week containing the forecast origin has not yet completed.

Therefore, it must not be treated as a completed weekly observation.

The default weekly price features shall use completed calendar weeks only.

For the example forecast origin of 4 January 2026 at 18:00 IST:

- The origin week is 29 December 2025 through 4 January 2026.
- The most recent completed calendar week is 22 December through 28 December 2025.
- The target week is 5 January through 11 January 2026.

The latest completed week may still contain delayed or missing reports.

Calendar completion does not imply that all source records are available.

If partial-week features are introduced later, they must:

- Be explicitly identified as partial-week features.
- Use only observations available at the cutoff.
- Include appropriate coverage indicators.
- Be implemented consistently during training and inference.
- Never be represented as completed weekly aggregates.

## 14. Observation Time and Information Availability

The date on which a price was observed is not necessarily the date on which it became available to KCCPI.

The following concepts must remain separate:

| Concept | Meaning |
|---|---|
| Observation date | Date the market price was recorded |
| Publication time | Time the source published the observation |
| First-seen time | Earliest recorded time the system obtained the record |
| Ingestion time | Time the record entered the pipeline |
| Availability time | Effective time the record becomes eligible for forecasting |

A record observed on Monday but published on Wednesday must not be used by a forecast whose cutoff occurred on Tuesday.

Observation dates alone are insufficient to establish point-in-time availability.

### 14.1 Operational Availability

For live forecasting, a record is eligible only after the system has obtained the relevant record version.

Where reliable publication timestamps exist:

`available_at = max(published_at, first_seen_at)`

Where publication timestamps are unavailable:

`available_at = first_seen_at`

For observed daily price features, the corresponding local observation date must also have completed.

Every revision must have its own availability information.

The first-seen timestamp must not be overwritten by subsequent ingestion runs.

## 15. Reporting Latency

Reporting latency represents the delay between the observation event and the availability of the corresponding information.

Potential causes include:

- Delayed mandi reporting.
- Source publication schedules.
- Public holidays.
- Source system failures.
- Data collection delays.
- Corrections and revisions.
- Network or ingestion failures.

Where reliable timestamps exist, reporting latency should be measured directly.

Source-specific reporting behaviour must be documented in the data source register.

### 15.1 Historical Availability Limitations

Historical datasets may contain observation dates without reliable original publication timestamps or historical snapshots.

Such datasets cannot automatically establish what was known at a past forecast origin.

The ingestion date of a newly downloaded historical archive must not be falsely represented as its original historical publication date.

### 15.2 Provisional Historical Availability Assumption

When original historical availability evidence is unavailable, an explicitly labelled retrospective experiment may use the following provisional price-reporting assumption:

`assumed_available_at = observation_day_end_exclusive + 7 calendar days`

This assumption is an initial conservative engineering policy, not a verified property of any agricultural data source.

The corresponding availability basis must be recorded as assumed.

The assumption must be reviewed after the source audit.

Sensitivity analysis should examine alternative reporting delays where practical.

This assumption does not reconstruct historical record revisions or prove that the final archived values were available at the simulated cutoff.

Results produced using assumed availability must be labelled as retrospective simulations.

They must not be presented as fully verified point-in-time backtests.

## 16. Feature Availability Rules

For a feature to be eligible for a forecast:

1. Its underlying source information must be available at or before `as_of`.
2. Its source record version must be eligible at the cutoff.
3. Its observation period must comply with the feature definition.
4. Its calculation must not depend on future target information.
5. Its preprocessing parameters must be derived from eligible training data.

The general availability condition is:

`feature_available_at <= as_of`

For observed historical features, the relevant observation period must also have completed by the cutoff.

Deterministic calendar features for future dates may be used because the calendar is known in advance.

Future weather forecasts may be used only if their original forecast issuance time is available and the forecast was accessible before the KCCPI cutoff.

Realised future weather observations must never be substituted for historical weather forecasts.

The same principle applies to market arrivals, government announcements, production statistics and other external variables.

## 17. Target Construction Procedure

The target construction pipeline shall follow this sequence:

1. Identify the canonical series.
2. Determine the origin calendar week.
3. Calculate the immediately following calendar week's start date.
4. Calculate the target week's exclusive end boundary.
5. Determine the applicable label maturity cutoff.
6. Select observations belonging to the target week.
7. Apply the authoritative source policy.
8. Select eligible record revisions.
9. Validate modal prices and canonical units.
10. Resolve exact duplicates.
11. Quarantine unresolved conflicting observations.
12. Retain at most one accepted price per observation date.
13. Count distinct valid observation dates.
14. Calculate the arithmetic median when at least one valid observation exists.
15. Determine label maturity and evaluation eligibility.
16. Record the dataset version and availability basis.

The target must remain associated with the originally intended calendar week.

### 17.1 Reference Pseudocode

```text
target_start = origin_week_start + 7 calendar days
target_end = target_start + 7 calendar days
label_cutoff = target_end + 14 calendar days

records = select records for the requested series

records = select records with:
    observation_date >= target_start
    observation_date < target_end

records = select eligible revisions at label_cutoff
records = apply authoritative source policy
records = validate and normalise records
records = resolve duplicates and conflicts

daily_prices = accepted unique daily modal prices
observation_count = count(daily_prices)

if dataset_snapshot_at < label_cutoff:
    label_status = PENDING
    final_target = null

else if observation_count == 0:
    label_status = MISSING
    final_target = null

else:
    final_target = median(daily_prices)

    if observation_count < minimum_required_observations:
        label_status = INSUFFICIENT_OBSERVATIONS
    else:
        label_status = ELIGIBLE
```

The pseudocode defines expected behaviour rather than production implementation.

## 18. Label Maturity and Revisions

The actual target becomes observable only after the target week has completed and relevant market reports become available.

To avoid indefinitely changing evaluation labels, KCCPI shall use a defined label maturity cutoff.

The initial label maturity convention is:

`label_cutoff = target_week_end_exclusive + 14 calendar days`

The 14-day reporting allowance is a provisional engineering decision pending source validation.

For the example target week of 5 January through 11 January 2026:

- Target week end exclusive: 12 January 2026 at 00:00 IST.
- Label maturity cutoff: 26 January 2026 at 00:00 IST.

The evaluation label shall use eligible record versions available at or before the label cutoff.

Records arriving after the cutoff shall not silently modify previously frozen evaluation labels.

Late corrections may be incorporated into a new versioned dataset and evaluation run.

If historical record availability or revision history cannot be reconstructed, the resulting labels must be marked as retrospective labels with assumed availability or incomplete vintage evidence.

### 18.1 Training Label Availability

At a historical training cutoff, a supervised learning example may be used only if its target label has matured and the required label information is available.

A training example must not be included merely because its target week has ended.

This requirement also applies to rolling-origin validation and historical retraining simulations.

## 19. Minimum Observation Requirements

The mathematical weekly median is defined whenever at least one accepted daily modal price exists.

However, a weekly median calculated from a single observation may provide insufficient representation of weekly market behaviour.

Consistent with the project success criteria, the initial provisional minimum for training and evaluation eligibility is:

`minimum_required_observations = 2`

This refers to two distinct valid observation dates, not two raw records.

The minimum observation requirement is an eligibility rule rather than a modification of the target definition.

| Valid Observation Dates | Mathematical Target | Default Eligibility |
|---|---|---|
| 0 | Missing | Ineligible |
| 1 | Median of one price | Ineligible |
| 2–7 | Median of valid daily prices | Eligible after maturity |

Other data quality and availability requirements must also be satisfied.

The observation count and exclusion reason must be retained.

## 20. Missing Week Semantics

A missing week is a calendar week for which no accepted daily modal price is available for the series under the applicable cutoff.

Missing weeks must remain represented in the regular calendar index.

A missing week must not:

- Be replaced with zero.
- Be removed before constructing calendar-based lags.
- Be automatically replaced with the previous observed week.
- Be automatically replaced with the next observed week.
- Be assigned an artificial training label.
- Be treated as evidence that the market was closed.

### 20.1 Example

| Week Start | Weekly Median Price |
|---|---:|
| 5 January 2026 | 6,200 |
| 12 January 2026 | Missing |
| 19 January 2026 | 6,500 |

The target for a forecast intended for the week beginning 12 January is missing.

The price of 6,500 from the week beginning 19 January must not become its target.

Calendar-based lag features must preserve the missing intermediate week.

## 21. No Report Versus Zero

Missing data and numerical zero have different meanings.

| Source Condition | Interpretation |
|---|---|
| No price record | No accepted price observation |
| Null modal price | Missing price |
| Zero modal price | Invalid price under the current contract |
| Negative modal price | Invalid price |
| Explicit zero arrivals | Potentially valid if supported by source semantics |
| Missing arrivals | Unknown arrival quantity |
| Documented market closure | Known closure |
| Unresolved conflicting price records | Quarantined observation |

A missing price record does not prove that no transactions occurred.

A zero arrivals value must not automatically be converted into a zero price.

Missing arrivals must not automatically be interpreted as zero arrivals.

Invalid prices must be excluded from target calculations and recorded in data quality reports.

## 22. Missing Feature Policy

Missing feature values may be handled using documented model-specific preprocessing strategies.

Potential approaches include:

- Explicit missing-value indicators.
- Training-fitted imputation.
- Model-native missing-value handling.
- Feature-specific fallback rules.
- Baseline fallback.
- Forecast abstention.

Imputation must use only eligible information.

Interpolation or backward filling that introduces future observations into historical features is prohibited.

Training labels must not be imputed.

Feature imputation and target construction are separate processes.

## 23. Lag Feature Semantics

All weekly lag features must be defined relative to an explicit calendar anchor.

For the default completed-week feature policy:

`anchor_week_start = origin_week_start - 7 calendar days`

The anchor is the most recent completed calendar week at the scheduled Sunday forecast origin.

Examples:

| Feature | Meaning |
|---|---|
| price_lag_1w | Price of the anchor week |
| price_lag_2w | Price of the calendar week immediately before the anchor |
| price_lag_4w | Price three calendar weeks before the anchor |
| rolling_mean_4w | Mean of eligible prices across the four-calendar-week window ending at the anchor |
| rolling_std_4w | Standard deviation across that same calendar window |

Missing weeks must remain missing.

A lag of one week must not mean the most recent non-missing observation.

A separate latest-available-price feature may be created if its observation age and availability are recorded.

Rolling window minimum observation requirements and standard deviation conventions shall be defined in the feature registry.

## 24. Leakage Prevention Requirements

The following practices are prohibited:

- Using target-week observed prices as input features.
- Using target-week realised market arrivals.
- Using target-week realised rainfall or temperature.
- Using source records published after the forecast cutoff.
- Using revised historical values that were unavailable at the cutoff in a verified point-in-time experiment.
- Calculating rolling features using future observations.
- Fitting preprocessing transformations on the complete dataset before splitting.
- Using random train-test splitting for primary forecasting evaluation.
- Using future target labels during historical training.
- Using final test results for repeated model selection.
- Allowing unintended feature contamination between market-crop-variety series.

Related-market features may be introduced only through explicitly documented, point-in-time-safe joins.

## 25. Training Dataset Contract

Each supervised learning example represents one series and one scheduled forecast origin.

A training row must contain or be traceable to:

| Field | Purpose |
|---|---|
| series_id | Canonical forecasting series |
| forecast_origin | Scheduled forecast decision time |
| as_of | Information cutoff |
| origin_week_start | Origin calendar week |
| feature_anchor_week_start | Most recent completed calendar week |
| target_week_start | Beginning of target week |
| target_week_end_exclusive | End boundary of target week |
| horizon_weeks | Forecast horizon |
| feature_vector | Point-in-time eligible features |
| target_price | Observed weekly median |
| target_observation_count | Number of valid daily observations |
| label_cutoff | Label maturity cutoff |
| label_status | Label eligibility state |
| availability_basis | Verified or assumed information availability |
| dataset_version | Dataset identity |
| forecast_contract_version | Applicable contract version |

The logical uniqueness constraint is:

`(series_id, forecast_origin, horizon_weeks, forecast_contract_version)`

Dataset versions and experiment manifests must distinguish different snapshots of the same logical training example.

## 26. Training and Inference Consistency

Training and inference must use the same:

- Canonical series definitions.
- Calendar conventions.
- Forecast origin rules.
- Feature availability rules.
- Feature calculations.
- Unit conversions.
- Missing feature handling.
- Feature ordering.
- Preprocessing definitions.
- Forecast contract version.

Inference must not require target prices.

Training-only fields, including future target values and target observation counts, must never enter the inference feature vector.

## 27. Baseline Forecast Semantics

### 27.1 Persistence Baseline

The persistence baseline predicts the latest available completed weekly price satisfying the applicable quality and freshness requirements.

It must use only weekly prices constructed from information available at the forecast cutoff.

If the immediately preceding completed week is missing, an older eligible weekly price may be used according to the documented baseline freshness policy.

This fallback does not redefine calendar-based lag features.

### 27.2 Rolling Median Baseline

The rolling median baseline predicts the median of eligible historical weekly prices within a predefined calendar window.

The window length and minimum observation requirements shall be selected using training and validation data.

### 27.3 Seasonal Naive Baseline

The seasonal naive baseline predicts the eligible price from the corresponding historical seasonal period.

The exact seasonal alignment rule shall be documented before evaluation.

### 27.4 Baseline Comparability

All forecasting methods must predict the same target.

They must use equivalent forecast cutoffs and comparable evaluation rows.

Baseline methods must not receive future information unavailable to advanced models.

## 28. Forecast Output Contract

A released forecast should contain the following logical information:

| Field | Meaning |
|---|---|
| forecast_id | Unique forecast identifier |
| series_id | Canonical series identifier |
| forecast_origin | Scheduled decision timestamp |
| as_of | Information cutoff |
| generated_at | Actual computation timestamp |
| issued_at | Actual release timestamp |
| target_week_start | Target period start |
| target_week_end_exclusive | Target period end boundary |
| horizon_weeks | Forecast horizon |
| predicted_price | Estimated weekly median modal price |
| price_unit | INR/quintal |
| lower_bound | Prediction interval lower bound, if validated |
| upper_bound | Prediction interval upper bound, if validated |
| interval_nominal_coverage | Intended interval coverage |
| forecast_state | MODEL, BASELINE or ABSTAIN |
| reliability_level | Validated reliability category |
| latest_observation_date | Latest eligible price observation date |
| data_freshness_days | Age of latest eligible observation |
| model_version | Forecasting artifact version |
| forecast_contract_version | Forecast semantics version |
| warnings | Relevant limitations or warnings |

The API schema may extend this contract but must not change its established semantics.

## 29. Forecast Output States

### MODEL

An eligible, validated machine learning model generated the forecast.

### BASELINE

An eligible baseline method generated the forecast.

### ABSTAIN

The system cannot produce a sufficiently supported forecast.

For ABSTAIN responses:

- Predicted price must be null.
- Prediction interval bounds must be null.
- An understandable abstention reason must be provided.
- A fabricated numerical prediction must not be returned.

## 30. Prediction Interval Semantics

A prediction interval represents an estimated range for the future observed weekly median price.

It does not represent:

- The minimum and maximum daily mandi prices.
- A guaranteed future price range.
- A transaction-level price range.
- A confidence interval for the mean price.
- A guarantee that the actual target will fall inside the interval.

The provisional nominal coverage is 80%, consistent with the project success criteria.

Prediction intervals must be calibrated using appropriate historical evaluation procedures.

If interval calibration is unavailable or invalid, the interval must not be fabricated.

## 31. Price Change and Direction

Price change is a secondary output derived from the regression forecast.

The reference price shall be the latest eligible completed weekly price available at the forecast cutoff.

Absolute price change:

`predicted_change = predicted_price - reference_price`

Percentage price change:

`predicted_change_pct = 100 × predicted_change / reference_price`

Percentage change must only be calculated when the reference price is valid and positive.

The reference week must be disclosed.

If no eligible reference price exists, price change and direction must be unavailable.

A future direction classification may use predefined thresholds for increasing, decreasing and approximately stable prices.

Direction thresholds must be defined and validated separately.

The primary model target remains the numerical weekly median price.

## 32. Worked End-to-End Example

The following example uses fictional data for specification purposes.

### Forecast Context

| Field | Value |
|---|---|
| State | Karnataka |
| District | Example District |
| Market | Example Mandi |
| Commodity | Groundnut |
| Variety | Example Variety |
| Forecast origin | 4 January 2026, 18:00 IST |
| as_of | 4 January 2026, 18:00 IST |
| Target week | 5–11 January 2026 |
| Latest eligible completed weekly price | 6,200 INR/quintal |

### Illustrative Forecast

| Output | Value |
|---|---:|
| Predicted weekly median | 6,350 |
| Lower prediction bound | 6,050 |
| Upper prediction bound | 6,650 |
| Predicted absolute change | +150 |
| Predicted percentage change | +2.42% |

These values are hypothetical and do not represent an actual trained model or validated interval.

### Actual Target Week Observations

| Date | Daily Modal Price |
|---|---:|
| 5 January 2026 | 6,200 |
| 6 January 2026 | 6,300 |
| 7 January 2026 | No report |
| 8 January 2026 | 6,500 |
| 9 January 2026 | 6,400 |
| 10 January 2026 | No report |
| 11 January 2026 | No report |

Assuming all four valid prices are eligible at the label cutoff:

Sorted prices:

`[6200, 6300, 6400, 6500]`

Actual target:

`(6300 + 6400) / 2 = 6350 INR/quintal`

Target observation count:

`4`

Absolute prediction error:

`abs(6350 - 6350) = 0 INR/quintal`

This example demonstrates the target calculation only.

It is not evidence of forecasting accuracy.

## 33. Required Contract Test Scenarios

Future automated tests must cover at least the following scenarios.

| Test ID | Scenario | Expected Behaviour |
|---|---|---|
| FC-01 | Odd number of valid daily prices | Correct middle-value median |
| FC-02 | Even number of valid daily prices | Mean of two middle values |
| FC-03 | No accepted daily prices | Missing target |
| FC-04 | One accepted daily price | Mathematical target exists but is ineligible |
| FC-05 | Exact duplicate daily record | Counted once |
| FC-06 | Conflicting daily records | Resolved by verified revision policy or quarantined |
| FC-07 | Zero modal price | Rejected |
| FC-08 | Negative modal price | Rejected |
| FC-09 | Unknown price unit | Quarantined |
| FC-10 | Missing intermediate calendar week | Preserved in weekly index |
| FC-11 | Target week missing | Target remains missing |
| FC-12 | Record published after as_of | Excluded from forecast features |
| FC-13 | Record available exactly at as_of | Eligible if all other rules pass |
| FC-14 | Week crossing month boundary | Correct weekly grouping |
| FC-15 | Week crossing year boundary | Correct weekly grouping |
| FC-16 | Sunday forecast origin | Following Monday is target start |
| FC-17 | Forecast issued after target begins | Not classified as a live full-week forecast |
| FC-18 | Different commodity varieties | Separate series |
| FC-19 | Different markets | Separate series |
| FC-20 | Target-week data modified | Earlier forecast features remain unchanged |
| FC-21 | Late price correction | Frozen label remains unchanged |
| FC-22 | Label not yet mature | Excluded from supervised training |
| FC-23 | Missing publication timestamp | Availability basis explicitly recorded |
| FC-24 | Missing arrivals | Not interpreted as zero arrivals |
| FC-25 | Abstention response | Null forecast and explicit reason |
| FC-26 | Partial origin week | Not treated as a completed weekly feature |
| FC-27 | Training and inference feature generation | Equivalent feature semantics |
| FC-28 | Assumed historical availability | Retrospective limitation disclosed |
| FC-29 | Future target observation count | Excluded from model input |
| FC-30 | Timestamp time zone conversion | Calendar week boundaries remain correct |

These tests are planned requirements.

No test is currently claimed to have been implemented or passed.

## 34. Contract Versioning

The initial forecast contract version is:

`1.0.0`

Changes requiring explicit contract review include:

- Forecast target statistic.
- Forecast horizon.
- Forecast frequency.
- Forecast origin schedule.
- Calendar week boundaries.
- Canonical price unit.
- Series identity.
- Label maturity rules.
- Availability assumptions.
- Observation eligibility rules.
- Missing-data semantics.
- Feature anchor conventions.

Changes that affect existing label or feature semantics require an appropriate version increment.

Models trained under incompatible contract versions must not be silently reused.

Every released model must record its applicable forecast contract version.

## 35. Acceptance Criteria

This document is considered specification-complete when another engineer can independently determine:

- The exact forecasting target.
- The canonical series identity.
- The calendar week boundaries.
- The forecast origin.
- The information cutoff.
- The forecast horizon.
- The daily price selection rules.
- The weekly aggregation method.
- The label maturity rules.
- The missing-week behaviour.
- The difference between missing and zero values.
- The point-in-time feature eligibility rules.
- The training label eligibility rules.
- The expected forecast output semantics.

Implementation correctness must be verified through future automated tests and data audits.

## 36. Assumptions Pending Validation

The following decisions require validation against real source data and project constraints:

| Decision | Initial Convention |
|---|---|
| Forecast schedule | Sunday at 18:00 IST |
| Historical price availability assumption | Seven calendar days after observation day ends |
| Label maturity allowance | Fourteen calendar days after target week ends |
| Minimum eligible weekly observations | Two distinct dates |
| Nominal prediction interval coverage | 80% |

These conventions define the initial implementation contract.

They are not claims about verified mandi reporting behaviour or achieved model performance.

Any revisions must follow the project threshold revision policy and forecast contract versioning rules.

## 37. Responsible Usage Disclaimer

KCCPI forecasts are statistical estimates based on available agricultural market information.

Actual market prices may differ due to weather, supply conditions, demand changes, reporting delays, policy changes and other unobserved factors.

Statistical associations must not be interpreted as proof of causation.

Forecasts must not be represented as guaranteed outcomes or direct instructions to buy, sell, store or transport agricultural commodities.

**KCCPI provides analysis, not investment advice.**