Document: KCCPI Pilot Selection Rules
Version: 1.0.0
Status: PROVISIONAL — PENDING REAL DATA VALIDATION
Scope: Karnataka agricultural price forecasting
Candidate crops: Cotton, Groundnut, Dry Chilli
Final pilot crops: NOT_SELECTED
Final pilot markets: NOT_SELECTED

# KCCPI Provisional Pilot Crop and Market Selection Rules

## 1. Document Status and Governance

This document defines the provisional, reproducible selection policy for evaluating and approving candidate crops, agricultural markets (`mandis`), and varieties for Karnataka Cash Crop Price Intelligence (KCCPI).

Governance rules:

- **Pre-inspection commitment**: These rules are established before examining actual Karnataka agricultural price coverage results to prevent cherry-picking, post-hoc threshold tuning, and arbitrary pilot choices.
- **Provisional status**: Newly introduced selection weights, diversity preferences, and scoring rubrics remain provisional until reviewed against verified data and frozen prior to final model testing.
- **Hierarchy of authority**: Existing approved definitions in `docs/success_criteria.md`, `docs/forecast_contract.md`, `docs/product_charter.md`, and `docs/resource_budget.md` take precedence over newly proposed selection preferences.
- **No selective threshold relaxation**: Thresholds must not be lowered merely to allow a preferred crop, market, or variety to qualify.
- **Change control**: Any modification to thresholds, gates, or weights requires documented engineering justification, version increment, and explicit project-owner approval before final test partitions are evaluated.
- **Synthetic test boundary**: Passing unit tests on synthetic data (including `tests/fixtures/synthetic_weekly_prices.csv` and unit test fixtures) verifies implementation mechanics only and does not establish real-world Karnataka crop suitability.

## 2. Purpose and Scope

The purpose of this policy is to provide a deterministic, auditable framework for selecting a focused, high-integrity pilot scope across Karnataka cash crops (`Cotton`, `Groundnut`, `Dry Chilli`).

The policy explicitly favours:

- Long historical price coverage (`>= 104` calendar weeks minimum, preferring up to five years).
- Consistent weekly and daily market reporting across a common evaluation window.
- Reasonable missingness (`<= 20.0%` missing weeks in the common evaluation window).
- Reliable observation quality and verified canonical units (`INR/quintal`).
- Sufficient evaluation-eligible weekly forecasting targets (`>= 2` distinct valid observation days per week).
- Useful geographic and market diversity across Karnataka districts.
- Reproducible official data acquisition and verifiable point-in-time semantics.
- CPU-efficient processing consistent with KCCPI's local-first resource budget.

This policy governs selection only. It does **not** implement selection logic, approve data sources for production ingestion, or select final pilot crops, markets, or varieties.

## 3. Selection Principles

1. **Mandatory gates precede ranking**: A series must satisfy every applicable mandatory gate (`G01`–`G12`) before receiving final `ELIGIBLE` status. A high composite ranking score can never override a failed gate.
2. **Series-level accountability**: Eligibility and quality are evaluated per complete market-crop-variety series rather than aggregated crop totals.
3. **Neutrality across candidates**: Cotton, Groundnut, and Dry Chilli start as unevaluated candidates. Mention in the initial project proposal grants no preferential treatment.
4. **No metric inflation**: Missing weeks are never filled with `0`, never dropped from the expected calendar denominator (absent a separately approved market-closure rule), and incompatible varieties/units are never merged to boost apparent coverage.
5. **Distinguish existing contracts from newly proposed rules**: Provenance, reporting, and scoring rules clearly label whether each requirement comes from existing approved specifications or is newly proposed here as a selection preference.

## 4. Selection Unit and Series Identity

Consistent with `docs/forecast_contract.md` and `src/kccpi/coverage_audit.py`, the fundamental unit of evaluation is a single price series uniquely identified by:

```text
(state, district, market, commodity, variety)
```

Where verified canonical identifiers exist in downstream canonical datasets, canonical IDs (`state_id`, `district_id`, `market_id`, `commodity_id`, `variety_id`) must align one-to-one with these five identity dimensions.

### Granularity Distinctions

| Level | Definition | Governance rule |
|---|---|---|
| Crop-level eligibility | Whether any series belonging to a candidate crop satisfies mandatory gates | A crop is not approved solely because statewide aggregate record counts are high |
| Market-level eligibility | Whether a specific `(state, district, market)` reports reliably for one or more crops | Identical market names in different districts must remain strictly separate |
| Variety-level eligibility | Whether a distinct `variety` within a market-crop exhibits coherent units and history | Different varieties or commodity forms must not be merged without a verified mapping |
| Price-series eligibility | Final gate assessment of one `(state, district, market, commodity, variety)` tuple | All mandatory eligibility and modeling decisions occur at this exact unit |

## 5. Candidate Crop Policy

The three candidate crops remain unevaluated hypotheses pending real Karnataka data verification:

| Candidate crop | Potential analytical relevance | Current selection status |
|---|---|---|
| Cotton | Agricultural supply, weather, market arrivals and applicable MSP context | NOT_EVALUATED |
| Groundnut | Oilseed supply, rainfall, seasonality and applicable MSP context | NOT_EVALUATED |
| Dry chilli | Spice-market supply, seasonality and price variability | NOT_EVALUATED |

Candidate governance rules:

- Candidate status does **not** imply data adequacy or pilot eligibility.
- Consistent with `DATA-03` in `docs/success_criteria.md`, the intended pilot scope targets **2 to 3 eligible crops**.
- Regular central **MSP applicability is optional**: unavailability of MSP (such as for a non-MSP crop) must result in null MSP representation and never disqualifies a crop.
- **Agricultural statistics** (area, production, yield) and **arrivals** remain optional supporting datasets; missing optional sources must never disqualify an otherwise strong price series.
- **Weather availability** is evaluated independently and must not substitute for primary price coverage.
- If fewer than two candidate crops pass mandatory gates on real data, the team must report the shortfall and obtain project-owner approval before reducing scope or investigating replacement crops.

## 6. Historical Acquisition and Audit Windows

KCCPI separates the repository-level historical acquisition goal from the per-series minimum history requirement:

| Horizon level | Scope | Rule | Source status |
|---|---|---|---|
| Preferred historical acquisition | Candidate acquisition dataset | Approximately `5 years` (`~260` calendar weeks) of daily mandi prices | Project acquisition goal |
| Alternative historical acquisition | Fallback acquisition dataset | Approximately `3 years` (`~156` calendar weeks) when five-year history is unavailable | Project fallback goal |
| Minimum series history (`DATA-01`) | Individual candidate series | At least `104` completed calendar weeks | Approved provisional requirement (`DATA-01`) |

An acquisition horizon of five years does **not** require every single market-crop-variety series to span five full years, provided the series meets `DATA-01` (`>= 104` calendar weeks) and supports chronological validation (`ML-03`, `ML-04`).

### Audit Modes (via `audit_historical_coverage`)

The Step 33 function `audit_historical_coverage` (`src/kccpi/coverage_audit.py`) supports two complementary audit modes that must both be executed during real-data screening:

1. **Series-span mode (`window_start=None, window_end=None`)**:
   - Evaluates each series across its own `[first_date, last_date]` span.
   - Measures internal continuity and detects internal week gaps.
   - **Limitation**: Conceals missing leading history before `first_date` and missing trailing history after `last_date`.
2. **Fixed-window mode (`window_start` and `window_end` supplied)**:
   - Evaluates every candidate series against an identical inclusive calendar window.
   - Captures leading, internal, and trailing missing weeks across Monday–Sunday `Asia/Kolkata` calendar weeks and retains series with zero in-window observations.

### Common Fixed Evaluation Window Rules

- Before inspecting individual candidate scores, establish a common recent comparison window spanning **at least 104 completed Monday–Sunday calendar weeks** from verified acquisition bounds.
- Exclude the active, uncompleted current calendar week when defining completed historical evaluation windows.
- Apply the identical window to all candidate series; per-series cherry-picked windows are prohibited.
- If a verified common window of at least 104 completed calendar weeks cannot be constructed from available data, eligibility assessment must be marked `BLOCKED`.

## 7. Mandatory Eligibility Gates

Every candidate series must satisfy all applicable mandatory gates (`G01`–`G12`) before final pilot approval. Gates cleanly separate hard requirements from preference-based ranking.

| Gate | Name | Mandatory requirement | Authority | Evaluable with Step 33 alone? |
|---|---|---|---|---|
| `G01` | Geographic eligibility | Series belongs to Karnataka; district and market identities are unambiguous; homonymous markets in separate districts remain separated | Approved (`forecast_contract.md`) | Partial (identity strings present; canonical IDs pending) |
| `G02` | Commodity and variety identity | Commodity and variety/grade identities are established and source labels preserved; incompatible forms (e.g., seed cotton vs. lint, groundnut in shell vs. kernels, dry vs. green chilli) are never combined | Approved (`forecast_contract.md`) | Partial (identity strings present; canonical mappings pending) |
| `G03` | Minimum historical span | Series spans at least `104` calendar weeks in the common evaluation window and covers training, validation, calibration, and test horizons; 104 rows != 104 weeks | Approved (`DATA-01`) | Yes (for observation span via Step 33) |
| `G04` | Weekly observation coverage | Common fixed-window `weekly_coverage_pct >= 80.0` (equivalently `missing_week_pct <= 20.0`) on Monday–Sunday `Asia/Kolkata` weeks; series-span coverage also reported diagnostically | Approved (`DATA-02`) | Yes (presence-only via Step 33 fixed window) |
| `G05` | Weekly target eligibility | Eligible weekly target requires `>= 2` distinct valid observation days in the target calendar week (`DATA-04`), with sufficient eligible targets for chronological evaluation | Approved (`DATA-04`, `ML-03`, `ML-04`) | No (`NOT_EVALUATED` until canonical validation and target construction) |
| `G06` | Price-unit consistency | Original measurement units are documented and 100% of accepted prices resolve deterministically to canonical `INR/quintal` (`INR/kg * 100`, `INR/tonne / 10`); unknown/ambiguous units quarantined | Approved (`DATA-08`, `forecast_contract.md`) | No (pending canonical validation) |
| `G07` | Price quality | Valid observation dates and identifiers, finite positive `modal_price`, verified units, `0` unresolved critical schema violations, and `0` unresolved duplicate canonical daily keys; valid market spikes are not dropped arbitrarily | Approved (`DATA-05`–`DATA-10`) | No (pending canonical validation) |
| `G08` | Duplicate resolution readiness | Unresolved canonical daily-key duplicates in accepted processed data must equal `0` (`DATA-06`); raw duplicate rate (`duplicate_rate_pct`) is diagnostic and does not enforce an arbitrary hard ceiling | Approved (`DATA-06`, `coverage_audit.py`) | Diagnostic only in Step 33 (`raw_row_count - observed_days`) |
| `G09` | Source provenance and acquisition | Official source verified, acquisition reproducible, raw records preserved immutably, historical scope documented, and licensing/terms established | Approved (`DATA-09`, `AGENTS.md`) | Partial (`source_register.yaml` / `docs/source_audits/`) |
| `G10` | Point-in-time readiness | Observation dates, publication/availability timestamps (`available_at`), reporting latency rules, and revision semantics are established so future information never enters historical features | Approved (`ML-06`, `forecast_contract.md`) | No (pending ingestion and temporal contracts) |
| `G11` | Evaluation feasibility | Series supports `>= 3` rolling-origin validation folds (`ML-04`), `>= 26` distinct final-test target weeks (`ML-03`), separate calibration/training/test partitions, and adequate paired evaluation rows (`>= 20` per series provisional) without random splitting | Approved (`ML-03`, `ML-04`, `success_criteria.md`) | No (pending weekly target construction) |
| `G12` | CPU feasibility | Processing fits within CPU-only execution, `2` default / `4` max threads, bounded search, provisional `4 GB` peak memory target, and provisional `30 min` final-training target | Approved (`resource_budget.md`) | Pending pipeline implementation and benchmarking |

> [!NOTE]
> Under `G04`, missing weeks must never be excluded from `expected_weeks` unless a separately documented and approved market-closure rule applies. Under `G08`, repeated daily keys may reflect valid multiple trading sessions, grades, or revisions rather than errors; therefore raw `duplicate_rate_pct` is not an automatic rejection gate, whereas unresolved duplicates after canonicalisation fail `G08` (`DATA-06`).

## 8. Coverage Metric Definitions

All baseline coverage metrics align strictly with `audit_historical_coverage` (`src/kccpi/coverage_audit.py`):

| Metric | Exact implemented formula / definition |
|---|---|
| `first_date`, `last_date` | Minimum and maximum in-window observation dates (`NaT` if zero in-window rows) |
| `calendar_span_days` | `(last_date - first_date).days + 1` (`<NA>` if zero in-window rows) |
| `raw_row_count` | Total input records falling inside `[audit_window_start, audit_window_end]` |
| `observed_days` | Count of distinct in-window dates per `(state, district, market, commodity, variety)` |
| `active_weeks` | Count of distinct Monday–Sunday weeks containing at least `1` in-window observation |
| `expected_weeks` | `((last_expected_monday - first_expected_monday).days // 7) + 1`, counting every Monday–Sunday week intersecting `[audit_window_start, audit_window_end]` |
| `missing_weeks` | `expected_weeks - active_weeks` |
| `missing_week_pct` | `100.0 * missing_weeks / expected_weeks` |
| `weekly_coverage_pct` | `100.0 * active_weeks / expected_weeks` |
| `duplicate_count` | `raw_row_count - observed_days` (excess repeated daily keys) |
| `duplicate_rate_pct` | `100.0 * duplicate_count / raw_row_count` (`NaN` when `raw_row_count == 0`) |
| `variety_count` | Count of distinct varieties for parent `(state, district, market, commodity)` (all rows in series-span mode; in-window rows in fixed-window mode) |

No internal percentage rounding is permitted during calculation.

## 9. Weekly Target Eligibility

`active_weeks` in Step 33 verifies only whether **at least one** observation date exists in a Monday–Sunday calendar week. Under `DATA-04` of `docs/success_criteria.md`, an **evaluation-eligible weekly target** requires **at least two distinct valid observation dates** in that target calendar week, computed after canonical validation and price-unit verification.

Accordingly, future target-audit reporting must separately track and report:

- `active_weeks`: weeks with `>= 1` observation date (Step 33 metric).
- `eligible_weekly_targets`: weeks with `>= 2` distinct validated daily modal price observations.
- `eligible_target_coverage_pct`: `100.0 * eligible_weekly_targets / expected_weeks`.
- `insufficient_observation_weeks`: `active_weeks - eligible_weekly_targets` (weeks observed on only 1 valid day).
- `missing_target_weeks`: `expected_weeks - eligible_weekly_targets`.

Because a series with `>= 80%` `weekly_coverage_pct` (`>= 1` day/week) could still fail `DATA-04` if markets report predominantly once per week, Gate `G05` remains `NOT_EVALUATED` until canonical validation and target aggregation exist. No arbitrary target-coverage floor beyond `DATA-01`, `DATA-02`, `DATA-04`, `ML-03`, and `ML-04` is invented here.

## 10. Data Quality and Unit Requirements

1. **Canonical Price Unit**: All accepted daily modal prices must be expressed in `INR/quintal` (`100%` compliance per `DATA-08`).
2. **Deterministic Unit Conversions**: When verified source unit metadata specifies an exact compatible rate:
   - `INR/kg * 100 = INR/quintal`
   - `INR/tonne / 10 = INR/quintal`
   Unit magnitude alone (such as assuming small numbers are per kilogram) must never trigger unverified unit conversions.
3. **Price Validity**: Accepted observations require positive (`> 0`), finite `modal_price`. Where `min_price` and `max_price` exist, downstream validation must check price ordering consistency (`min_price <= modal_price <= max_price` or flag/quarantine source anomalies) without silently discarding genuine extreme market spikes.
4. **Raw vs. Canonical Separation**: Raw data defects (such as quarantined unit errors, invalid rows, or pre-resolution daily duplicates) must be recorded transparently alongside accepted canonical dataset counts rather than masked by silent deletion.

## 11. Preference-Based Ranking Framework

Once mandatory gates (`G01`–`G12`) are satisfied, eligible candidates are ranked using a **provisional, deterministic composite score** normalised to `[0, 100]`. These weights are engineering preferences (not empirically optimised constants) and must be frozen before real-data selection.

| Criterion | Provisional weight | Underlying metric | Normalisation formula (`[0, 100]`) | Missing-evidence rule | Relevance to forecasting |
|---|---:|---|---|---|---|
| Historical depth | `25%` | `history_calendar_weeks` within acquisition window | `100 * min(history_calendar_weeks / 260, 1)` | Mark `RANKING_COMPONENT_UNAVAILABLE`; do not impute `0` | Rewards ~5-year history for seasonal/multi-fold training without letting ultra-long series dominate indefinitely |
| Fixed-window weekly coverage | `25%` | `weekly_coverage_pct` over common fixed window | `fixed_window_weekly_coverage_pct` | Mark `RANKING_COMPONENT_UNAVAILABLE`; do not impute `0` | Measures week-by-week reporting density over the shared horizon |
| Eligible weekly target density | `20%` | `eligible_weekly_targets / expected_weeks` (`>= 2` valid days/week) | `100 * eligible_weekly_targets / expected_weeks` | `RANKING_COMPONENT_UNAVAILABLE` until Gate `G05` pipeline exists | Directly measures usable supervised regression labels and backtest fold density |
| Data quality and unit consistency | `15%` | Verified valid canonical rate (`valid_canonical_rows / raw_row_count`) and confirmed unit rate (`DATA-07`, `DATA-08`, resolved duplicates) | `100 * verified_quality_ratio` (derived identically across all candidates once canonical validation pipeline exists; raw daily duplicates are not treated as confirmed errors) | `RANKING_COMPONENT_UNAVAILABLE` until canonical validation pipeline runs | Higher canonical cleanliness lowers quarantine loss and revision risk |
| Recent reporting continuity | `10%` | Weekly coverage over the most recent `26` completed calendar weeks (common fixed window) | `recent_weekly_coverage_pct` (`100 * recent_active_weeks / 26`) | `RANKING_COMPONENT_UNAVAILABLE` if recent 26-week window cannot be verified | Favours actively reporting series suitable for recent evaluation folds and serving freshness |
| Source acquisition reproducibility | `5%` | Evidence-based rubric across 5 checks (`20` pts each): official source documented, automated/reproducible acquisition verified, deterministic query filters verified, historical depth verified, raw provenance preserved | Sum of verified rubric points (`0`–`100`) | Unverified items remain unverified (`RANKING_COMPONENT_UNAVAILABLE` if source cannot be assessed) | Ensures updates and historical rebuilds remain repeatable and auditable |
| **Total** | **`100%`** | Composite weighted sum | `pilot_score` | Composite calculated **only** when all 6 components exist | Overall preference ranking among gate-eligible series |

### Composite Score Formula

```text
pilot_score =
    0.25 * history_score
    + 0.25 * coverage_score
    + 0.20 * target_density_score
    + 0.15 * quality_score
    + 0.10 * recent_continuity_score
    + 0.05 * reproducibility_score
```

Strict aggregation constraints:

- Never replace missing component scores with `0`.
- Never re-normalise or redistribute weights across remaining components when evidence is incomplete.
- If any component is unavailable, report `RANKING_PENDING` alongside `RANKING_COMPONENT_UNAVAILABLE`.
- An early coverage-only shortlist (using Step 33 metrics prior to canonical validation) must be explicitly labelled a preliminary shortlist, never a final `pilot_score` ranking.

## 12. Market and Geographic Diversity

To avoid overfitting the pilot to a single mandi micro-climate or duplicate reporting feed, KCCPI applies the following **provisional scope preferences** (not hard eligibility thresholds):

| Dimension | Provisional preference | Governance rule |
|---|---|---|
| Eligible crops | `2–3` crops | Aligned with `DATA-03` |
| Markets per crop | `2–4` markets where eligible | Calculated from actual qualified series, never forced |
| Districts per crop | At least `2` districts where feasible | Encourages geographic breadth within Karnataka |
| Varieties per market-crop | `1–2` well-supported varieties initially | Bounds pilot complexity and avoids collinear duplicates |
| Total market-crop-variety series | Approximately `6–18` series | Resulting count depends strictly on verified eligibility |

Diversity decision rules:

- **Prefer**: Markets in distinct Karnataka districts with independently established identities, long and recent histories, reproducible acquisition, and diverse price dynamics.
- **Avoid**: Selecting only the single largest market by raw row count, counting two source portals for the same physical mandi as distinct markets, artificially diversifying varieties when one variety is low-quality, or picking markets based on perceived predictability.
- **Quality overrides diversity**: When geographic diversity conflicts with mandatory quality or coverage gates (`G01`–`G12`), data quality strictly prevails and the resulting geographic limitation is documented.

## 13. Variety Selection

For every eligible `(state, district, market, commodity)` group:

1. Report coverage, unit consistency, and quality metrics separately for each observed `variety`.
2. Preserve exact source variety strings (`"Unspecified"`, `"FAQ"`, etc. remain distinct unless mapped by verified domain evidence).
3. Never merge different varieties into a single series without an explicit, approved mapping.
4. Never interpret generic mandi variety names (e.g., `"Other"`, `"Local"`) as verified cotton staple-length grades or MSP grades.
5. Never select a variety merely because it exhibits higher absolute prices or higher raw row counts (which may reflect duplicated rows).
6. Initially prioritise the top-scoring eligible variety per market-crop, adding a second variety only if it satisfies all mandatory gates and contributes distinct, well-supported series history within the pilot series budget.

## 14. Optional Supporting Datasets

Supporting exogenous datasets are assessed independently and never gate primary price eligibility:

| Dataset category | Approval conditions | Restrictions |
|---|---|---|
| Market arrivals | Verified quantity definitions, compatible weight/volume units, reliable market-crop keys, historical availability | Never conflate traded quantity with arrivals; missing arrivals never disqualify a price series |
| Weather observations | Verified market/district coordinates, documented spatial grid/station source, verified history and availability | Gridded products (such as NASA POWER) must not be presented as exact on-site mandi gauges |
| Agricultural statistics | Verified spatial/crop scope and publication vintage availability | Latest revised annual statistics must not leak into historical forecasts unless historical vintages exist |
| Government MSP | `available_at <= forecast_as_of`, verified commodity/grade/season applicability, canonical units | Unsupported crops (potentially Dry Chilli) keep `msp_value = null`; absence of MSP never disqualifies a crop |

Supporting-data availability may be documented as contextual research commentary, never as a substitute for failed primary price gates.

## 15. Seasonality and Volatility Considerations

Subsequent pre-test exploratory diagnostics may inspect candidate series for harvest seasonality, rainfall sensitivity, price regime shifts, stable vs. volatile periods, and reporting continuity.

- Strong seasonality is **not** mandatory for selection.
- High price volatility does **not** automatically disqualify a series, nor does flat price stability automatically qualify one.
- Exploratory price diagnostics used during selection must be restricted strictly to the **pre-test selection period**.
- Inspecting reserved final-test period targets (`>= 26` test weeks per `ML-03`) or selecting crops/markets based on final-test model or baseline accuracy is strictly prohibited.

## 16. Reporting Continuity and Freshness

KCCPI distinguishes historical dataset span, recent 26-week reporting continuity (`recent_weekly_coverage_pct`), latest observation date, dataset ingestion timestamp, and live forecast-serving freshness.

- Every real-data coverage audit must record the latest observed calendar date (`last_date`) per series.
- Markets with active recent reporting are preferred for operational realism.
- Existing provisional serving freshness (`REL-03` in `docs/success_criteria.md`: latest valid observation `<= 14 calendar days` before forecast origin) remains preserved for live forecast release/abstention, **not** applied retroactively as a historical dataset disqualification rule if an otherwise sound retrospective dataset experiences portal lag.

## 17. Eligibility Status Definitions

Every evaluated series must receive exactly one standardised status from:

| Status | Precise definition |
|---|---|
| `NOT_EVALUATED` | Required assessment has not yet been performed |
| `PROVISIONALLY_ELIGIBLE` | Initial Step 33 screening passes (`G03`/`G04` presence gates pass and initial identities are coherent), while downstream quality, target-eligibility (`G05`), unit (`G06`), or point-in-time (`G10`) gates remain pending verification |
| `ELIGIBLE` | Every applicable mandatory gate (`G01`–`G12`) has been evaluated with verified evidence and passed |
| `INELIGIBLE` | One or more mandatory gates have definitively failed |
| `BLOCKED` | Required source data, metadata, unit documentation, or pipeline validation tooling is unavailable, preventing a reliable gate determination |

Rules:

- Never equate `BLOCKED` (missing evidence/tooling) with `INELIGIBLE` (confirmed gate failure).
- Never assign `ELIGIBLE` solely on Step 33 daily/weekly observation presence metrics.

## 18. Rejection and Warning Reason Codes

Future selection pipelines shall emit zero or more standardised reason codes per series, distinguishing **mandatory failures**, **evidence blockers**, and **ranking/preference warnings**:

| Reason code | Category | Description |
|---|---|---|
| `INSUFFICIENT_HISTORY` | Mandatory failure (`G03`) | Series history is below `104` calendar weeks |
| `INSUFFICIENT_WEEKLY_COVERAGE` | Mandatory failure (`G04`) | Fixed-window `weekly_coverage_pct < 80.0` (`missing_week_pct > 20.0`) |
| `INSUFFICIENT_ELIGIBLE_TARGETS` | Mandatory failure (`G05`/`G11`) | Too few weeks meet `>= 2` valid daily observations or chronological fold/test targets |
| `GEOGRAPHIC_IDENTITY_UNVERIFIED` | Blocker / Failure (`G01`) | State, district, or market identity is unresolved or ambiguous |
| `COMMODITY_IDENTITY_UNVERIFIED` | Blocker / Failure (`G02`) | Commodity identity or form compatibility cannot be verified |
| `VARIETY_IDENTITY_UNVERIFIED` | Blocker / Failure (`G02`) | Variety or grade mapping is missing or inconsistent |
| `UNIT_UNVERIFIED` | Blocker (`G06`) | Measurement unit metadata is absent or unverified |
| `UNIT_INCOMPATIBLE` | Mandatory failure (`G06`) | Price unit cannot convert deterministically to `INR/quintal` |
| `PRICE_QUALITY_FAILURE` | Mandatory failure (`G07`) | Accepted observations fail positive/finite modal price or schema integrity |
| `UNRESOLVED_DAILY_KEY_DUPLICATES` | Mandatory failure (`G08`) | Canonical daily keys retain unresolved duplicates (`DATA-06` violation) |
| `SOURCE_PROVENANCE_UNVERIFIED` | Blocker (`G09`) | Official source authority or record lineage is undocumented |
| `ACQUISITION_NOT_REPRODUCIBLE` | Blocker / Failure (`G09`) | Dataset cannot be re-acquired via documented deterministic steps |
| `LICENSING_UNVERIFIED` | Blocker (`G09`) | Usage, academic, or retention permissions are unverified |
| `AVAILABILITY_POLICY_UNVERIFIED` | Blocker (`G10`) | Publication timing or historical availability rules are unestablished |
| `EVALUATION_HISTORY_INSUFFICIENT` | Mandatory failure (`G11`) | Cannot form `>= 3` rolling-origin folds plus `>= 26` test weeks |
| `RESOURCE_FEASIBILITY_UNVERIFIED` | Blocker (`G12`) | CPU/memory feasibility within budget is unverified or exceeded |
| `RECENT_REPORTING_GAP` | Preference warning | Recent `26`-week window shows reporting gaps (reduces continuity score without automatic historical rejection) |
| `INSUFFICIENT_MARKET_DIVERSITY` | Scope warning | Candidate crop passes quality gates in fewer districts/markets than diversity preferences (`2–4` markets, `>= 2` districts) |
| `RANKING_COMPONENT_UNAVAILABLE` | Ranking blocker | One or more composite score components cannot be computed (`RANKING_PENDING`) |
| `REQUIRED_DATA_UNAVAILABLE` | Blocker | Mandatory source dataset or audit window cannot be constructed |

Multiple reason codes may apply concurrently to one series.

## 19. Deterministic Selection Procedure

1. Establish the official acquisition scope, source version, and historical comparison window (`>= 104` completed calendar weeks).
2. Preserve original raw source files and acquisition provenance metadata under immutable storage rules.
3. Extract all candidate `(state, district, market, commodity, variety)` series combinations.
4. Execute `audit_historical_coverage` in **series-span mode** (`window_start=None, window_end=None`) for diagnostic internal continuity.
5. Execute `audit_historical_coverage` in **common fixed-window mode** (`window_start`, `window_end`) across all candidate series.
6. Apply initial observation-presence screening (`>= 104` calendar weeks, `weekly_coverage_pct >= 80.0`) to produce a **provisional shortlist**.
7. Standardise canonical market, commodity, and variety identifiers and verify `INR/quintal` units (`G01`, `G02`, `G06`).
8. Validate price quality and resolve or quarantine duplicate daily keys (`G07`, `G08`).
9. Aggregate valid weekly targets (`>= 2` distinct valid observation days per week) and confirm target eligibility (`G05`).
10. Evaluate provenance, point-in-time availability, evaluation fold capacity, and CPU feasibility (`G09`–`G12`).
11. Compute each ranking component score (`0–100`) where verified evidence exists.
12. Compute `pilot_score` strictly when all six components are present; otherwise mark `RANKING_PENDING`.
13. Rank `ELIGIBLE` series deterministically within each candidate crop.
14. Apply geographic diversity (`>= 2` districts, `2–4` markets/crop) and variety-limit preferences without breaching quality gates.
15. Verify full pilot scope resource consumption remains within KCCPI CPU/memory policy.
16. Document every evaluated, selected, rejected (`INELIGIBLE`), and `BLOCKED` series with exact `reason_codes`.
17. Obtain documented project-owner approval.
18. Freeze the selected pilot scope and selection policy version before running final-test model evaluation.

### Deterministic Tie-Breaking Order

For equal `pilot_score` values among `ELIGIBLE` series, break ties deterministically in strict order:

1. Higher `eligible_weekly_targets` count.
2. Higher fixed-window `weekly_coverage_pct`.
3. Longer `history_calendar_weeks`.
4. Higher `recent_weekly_coverage_pct` (26-week window).
5. Lexicographic ascending order of `(state, district, market, commodity, variety)`.

Final-test forecast performance must never serve as a tie-breaker.

## 20. Required Audit Outputs

The table below defines the complete proposed selection-audit report schema and clearly separates what Step 33 currently produces from downstream stages:

| Proposed report column | Origin stage | Description |
|---|---|---|
| `state`, `district`, `market`, `commodity`, `variety` | **Step 33 implemented** | Complete grouping key (`GROUP_COLUMNS`) |
| `audit_window_start`, `audit_window_end` | **Step 33 implemented** | Effective audit bounds (`coverage_audit.py`) |
| `first_date`, `last_date`, `calendar_span_days` | **Step 33 implemented** | Observed span and inclusive days (`coverage_audit.py`) |
| `raw_row_count`, `observed_days` | **Step 33 implemented** | In-window row count and distinct observation dates |
| `active_weeks`, `expected_weeks`, `missing_weeks` | **Step 33 implemented** | Monday–Sunday week presence counts |
| `missing_week_pct`, `weekly_coverage_pct` | **Step 33 implemented** | Exact presence coverage and missingness percentages |
| `duplicate_count`, `duplicate_rate_pct`, `variety_count` | **Step 33 implemented** | Excess daily keys, duplicate rate, and parent variety count |
| `history_calendar_weeks` | **Derived from Step 33** | Completed calendar weeks across series span (`expected_weeks` from series-span mode or integer week span) |
| `recent_weekly_coverage_pct` | **Derived from Step 33** | Fixed-window `weekly_coverage_pct` computed over recent `26` completed weeks |
| `unit_consistency_status`, `price_quality_status` | **Downstream canonical validation** | Gate `G06` and Gate `G07`/`G08` pass/fail/blocked indicators |
| `eligible_weekly_targets`, `eligible_target_coverage_pct` | **Downstream target builder** | Count and percentage of weeks meeting `DATA-04` (`>= 2` valid observation days) |
| `source_provenance_status`, `availability_status`, `evaluation_feasibility_status`, `resource_feasibility_status` | **Downstream gate assessment** | Gate `G09`–`G12` verification indicators |
| `history_score`, `coverage_score`, `target_density_score`, `quality_score`, `recent_continuity_score`, `reproducibility_score`, `pilot_score` | **Downstream selection ranker** | Normalised `0–100` ranking metrics and composite weighted score |
| `eligibility_status`, `reason_codes`, `selection_rank`, `selection_status` | **Downstream selection ranker** | Final gate outcome, standardised codes, rank, and pilot decision |

## 21. Synthetic Selection Examples

All examples below use **entirely synthetic values** solely to illustrate how gates and metrics operate together. They do not represent real Karnataka agricultural data.

### Example A — Synthetic Strong Initial Candidate

```text
Crop: Synthetic Crop A
Historical span: 260 calendar weeks
Expected weeks: 260
Active weeks: 247
Weekly coverage: 95.0%
Missing-week percentage: 5.0%
Unit verification: NOT_EVALUATED
Canonical quality: NOT_EVALUATED
```

- **Check**: `260 >= 104` (`G03` pass) and `247 / 260 = 95.0% >= 80.0%` (`G04` pass, `13 / 260 = 5.0% <= 20.0%`). Downstream quality, unit, target, and availability gates remain pending.
- **Outcome**: `PROVISIONALLY_ELIGIBLE` (shortlisted for downstream canonical validation; final eligibility and composite `pilot_score` remain pending).

### Example B — Synthetic Insufficient History

```text
Crop: Synthetic Crop B
Historical span: 78 calendar weeks
Weekly coverage: 100.0%
```

- **Check**: `78 < 104` fails Gate `G03` (`DATA-01`).
- **Outcome**: `INELIGIBLE` with reason code `INSUFFICIENT_HISTORY`. `100.0%` weekly coverage cannot override insufficient historical span.

### Example C — Synthetic Excessive Missingness

```text
Crop: Synthetic Crop C
Historical span: 156 calendar weeks
Expected weeks: 156
Active weeks: 109
Weekly coverage: 69.87% (exact: 109 / 156 * 100 = 69.871795%, missing: 47 / 156 * 100 = 30.128205%)
```

- **Check**: `156 >= 104` (`G03` pass), but `69.87% < 80.0%` (`30.13% > 20.0%`) fails Gate `G04` (`DATA-02`).
- **Outcome**: `INELIGIBLE` with reason code `INSUFFICIENT_WEEKLY_COVERAGE`.

### Example D — Synthetic Unknown Units

```text
Crop: Synthetic Crop D
Historical span: 260 calendar weeks
Weekly coverage: 98.0%
Price unit: UNVERIFIED
```

- **Check**: Presence gates (`G03`, `G04`) pass, but Gate `G06` (`DATA-08`) lacks verified unit metadata.
- **Outcome**: `BLOCKED` for final model-ready approval with reason code `UNIT_UNVERIFIED` until units are established and converted to `INR/quintal`. High coverage never excuses unknown price units.

### Example E — Synthetic Crop Without Applicable MSP

```text
Crop: Synthetic Crop E
Historical span: 208 calendar weeks
Weekly coverage: 90.0%
MSP applicability: NOT_APPLICABLE
```

- **Check**: MSP is an optional supporting policy reference (`msp_value = null`, `msp_applicable = false`), never a gate or eligibility requirement.
- **Outcome**: Do **not** reject; proceed normally with primary price gates (`G01`–`G12`).

### Example F — Synthetic Active Weeks With Insufficient Daily Observations

```text
Crop: Synthetic Crop F
Historical span: 156 calendar weeks
Active weeks: 156 (weekly_coverage_pct = 100.0%)
Distinct valid observation days per week: 1
```

- **Check**: Passes initial active-week screen (`G04` via Step 33, `>= 1` observation/week), but fails `G05` (`DATA-04` requires `>= 2` distinct valid observation days per week), yielding `eligible_weekly_targets = 0`.
- **Outcome**: `INELIGIBLE` once target eligibility runs, emitting `INSUFFICIENT_ELIGIBLE_TARGETS` (and `EVALUATION_HISTORY_INSUFFICIENT`). Demonstrates why initial Step 33 screening alone never grants final approval.

## 22. CPU and Pilot Scope Constraints

Consistent with `docs/resource_budget.md`, the resulting pilot series count (targeted around `6–18` series across `2–3` crops) must remain comfortably runnable under:

- Strict CPU-only execution (no CUDA or GPU dependency).
- Default `2` CPU threads (`4` configurable maximum) without uncontrolled nested parallelism.
- Single concurrent training job (`1` at a time) and bounded hyperparameter searches.
- Provisional targets of `4 GB` peak training memory and `30 minutes` single final-model training runtime, both subject to future empirical benchmarking rather than pre-claimed before implementation.

## 23. Temporal Leakage and Selection Bias Prevention

To safeguard scientific validity across KCCPI's chronological evaluation design:

- **Pre-test selection isolation**: No candidate ranking metric, diversity adjustment, or tie-break decision may inspect observations, error rates, or model/baseline skill scores from the reserved final-test partition (`>= 26` weeks per `ML-03`).
- **Pre-audit threshold freezing**: Gate values (`104` weeks, `80.0%` coverage) and ranking weights are fixed prior to reading real data coverage statistics.
- **Point-in-time gate enforcement**: Every selected series must satisfy `available_at <= forecast_as_of` across primary and supporting features prior to final approval (`G10`).
- **No future revision leakage**: Downstream quality gates must preserve historical revision boundaries rather than backdating later corrections or revised annual crop statistics.

## 24. Threshold Change Governance

If subsequent empirical inspection indicates that adjustments are warranted, changes are governed strictly as follows:

1. **Pre-test timing**: Threshold revisions may occur only prior to examining reserved final-test outcomes.
2. **Traceable versioning**: Update `Version` in this document, document exact rationale, and obtain explicit project-owner approval.
3. **Preserve prior audit artefacts**: Original pre-revision audit outputs must remain preserved alongside any re-evaluated results under the new policy version.
4. **No ad-hoc waivers**: Individual crops or markets must not receive undocumented rule exemptions.
5. **Honest zero-qualifier fallback**: If fewer than two candidate crops pass mandatory gates under approved thresholds, report the shortfall factually and consider approved responses (acquiring deeper historical archives, fixing upstream parsing/unit defects, checking alternative official portals, or formally revising pilot scope) rather than silently lowering `DATA-01` or `DATA-02`.

## 25. Final Pilot Approval Requirements

Final sign-off promoting candidate series from `PROVISIONALLY_ELIGIBLE` to approved `ELIGIBLE` pilot scope requires a versioned selection decision record containing:

- Canonical identities of every selected crop, district, market, and variety.
- Explicit historical acquisition bounds and fixed evaluation window (`window_start`, `window_end`).
- Documented source provenance identifiers (`source_register.yaml` IDs and audit references).
- Full Step 33 series-span and fixed-window coverage tables.
- Downstream canonical unit-consistency (`G06`), price-quality (`G07`), and duplicate-resolution (`G08`) validation summaries.
- Weekly target eligibility counts (`DATA-04`) and chronological fold/test partition feasibility (`G11`).
- Gate-by-gate pass/fail outcomes (`G01`–`G12`), component scores, and composite `pilot_score` / tie-break trace.
- Market and district diversity summary and supporting-data availability notes.
- CPU/memory feasibility confirmation (`G12`).
- Complete list of rejected (`INELIGIBLE`) and `BLOCKED` candidates with `reason_codes`.
- Selection-policy version (`1.0.0`), dataset version/fingerprint, and explicit project-owner approval state (never fabricated).

## 26. Current Candidate Status

| Candidate crop | Real coverage | Unit consistency | Price quality | Eligible weekly targets | Selection status |
|---|---|---|---|---|---|
| Cotton | NOT_EVALUATED | NOT_EVALUATED | NOT_EVALUATED | NOT_EVALUATED | NOT_SELECTED |
| Groundnut | NOT_EVALUATED | NOT_EVALUATED | NOT_EVALUATED | NOT_EVALUATED | NOT_SELECTED |
| Dry chilli | NOT_EVALUATED | NOT_EVALUATED | NOT_EVALUATED | NOT_EVALUATED | NOT_SELECTED |

```text
REAL_COVERAGE_AUDIT_COMPLETED: NO
FINAL_PILOT_CROPS_SELECTED: NO
FINAL_PILOT_MARKETS_SELECTED: NO
FINAL_PILOT_VARIETIES_SELECTED: NO
SELECTION_ALGORITHM_IMPLEMENTED: NO
SELECTION_POLICY_STATUS: PROVISIONAL
```

## 27. Limitations and Next Actions

### Current Limitations

- Only the raw observation-presence coverage audit (`src/kccpi/coverage_audit.py`) is implemented today; canonical identifier normalisation, unit validation, duplicate resolution, price-quality checks, weekly target construction (`DATA-04`), point-in-time availability tracking, and automated selection ranking remain unimplemented.
- Actual historical Karnataka mandi price files have not yet been ingested or audited under these rules, so all real candidate suitability judgements remain `NOT_EVALUATED`.
- Weightings (`25/25/20/15/10/5%`), the `26`-week recent continuity preference window, and market diversity counts (`2–4` markets, `>= 2` districts, `1–2` varieties, `6–18` total series) are provisional engineering recommendations pending pre-test validation review.

### Planned Next Engineering Actions

1. Build source acquisition and raw preservation pipelines for verified Karnataka mandi price sources recorded in `config/source_register.yaml` and `docs/source_audits/mandi_prices.md`.
2. Implement canonical identifier mapping, `INR/quintal` unit verification, price-quality validation, and daily-key duplicate resolution.
3. Implement `DATA-04` (`>= 2` distinct valid days/week) weekly target construction and point-in-time `available_at` controls.
4. Execute initial coverage audits and full `G01`–`G12` gate evaluation before generating an auditable pilot selection recommendation for project-owner sign-off.
