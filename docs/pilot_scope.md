# KCCPI Evidence-Based Pilot Scope

## 1. Executive Summary

- **Proposed pilot scope**: **`2` crops (`Groundnut`, `Dry Chillies`)**, **`7` distinct markets** across **`6` Karnataka districts**, **`7` market-crop combinations**, and **`8` market-crop-variety series** spanning **`6,915` observed raw records** (`0` duplicates) over `2021-12-07` to `2026-12-06` (`261` completed Monday–Sunday calendar weeks).
- **Evidence basis**: Derived strictly from the 5-year 3-crop real historical coverage audit recorded in `reports/data/coverage_audit.csv` (`329` audited series across `35,833` Karnataka rows; SHA-256 `f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289`) and curated in `docs/source_audits/pilot_coverage_audit.md`.
- **Cotton disposition**: **`Cotton` is rejected for the current single-variety pilot scope** because `0 / 150` audited Cotton series achieve the mandatory `80.0%` fixed-window weekly coverage threshold (`max = 65.13%` at `Vijayapura / Vijayapura APMC / LH-1556`), even though `35` series span `>= 104` weeks.
- **Governance status**: Because `docs/pilot_selection_rules.md` (`v1.0.0`, Section 19 step 17–18) requires documented project-owner approval prior to freezing the pilot scope, and downstream gates (`G01`–`G02` canonical IDs, `G05` `DATA-04` target density, `G06`–`G08` units/price validation/deduplication, `G10`–`G12`) remain unimplemented, this scope is submitted as **`PROPOSED_PENDING_OWNER_APPROVAL`** with **`MODEL_READY_APPROVAL: PENDING_DOWNSTREAM_VALIDATION`**.

## 2. Document Status and Version

```text
PILOT_SCOPE_VERSION: 1.0.0
SELECTION_POLICY_VERSION: 1.0.0
PILOT_SCOPE_STATUS: PROPOSED_PENDING_OWNER_APPROVAL
OWNER_APPROVAL_STATUS: APPROVAL_PENDING
MODEL_READY_APPROVAL: PENDING_DOWNSTREAM_VALIDATION
PRODUCTION_READINESS: NOT_EVALUATED
```

## 3. Selection Objective

Select `2–3` candidate Karnataka cash crops and a focused, CPU-manageable inventory of markets and varieties that:

1. Satisfy existing mandatory preliminary coverage thresholds (`>= 104` calendar weeks history per `DATA-01` and `>= 80.0%` fixed-window weekly coverage per `DATA-02`) without relaxing rules or cherry-picking windows.
2. Provide multi-district, multi-market diversity while staying within the provisional scope preference (`2–4` markets per crop, `>= 2` districts per crop, `1–2` varieties per market-crop, `~6–18` total series).
3. Preserve exact source labels and full traceability to verified official AGMARKNET 2.0 exports without fabricating missing data, scores, or downstream readiness.

## 4. Official Data Source and Audit Provenance

- **Registered primary source**: `agmarknet_mandi_prices` in `config/source_register.yaml` (`PARTIALLY_VERIFIED` — DMI / DA&FW / MoAFW / NIC AGMARKNET 2.0 portal `https://agmarknet.gov.in/daily-price-and-arrival-report`).
- **Consolidated intermediate audit input**: `data/interim/agmarknet_karnataka_prices_20211207_20261206.csv` (`4,385,871` bytes, `35,833` rows, SHA-256 `fce37e5fa99db953e6d68e87f84827c661129977632027ca6783c25cacf2a42e`), losslessly built from all `15` immutable raw annual CSVs in `data/raw/agmarknet/mandi_prices/` (`0` cross-batch duplicates, identical raw SHA-256 checksums before/after).
- **Synthetic-data confirmation**: `0` synthetic fixture rows were used. All statistics come from official AGMARKNET 2.0 daily modal price reports.

## 5. Coverage Audit Fingerprint

| Artefact | Path | Size / Rows | Verified SHA-256 |
|---|---|---:|---|
| Coverage report CSV | `reports/data/coverage_audit.csv` | `76,747` bytes / `329` rows | `f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289` |
| Consolidated input CSV | `data/interim/agmarknet_karnataka_prices_20211207_20261206.csv` | `4,385,871` bytes / `35,833` rows | `fce37e5fa99db953e6d68e87f84827c661129977632027ca6783c25cacf2a42e` |
| Provenance document | `docs/source_audits/pilot_coverage_audit.md` | Curated audit summary | Matches report & input SHA-256 |

Required columns (`20` core Step 33 columns + `7` Step 35 diagnostic columns = `27` columns), uniqueness of all `329` `(state, district, market, commodity, variety)` keys, non-negativity, percentage bounds (`0–100%`), `active_weeks <= expected_weeks`, `missing_weeks = expected_weeks - active_weeks`, `duplicate_count = raw_row_count - observed_days`, and `weekly_coverage_pct + missing_week_pct = 100` were independently verified in pandas.

## 6. Historical Selection Window

- **Common fixed evaluation window**: `2021-12-07` through `2026-12-06` (`261` expected Monday–Sunday `Asia/Kolkata` calendar weeks, matching `2021-12-06` Monday through `2026-11-30` Monday).
- **Boundary behaviour**: Includes both leading and trailing gaps across all `329` series. Week 1 (`2021-12-06`..`2021-12-12`) covers `Dec 7–12`; week 261 (`2026-11-30`..`2026-12-06`) is a full completed week prior to `2026-12-09`.
- **Chronological selection-bias guard**: The coverage audit tracks observation-date presence only across the entire 5-year window (including dates that will form future training, validation, and reserved `>= 26`-week test partitions). No price levels, baseline errors, or model predictions from any test period were inspected or used in candidate ordering or selection.

## 7. Applicable Pilot Selection Rules

Selection enforces `docs/pilot_selection_rules.md` (`v1.0.0`):

| Criterion | Approved / Provisional requirement | Evaluable in Step 36? |
|---|---|---|
| Minimum historical span (`G03` / `DATA-01`) | `>= 104` calendar weeks | Yes (`history_calendar_weeks`) |
| Minimum fixed-window weekly coverage (`G04` / `DATA-02`) | `>= 80.0%` (`missing_week_pct <= 20.0%`) | Yes (`weekly_coverage_pct`) |
| Weekly target eligibility (`G05` / `DATA-04`) | `>= 2` valid observation days per target week | **No** (`NOT_EVALUATED` — active weeks measure `>= 1` observed day only) |
| Accepted price unit consistency (`G06` / `DATA-08`) | `100%` canonical `INR/quintal` | **No** (`NOT_EVALUATED` — raw unit strings `Rs./Quintal` unvalidated canonically) |
| Canonical daily-key duplicates (`G08` / `DATA-06`) | `0` unresolved canonical duplicates | **No** (only provisional raw key `duplicate_count` measured) |
| Intended pilot crop count (`DATA-03`) | `2–3` crops | Yes (`2` qualifying crops available) |
| CPU thread policy (`resource_budget.md`) | `2` default / `4` max threads | Provisional target (`NOT_EVALUATED` empirically) |

Active weeks (`>= 1` day/week) do not prove eligible weekly targets (`>= 2` valid days/week), raw coverage is not canonical price quality, and series-span coverage is never substituted for fixed-window coverage.

## 8. Candidate Crop Coverage Comparison

| Candidate crop | Districts | Markets | Series | Total raw rows | Series-date obs | First date | Last date | Span wks (min/med/max) | Fixed cov % (min/med/max) | Span >= 104 wks | Fixed cov >= 80% | Passing both | Excess daily dups (weighted %) | Status |
|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---:|---|
| **Groundnut** (`Groundnut`) | 27 | 73 | 107 | `16,160` | `16,160` | `2021-12-07` | `2026-12-05` | `1` / `112.0` / `261` | `0.38` / `3.07` / `98.85` | `56` | `8` | **`8`** | `0` (`0.000000%`) | `PROVISIONALLY_ELIGIBLE` |
| **Dry chilli** (`Dry Chillies`) | 26 | 50 | 72 | `8,832` | `8,832` | `2021-12-07` | `2026-12-05` | `1` / `78.5` / `261` | `0.38` / `4.02` / `100.00` | `31` | `6` | **`6`** | `0` (`0.000000%`) | `PROVISIONALLY_ELIGIBLE` |
| **Cotton** (`Cotton`) | 23 | 62 | 150 | `10,841` | `10,840` | `2021-12-07` | `2026-12-06` | `1` / `76.0` / `251` | `0.38` / `4.60` / `65.13` | `35` | `0` | **`0`** | `1` (`0.009224%`) | `INELIGIBLE` (fails `G04`) |

*(Summed `observed_days` across series represent series-date observations, not distinct statewide calendar dates. Weighted duplicate rate equals `100 * sum(duplicate_count) / sum(raw_row_count)`.)*

## 9. Mandatory Coverage Screening Results

Across `329` audited series over `261` expected fixed-window weeks:

- **`COVERAGE_SCREEN_PASS` (`14` series)**: `8` Groundnut series (`85.44%`–`98.85%`) and `6` Dry Chillies series (`86.21%`–`100.00%`), all spanning `245–261` calendar weeks.
- **`COVERAGE_SCREEN_FAIL` (`315` series)**:
  - `108` series meet `>= 104` weeks span but fail `< 80.0%` fixed-window weekly coverage (`35` Cotton, `25` Dry Chillies, `48` Groundnut).
  - `207` series fail both `< 104` weeks and `< 80.0%` coverage (`115` Cotton, `41` Dry Chillies, `51` Groundnut).
  - `0` series fail only historical span while exceeding `80.0%` fixed-window coverage.
- **`COVERAGE_SCREEN_BLOCKED` (`0` series)**.

## 10. Available Ranking Components

Applying `docs/pilot_selection_rules.md` (`v1.0.0`, Section 11):

| Criterion | Policy weight | Availability in Step 36 | Status |
|---|---:|---|---|
| Historical depth (`history_score = 100 * min(history_calendar_weeks / 260, 1)`) | `25%` | Computed (`100.0` for all `261`-wk series; `94.230769` for `245`-wk `Bengaluru / Byadgi`) | Evaluated |
| Fixed-window weekly coverage (`coverage_score = weekly_coverage_pct`) | `25%` | Computed (`85.440613`–`100.000000` across the `14` passing series) | Evaluated |
| Eligible weekly target density (`DATA-04`) | `20%` | Pending target-construction pipeline | `NOT_EVALUATED` |
| Data quality and unit consistency (`DATA-07`, `DATA-08`) | `15%` | Pending canonical quality validation | `NOT_EVALUATED` |
| Recent reporting continuity (recent `26` completed weeks) | `10%` | Separate 26-week audit not yet run in pipeline | `NOT_EVALUATED` |
| Source acquisition reproducibility rubric | `5%` | Verified manually at source level, formal automated rubric unimplemented | `NOT_EVALUATED` |

```text
COMPOSITE_RANKING_STATUS: RANKING_PENDING
```

No unavailable score was replaced with `0`, and no weights were redistributed. The `14` passing candidates are ordered transparently within each crop using the preliminary shortlisting order permitted by Section 13: (1) higher fixed-window `weekly_coverage_pct`, (2) longer `history_calendar_weeks`, (3) recent continuity (`NOT_EVALUATED`), (4) lower `duplicate_rate_pct` (`0.0%` on all 14), and (5) lexicographic series identity.

## 11. Selected Pilot Crops

Two candidate crops qualify under `G03` + `G04` (`DATA-03` target: `2–3` crops) and are selected for the proposed development pilot:

1. **`Groundnut`** — `4` markets across `3` districts (`4` series; selected median `261.0` history weeks, selected median `97.32%` fixed-window weekly coverage).
2. **`Dry Chillies`** — `3` markets across `3` districts (`4` series; selected median `261.0` history weeks, selected median `95.79%` fixed-window weekly coverage).

**Cotton (`Cotton`) is rejected (`0 / 150` passing series)**; only two crops have qualifying evidence, so `2` crops are selected without forcing Cotton or inventing replacement crops.

## 12. Selected Markets and Districts

- **Groundnut (`4` markets across `3` districts — top 4 strictly by preliminary rank)**:
  1. `Chitradurga / Challakere APMC` (`98.85%`)
  2. `Chitradurga / Chitradurga APMC` (`97.32%`)
  3. `Vijayanagara / Kottur APMC` (`97.32%`)
  4. `Gadag / Laxmeshwar APMC` (`96.17%`)
- **Dry Chillies (`3` markets across `3` districts — all 3 eligible markets)**:
  1. `Dharwad / APMC Hubballi` (`100.00%`)
  2. `Bengaluru / Bengaluru APMC` (`96.93%`)
  3. `Haveri / Byadagi APMC` (`94.64%`)
- **Combined distinct scope**: `6` districts (`Bengaluru`, `Chitradurga`, `Dharwad`, `Gadag`, `Haveri`, `Vijayanagara`), `7` distinct markets, `7` market-crop combinations.

## 13. Selected Varieties

Original source variety labels are retained verbatim without merging or aliasing:

- **Groundnut**: `Gejje` (`Challakere APMC`, `Laxmeshwar APMC`) and `Natte` (`Chitradurga APMC`, `Kottur APMC`) — `1` variety per market-crop, capturing the sole eligible variety in each selected market cleanly (`variety_count = 1` at 3 markets, `2` at `Laxmeshwar APMC`).
- **Dry Chillies**: `Kaddi` (`APMC Hubballi`, `Byadagi APMC`) and `Guntur` (`Bengaluru APMC`, `Byadagi APMC`) — capped at `1–2` varieties per market-crop (`1` at `APMC Hubballi`, `1` active/non-stale at `Bengaluru APMC` since `Byadgi` ended `2026-08-12`, and `2` top-ranked varieties `Guntur`/`Kaddi` at `Byadagi APMC` leaving 3rd-ranked `Dabbi` unselected).

## 14. Complete Selected Series Inventory

Audit source: `reports/data/coverage_audit.csv` (`SHA-256: f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289`, window `2021-12-07` to `2026-12-06`).

| CSV row | State | District | Market | Commodity | Variety | First date | Last date | Hist wks | Raw rows | Obs days | Active / Exp wks | Missing wks | Fixed cov % | Dups (rate %) | Var cnt | History score | Coverage score | Screen / Eligibility status |
|---:|---|---|---|---|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| `113` | `Karnataka` | `Dharwad` | `APMC Hubballi` | `Dry Chillies` | `Kaddi` | `2021-12-08` | `2026-12-03` | 261 | 1,031 | 1,031 | `261` / `261` | 0 | 100.00 | `0` (`0.0%`) | 4 | 100.0 | 100.00 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `50` | `Karnataka` | `Bengaluru` | `Bengaluru APMC` | `Dry Chillies` | `Guntur` | `2021-12-07` | `2026-12-05` | 261 | 1,242 | 1,242 | `253` / `261` | 8 | 96.93 | `0` (`0.0%`) | 4 | 100.0 | 96.93 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `161` | `Karnataka` | `Haveri` | `Byadagi APMC` | `Dry Chillies` | `Guntur` | `2021-12-07` | `2026-12-03` | 261 | 887 | 887 | `247` / `261` | 14 | 94.64 | `0` (`0.0%`) | 3 | 100.0 | 94.64 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `162` | `Karnataka` | `Haveri` | `Byadagi APMC` | `Dry Chillies` | `Kaddi` | `2021-12-07` | `2026-12-03` | 261 | 886 | 886 | `247` / `261` | 14 | 94.64 | `0` (`0.0%`) | 3 | 100.0 | 94.64 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `83` | `Karnataka` | `Chitradurga` | `Challakere APMC` | `Groundnut` | `Gejje` | `2021-12-08` | `2026-12-04` | 261 | 662 | 662 | `258` / `261` | 3 | 98.85 | `0` (`0.0%`) | 1 | 100.0 | 98.85 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `88` | `Karnataka` | `Chitradurga` | `Chitradurga APMC` | `Groundnut` | `Natte` | `2021-12-08` | `2026-12-04` | 261 | 622 | 622 | `254` / `261` | 7 | 97.32 | `0` (`0.0%`) | 1 | 100.0 | 97.32 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `305` | `Karnataka` | `Vijayanagara` | `Kottur APMC` | `Groundnut` | `Natte` | `2021-12-07` | `2026-12-04` | 261 | 454 | 454 | `254` / `261` | 7 | 97.32 | `0` (`0.0%`) | 1 | 100.0 | 97.32 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |
| `144` | `Karnataka` | `Gadag` | `Laxmeshwar APMC` | `Groundnut` | `Gejje` | `2021-12-07` | `2026-12-05` | 261 | 1,131 | 1,131 | `251` / `261` | 10 | 96.17 | `0` (`0.0%`) | 2 | 100.0 | 96.17 | `COVERAGE_SCREEN_PASS` / `PROVISIONALLY_ELIGIBLE` |

*(Exact unrounded percentages are preserved in `reports/data/coverage_audit.csv`. All 8 selected series await downstream gates `G01`–`G02` canonical IDs, `G05` `DATA-04` weekly targets, `G06`–`G08` units/quality/deduplication, and `G09`–`G12` availability/folds/CPU validation.)*

## 15. Series-Level Selection Evidence

- Every selected series runs continuously from December `2021` (`2021-12-07` or `2021-12-08`) to December `2026` (`2026-12-03`..`2026-12-05`) across all `261` weeks (`history_score = 100.0`).
- Zero daily-key duplicates occur across all `6,915` selected records.
- Observation density averages range from `~1.79` (`Kottur APMC / Natte`, `454 / 254` active weeks) to `~4.91` (`Bengaluru APMC / Guntur`, `1,242 / 253` active weeks) observed days per active week; whether `Kottur APMC / Natte`, `Chitradurga APMC / Natte`, and `Challakere APMC / Gejje` sustain enough `>= 2`-day weeks under Gate `G05` (`DATA-04`) will be determined in target construction.

## 16. Geographic and Market Diversity

| Diversity dimension | Policy preference | Selected scope | Status |
|---|---|---|---|
| Pilot crops | `2–3` | `2` (`Groundnut`, `Dry Chillies`) | Satisfied |
| Markets per crop | `2–4` | `Groundnut`: `4`; `Dry Chillies`: `3` | Satisfied |
| Districts per crop | `>= 2` | `Groundnut`: `3`; `Dry Chillies`: `3` | Satisfied |
| Varieties per market-crop | `1–2` | `1` across 6 market-crops; `2` at `Byadagi APMC` | Satisfied |
| Total selected series | `~6–18` | `8` series | Satisfied |

*(Limitation: `Chitradurga` hosts two selected Groundnut markets (`Challakere APMC`, `Chitradurga APMC`), accepted because they occupy ranks #1 and #2 at `98.85%` and `97.32%` while `Laxmeshwar APMC` and `Kottur APMC` add `Gadag` and `Vijayanagara` districts.)*

## 17. Rejected Crops and Series

### Rejected Crops

| Crop | Failed requirement | Measured evidence | Reason code |
|---|---|---|---|
| `Cotton` | Gate `G04` (`>= 80.0%` fixed-window weekly coverage; `115/150` also fail `G03` `< 104` wks) | `0 / 150` series pass (`max = 65.13%`, `Vijayapura / Vijayapura APMC / LH-1556`; median `4.60%`) | `INSUFFICIENT_WEEKLY_COVERAGE`, `INSUFFICIENT_HISTORY` |

### Rejected Series Summary (`315` Failed Series)

Every non-passing series fails mandatory Gates `G03`/`G04` and is directly reproducible from `reports/data/coverage_audit.csv` via `coverage_screen_status == "COVERAGE_SCREEN_FAIL"`:

| Commodity | Total failed series | Failed `G04` only (`>= 104` wks, `< 80%` cov) [`INSUFFICIENT_WEEKLY_COVERAGE`] | Failed both `G03` & `G04` (`< 104` wks, `< 80%` cov) [`INSUFFICIENT_HISTORY`, `INSUFFICIENT_WEEKLY_COVERAGE`] | Representative highest failing series |
|---|---:|---:|---:|---|
| `Cotton` | `150` | `35` | `115` | `Vijayapura / Vijayapura APMC / LH-1556` (`234` wks, `65.13%`) |
| `Dry Chillies` | `66` | `25` | `41` | `Raichur / Sindhanur APMC / Local` (`258` wks, `72.80%`) |
| `Groundnut` | `99` | `48` | `51` | Top Groundnut series all pass (`85.44%`–`98.85%`); highest failing `< 80%` reproducible from `reports/data/coverage_audit.csv` |
| **Total** | **`315`** | **`108`** | **`207`** | — |

## 18. Deferred Candidates

| Candidate identity | Missing evidence | Current status | Required next action |
|---|---|---|---|
| All `8` selected series (`Groundnut` x 4, `Dry Chillies` x 4) | Downstream gates `G01`–`G02`, `G05` (`DATA-04`), `G06`–`G12` | `PROVISIONALLY_ELIGIBLE` (`NOT_EVALUATED` downstream) | Run canonical validation, unit/price checks, target builder & CPU benchmark |
| `Cotton` (`35` series `>= 104` wks) | Cross-variety / seasonal reporting coherence (`< 80%` per single variety) | `INELIGIBLE` under `v1.0.0` rules | Remains excluded unless future domain contract justifies variety-level consolidation with owner approval |

## 19. Eligible but Unselected Candidates

All `6` remaining `COVERAGE_SCREEN_PASS` series passed preliminary screening (`>= 104` weeks, `>= 80%` coverage, `0` raw duplicates) and are **not** rejected for poor coverage — they are omitted from the initial `8`-series development scope solely to respect scope-size and variety-count limits (`2–4` markets/crop, `1–2` varieties/market-crop):

| Candidate identity (`State / District / Market / Commodity / Variety`) | Hist wks | Fixed cov % | Last date | Reason not selected |
|---|---:|---:|---|---|
| `Karnataka / Haveri / Byadagi APMC / Dry Chillies / Dabbi` | 261 | 94.25 | `2026-12-03` | `Byadagi APMC` capped at `2` top varieties (`Guntur`, `Kaddi`) per `1–2` variety/market-crop preference |
| `Karnataka / Bengaluru / Bengaluru APMC / Dry Chillies / Byadgi` | 245 | 86.21 | `2026-08-12` | `Bengaluru APMC` already represented by `Guntur` (`96.93%`, `261` wks ending `2026-12-05`); lower rank & earlier end date |
| `Karnataka / Gadag / Gadag APMC / Groundnut / Gejje` | 261 | 94.64 | `2026-12-05` | Ranked #5 Groundnut series; excluded by `2–4` markets/crop preference (`Gadag` represented via #4 `Laxmeshwar APMC`) |
| `Karnataka / Bengaluru / Bengaluru APMC / Groundnut / Big (With Shell)` | 261 | 94.25 | `2026-12-05` | Ranked #6 Groundnut series; excluded by `2–4` markets/crop preference (also carries explicit shell-form `G02` mapping dependency) |
| `Karnataka / Dharwad / APMC Hubballi / Groundnut / Gejje` | 261 | 90.42 | `2026-12-04` | Ranked #7 Groundnut series; excluded by `2–4` markets/crop preference |
| `Karnataka / Gadag / Mundaragi APMC / Groundnut / Gejje` | 261 | 85.44 | `2026-12-05` | Ranked #8 Groundnut series; excluded by `2–4` markets/crop preference |

## 20. Supporting Dataset Availability

All supporting datasets remain strictly **optional** under `docs/pilot_selection_rules.md`:

| Supporting dataset | Status in current `main` repo | Notes & policy constraints |
|---|---|---|
| Market arrivals | Documented in `config/source_register.yaml` (`agmarknet_mandi_prices`) & `docs/source_audits/mandi_prices.md`; `15` raw arrival CSVs exist locally | Units (`Quintals` vs `Tonnes`), market mappings & coverage `NOT_EVALUATED`; arrival quantities are not traded quantities |
| Weather observations | Dedicated audit document not present on `main` (`UNVERIFIED` / `NOT_EVALUATED`) | Requires spatial/market coordinate mapping & point-in-time rules before future use |
| Agricultural statistics | Dedicated audit document not present on `main` (`UNVERIFIED` / `NOT_EVALUATED`) | Remains optional; latest revised annual stats must not leak into historical forecasts |
| Minimum Support Price (`MSP`) | Dedicated audit document not present on `main` (`UNVERIFIED` / `NOT_EVALUATED`) | Strictly optional; unsupported crops (e.g., if `Dry Chillies` is uncovered) retain `msp_value = null` without penalty, and eligible MSP requires `available_at <= forecast_as_of` |

## 21. CPU and Resource Feasibility

| Pilot size metric | Measured value |
|---|---:|
| Selected crop count | `2` (`Dry Chillies`, `Groundnut`) |
| Selected district count | `6` |
| Selected market count | `7` |
| Selected market-crop combinations | `7` |
| Selected market-crop-variety series count | `8` |
| Selected raw observation count | `6,915` |
| Selected observed series-date count | `6,915` |
| Selected expected series-week positions | `2,088` (`8 * 261`) |
| Selected active series-week positions | `2,025` (`96.98%` pooled active positions) |

Under `docs/resource_budget.md`, all subsequent workloads run CPU-only (`2` default / `4` max threads, bounded tuning, no GPU or mandatory paid cloud). Given only `8` weekly series (`<= 2,088` weekly targets before `DATA-04` filtering), provisional `4 GB` peak RAM and `30`-minute single training budgets are expected to be comfortable, **strictly marked `PROVISIONAL / NOT_EVALUATED` until feature engineering and training benchmarks run empirically**.

## 22. Outstanding Data Quality Requirements

- Standardise canonical `state_id`, `district_id`, `market_id`, `commodity_id`, and `variety_id` (`G01`–`G02`), verifying shell vs. kernel definitions in Groundnut (`Gejje`, `Natte`) and Chilly form consistency (`Dry Chillies` varieties `Guntur`, `Kaddi`).
- Verify `100%` `Rs./Quintal` -> canonical `INR/quintal` unit equivalence (`G06`).
- Enforce positive finite `Modal Price` and resolve `Min <= Modal <= Max` anomalies across the `35,833`-row archive (`205` raw violations archive-wide; check within the `6,915` selected rows cleanly in validation stage) (`G07`).
- Confirm `0` unresolved canonical daily-key duplicates (`G08`) and establish historical availability latency (`available_at <= forecast_as_of`, `G10`).

## 23. Outstanding Forecasting Eligibility Gates

- `G05` (`DATA-04`): Count weeks per selected series with `>= 2` distinct valid daily observations (`Kottur APMC / Natte` averages `~1.79` obs/active week and requires close `DATA-04` verification).
- `G11` (`ML-03`, `ML-04`): Verify `>= 3` rolling-origin folds, `>= 26` distinct final-test weeks, and `>= 20` paired test targets per selected series.
- `G12`: Measure actual CPU runtime and peak memory on training/backtesting pipelines.

## 24. Reproducibility Instructions

```powershell
.\.venv\Scripts\python.exe -c "
import pandas as pd
df = pd.read_csv('reports/data/coverage_audit.csv')
passing = df[df['coverage_screen_status'] == 'COVERAGE_SCREEN_PASS']
print('Total:', len(df), 'Passing:', len(passing))
print(passing.sort_values(['commodity','weekly_coverage_pct','district','market','variety'], ascending=[True,False,True,True,True])[['commodity','district','market','variety','history_calendar_weeks','weekly_coverage_pct']])
"
```

## 25. Frozen Development Scope

Because project-owner approval is required under `docs/pilot_selection_rules.md` before freezing scope, the embedded machine-readable summary below specifies `PROPOSED_PENDING_OWNER_APPROVAL` and `APPROVAL_PENDING` (not yet `FROZEN_FOR_DEVELOPMENT`):

```yaml
pilot_scope_version: "1.0.0"
selection_policy_version: "1.0.0"
scope_status: "PROPOSED_PENDING_OWNER_APPROVAL"
approval_status: "APPROVAL_PENDING"

coverage_audit:
  path: "reports/data/coverage_audit.csv"
  sha256: "f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289"
  window_start: "2021-12-07"
  window_end: "2026-12-06"

selected_crops:
  - source_commodity_name: "Dry Chillies"
  - source_commodity_name: "Groundnut"

rejected_crops:
  - source_commodity_name: "Cotton"
    reason_codes:
      - "INSUFFICIENT_WEEKLY_COVERAGE"
      - "INSUFFICIENT_HISTORY"

selected_series:
  - state: "Karnataka"
    district: "Dharwad"
    market: "APMC Hubballi"
    commodity: "Dry Chillies"
    variety: "Kaddi"
    history_calendar_weeks: 261
    weekly_coverage_pct: 100.0
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Bengaluru"
    market: "Bengaluru APMC"
    commodity: "Dry Chillies"
    variety: "Guntur"
    history_calendar_weeks: 261
    weekly_coverage_pct: 96.93486590038314
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Haveri"
    market: "Byadagi APMC"
    commodity: "Dry Chillies"
    variety: "Guntur"
    history_calendar_weeks: 261
    weekly_coverage_pct: 94.6360153256705
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Haveri"
    market: "Byadagi APMC"
    commodity: "Dry Chillies"
    variety: "Kaddi"
    history_calendar_weeks: 261
    weekly_coverage_pct: 94.6360153256705
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Chitradurga"
    market: "Challakere APMC"
    commodity: "Groundnut"
    variety: "Gejje"
    history_calendar_weeks: 261
    weekly_coverage_pct: 98.85057471264368
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Chitradurga"
    market: "Chitradurga APMC"
    commodity: "Groundnut"
    variety: "Natte"
    history_calendar_weeks: 261
    weekly_coverage_pct: 97.31800766283524
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Vijayanagara"
    market: "Kottur APMC"
    commodity: "Groundnut"
    variety: "Natte"
    history_calendar_weeks: 261
    weekly_coverage_pct: 97.31800766283524
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"
  - state: "Karnataka"
    district: "Gadag"
    market: "Laxmeshwar APMC"
    commodity: "Groundnut"
    variety: "Gejje"
    history_calendar_weeks: 261
    weekly_coverage_pct: 96.16858237547893
    duplicate_rate_pct: 0.0
    eligibility_status: "PROVISIONALLY_ELIGIBLE"

model_ready_approval: "PENDING_DOWNSTREAM_VALIDATION"
```

## 26. Approval Status

- **Project-owner sign-off**: `APPROVAL_PENDING` (not fabricated; requires explicit human review of the proposed `2`-crop, `8`-series scope and confirmation to freeze `PILOT_SCOPE_STATUS = FROZEN_FOR_DEVELOPMENT`).
- **Model-ready approval**: `PENDING_DOWNSTREAM_VALIDATION` (gates `G01`–`G02`, `G05`–`G12` remain outstanding).

## 27. Scope Change Governance

If owner review or downstream validation reveals unit incompatibilities, unresolved canonical identities/duplicates, insufficient `DATA-04` weekly targets (e.g., at `Kottur APMC / Natte`), inadequate test-fold observations, or CPU budget violations, revisions must:

1. Record exact empirical justification and preserve `v1.0.0` evidence.
2. Evaluate replacement candidates (`Gadag APMC / Gejje`, `Byadagi APMC / Dabbi`, etc.) strictly via `docs/pilot_selection_rules.md` (`v1.0.0`).
3. Obtain explicit project-owner approval and increment `pilot_scope_version`.
4. Never inspect final-test forecast metrics to alter scope.

## 28. Risks and Limitations

- **`Kottur APMC / Natte` daily reporting frequency**: `454` observed days across `254` active weeks (~`1.79` days/active week) creates material risk of failing `DATA-04` (`>= 2` valid days/week) in many weeks; `Gadag / Gadag APMC / Gejje` (`1,099` days / `247` active weeks = `~4.45` days/week) is the first unselected Groundnut fallback if `Kottur` fails `G05`.
- **Cotton exclusion**: Rejecting Cotton (`0 / 150` passing single-variety series) leaves `2` crops instead of `3`, matching `DATA-03` (`2–3` crops) but increasing dependency on `Groundnut` and `Dry Chillies` passing downstream gates.
- **Unverified supporting & provenance attributes**: `published_at` timestamps, historical revisions, weather/crop-stats/MSP audits (on current `main`), and canonical `INR/quintal` validation remain unverified.

## 29. Next Actions

1. **Project-owner review & approval**: Review this `8`-series `Groundnut` + `Dry Chillies` scope (`docs/pilot_scope.md`), confirm whether to adopt as proposed (or promote a fallback like `Gadag APMC / Gejje` if desired before target checks), and authorise freezing & committing `docs/pilot_scope.md`.
2. **Downstream engineering**: Implement canonical ingestion (`data/processed/`), price/unit/duplicate validation (`G06`–`G08`), `DATA-04` weekly target construction (`G05`), and chronological partition validation (`G11`).
