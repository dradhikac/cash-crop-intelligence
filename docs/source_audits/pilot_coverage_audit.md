# KCCPI Real Historical Price Coverage Audit

## 1. Executive Summary

- **Audit execution outcome**: Executed successfully via `python -m kccpi source-audit` (`exit code = 0`) across the consolidated 5-year verified AGMARKNET 2.0 Karnataka archive (`data/interim/agmarknet_karnataka_prices_20211207_20261206.csv`, built cleanly from `15` unmodified annual raw CSVs in `data/raw/agmarknet/mandi_prices/`).
- **Dataset scope measured**: `35,833` Karnataka rows across `3` candidate commodities (`Cotton`, `Dry Chillies`, `Groundnut`), `29` districts, `111` distinct markets, and `329` market-crop-variety series over `261` completed Monday–Sunday calendar weeks (`2021-12-07` to `2026-12-06`).
- **Primary output generated**: `reports/data/coverage_audit.csv` (`76,747` bytes, UTF-8, `329` rows + header, SHA-256 `f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289`), intentionally ignored from Git tracking per `.gitignore` (`git check-ignore` exit code `0`).
- **Preliminary screening result**: **`14 / 329`** series pass combined preliminary screening (`>= 104` historical calendar weeks AND `>= 80.0%` fixed-window weekly coverage across `261` expected weeks):
  - **`Groundnut`**: `8` passing series across `5` districts (`Bengaluru`, `Chitradurga`, `Dharwad`, `Gadag`, `Vijayanagara`) and `8` markets (max `98.85%`).
  - **`Dry Chillies`**: `6` passing series across `3` districts (`Bengaluru`, `Dharwad`, `Haveri`) and `3` markets (max `100.00%`).
  - **`Cotton`**: `0` passing series out of `150` (`35` meet `>= 104` weeks, `0` meet `>= 80.0%` fixed-window weekly coverage; max `65.13%` at `Vijayapura APMC / LH-1556`).
- **Pilot selection state**: `NOT_PERFORMED` (`docs/pilot_scope.md` is deferred strictly to Step 36 and downstream validation gates `G01`–`G12`).

## 2. Audit Status

| Dimension | Status |
|---|---|
| `REAL_COVERAGE_AUDIT_STATUS` | `EXECUTED_CONSOLIDATED_FIVE_YEAR` (`2021-12-07` to `2026-12-06`, `261` Monday–Sunday weeks) |
| `COVERAGE_SCREENING_STATUS` | `EXECUTED_ALL_THREE_CANDIDATE_CROPS` (`14` pass, `315` fail, `0` blocked) |
| `FINAL_PILOT_SELECTION` | `NOT_PERFORMED` |
| Policy version applied | `1.0.0` (`docs/pilot_selection_rules.md`) |

## 3. Official Source and Input Provenance

- **Source register reference**: `agmarknet_mandi_prices` in `config/source_register.yaml` and [mandi_prices.md](mandi_prices.md).
- **Responsible organisation**: Directorate of Marketing and Inspection (DMI), Department of Agriculture and Farmers Welfare (DAFW), Ministry of Agriculture and Farmers Welfare (MoAFW), Government of India, hosted by National Informatics Centre (NIC).
- **Official portal & report route**: `https://agmarknet.gov.in/daily-price-and-arrival-report`.
- **Attribution / disclaimer constraints**: Subject to AGMARKNET 2.0 terms (`https://agmarknet.gov.in/copyrightpolicy`, `termsconditions`, `disclaimer`), requiring attribution to AGMARKNET (`http://agmarknet.gov.in`) and preserving APMC reporting disclaimers.
- **Deduplication guarantee**: `data/raw/agmarknet/mandi_prices/*.csv` exports remain untouched and are never combined with `data.gov.in` or `data/raw/agmarknet/market_arrivals/*.csv` exports.

## 4. Input File Metadata and SHA-256

### Consolidated Intermediate Input File (Audited by CLI)

| Attribute | Value |
|---|---|
| Path | `data/interim/agmarknet_karnataka_prices_20211207_20261206.csv` *(git-ignored intermediate snapshot)* |
| Source inputs | Lossless header-verified concatenation of all `15` untouched raw CSVs in `data/raw/agmarknet/mandi_prices/` (`0` cross-batch exact duplicates) |
| File size | `4,385,871` bytes (`35,833` data rows) |
| SHA-256 | `fce37e5fa99db953e6d68e87f84827c661129977632027ca6783c25cacf2a42e` |

### Verified Raw Source Inventory (`15` Immutable Files in `data/raw/agmarknet/mandi_prices/`)

All `15` raw files verified identical SHA-256 digests before and after consolidation (`0` unparseable dates, `0` non-Karnataka rows, `100%` `Rs./Quintal`, `0` non-positive `Modal Price`, `0` cross-batch exact `(State, District, Market, Commodity, Variety, Grade, Price Date)` duplicates):

| Filename | Bytes | Rows | Observed dates | Districts / Markets / Series | SHA-256 |
|---|---:|---:|---|---:|---|
| `agmarknet_karnataka_cotton_20211207_20221206.csv` | 194,793 | 1,588 | `2021-12-07`..`2022-12-06` | `16` / `28` / `40` | `fad59f18786c717bfd4b611ef7bb05de4237f5b07cd951965119721c02527b17` |
| `agmarknet_karnataka_cotton_20221207_20231206.csv` | 160,605 | 1,323 | `2022-12-07`..`2023-12-06` | `15` / `27` / `31` | `50ad7249e3b113ee9acf019214f8d239d9b75e5b6f197c8f2ba28c8b92a12adc` |
| `agmarknet_karnataka_cotton_20231207_20241206.csv` | 152,034 | 1,236 | `2023-12-07`..`2024-12-06` | `18` / `41` / `49` | `73d2a45775c0e6b1a49bf003943828bdaf5ce7ac0007da3a2329b67ed142fe6f` |
| `agmarknet_karnataka_cotton_20241207_20251206.csv` | 366,641 | 2,888 | `2024-12-07`..`2025-12-06` | `22` / `55` / `91` | `8950bbdb9bf950b43177db2a795bf1c31652b62a8801c72ec420772660dbfbbe` |
| `agmarknet_karnataka_cotton_20251207_20261206.csv` | 477,891 | 3,806 | `2025-12-07`..`2026-12-06` | `21` / `54` / `102` | `c8865650a24567629f93c4eaef64367732eae3bbec9a85361e5d579ddbd18544` |
| `agmarknet_karnataka_dry_chilli_20211207_20221206.csv` | 227,415 | 1,879 | `2021-12-07`..`2022-12-06` | `14` / `17` / `26` | `20477567d1e470205c8c9ee82d45f1cbb3f7354e46bf790e9880fc4c112a34f6` |
| `agmarknet_karnataka_dry_chilli_20221207_20231206.csv` | 183,868 | 1,510 | `2022-12-07`..`2023-12-06` | `15` / `16` / `24` | `40dcc252b9799008f4483ef90a79c90a66e0f27aa11fcf059e25b6fe3e688ad9` |
| `agmarknet_karnataka_dry_chilli_20231207_20241205.csv` | 167,129 | 1,378 | `2023-12-07`..`2024-12-06` | `16` / `21` / `34` | `f4592f7e3cff6755a78c699605ec4d71ba6907abd3935246777b4d18f441e6ba` |
| `agmarknet_karnataka_dry_chilli_20241206_20251205.csv` | 250,919 | 2,022 | `2024-12-07`..`2025-12-06` | `23` / `34` / `46` | `11196cc9f140133092e990d76fc1757630d958b2a0f9ad87e3e6d199a1fa2b94` |
| `agmarknet_karnataka_dry_chilli_20251206_20261206.csv` | 254,626 | 2,043 | `2025-12-07`..`2026-12-05` | `24` / `40` / `57` | `a7fe56226c7a4b194525c8b38da3364be8a6a0d3ab358ce359ccd0a39d4c793a` |
| `agmarknet_karnataka_groundnut_20211207_20221206.csv` | 432,067 | 3,542 | `2021-12-07`..`2022-12-06` | `19` / `37` / `45` | `e6df4cb0c9687868167228690e6ba0921ef64ad83884109fd0b2bceb6a8ccaf8` |
| `agmarknet_karnataka_groundnut_20221207_20231206.csv` | 357,872 | 2,926 | `2022-12-07`..`2023-12-06` | `20` / `41` / `50` | `f59b4f67c3336ce60d35a731f020dd6f2f8d6e89d019426d0f43f5f694a2f5d0` |
| `agmarknet_karnataka_groundnut_20231207_20241205.csv` | 328,078 | 2,677 | `2023-12-07`..`2024-12-06` | `22` / `41` / `52` | `3bfd2001c64cb560cc80d65419c40ebc4e29d541c2132ca2df76a1eb53bdcb1b` |
| `agmarknet_karnataka_groundnut_20241206_20251205.csv` | 427,490 | 3,450 | `2024-12-07`..`2025-12-06` | `24` / `59` / `84` | `47fe7179b1c2cbb19cf9cee574c361cacfc54bc838cba8042853dd2af6ca4a4e` |
| `agmarknet_karnataka_groundnut_20251206_20261206.csv` | 443,037 | 3,565 | `2025-12-08`..`2026-12-05` | `27` / `56` / `73` | `922b9c11099cbe93ef6ccae5892d4a9d93d8e8e1ce4318e28a789a115bbf3229` |

*(Note: Separately, `15` optional arrival CSV exports exist in `data/raw/agmarknet/market_arrivals/` and remain untouched outside this price coverage audit.)*

## 5. Actual Source Schema

Every raw AGMARKNET 2.0 CSV contains:

- **Line 1 (Report Banner)**: `,,,,,,Daily Price Report-<DD-MM-YYYY> to <DD-MM-YYYY> for Karnataka,,,,,`
- **Line 2 (Header, `12` columns)**: `State/UT`, `District`, `Market`, `Commodity Group`, `Commodity`, `Variety`, `Grade`, `Min Price`, `Max Price`, `Modal Price`, `Price Unit`, `Price Date`
- **Line 3+ (Data rows)**: Comma-formatted quoted prices (e.g., `"8,650.00"`), `Rs./Quintal`, `DD-MM-YYYY` dates. Trailing blank newline at EOF.

## 6. Source-to-Audit Field Mapping

| Original source field | Audit field | Transformation | Evidence | Status |
|---|---|---|---|---|
| `State/UT` | `state` | Strip whitespace; verify non-null and filter `== "Karnataka"` | All `35,833` rows equal `"Karnataka"` | Mapped (preliminary) |
| `District` | `district` | Strip whitespace; verify non-null/non-empty string | `29` distinct districts, `0` nulls | Mapped (preliminary) |
| `Market` | `market` | Strip whitespace; verify non-null/non-empty string | `111` distinct `(district, market)` pairs, `0` nulls | Mapped (preliminary) |
| `Commodity` | `commodity` | Strip whitespace; preserve `"Cotton"`, `"Dry Chillies"`, `"Groundnut"` verbatim | `3` distinct source labels, `0` nulls | Mapped (preliminary) |
| `Variety` | `variety` | Strip whitespace; preserve all source strings verbatim | `329` complete series, `0` nulls | Mapped (preliminary) |
| `Price Date` | `observation_date` | Validate strict `DD-MM-YYYY` regex and calendar date (`%d-%m-%Y`) -> `YYYY-MM-DD` | `0` invalid dates across `35,833` rows | Mapped (preliminary) |
| `Modal Price` | *(not used in coverage math)* | Inspected only for dataset confirmation | `0` nulls, `0` non-positive (`420.0`–`75,000.0`, median `7,051.0`) | Inspected |
| `Price Unit` | *(not canonicalised yet)* | Inspected verbatim | `100%` `"Rs./Quintal"` | Pending `G06` |
| `Grade` | *(retained outside `GROUP_COLUMNS`)* | Inspected across files | Explains the `1` Cotton duplicate daily key (`FAQ` vs `Local`) | Pending `G02`/`G08` |

## 7. Karnataka and Commodity Scope

- **Raw records**: `35,833` across `15` official CSVs (`10,841` Cotton, `8,832` Dry Chillies, `16,160` Groundnut).
- **Karnataka records**: `35,833` (`0` non-Karnataka rows excluded).
- **Source commodity labels preserved verbatim**: `"Cotton"`, `"Dry Chillies"`, `"Groundnut"`.

## 8. Historical Audit Window

- **Fixed-window boundaries**: `window_start = "2021-12-07"`, `window_end = "2026-12-06"` (spanning all `5` verified contiguous 1-year AGMARKNET report periods prior to `2026-12-09`).
- **Expected calendar weeks**: `261` Monday–Sunday calendar weeks (`2021-12-06` Monday through `2026-11-30` Monday). Boundary week 1 (`2021-12-06`..`2021-12-12`) includes `Dec 7–12`; week `261` (`2026-11-30`..`2026-12-06`) is complete.

## 9. Coverage Audit Methodology

- Executed via `run_source_audit` (`src/kccpi/source_audit.py`), validating file integrity, mapping AGMARKNET fields, invoking `audit_historical_coverage` (`src/kccpi/coverage_audit.py`) in both Mode A (series-span diagnostics) and Mode B (fixed-window primary screening), and writing `reports/data/coverage_audit.csv` atomically.

## 10. Series-Span Coverage Results

Across all `329` market-crop-variety series (`2021-12-07`..`2026-12-06`):

- **Series-span weekly coverage (`series_span_weekly_coverage_pct`)**: minimum `1.19%`, median `40.00%`, maximum `100.00%`.
- `15 / 329` series have `history_calendar_weeks >= 104` AND `series_span_weekly_coverage_pct >= 80.0%` (`1` more than pass fixed-window `>= 80.0%`, demonstrating how series-span hides leading/trailing gaps relative to the full `261`-week horizon).

## 11. Fixed-Window Coverage Results

Across the common 5-year window (`2021-12-07` to `2026-12-06`, `261` expected weeks):

- **Fixed-window weekly coverage (`weekly_coverage_pct`)**: minimum `0.38%`, median `3.83%`, maximum `100.00%`.
- **`14 / 329`** series pass combined preliminary screening (`8` Groundnut, `6` Dry Chillies, `0` Cotton).

### All `14` Preliminary Screening Passing Series (`Groundnut` and `Dry Chillies`)

| Commodity | District | Market | Variety | First date | Last date | Hist wks | Observed days | Active / Exp wks | Fixed cov % | Series-span cov % | Dups | Var cnt |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Dry Chillies` | Dharwad | APMC Hubballi | Kaddi | `2021-12-08` | `2026-12-03` | 261 | 1,031 | `261` / `261` | 100.00 | 100.00 | 0 | 4 |
| `Dry Chillies` | Bengaluru | Bengaluru APMC | Guntur | `2021-12-07` | `2026-12-05` | 261 | 1,242 | `253` / `261` | 96.93 | 96.93 | 0 | 4 |
| `Dry Chillies` | Haveri | Byadagi APMC | Guntur | `2021-12-07` | `2026-12-03` | 261 | 887 | `247` / `261` | 94.64 | 94.64 | 0 | 3 |
| `Dry Chillies` | Haveri | Byadagi APMC | Kaddi | `2021-12-07` | `2026-12-03` | 261 | 886 | `247` / `261` | 94.64 | 94.64 | 0 | 3 |
| `Dry Chillies` | Haveri | Byadagi APMC | Dabbi | `2021-12-07` | `2026-12-03` | 261 | 825 | `246` / `261` | 94.25 | 94.25 | 0 | 3 |
| `Dry Chillies` | Bengaluru | Bengaluru APMC | Byadgi | `2021-12-07` | `2026-08-12` | 245 | 728 | `225` / `261` | 86.21 | 91.84 | 0 | 4 |
| `Groundnut` | Chitradurga | Challakere APMC | Gejje | `2021-12-08` | `2026-12-04` | 261 | 662 | `258` / `261` | 98.85 | 98.85 | 0 | 1 |
| `Groundnut` | Chitradurga | Chitradurga APMC | Natte | `2021-12-08` | `2026-12-04` | 261 | 622 | `254` / `261` | 97.32 | 97.32 | 0 | 1 |
| `Groundnut` | Vijayanagara | Kottur APMC | Natte | `2021-12-07` | `2026-12-04` | 261 | 454 | `254` / `261` | 97.32 | 97.32 | 0 | 1 |
| `Groundnut` | Gadag | Laxmeshwar APMC | Gejje | `2021-12-07` | `2026-12-05` | 261 | 1,131 | `251` / `261` | 96.17 | 96.17 | 0 | 2 |
| `Groundnut` | Gadag | Gadag APMC | Gejje | `2021-12-07` | `2026-12-05` | 261 | 1,099 | `247` / `261` | 94.64 | 94.64 | 0 | 2 |
| `Groundnut` | Bengaluru | Bengaluru APMC | Big (With Shell) | `2021-12-07` | `2026-12-05` | 261 | 955 | `246` / `261` | 94.25 | 94.25 | 0 | 1 |
| `Groundnut` | Dharwad | APMC Hubballi | Gejje | `2021-12-07` | `2026-12-04` | 261 | 884 | `236` / `261` | 90.42 | 90.42 | 0 | 4 |
| `Groundnut` | Gadag | Mundaragi APMC | Gejje | `2021-12-07` | `2026-12-05` | 261 | 1,014 | `223` / `261` | 85.44 | 85.44 | 0 | 2 |

### Top Cotton Series (`0` Passing; Top Measured Below `80.0%` Gate)

| Commodity | District | Market | Variety | First date | Last date | Hist wks | Observed days | Active / Exp wks | Fixed cov % | Series-span cov % | Screen status |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|
| `Cotton` | Vijayapura | Vijayapura APMC | LH-1556 | `2021-12-07` | `2026-05-26` | 234 | 844 | `170` / `261` | 65.13 | 72.65 | `COVERAGE_SCREEN_FAIL` |
| `Cotton` | Raichur | Raichur APMC | F-1054 | `2021-12-14` | `2026-05-26` | 233 | 762 | `166` / `261` | 63.60 | 71.24 | `COVERAGE_SCREEN_FAIL` |
| `Cotton` | Chitradurga | Chitradurga APMC | Varalakshmi  (Ginned) | `2021-12-07` | `2026-05-21` | 233 | 372 | `165` / `261` | 63.22 | 70.82 | `COVERAGE_SCREEN_FAIL` |

## 12. Candidate Crop Coverage Summary

### Dataset Summary

| Metric | Measured value |
|---|---|
| Official source | `agmarknet_mandi_prices` (AGMARKNET 2.0, DMI/MoAFW) |
| Consolidated input filename | `data/interim/agmarknet_karnataka_prices_20211207_20261206.csv` (from `15` raw CSVs) |
| Consolidated input SHA-256 | `fce37e5fa99db953e6d68e87f84827c661129977632027ca6783c25cacf2a42e` |
| Raw records | `35,833` |
| Karnataka records | `35,833` |
| First observed date | `2021-12-07` |
| Last observed date | `2026-12-06` |
| Distinct districts | `29` |
| Distinct markets | `111` |
| Distinct commodities | `3` (`Cotton`, `Dry Chillies`, `Groundnut`) |
| Distinct market-crop-variety series | `329` (`150` Cotton, `72` Dry Chillies, `107` Groundnut) |
| Excess repeated daily keys | `1` |
| Overall duplicate rate | `0.002791%` (`1 / 35,833`) |

### Candidate Crop Summary

| Candidate crop | Actual source label | Markets | Districts | Series | Median fixed-window coverage | Coverage-screen passing series | Status |
|---|---|---:|---:|---:|---:|---:|---|
| Cotton | `Cotton` | 62 | 23 | 150 | `4.60%` (median span `76.0` wks; max `65.13%`) | `0` | `COVERAGE_SCREEN_FAIL` (`0/150 >= 80%` fixed-window) |
| Groundnut | `Groundnut` | 73 | 27 | 107 | `3.07%` (median span `112.0` wks; max `98.85%`) | `8` | `PROVISIONALLY_ELIGIBLE` candidates present (`8` series across `5` districts / `8` markets) |
| Dry chilli | `Dry Chillies` | 50 | 26 | 72 | `4.02%` (median span `78.5` wks; max `100.00%`) | `6` | `PROVISIONALLY_ELIGIBLE` candidates present (`6` series across `3` districts / `3` markets) |

## 13. Market and District Coverage

- Overall coverage spans `29` Karnataka districts and `111` distinct `(state, district, market)` identities (top districts by series count: `Haveri` `29`, `Dharwad` `26`, `Raichur` `26`, `Belagavi` `22`, `Gadag` `17`).
- Passing series provide geographic breadth for **Groundnut** (`5` districts, `8` markets) and **Dry Chillies** (`3` districts, `3` markets).

## 14. Variety Coverage

- Variety strings are preserved verbatim without merging: e.g., Groundnut (`Gejje`, `Natte`, `Big (With Shell)`), Dry Chillies (`Kaddi`, `Guntur`, `Dabbi`, `Byadgi`), and Cotton (`LH-1556`, `F-1054`, `Varalakshmi  (Ginned)`, `Narma BT Cotton`, `DCH-32(Unginned)`, `Other`, etc.).
- Note that none of the `14` passing series rely on generic `"Other"` variety labels (`Big (With Shell)` requires canonical shell-vs-kernel form confirmation under `G02`).

## 15. Missing-Week Analysis

- Out of `329` total series across the `261`-week window, `122` span `>= 104` weeks, yet only `14` sustain `>= 80%` weekly coverage over the 5-year fixed window (`315` fail preliminary screening).
- In Cotton specifically, variety labels turnover across years (`LH-1556`, `F-1054`, `Varalakshmi  (Ginned)` stop around `2026-05-26`, while other varieties report mainly in harvest months), causing `0 / 150` single-variety Cotton series to exceed `65.13%` fixed-window coverage.

## 16. Duplicate-Key Analysis

- Across all `35,833` rows, `35,832` distinct `(state, district, market, commodity, variety, observation_date)` daily keys exist, yielding **`1` excess repeated daily key** overall (`0.002791%`), occurring in Cotton (`Haveri APMC`, `Cotton`, `GCH`, `2026-04-09`, `FAQ` at `6,869.00` vs. `Local` at `7,509.00`), and **`0` excess daily-key duplicates** across all `14` passing Groundnut/Dry Chillies series.

## 17. Preliminary Coverage Screening

| Screening criterion | Passing series | Failing series | Blocked series |
|---|---:|---:|---:|
| Minimum historical span (`>= 104` weeks, `G03`) | `122` | `207` | `0` |
| Minimum fixed-window weekly coverage (`>= 80.0%`, `G04`) | `14` | `315` | `0` |
| Combined preliminary coverage screen | `14` (`8` Groundnut, `6` Dry Chillies, `0` Cotton) | `315` | `0` |

## 18. Data Quality and Unit Limitations

- **Zero Min/Max & Price-Ordering Anomalies**: Across `35,833` rows, `Modal Price` has `0` nulls and `0` non-positive values (`420.0`–`75,000.0`), while `Min Price` and `Max Price` each contain `180` zero values and `205` rows violate `Min <= Modal <= Max` (`Cotton`: `104`, `Groundnut`: `96`, `Dry Chillies`: `5`), requiring Gate `G07` validation.
- **Form/Grade Verification (`G02`/`G06`)**: `100%` specify `Rs./Quintal`, but formal canonical unit confirmation, Groundnut `Big (With Shell)` vs. kernel forms, variety whitespace cleanup, and `DATA-04` (`>= 2` valid observation days/week) remain pending downstream validation.
- **No `published_at` / revision metadata**: AGMARKNET provides `Price Date` without source publication timestamps or revision IDs.

## 19. Outstanding Validation

| Requirement | Status | Evidence | Remaining action |
|---|---|---|---|
| Gate `G01`–`G02` canonical IDs & form separation | `NOT_EVALUATED` | Raw keys complete; `Big (With Shell)` & variety forms observed | Implement canonical identifier & form mapping |
| Gate `G05` weekly target eligibility (`DATA-04`) | `NOT_EVALUATED` | Only `>= 1` day/week active-week presence measured | Implement `>= 2` valid days/week target builder |
| Gate `G06`–`G08` units, price quality & duplicates | `NOT_EVALUATED` | `180` zero Min/Max & `205` ordering violations found; `0` dupes on passing series | Implement canonical validation & deduplication |
| Gate `G09`–`G12` availability, folds, CPU benchmark | `NOT_EVALUATED` | `261`-week horizon verified for `14` passing series | Define latency policy, folds (`ML-03`/`04`) & benchmark |

## 20. Reproducibility Instructions

```powershell
.\.venv\Scripts\python.exe -m kccpi source-audit `
  --input "data/interim/agmarknet_karnataka_prices_20211207_20261206.csv" `
  --output reports/data/coverage_audit.csv `
  --window-start "2021-12-07" `
  --window-end "2026-12-06"
```

Verify consolidated input SHA-256 equals `fce37e5fa99db953e6d68e87f84827c661129977632027ca6783c25cacf2a42e` and output report SHA-256 equals `f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289`.

## 21. Generated Report Location and Checksum

- **Path**: `reports/data/coverage_audit.csv` (`76,747` bytes, `329` rows + header, `27` columns).
- **SHA-256**: `f2bd1f0b3b2d9f34fe2a849a9054d6a28888f88bfc4be7888a2b63b33cd3a289`.
- **Git governance**: Ignored by `.gitignore` (`git check-ignore --no-index -q -- reports/data/coverage_audit.csv` returned exit code `0`); retained locally and not forced into Git.

## 22. Manual Actions Required

None. All `15` raw price CSVs are verified intact in `data/raw/agmarknet/mandi_prices/`, and the consolidated 5-year audit report is ready for Step 36.

## 23. Conclusion and Next Steps

The consolidated 5-year audit across `35,833` Karnataka records confirms **`14` preliminary qualifying series spanning `2` candidate crops (`8` Groundnut across `5` districts / `8` markets; `6` Dry Chillies across `3` districts / `3` markets)**, while **`0 / 150` Cotton series** meet the mandatory `80.0%` fixed-window weekly coverage criterion.

The pipeline is now unblocked to proceed to **Step 36 (`docs/pilot_scope.md`)** for evidence-based pilot crop, market, and variety scope selection.
