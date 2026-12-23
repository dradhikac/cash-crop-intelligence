# KCCPI Real Historical Price Coverage Audit

## 1. Executive Summary

- **Audit execution outcome**: Executed successfully via `python -m kccpi source-audit` (`exit code = 0`) against the selected verified official single-file AGMARKNET 2.0 Karnataka export (`data/raw/agmarknet/mandi_prices/agmarknet_karnataka_cotton_20251206_20261206.csv`, `3,692` Karnataka rows, `102` market-crop-variety series, `54` markets, `21` districts).
- **Primary output generated**: `reports/data/coverage_audit.csv` (`22,808` bytes, UTF-8, SHA-256 `854f3ac338ff8be5a7557a42cb7d75cdb10895eef06f6e7cbc065c5ac7e032e3`), intentionally ignored from Git tracking per `.gitignore` (`git check-ignore` exit code `0`).
- **Multi-file dataset context**: All `15` annual Karnataka daily price CSV exports planned in [mandi_prices.md](mandi_prices.md) (`5` Cotton, `5` Dry Chillies, `5` Groundnut; `35,788` combined rows across `2021-12-07` to `2026-12-06`) exist in `data/raw/agmarknet/mandi_prices/`, alongside `15` optional arrival CSV exports in `data/raw/agmarknet/market_arrivals/`. Because AGMARKNET 2.0 caps each export at 1 year (`allowed_year_range: 1`) and one commodity, and the Step 35 `source-audit` CLI accepts a single `--input` CSV file without raw concatenation, no single unmodified file spans `>= 104` weeks or all three candidate crops.
- **Preliminary screening result (single-file audit)**: `0 / 102` Cotton series pass preliminary screening (`102 COVERAGE_SCREEN_FAIL`, maximum fixed-window weekly coverage `76.92%` at `Dharwad / Dharwar APMC / Cotton / Bunny`, median `15.38%`), primarily because a single 1-year export spans `52` weeks (`< 104` minimum) and seasonal trading produces wide differences between series-span and fixed-window coverage.
- **Pilot selection state**: `NOT_PERFORMED` (`Cotton`, `Groundnut`, and `Dry Chilli` all remain pending multi-file consolidation, canonical quality/unit validation, and `DATA-04` weekly target construction).

## 2. Audit Status

| Dimension | Status |
|---|---|
| `REAL_COVERAGE_AUDIT_STATUS` | `EXECUTED_SINGLE_FILE` (fixed-window `2025-12-12` to `2026-12-06` + series-span diagnostics) |
| `FULL_FIVE_YEAR_MULTI_FILE_AUDIT` | `PENDING_SEPARATE_CONSOLIDATION_TASK` (`15` non-overlapping annual CSVs verified locally) |
| `COVERAGE_SCREENING_STATUS` | `EXECUTED_ON_SELECTED_EXPORT` (`0` pass, `102` fail, `0` blocked on single 52-week file) |
| `FINAL_PILOT_SELECTION` | `NOT_PERFORMED` |
| Policy version applied | `1.0.0` (`docs/pilot_selection_rules.md`) |

## 3. Official Source and Input Provenance

- **Source register reference**: `agmarknet_mandi_prices` in `config/source_register.yaml` (`PARTIALLY_VERIFIED` — metadata verified, live export inspected via this audit) and [mandi_prices.md](mandi_prices.md).
- **Responsible organisation**: Directorate of Marketing and Inspection (DMI), Department of Agriculture and Farmers Welfare (DAFW), Ministry of Agriculture and Farmers Welfare (MoAFW), Government of India, hosted by National Informatics Centre (NIC).
- **Official portal & report route**: `https://agmarknet.gov.in/daily-price-and-arrival-report`.
- **Attribution / disclaimer constraints**: Subject to AGMARKNET 2.0 terms (`https://agmarknet.gov.in/copyrightpolicy`, `termsconditions`, `disclaimer`), requiring attribution to AGMARKNET (`http://agmarknet.gov.in`) and preserving APMC reporting disclaimers.
- **Deduplication guarantee**: `data/raw/agmarknet/mandi_prices/` exports are not combined with `data.gov.in` or `market_arrivals/` exports.

## 4. Input File Metadata and SHA-256

### Primary Selected Input File (Audited by CLI)

| Attribute | Value |
|---|---|
| Path | `data/raw/agmarknet/mandi_prices/agmarknet_karnataka_cotton_20251206_20261206.csv` |
| Banner text | `Daily Price Report-12-12-2025 to 06-12-2026 for Karnataka` |
| File size | `463,465` bytes |
| SHA-256 before audit | `1f3918887fc912bc3db0d896f2ae7925824f325ee032fcbf3a3871e2d163577d` |
| SHA-256 after audit | `1f3918887fc912bc3db0d896f2ae7925824f325ee032fcbf3a3871e2d163577d` (unchanged) |
| Selection rationale | Highest single-file raw row count (`3,692`) and series count (`102`), covers the latest completed week ending `2026-12-06`, and surfaces a real grade-driven daily-key duplicate |

### Complete Local `data/raw/agmarknet/mandi_prices/` Inventory (`15` Files)

All `15` annual official price CSVs were inspected read-only. Every file is UTF-8, clean-schema, `State/UT == Karnataka`, `Price Unit == Rs./Quintal`, `0` unparseable dates, `0` negative/null modal prices, and `0` exact `(State, District, Market, Commodity, Variety, Grade, Price Date)` duplicates across batches:

| Filename | Bytes | Rows | Observed dates | Districts / Markets / Series | SHA-256 |
|---|---:|---:|---|---:|---|
| `agmarknet_karnataka_cotton_20211207_20221206.csv` | 194,793 | 1,588 | `2021-12-07`..`2022-12-06` | `16` / `28` / `40` | `fad59f18786c717bfd4b611ef7bb05de4237f5b07cd951965119721c02527b17` |
| `agmarknet_karnataka_cotton_20221207_20231206.csv` | 159,912 | 1,317 | `2022-12-12`..`2023-12-11` | `15` / `27` / `31` | `10e585a903b830da60124f6bc075795868718e537fc3afc2c8fe31caaca22f28` |
| `agmarknet_karnataka_cotton_20231207_20241205.csv` | 152,874 | 1,242 | `2023-12-12`..`2024-12-10` | `18` / `40` / `48` | `29a0a70f34c990206b9cc38d0dbb08e2835fb63baafa94ec2ec367b604572ee6` |
| `agmarknet_karnataka_cotton_20241206_20251205.csv` | 375,428 | 2,957 | `2024-12-12`..`2025-12-11` | `22` / `55` / `92` | `2a86a01f94a08831931f8bcd17349086f4467a3130880aba1e9603c3bb77db72` |
| `agmarknet_karnataka_cotton_20251206_20261206.csv` | 463,465 | 3,692 | `2025-12-12`..`2026-12-06` | `21` / `54` / `102` | `1f3918887fc912bc3db0d896f2ae7925824f325ee032fcbf3a3871e2d163577d` |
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

*(Note: `Cotton` batch 2 (`agmarknet_karnataka_cotton_20221207_20231206.csv`) starts on `12-12-2022` in both its AGMARKNET banner and data rows, leaving a 5-day gap `2022-12-07`..`2022-12-11` relative to batch 1. Separately, `15` optional arrival CSVs exist in `data/raw/agmarknet/market_arrivals/` and were kept untouched.)*

## 5. Actual Source Schema

Every AGMARKNET 2.0 export contains:

- **Line 1 (Report Banner)**: `,,,,,,Daily Price Report-<DD-MM-YYYY> to <DD-MM-YYYY> for Karnataka,,,,,`
- **Line 2 (Header, `12` columns)**:
  `State/UT`, `District`, `Market`, `Commodity Group`, `Commodity`, `Variety`, `Grade`, `Min Price`, `Max Price`, `Modal Price`, `Price Unit`, `Price Date`
- **Line 3+ (Data rows)**: Comma-formatted quoted prices (e.g., `"8,650.00"`), `Rs./Quintal`, `DD-MM-YYYY` dates. Trailing blank newline at EOF.

## 6. Source-to-Audit Field Mapping

| Original source field | Audit field | Transformation | Evidence | Status |
|---|---|---|---|---|
| `State/UT` | `state` | Strip whitespace; verify non-null and filter `== "Karnataka"` | All `3,692` rows in file equal `"Karnataka"` | Mapped (preliminary) |
| `District` | `district` | Strip whitespace; verify non-null/non-empty string | `21` distinct districts, `0` nulls | Mapped (preliminary) |
| `Market` | `market` | Strip whitespace; verify non-null/non-empty string | `54` distinct `(district, market)` pairs, `0` nulls | Mapped (preliminary) |
| `Commodity` | `commodity` | Strip whitespace; preserve `"Cotton"` without aliasing | `1` source label (`"Cotton"`), `0` nulls | Mapped (preliminary) |
| `Variety` | `variety` | Strip whitespace; preserve source strings (`20` distinct values) | `0` nulls; double spaces exist internally (preserved verbatim) | Mapped (preliminary) |
| `Price Date` | `observation_date` | Validate strict `DD-MM-YYYY` regex and calendar date (`%d-%m-%Y`) -> `YYYY-MM-DD` | Banner and values (`31-07-2026`, `14-11-2025`) confirm `DD-MM-YYYY` | Mapped (preliminary) |
| `Modal Price` | *(not used in coverage math)* | Inspected only for source dataset confirmation (comma-stripped numeric) | `0` nulls, min `1,000.0`, median `8,732.0`, max `18,200.0` | Inspected |
| `Price Unit` | *(not canonicalised yet)* | Inspected verbatim | `100%` `"Rs./Quintal"` | Pending `G06` |
| `Grade` | *(retained outside `GROUP_COLUMNS`)* | Inspected (`7` grades: `Local`, `FAQ`, `Non-FAQ`, `Small`, `Medium`, `Large`, `Grade Range-1`) | Explains duplicate daily key on `Haveri APMC / GCH` | Pending `G02`/`G08` |

## 7. Karnataka and Commodity Scope

- **Audited file scope**: `3,692` raw rows, `3,692` Karnataka rows, `0` non-Karnataka rows excluded, `1` source commodity (`"Cotton"`).
- **Candidate crops absent from audited single file (`Groundnut`, `Dry Chillies`)**: Present in separate annual CSVs (`16,160` rows Groundnut; `8,832` rows Dry Chillies) in `data/raw/agmarknet/mandi_prices/`, not missing from Karnataka—excluded from the single-file run strictly because AGMARKNET 2.0 exports one commodity per file and Step 35's `--input` CLI accepts one file.

## 8. Historical Audit Window

- **Fixed-window boundaries used**: `window_start = "2025-12-12"`, `window_end = "2026-12-06"` (taken directly from the official AGMARKNET banner `Daily Price Report-12-12-2025 to 06-12-2026 for Karnataka`; `2026-12-06` is Sunday of the latest completed calendar week prior to `2026-12-09`).
- **Expected calendar weeks**: `52` Monday–Sunday weeks (`2025-12-08` Monday through `2026-11-30` Monday). Boundary week `2025-12-08`..`2025-12-14` is a partial window week (`Dec 12–14` within the file).
- **Historical span limitation**: `52` weeks is strictly below the approved `DATA-01` minimum (`104` weeks) and `260`-week preferred target, demonstrating that single-year AGMARKNET files require multi-file consolidation before full `DATA-01` eligibility assessment.

## 9. Coverage Audit Methodology

- Executed via `run_source_audit` (`src/kccpi/source_audit.py`), which validates paths and structure cleanly, loads AGMARKNET CSV without touching source bytes, maps verified fields, calls `audit_historical_coverage` (`src/kccpi/coverage_audit.py`) twice (once for Mode A series-span diagnostics, once for Mode B fixed-window screening), writes output atomically, and checks before/after SHA-256 checksums.

## 10. Series-Span Coverage Results

Across the `102` audited Cotton series in `2025-12-12..2026-12-06`:

- **Series-span weekly coverage (`series_span_weekly_coverage_pct`)**: minimum `5.56%`, median `66.67%`, maximum `100.0%`.
- `39 / 102` series reach `>= 80.0%` internally between their own `first_date` and `last_date` (several due to short 1–3 week spans), concealing missing months outside their active marketing season.
- `0 / 102` series reach `>= 104` `history_calendar_weeks` (maximum span within this single-year file is `52` weeks).

## 11. Fixed-Window Coverage Results

Using the common fixed window `2025-12-12` to `2026-12-06` (`52` expected weeks):

- **Fixed-window weekly coverage (`weekly_coverage_pct`)**: minimum `1.92%` (`1/52` weeks), median `15.38%` (`8/52` weeks), maximum `76.92%` (`40/52` weeks).
- **`0 / 102`** series achieve `>= 80.0%` fixed-window weekly coverage.
- **Top 10 measured series by fixed-window coverage & observed days**:

| District | Market | Variety | First date | Last date | Observed days | Active / Expected wks | Fixed cov % | Series-span cov % | Dups | Var count | Screen status |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Dharwad | Dharwar APMC | Bunny | `2025-12-12` | `2026-12-04` | 183 | `40` / `52` | 76.92 | 76.92 | 0 | 2 | `COVERAGE_SCREEN_FAIL` |
| Belagavi | Soundati APMC | Narma BT Cotton | `2025-12-12` | `2026-12-04` | 229 | `39` / `52` | 75.00 | 75.00 | 0 | 2 | `COVERAGE_SCREEN_FAIL` |
| Vijayapura | Vijayapura APMC | Bunny | `2025-12-12` | `2026-12-05` | 213 | `39` / `52` | 75.00 | 75.00 | 0 | 2 | `COVERAGE_SCREEN_FAIL` |
| Raichur | Raichur APMC | H4 | `2025-12-12` | `2026-12-05` | 184 | `39` / `52` | 75.00 | 75.00 | 0 | 2 | `COVERAGE_SCREEN_FAIL` |
| Vijayapura | Talikot APMC | Cotton (Ginned) | `2025-12-12` | `2026-12-05` | 176 | `38` / `52` | 73.08 | 73.08 | 0 | 1 | `COVERAGE_SCREEN_FAIL` |
| Chitradurga | Chitradurga APMC | DCH-32(Unginned) | `2025-12-13` | `2026-12-03` | 92 | `38` / `52` | 73.08 | 73.08 | 0 | 4 | `COVERAGE_SCREEN_FAIL` |
| Yadgir | Shahapur APMC | Bunny | `2025-12-12` | `2026-12-04` | 170 | `36` / `52` | 69.23 | 69.23 | 0 | 3 | `COVERAGE_SCREEN_FAIL` |
| Koppal | Kanakagiri APMC | Narma BT Cotton | `2025-12-12` | `2026-12-05` | 156 | `36` / `52` | 69.23 | 69.23 | 0 | 1 | `COVERAGE_SCREEN_FAIL` |
| Haveri | Haveri APMC | Narma BT Cotton | `2025-12-12` | `2026-12-05` | 114 | `34` / `52` | 65.38 | 65.38 | 0 | 3 | `COVERAGE_SCREEN_FAIL` |
| Haveri | Ranebennur APMC | Narma BT Cotton | `2025-12-15` | `2026-12-04` | 96 | `34` / `52` | 65.38 | 66.67 | 0 | 4 | `COVERAGE_SCREEN_FAIL` |

## 12. Candidate Crop Coverage Summary

### Dataset Summary (Audited Single File)

| Metric | Measured value |
|---|---|
| Official source | `agmarknet_mandi_prices` (AGMARKNET 2.0, DMI/MoAFW) |
| Input filename | `data/raw/agmarknet/mandi_prices/agmarknet_karnataka_cotton_20251206_20261206.csv` |
| Input SHA-256 | `1f3918887fc912bc3db0d896f2ae7925824f325ee032fcbf3a3871e2d163577d` |
| Raw records | `3,692` |
| Karnataka records | `3,692` |
| First observed date | `2025-12-12` |
| Last observed date | `2026-12-06` |
| Distinct districts | `21` |
| Distinct markets | `54` |
| Distinct commodities | `1` (`Cotton`) |
| Distinct market-crop-variety series | `102` |
| Excess repeated daily keys | `1` |
| Overall duplicate rate | `0.027086%` (`1 / 3,692`) |

### Candidate Crop Summary

| Candidate crop | Actual source label | Markets | Districts | Series | Median fixed-window coverage | Coverage-screen passing series | Status |
|---|---|---:|---:|---:|---:|---:|---|
| Cotton | `Cotton` | 54 | 21 | 102 | `15.38%` (`52`-wk single file) | `0` | `COVERAGE_SCREEN_FAIL` (single 1-yr export `< 104` wks; 5-yr multi-file consolidation needed) |
| Groundnut | `Groundnut` | `NOT_RUN` (`73` across 5 raw files) | `NOT_RUN` (`27`) | `NOT_RUN` (`107`) | `NOT_EVALUATED` | `NOT_EVALUATED` | Separate annual files locally available; single-file CLI audited Cotton export |
| Dry chilli | `Dry Chillies` | `NOT_RUN` (`50` across 5 raw files) | `NOT_RUN` (`26`) | `NOT_RUN` (`72`) | `NOT_EVALUATED` | `NOT_EVALUATED` | Separate annual files locally available; single-file CLI audited Cotton export |

## 13. Market and District Coverage

- Top districts by distinct Cotton series count in `2025-12-12..2026-12-06`: `Belagavi` (`13`), `Haveri` (`12`), `Raichur` (`9`), `Dharwad` (`8`), `Gadag` (`7`).
- All `54` audited markets remain keyed by `(state, district, market)` so homonymous market names cannot collide.

## 14. Variety Coverage

- `20` distinct Cotton variety labels appear verbatim across the `102` series (top varieties by raw rows: `Narma BT Cotton` `1,163`, `Bunny` `731`, `Other` `325`, `DCH-32(Unginned)` `312`, `H4` `271`).
- `80 / 102` series share their market-crop with sibling varieties (parent `variety_count` up to `4`, e.g., `Chitradurga APMC` and `Ranebennur APMC`).
- Distinct biological/processing forms coexist in `Variety` (`Cotton (Ginned)`, `Varalakshmi  (Ginned)`, `Suyodhar  (Ginned)` vs. `DCH-32(Unginned)`, `170-CO2 (Unginned)`), including double-whitespace variants; all preserved verbatim pending `G02` standardisation.

## 15. Missing-Week Analysis

- `34 / 102` Cotton series have `<= 4` active weeks out of `52` expected weeks (including `17` single-week series).
- Even the highest-coverage market (`Dharwar APMC / Bunny`, `40/52` weeks) exhibits `12` missing weeks (`23.08%`), driven largely by seasonal off-harvest periods in late monsoon / pre-harvest months—underscoring that single-crop agricultural seasonality affects active-week counts.

## 16. Duplicate-Key Analysis

- Across `3,692` rows, `3,691` distinct `(state, district, market, commodity, variety, observation_date)` daily keys exist, producing exactly **`1` excess repeated daily key** (`duplicate_rate_pct = 0.027086%` overall).
- Inspected directly in the raw export: `Haveri APMC`, `Cotton`, `GCH`, `2026-04-09` has two rows differing by `Grade` and `Modal Price` (`FAQ`: `6,869.00` vs. `Local`: `7,509.00`). Grade-preserving canonical keys or explicit canonical rules (`G08`) are therefore required downstream rather than blind deduplication.

## 17. Preliminary Coverage Screening

| Screening criterion | Passing series | Failing series | Blocked series |
|---|---:|---:|---:|
| Minimum historical span (`>= 104` weeks, `G03`) | `0` | `102` | `0` |
| Minimum fixed-window weekly coverage (`>= 80.0%`, `G04`) | `0` | `102` | `0` |
| Combined preliminary coverage screen | `0` | `102` | `0` |

## 18. Data Quality and Unit Limitations

- **Price ordering (`Min Price <= Modal Price <= Max Price`)**: `10` rows in the audited Cotton CSV violate `Min <= Modal <= Max` bounds (`Max Price` up to `96,050.00`, `Min Price` down to `523.00`), requiring downstream Gate `G07` quality checks.
- **Unverified unit equivalence / generic varieties**: `100%` report `"Rs./Quintal"`, but formal canonical `INR/quintal` validation, ginned vs. unginned form isolation (`G02`), generic `"Other"` variety handling (`325` rows), double-space variety strings, and `DATA-04` (`>= 2` valid days/week) target checks remain outstanding.
- **No `published_at` / revision metadata**: AGMARKNET exports provide `Price Date` only without publication timestamps or revision IDs.

## 19. Outstanding Validation

| Requirement | Status | Evidence | Remaining action |
|---|---|---|---|
| Multi-file 5-yr / 3-crop consolidation | `BLOCKED_SINGLE_FILE_CLI` | All `15` annual price CSVs verified non-overlapping locally | Authorise consolidation task over the `15` price CSVs into consolidated interim dataset |
| Gate `G01`–`G02` canonical IDs & form separation | `NOT_EVALUATED` | Raw string identity complete; mixed ginned/unginned & `'Other'` found | Implement canonical identifier mapping & form checks |
| Gate `G05` weekly target eligibility (`DATA-04`) | `NOT_EVALUATED` | Only observation presence (`>= 1` day/wk) audited | Implement weekly target construction (`>= 2` valid days/wk) |
| Gate `G06`–`G08` units, price quality & duplicates | `NOT_EVALUATED` | `10` price-order violations & `1` multi-grade daily duplicate observed | Implement canonical quality & grade-aware deduplication pipeline |
| Gate `G09`–`G12` availability, folds, CPU benchmark | `NOT_EVALUATED` | Source registered (`PARTIALLY_VERIFIED`) | Define publication latency policy, chronological partitions & benchmark |

## 20. Reproducibility Instructions

```powershell
.\.venv\Scripts\python.exe -m kccpi source-audit `
  --input "data/raw/agmarknet/mandi_prices/agmarknet_karnataka_cotton_20251206_20261206.csv" `
  --output reports/data/coverage_audit.csv `
  --window-start "2025-12-12" `
  --window-end "2026-12-06"
```

Verify raw file SHA-256 equals `1f3918887fc912bc3db0d896f2ae7925824f325ee032fcbf3a3871e2d163577d` and report SHA-256 equals `854f3ac338ff8be5a7557a42cb7d75cdb10895eef06f6e7cbc065c5ac7e032e3`.

## 21. Generated Report Location and Checksum

- **Path**: `reports/data/coverage_audit.csv` (`22,808` bytes, `102` rows + header, `27` columns).
- **SHA-256**: `854f3ac338ff8be5a7557a42cb7d75cdb10895eef06f6e7cbc065c5ac7e032e3`.
- **Git governance**: Ignored by `.gitignore` (`git check-ignore --no-index -q -- reports/data/coverage_audit.csv` returned exit code `0`); retained locally and not forced into Git.

## 22. Manual Actions Required

No additional manual AGMARKNET downloads are required for the primary 5-year daily price archive (`MANDI-001..003`): all `15` annual price CSVs (plus `15` optional arrival CSVs) already exist locally in `data/raw/agmarknet/`.

## 23. Conclusion and Next Steps

The offline Step 35 audit verified genuine AGMARKNET 2.0 Karnataka price data end-to-end, preserved raw file immutability, confirmed all report invariants and independent raw cross-checks, and quantified both seasonal weekly gaps (`76.92%` max single-year Cotton coverage) and real data-quality findings (`FAQ`/`Local` daily duplicates, `10` price-order violations, mixed ginned/unginned forms).

Because each official AGMARKNET file covers at most 1 year (`52` weeks `< 104` minimum) and 1 crop, the required next step is a **separately authorised multi-file consolidation and canonical validation task** across all `15` non-overlapping `data/raw/agmarknet/mandi_prices/*.csv` files prior to full 5-year candidate screening and pilot crop selection.
