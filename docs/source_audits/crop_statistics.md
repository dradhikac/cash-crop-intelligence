# KCCPI Agricultural Statistics Source Audit and Acquisition Strategy

## 1. Executive Summary

- **Preferred Supporting Source**: **UPAg (Unified Portal for Agricultural Statistics)** (`upag_crop_apy`, [upag.gov.in](https://upag.gov.in/)) for optional district-level **Area, Production & Yield (APY)** and Horticulture Excel exports, supplemented by **Karnataka DES Fully Revised Estimates (FRE)** PDFs (`karnataka_des_crop_apy`, [des.karnataka.gov.in/29/reports/en](https://des.karnataka.gov.in/29/reports/en)) as authoritative state verification reference.
- **Legacy URL Status**: Supplied Central DES URL `https://data.desagri.gov.in/website/crops-apy-report-web` (`central_des_crop_apy`) and `https://desagri.gov.in/` timed out on both HTTPS (`25s`) and HTTP (`12s`) despite valid DNS resolution; Central DA&FW APY reporting and APIs have transitioned to UPAg.
- **Vintage Reproducibility**: **`LATEST_REVISED_VALUES_ONLY` / `PUBLICATION_DATES_UNVERIFIED`** at Karnataka district granularity. Exact release timestamps were verified for All-India national Advance/Final Estimates on PIB (`2024-11-05`, `2025-11-26`, `2026-03-10`, `2026-11-26`), and Karnataka DES `2023-24` FRE PDF carries server `Last-Modified: 2025-11-13` (~16 months after June 2024), whereas point-in-time historical district release vintages could not be reproduced.
- **Forecasting Eligibility**: **`EXCLUDED_PENDING_VERIFICATION`** for weekly forecasting models. Datasets are approved strictly for **`RETROSPECTIVE_EDA`** and **`DASHBOARD_CONTEXT`**, keeping **`CORE_FORECASTING_DEPENDENCY: OPTIONAL`**.
- **Manual Downloads & Credentials**: **Optional analytical downloads only** (primary price + weather pipelines proceed immediately without them; interactive UPAg React export is `VISIBLE_NOT_TESTED` due to unavailable browser automation). **No API credentials are required** unless the project owner later opts to apply for OAuth2 access on `data.upag.gov.in`.

---

## 2. Agricultural Statistics Requirements

Per [docs/product_charter.md](../product_charter.md), [docs/forecast_contract.md](../forecast_contract.md), [docs/success_criteria.md](../success_criteria.md), and [docs/source_audits/mandi_prices.md](mandi_prices.md):
- **Geographic Scope**: Karnataka (district granularity preferred; state totals only as macro context).
- **Candidate Crops**: Cotton, Groundnut, Dry Chilli (`Cotton`, `Groundnut`, `Dry Chillies` in AGMARKNET).
- **Primary Price Window**: `2021-12-07` to `2026-12-06` (`Asia/Kolkata`, weekly median modal price in INR/quintal). Optional supporting context may include `2018-19` to `2025-26` July–June agricultural years (~3 pre-window years).
- **Core Architectural Guardrail**: CPU-only (`2` default / `4` max threads), local-first, immutable raw storage, strict point-in-time eligibility (`available_at <= forecast_origin`), and zero dependency of initial weekly forecasting models on annual agricultural statistics.

---

## 3. Agricultural Relevance to Cash Crop Prices

- **Area Under Cultivation / Sown / Harvested**: Signals planting intentions and seasonal acreage shifts (e.g., Kharif cotton or groundnut expansion vs competing pulses/oilseeds) affecting multi-month supply outlook.
- **Production**: Contextualizes regional and national supply shocks across July–June crop years.
- **Yield (`kg/ha`)**: Separates acreage-driven production changes from weather-, pest-, or input-driven productivity changes.
- **Mandatory Econometric & Forecasting Caveats**:
  1. Annual/seasonal statistics operate at much lower frequency (`1`–`4` updates/year) than KCCPI's next-week forecasting horizon and may contribute minimal incremental predictive signal over high-frequency mandi prices, arrivals, and daily weather.
  2. Official estimates are often released **months after harvest**, after spot mandi prices have already repriced the crop.
  3. State/district production estimates do not equal weekly arrivals at an individual APMC (mandis draw cross-district flows and storage releases).
  4. Observed correlations with annual production do not establish causation; benefit to next-week accuracy can only be claimed after strict point-in-time ablation testing.

---

## 4. Verification Methodology

- **Verification Timestamp Window**: `2026-12-08T22:57:53+05:30` to `2026-12-08T23:06:00+05:30` (`Asia/Kolkata`).
- **Environment**: Python `3.11.9` virtual environment (`requests 2.34.2`, strict TLS `verify=True`), Git `main` at `6e7a876`. `chrome-devtools-mcp` was unavailable on this host (`Node v20.18.0 < 20.19.0`).
- **Discipline**: `search_web` used strictly for URL discovery; all official claims verified via bounded HTTP GET/HEAD/POST inspection of official HTML pages, UPAg OpenAPI v1.0.0 schema, served JS i18n/config bundles, PIB press releases, and Karnataka DES report tables. No credentials created or tested; `.env` was never read.

---

## 5. Official Resource Verification Log

| Source / Resource | Official URL | Verified At (`+05:30`) | Method | Status & Classification | Observed Evidence |
|---|---|---|---|---|---|
| Central DES Legacy APY Web | `https://data.desagri.gov.in/website/crops-apy-report-web` & `https://desagri.gov.in/` | `2026-12-08T22:59:00+05:30` | DNS + HTTPS/HTTP GET | `ConnectTimeout` (`UNAVAILABLE`) | DNS resolved (`164.100.114.165` / `.118`); both HTTPS (`25s`) and HTTP (`12s`) timed out |
| UPAg Portal & JS Bundles | `https://upag.gov.in/` (`main-8a4185f0.3aa8328f.js`, etc.) | `2026-12-08T23:02:00+05:30` | HTTP GET (`PERSONALLY_OBSERVED`) | `200` (`PARTIALLY_AVAILABLE` / `VISIBLE_NOT_TESTED`) | React SPA (`Requires JS`); i18n confirms `District Area, Production & Yield`, `Download Excel`, July–June year, `1st-4th` & `Final Advance Estimates`, `Yield (kg/ha)`, `Copyright Policy` |
| UPAg OpenAPI & Docs | `https://data.upag.gov.in/docs` & `/api/v1/openapi.json` | `2026-12-08T23:00:00+05:30` | HTTP GET + 4 unauth probes (`SUCCESSFULLY_TESTED` auth gate) | `200` docs / `401` endpoints (`AUTHENTICATION_REQUIRED`) | OpenAPI v1.0.0 lists `OAuth2PasswordBearer`, `/apy/districtwise`, `/apy/statewise`, `/crop/production`; unauth GET/POST returned `HTTP 401 {"detail":"Not authenticated"}` |
| Karnataka DES AGS Reports | `https://des.karnataka.gov.in/29/reports/en` | `2026-12-08T23:05:00+05:30` | HTTP GET + `HEAD` (`PERSONALLY_OBSERVED`) | `200` (`AVAILABLE_VERIFIED` PDF archive) | Lists 44 FRE PDFs (`1980-81..2023-24`), TRS (`2017-18..2024-25`), ICS (`2019-20..2024-25`); `2023-24 FRE` HEAD `3,479,370` B, `Last-Modified: 2025-11-13` |
| Karnataka DES Yield / Survey | `/31/reports/en`, `/32/reports/en`, `/48/economics-survey/en` | `2026-12-08T23:05:00+05:30` | HTTP GET + `HEAD` | `200` (`AVAILABLE_VERIFIED` PDFs) | Hobli yield (`Kharif/Rabi/Summer`), Karnataka at a Glance `2023-24`, Economic Survey `2023-24` & `2025-26` (`15.1 MB`, `2026-03-10`) |
| Karnataka DES Policies | `/info/Copyright+Policy/en`, `/info/privacy_policy/en` | `2026-12-08T23:06:00+05:30` | HTTP GET / HEAD | `500` / `404` (`UNVERIFIED`) | Policy routes returned HTTP `500`; footer CMS PDFs returned `404` |
| PIB Advance/Final Releases | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=...` (`2070834`, `2194726`, `2237560`, `2342093`) | `2026-12-08T23:03:00+05:30` | HTTP GET (`PERSONALLY_OBSERVED`) | `200` (`DOCUMENTATION_ONLY` / national timestamps) | Verified IST release timestamps (`2024-11-05`, `2025-11-26`, `2026-03-10`, `2026-11-26`), `170 kg` Cotton bale definition, national totals only |
| OGD India (`data.gov.in`) APY | `https://www.data.gov.in/catalog/district-wise-season-wise-crop-production-statistics` | `2026-12-08T23:02:00+05:30` | HTTP GET (browser UA) | `200` empty (`No Result Found...`, `UNVERIFIED`) | Static catalog page rendered `No Result Found...`; `/catalog/crop-production-statistics` redirected to `/not-found` |

---

## 6. Central DES Dataset Investigation

- **Legacy Portal (`data.desagri.gov.in`)**: Completely unreachable during bounded checks (`ConnectTimeout`), corroborating DA&FW's migration to **UPAg** (`upag.gov.in`).
- **UPAg (`upag.gov.in` & `data.upag.gov.in`)**: Serves as DA&FW's official unified statistics warehouse aggregating `DAFWStateLevel`, `DAFWDistrictLevel`, `DAFWStateReportedSource`, `HorticultureSource`, `TRSSource`, `PMFBYAYSource`, and `CWWGSource` (as documented in `openapi.json`). Exposes district-level APY (`apy/districtwise`), state-level APY (`apy/statewise`), progressive sowing (`CWWG`), and Horticulture reports, with Excel export in the web interface (`VISIBLE_NOT_TESTED`) and OAuth2 API access on `data.upag.gov.in` (`AUTHENTICATION_REQUIRED`).

---

## 7. Karnataka DES Dataset Investigation

- **Directorate of Economics and Statistics, Government of Karnataka (`des.karnataka.gov.in`)** publishes authoritative state agricultural compendia on `/29/reports/en` (`Agricultural Statistics (AGS)`), `/31/reports/en` (`Crop Insurance Scheme / Hobli yield`), `/32/reports/en` (`Karnataka at a Glance`), and `/48/economics-survey/en` (`Economic Survey of Karnataka`):
  - **Fully Revised Estimates (FRE) of Principal Crops**: Continuous English PDFs from **`1980-81` through `2023-24`**. No `2024-25` or `2025-26` FRE PDF is posted yet.
  - **Timely Reporting Scheme (TRS) & Improvement of Crop Statistics (ICS)**: Methodology and area estimation audit PDFs through **`2024-25`** (`TRS Report 2024-25`, `Last-Modified: 2026-12-01`).
  - **Limitation**: Every audited Karnataka DES crop report is a formatted **PDF** (`1–76 MB`); zero CSV, XLSX, or API endpoints exist, and footer copyright/terms pages threw `HTTP 500`/`404`.

---

## 8. Official Agricultural Estimate Publications

- Verified via **PIB (`pib.gov.in`)** and **DA&FW (`agriwelfare.gov.in`)**:
  - **Principal Crops (Foodgrains, Oilseeds including Groundnut, Commercial Crops including Cotton)**: Sequential **Advance Estimates** (1st, 2nd, 3rd; previously up to 4th) followed by **Final Estimates** for each July–June agricultural year. Verified `PRID=2342093` (posted `26 NOV 2026 5:52PM IST`) released both **2025-26 Final Estimates** and **2026-27 Kharif 1st Advance Estimates**.
  - **Horticulture & Spices (including Dry/Red Chillies)**: Published separately by DA&FW **Horticulture Statistics Division** (e.g., `2024_25_Final_Estimates.xls` served via DA&FW GCS bucket, plus `2025-26` 3rd Advance Estimates of Horticulture noted in Nov 2026 PIB releases), rather than in the principal-crop Advance Estimates releases.
  - **Gap for KCCPI**: PIB estimate releases report **All-India national totals**; state/district breakdowns appear inside UPAg/state final datasets without archived dated district vintage snapshots.

---

## 9. Dataset Availability Inventory

| Dataset Candidate | Official Source(s) | Classification | Evidence Basis |
|---|---|---|---|
| **Dataset A — Crop Area** (Harvested / Sown / TRS) | UPAg (`upag_crop_apy`); Karnataka DES FRE & TRS PDFs | `PARTIALLY_AVAILABLE` (`VISIBLE_NOT_TESTED` Excel on UPAg; `AVAILABLE_VERIFIED` PDFs on KDES) | UPAg Crop Estimation defines `"area harvested"`; KDES FRE + TRS PDFs cover through `2023-24`/`2024-25` |
| **Dataset B — Crop Production** | UPAg; Karnataka DES FRE PDFs; PIB national estimates | `PARTIALLY_AVAILABLE` (`AUTHENTICATION_REQUIRED` on UPAg Open API; `AVAILABLE_VERIFIED` PDFs through `2023-24`) | OpenAPI + JS UI confirm district APY & Horticulture; KDES FRE PDFs verified via `HEAD` |
| **Dataset C — Crop Yield (`kg/ha`)** | UPAg; Karnataka DES FRE & Hobli CIS PDFs (`/31/reports/en`) | `PARTIALLY_AVAILABLE` | UPAg defines `Yield (kg/ha)`; KDES provides district FRE yield & sub-district Hobli average yield PDFs |
| **Dataset D — Historical Publication Vintages** | PIB press releases (national); UPAg `Advance Estimates` UI; KDES FRE | `PARTIALLY_AVAILABLE` (National PIB dated; **District vintages `UNVERIFIED`**) | PIB timestamps `2024-26` national releases; KDES gives final FRE only (`~16m` lag); UPAg district vintage history unverified |
| **Dataset E — Methodology & Reference Docs** | Karnataka DES TRS / ICS PDFs (`/29/reports/en`), Technical Dictionary PDF, UPAg JS definitions | `AVAILABLE_VERIFIED` (`DOCUMENTATION_ONLY`) | TRS `2024-25` & ICS `2024-25` verified `HTTP 200`; `CropEstimateDescription2` verifies July–June year |

---

## 10. Karnataka and Candidate Crop Coverage

| Candidate crop | Exact official label | State coverage | District coverage | Season coverage | Area available | Production available | Yield available | Historical availability |
|---|---|---|---|---|---|---|---|---|
| **Cotton** | UPAg: `Cotton` (weekly sowing tracks `cotton_bt` / `cotton_nonbt`); PIB/DA&FW: `Cotton`; KDES FRE: `UNVERIFIED` inside PDF | `PERSONALLY_OBSERVED` (PIB national; UPAg state filter; KDES Karnataka) | `DOCUMENTED` (`APYDistrictwiseRequest` on UPAg; KDES FRE PDFs) | `Kharif` / Crop-year `UNVERIFIED` exact seasons in KDES | `DOCUMENTED` (UPAg / KDES) | `DOCUMENTED` (lint bales of `170 kg`; not seed cotton `kapas`) | `DOCUMENTED` (`kg/ha`) | UPAg `UNVERIFIED`; KDES FRE PDFs `1980-81..2023-24`; PIB `2024-25..2026-27` |
| **Groundnut** | UPAg / PIB: `Groundnut`; KDES FRE: `UNVERIFIED` inside PDF | `PERSONALLY_OBSERVED` (PIB; UPAg/KDES state coverage) | `DOCUMENTED` (UPAg APY / KDES FRE PDFs) | `Kharif` & `Rabi` verified in PIB (`PRID=2237560`); `Summer` `UNVERIFIED` | `DOCUMENTED` (UPAg / KDES) | `DOCUMENTED` (`Tonnes` / `LMT`; shell vs kernel basis `UNVERIFIED`) | `DOCUMENTED` (`kg/ha`) | UPAg `UNVERIFIED`; KDES FRE PDFs `1980-81..2023-24`; PIB `2024-25..2026-27` |
| **Dry Chilli** | DA&FW Horticulture: `Red Chillies (Dried)` (`agriwelfare.gov.in` / search); UPAg `HORTICULTURE_REPORT` / KDES label: `UNVERIFIED` | `DOCUMENTED` (Horticulture estimates; KDES horticulture/commercial tables `UNVERIFIED`) | `UNVERIFIED` (pending UPAg Horticulture / KDES PDF inspection) | `UNVERIFIED` (spice/horticulture crop vs Kharif/Rabi principal crops) | `DOCUMENTED` (Horticulture estimates; district `UNVERIFIED`) | `DOCUMENTED` (Horticulture `Tonnes`; district `UNVERIFIED`) | `UNVERIFIED` | Horticulture Final `2024-25` & 3rd AE `2025-26` noted; district history `UNVERIFIED` |

---

## 11. Area, Production and Yield Definitions

- **Area**: UPAg explicitly describes crop estimation APY area as **`area harvested`** (distinguished from `Progressive Area Sown Dashboard (CWWG)` / TRS area sown). Sown area and harvested area must never be mixed interchangeably.
- **Production**: Official output estimated via state Crop Estimation Surveys (CCEs) and horticultural reporting. **Critical Cotton Distinction**: Central DES / UPAg / PIB Cotton production measures **pressed cotton lint in bales of `170 kg` each** (`PRID=2342093`), whereas AGMARKNET mandi arrivals & prices generally trade **seed cotton (`kapas` / unginned raw cotton)** by `INR/quintal` and `Metric Tonnes` (`docs/source_audits/mandi_prices.md`). **Groundnut (`in shell` vs `kernel`)** and **Chilli (`dry` vs `green`)** distinctions in APY exports remain `UNVERIFIED` until sample inspection.
- **Yield**: Documented in UPAg as **`Yield (kg/ha)`** (district/state productivity ratio; Hobli-level CCE yield in Karnataka DES `/31/reports/en`).

---

## 12. Measurement Units and Conversion Rules

| Source | Crop | Variable | Original unit | Proposed canonical unit | Conversion rule | Evidence | Limitation |
|---|---|---|---|---|---|---|---|
| UPAg (`upag_crop_apy`) / KDES | All candidates | Area | `Hectares` or `Thousand Hectares` (selectable `uomkey`) | `hectares` (`ha`) | Multiply by `1` if `Hectares`, or `1,000` if `Thousand Hectares` after verifying exported column header | UPAg UI UOM strings & OpenAPI `uomkey` | Exact default UOM per Excel download is `VISIBLE_NOT_TESTED` |
| UPAg / PIB | Groundnut & Chillies | Production | `Tonnes` / `Thousand Tonnes` / `Lakh Tonnes` (`LMT`) | `metric_tonnes` (`t`) | Multiply by `1`, `1,000`, or `100,000` per verified original unit | UPAg i18n (`Tonnes`, `Lakh Tonnes`), PIB `LMT` | Preserve exact UOM string; check Groundnut shell/kernel definition |
| UPAg / PIB | Cotton | Production | `Bales` / `Lakh Bales` (`1 Bale = 170 kg` cotton lint) | **Preserve `bales_170kg_lint`** (`UNVERIFIED` equivalence to mandi `kapas` tonnes) | `bales * 0.17` gives **lint tonnes only** — **do NOT apply invented ginning conversion to equate with mandi seed cotton (`kapas`)** | PIB `PRID=2342093` verbatim (`each weighing 170 kg`); UPAg `Lakh Bales` | Incompatible commodity form vs AGMARKNET raw seed cotton unless ginning outturn factor is separately verified |
| UPAg (`upag_crop_apy`) | Cotton, Groundnut, Chillies | Yield | `Kg/Ha` | `kg_per_hectare` | `1:1` once header confirms `Kg/Ha` | UPAg i18n (`"Yield (kg/ha)"`) | For Cotton, yield reflects **lint kg/ha**, not kapas kg/ha; reconcile rounding tolerances with `Area * Yield / 1000` |

---

## 13. Agricultural Year and Season Definitions

- **Agricultural Crop Year (Verified verbatim in UPAg JS `CropEstimateDescription2`)**: Runs **`July 1` to `June 30`** (`YYYY-YY`, e.g., `2021-22` = `2021-07-01` to `2022-06-30`), distinct from Calendar Year (`Jan–Dec`) and Indian Financial Year (`Apr–Mar`).
- **Seasons**: Observed across UPAg and Karnataka DES CIS/FRE references: **`Kharif`** (monsoon), **`Rabi`** (post-monsoon/winter), **`Summer`**, plus annual **`Total` / `Whole Year`** rows.
- **Aggregation Safeguard**: Never assign an entire July–June agricultural year observation to `July 1` or `January 1` for feature joins, and never sum `Total / Whole Year` aggregate rows together with their constituent `Kharif`, `Rabi`, and `Summer` rows.

---

## 14. Historical Coverage

Relating to KCCPI's primary AGMARKNET price window (`2021-12-07` to `2026-12-06`, spanning `2021-22` through `2026-27` crop years, plus optional 3-year pre-window context `2018-19` to `2020-21`):

| Source | Earliest Documented | Earliest Observed | Latest Documented | Latest Observed | Seasons | Estimate Stages | Historical Vintages |
|---|---|---|---|---|---|---|---|
| `central_des_crop_apy` (`data.desagri.gov.in`) | `UNVERIFIED` | `UNAVAILABLE` (`ConnectTimeout`) | `UNVERIFIED` | `UNAVAILABLE` | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` |
| `upag_crop_apy` (`upag.gov.in`) | `UNVERIFIED` | `UNVERIFIED` (`VISIBLE_NOT_TESTED` / `401` API) | `UNVERIFIED` | `UNVERIFIED` | `Kharif`, `Rabi`, `Summer` UI filters | `1st`–`4th` AE + `Final` UI labels | `PUBLICATION_DATES_UNVERIFIED` |
| `karnataka_des_crop_apy` (`des.karnataka.gov.in/29`) | `1980-81` (`DOCUMENTED_HISTORY`) | `1980-81` HTML link (`2022-23` & `2023-24` HEAD `200`) | `2023-24` FRE (`2024-25` TRS/ICS; `2025-26` Econ. Survey) | `2023-24` FRE (`Last-Modified: 2025-11-13`) | `Kharif`, `Rabi`, `Summer` (CIS) | Final / Fully Revised Estimates (`FRE`) only | **None** (`LATEST_REVISED_VALUES_ONLY`) |
| `official_crop_production_estimates` (`pib.gov.in`) | `UNVERIFIED` | `2024-25` 1st AE (`2024-11-05`) | `2026-27` 1st AE (`2026-11-26`) | `2026-11-26` | `Kharif`, `Rabi` | `1st`, `2nd`, `3rd` AE & `Final` | National totals only (`NOT_DISTRICT_LEVEL`) |

---

## 15. Publication Timing and Release Schedules

Verified official publication dates observed during Step 31:

| Agricultural Year | Crop Scope | Estimate Stage | Geographic Scope | Actual Publication / Upload Date | Official Reference | Archived Version Accessible | Verification Status |
|---|---|---|---|---|---|---|---|
| `2022-23` | Principal crops | `Fully Revised Estimates (FRE)` | Karnataka State & Districts | `UNVERIFIED` (PDF server `Last-Modified: 2024-02-26T11:36:23Z`) | [KDES 2022-23 FRE PDF](https://des.karnataka.gov.in/storage/pdf-files/AGS/FRE2022-23Final.pdf) | Yes (single final PDF) | `PARTIALLY_VERIFIED` (`Last-Modified` ≠ guaranteed initial release) |
| `2023-24` | Principal crops | `Fully Revised Estimates (FRE)` | Karnataka State & Districts | `UNVERIFIED` (PDF server `Last-Modified: 2025-11-13T05:29:53Z`) | [KDES 2023-24 FRE PDF](https://des.karnataka.gov.in/uploads/media_to_upload1762321618.pdf) | Yes (single final PDF; ~16m post-crop-year) | `PARTIALLY_VERIFIED` |
| `2024-25` | `Cotton`, `Groundnut` (excl. `Dry Chillies`) | `First Advance Estimates (Kharif)` | All-India National Total | `2024-11-05T15:34:00+05:30` | [PIB PRID 2070834](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2070834) | Yes (HTML release) | `PERSONALLY_OBSERVED` (National only) |
| `2024-25` | Principal crops (Area survey) | `Timely Reporting Scheme (TRS)` | Karnataka Districts | `UNVERIFIED` (PDF `Last-Modified: 2026-12-01T07:37:37Z`) | [KDES 2024-25 TRS PDF](https://des.karnataka.gov.in/uploads/TRS%20Report%202024-25%20%2801_1796110657.pdf) | Yes (PDF) | `PARTIALLY_VERIFIED` |
| `2025-26` | `Cotton`, `Groundnut` (excl. `Dry Chillies`) | `First Advance Estimates (Kharif)` | All-India National Total | `2025-11-26T16:35:00+05:30` | [PIB PRID 2194726](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2194726) | Yes (HTML release) | `PERSONALLY_OBSERVED` (National only) |
| `2025-26` | `Cotton`, `Groundnut` (excl. `Dry Chillies`) | `Second Advance Estimates (Kharif & Rabi)` | All-India National Total | `2026-03-10T16:19:00+05:30` | [PIB PRID 2237560](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2237560) | Yes (HTML release) | `PERSONALLY_OBSERVED` (National only) |
| `2025-26` / `2026-27` | `Cotton`, `Groundnut` (excl. `Dry Chillies`) | `2025-26 Final` & `2026-27 1st AE (Kharif)` | All-India National Total | `2026-11-26T17:52:00+05:30` | [PIB PRID 2342093](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2342093) | Yes (HTML release) | `PERSONALLY_OBSERVED` (National only) |

---

## 16. Historical Publication Vintage Reproducibility

- **Official Classification**: **`LATEST_REVISED_VALUES_ONLY` / `PUBLICATION_DATES_UNVERIFIED`** for Karnataka district APY series.
- **Evidence**:
  - Karnataka DES `/29/reports/en` archives only one final **Fully Revised Estimates** PDF per year (`1980-81..2023-24`), arriving ~16+ months after crop-year close, with zero archived earlier Advance Estimate vintages.
  - UPAg (`openapi.json`) exposes `crop_year` and `season_id` parameters on `/apy/districtwise` without a documented `publication_vintage` or `release_date` filter parameter, and web APY history reflects overwritten revised figures.
  - PIB releases carry verified IST dates (`2024-11-05`, `2025-11-26`, `2026-03-10`, `2026-11-26`), proving real-world estimate revision progression (e.g. `2025-26` Groundnut Kharif `110.93 LMT` 1st AE -> Total `120.91 LMT` 2nd AE -> `130.74 LMT` 3rd AE -> `131.71 LMT` Final), **but** these dated press releases give All-India totals rather than Karnataka district tables.

---

## 17. Revision and Estimate-Stage Behaviour

- **Real Magnitude of Revisions Observed in PIB**: National Cotton `2025-26` shifted from `292.15 lakh bales` (1st AE, Nov 2025) to `290.91 lakh bales` (2nd AE, Mar 2026) -> `290.24 lakh bales` (3rd AE, May 2026) -> `280.06 lakh bales` (Final, Nov 2026). Similarly, Groundnut moved from `110.93 LMT` (Kharif 1st AE) to `131.71 LMT` (Final).
- **Implication for KCCPI**: Backfilling `280.06` or Karnataka's `2023-24` Fully Revised Estimates (`Last-Modified: 2025-11-13`) into 2023–2025 weekly forecast features would leak post-harvest reality that market participants did not possess at historical forecast cutoffs.

---

## 18. Export and Download Verification

| Resource | Controls / Navigation Observed | Available Formats | Auth Required | Export Test Status |
|---|---|---|---|---|
| **UPAg Web Reports** (`https://upag.gov.in/`) | React dashboards: `Reports` / `Area & Productivity` / `District Area, Production & Yield`, `Horticulture`; export button `Download Excel` verified in JS bundles | Excel (`.xlsx`/`.xls`) | No | **`VISIBLE_NOT_TESTED`** (browser DevTools MCP unavailable on host `Node v20.18.0`) |
| **Karnataka DES Reports** (`https://des.karnataka.gov.in/29/reports/en`) | Server HTML tables with direct `View` PDF links by year | PDF only | No | **`EXPORT_VERIFIED`** (`HEAD 200` on 4 PDFs; full binary PDFs not bulk-downloaded) |
| **DA&FW Horticulture File** (`agriwelfare.gov.in`) | Signed GCS redirect `2024_25_Final_Estimates.xls` | `.xls` | No | **`EXPORT_VERIFIED`** (`HTTP 200` observed via search redirect probe; expiring signed URL) |
| **OGD India** (`data.gov.in`) DES APY | `/catalog/district-wise-season-wise-crop-production-statistics` | `No Result Found...` rendered | API key for OGD APIs | **`NO_EXPORT_FOUND`** in static HTML check |

---

## 19. API and Machine-Access Verification

| API Portal | Documentation / Spec URL | Auth & Protocol | Endpoints Relevant to KCCPI | Bounded Probe Result | API Status |
|---|---|---|---|---|---|
| **UPAg API Data Share** (`https://data.upag.gov.in/`) | `https://data.upag.gov.in/docs`, `/redoc`, `/api/v1/openapi.json` (`200`, `43,407` B) | OAuth2 Password Bearer (`POST /v1/upag/api-data-share/login`) | `POST /apy/districtwise`, `GET /apy/districtwise/filter`, `POST /apy/statewise`, `GET /apy/filter`, `POST /crop/production`, `GET /crop/master` | 4 unauth calls returned `HTTP 401 {"detail":"Not authenticated"}` | **`AUTHENTICATION_REQUIRED`** |
| **Central DES Legacy** (`data.desagri.gov.in`) | None accessible | N/A | `website/crops-apy-report-web` | HTTPS `25s` & HTTP `12s` `ConnectTimeout` | **`TEMPORARILY_UNAVAILABLE`** / Transitioned |
| **Karnataka DES** (`des.karnataka.gov.in`) | None (no JSON/REST API) | N/A | Static HTML PDF links only | Static HTML `200` | **`NOT_DOCUMENTED`** |

---

## 20. Authentication and Environment Requirements

- Verified repository files: [src/kccpi/settings.py](../../src/kccpi/settings.py), [.env.example](../../.env.example), and [.gitignore](../../.gitignore).
- Implemented optional secret keys in `settings.py` and `.env.example` are exclusively:
  - `KCCPI_DATA_GOV_IN_API_KEY=`
  - `KCCPI_WEATHER_API_KEY=`
- **Env Ignore Check Executed**: `git check-ignore --no-index -q -- .env` -> exit code `0` (ignored); `git check-ignore --no-index -q -- .env.example` -> exit code `1` (tracked). Actual `.env` was never read or exposed.
- **Credential Ruling**:
  - `upag_crop_apy` **web portal (`Download Excel`)**: **`NOT_REQUIRED`** (no key needed).
  - `karnataka_des_crop_apy` **(public PDFs)**: **`NOT_REQUIRED`**.
  - `data.upag.gov.in` **OAuth2 API**: **`REQUIRED`** (OAuth2 user ID/password approval via `Connect to UPAg`), NOT supported by `KCCPI_DATA_GOV_IN_API_KEY` or `KCCPI_WEATHER_API_KEY`. A future optional variable such as `KCCPI_CROP_STATS_API_KEY=` (and username/token) is **not needed now** and must NOT be added to `.env` or `settings.py` unless automated UPAg API ingestion is authorised in a separate future task.
- **Environment-Loading Note**: `get_settings()` in [src/kccpi/settings.py](../../src/kccpi/settings.py) reads `os.environ` directly without `python-dotenv`; saving any future key in `.env` requires the active shell or IDE to export it.

---

## 21. Geographic Granularity and District Mapping

- **Granularity**: UPAg supports State and District APY; Karnataka DES FRE reports Karnataka Districts (plus sub-district Hobli average yield under `/31/reports/en`).
- **Known District Boundary Risks**: Karnataka created **Vijayanagara district** (carved from Ballari in 2020–21), bringing Karnataka from 30 to 31 districts, alongside historical renamings (e.g., Belgaum -> Belagavi, Bellary -> Ballari, Gulbarga -> Kalaburagi, Bijapur -> Vijayapura, Bangalore Rural/Urban, Shimoga -> Shivamogga, Mysore -> Mysuru, Hubli-Dharwad).
- **Mapping Rules**: Never perform unverified fuzzy matching across district boundary splits (`Ballari` vs `Vijayanagara`), maintain explicit canonical district IDs with effective date spans, and note that APMC catchment sheds cross district lines (e.g., Byadgi Dry Chilli mandi in Haveri receives produce from neighboring districts).

---

## 22. Sample Data Quality Inspection

- **Status**: **`NOT_RUN`** for structured tabular rows.
  - Legacy `data.desagri.gov.in` timed out (`ConnectTimeout`); `data.upag.gov.in` API requires OAuth2 approval (`HTTP 401`); UPAg web `Download Excel` requires interactive JS execution (`VISIBLE_NOT_TESTED` without `chrome-devtools-mcp`); Karnataka DES publishes PDF binaries rather than tabular CSV/XLSX (`openpyxl` / `xlrd` / PDF table extractors are absent in `.venv`).
  - Only `HEAD` byte counts/timestamps and HTML/JS metadata checks were executed; zero fabricated sample statistics are reported.

---

## 23. Point-in-Time Availability and Temporal Leakage

- **Illustrative Leakage Failure**: Suppose Karnataka DES publishes `2024-25` Fully Revised Estimates in November 2026 (analogous to `2023-24` FRE PDF carrying `Last-Modified: 2025-11-13`). Assigning that `2024-25` production or yield number to weekly forecast origins in October 2024–June 2025 leaks future realized weather/yield outcomes (`16–24` months ahead of availability) into training and backtesting.
- **Mandatory Temporal Distinction**: Future schemas must separate:
  - `reference_period_start`, `reference_period_end`, `agricultural_year`
  - `estimate_stage` (`1ST_AE`..`FINAL` / `FRE`), `revision_id`, `publication_vintage_id`
  - `publication_date`, `published_at`, `first_seen_at`, `available_at`, `ingested_at`, `availability_basis`
- **Conservative Convention**: Where only a verified `YYYY-MM-DD` publication date (no time) exists in `Asia/Kolkata`, set `available_at` to `YYYY-MM-DDT23:59:59+05:30` (or next market week eligibility) rather than midnight or acquisition timestamp (`ingested_at`).
- **Eligibility Rule (not implemented in Step 31)**:
  ```text
  available_at <= forecast_origin
  ```

---

## 24. Agricultural Statistics Usage Policy

| Dataset | Permitted Role(s) | Forecast Status | Governing Rule |
|---|---|---|---|
| **UPAg District APY & Horticulture (`upag_crop_apy`)** | `RETROSPECTIVE_EDA`, `DESCRIPTIVE_AGRICULTURAL_ANALYSIS`, `DASHBOARD_CONTEXT`, `MARKET_SUPPLY_CONTEXT` | **`EXCLUDED_PENDING_VERIFICATION`** | Apply **Case B & Case C**: only latest/unverified district release timing observed; exclude from weekly forecast features until historical vintages are reproducible. |
| **Karnataka DES FRE / TRS / CIS PDFs (`karnataka_des_crop_apy`)** | `RETROSPECTIVE_EDA`, `DESCRIPTIVE_AGRICULTURAL_ANALYSIS`, `DASHBOARD_CONTEXT` | **`EXCLUDED_PENDING_VERIFICATION`** (Ineligible Case B) | `LATEST_REVISED_VALUES_ONLY` (~16m lag); retrospective verification and Karnataka district mapping reference only. |
| **DA&FW / PIB National Releases (`official_crop_production_estimates`)** | `DESCRIPTIVE_AGRICULTURAL_ANALYSIS`, release-lag audit | **`EXCLUDED_PENDING_VERIFICATION`** | All-India national aggregates (`PRID` timestamps); never assign national production as Karnataka mandi supply. |
| **Legacy Central DES (`central_des_crop_apy`)** | Inactive / Superseded | `EXCLUDED_PENDING_VERIFICATION` | Host unreachable (`ConnectTimeout`); superseded by UPAg. |

**Mandatory Policy**: KCCPI's core forecasting pipeline (`price + calendar + weather`) must remain 100% functional without any agricultural statistics dataset.

---

## 25. Source Comparison Matrix

| Dimension | Central DES Legacy (`data.desagri.gov.in`) | Central UPAg (`upag.gov.in` / `data.upag.gov.in`) | Karnataka DES (`des.karnataka.gov.in`) | PIB / DA&FW Advance Releases | Preferred Option |
|---|---|---|---|---|---|
| **Official Authority** | DA&FW / DES GoI (legacy) | **DA&FW GoI (current unified portal)** | DES, Govt. of Karnataka | DA&FW / PIB GoI | UPAg & Karnataka DES |
| **Access Status (2026-12-08)** | `ConnectTimeout` (`UNAVAILABLE`) | `HTTP 200` web SPA; `HTTP 401` OAuth2 API | `HTTP 200` direct PDFs | `HTTP 200` HTML bulletins | UPAg (structured) + KDES (PDF) |
| **Karnataka & District Coverage** | `UNVERIFIED` | State + District APY filters | Karnataka Districts + Hobli yield | National aggregate only | UPAg + Karnataka DES |
| **Candidate Crops (`Cotton`, `Groundnut`, `Chillies`)** | `UNVERIFIED` | Principal APY + Horticulture modules | Principal crop FRE PDFs (Chillies exact table unverified) | `Cotton` & `Groundnut` (excl. Chillies in main AE) | UPAg |
| **Area, Production & Yield Together** | `UNVERIFIED` | Single unified APY view | Inside FRE PDFs | Production (Area mentioned sporadically) | **UPAg** |
| **Machine-Readable Format** | `UNVERIFIED` | **Excel (`Download Excel`) / JSON API (auth)** | **PDF only** (manual extraction needed) | HTML / `.xls` national Horticulture | **UPAg** |
| **Historical Depth** | `UNVERIFIED` | `UNVERIFIED` live rows | **1980-81 to 2023-24 FRE PDFs** (`TRS 2024-25`) | `2024-25`..`2026-27` inspected | KDES (proven archive) / UPAg (tabular) |
| **Historical Publication Vintages** | `UNVERIFIED` | `PUBLICATION_DATES_UNVERIFIED` | None (`LATEST_REVISED_VALUES_ONLY`, ~16m lag) | Dated national releases only | None verified at district level |
| **Authentication & Cost** | Unreachable | Free web export; OAuth2 login+approval for API | Free, no auth | Free, no auth | UPAg Web / KDES PDFs |
| **Licensing Clarity** | Unreachable | Clear Copyright/Terms in JS (email permission for redistribution) | Footer policy HTTP `500`/`404` | Public PIB press notice | **UPAg** |

---

## 26. Weighted Source Selection

Scores assigned (`0–5`) strictly where verified evidence exists; unsupported criteria marked `UNVERIFIED`:

| Criterion | Weight | UPAg Web (`upag.gov.in`) | Karnataka DES PDFs (`des.karnataka.gov.in`) | PIB National Releases | Legacy DES (`data.desagri.gov.in`) |
|---|---:|---:|---:|---:|---:|
| Historical publication-vintage reproducibility | 25% | `1` (UI stages exist; district dates unverified) | `1` (Final FRE only, ~16m lag) | `2` (Dated national releases; not district) | `UNVERIFIED` (`0`) |
| Karnataka & district coverage | 20% | `4` (District APY filters documented) | `5` (All Karnataka districts + Hobli) | `0` (All-India totals only) | `UNVERIFIED` (`0`) |
| Candidate crop & variable coverage | 15% | `4` (APY + Horticulture modules; Chillies exact row unverified) | `4` (FRE Principal Crops; Chillies exact row unverified) | `2` (Excludes Chillies in principal AE) | `UNVERIFIED` (`0`) |
| Historical coverage | 10% | `UNVERIFIED` | `4` (`1980-81..2023-24` FRE; lacks `2024-26` FRE) | `3` (Recent releases) | `UNVERIFIED` (`0`) |
| Reproducible acquisition | 10% | `3` (`Download Excel` visible; OAuth2 API gated) | `2` (Direct PDF URLs, heavy manual parsing) | `2` (Unstructured HTML) | `0` (Timed out) |
| Measurement & methodology clarity | 10% | `4` (Crop year, `170 kg` bale, `kg/ha`, harvested area) | `5` (Full TRS/ICS method reports) | `4` (`170 kg` bale explicitly stated) | `UNVERIFIED` (`0`) |
| Licensing & accessibility | 5% | `3` (Clear Copyright Policy; email permission to redistribute) | `1` (Footer policy `500`/`404`) | `4` (Public press releases) | `0` |
| CPU, cost & implementation simplicity | 5% | `4` (Free Excel export; zero extra libs for CSV/XLSX if exported cleanly) | `1` (Large PDFs require non-core PDF extractors) | `3` | `0` |

**Selection Scenario Outcome**: Maps to **Scenario C + Scenario D** — **UPAg (`upag_crop_apy`)** is selected as preferred structured APY source for **optional retrospective EDA & dashboard context**, paired with **Karnataka DES (`karnataka_des_crop_apy`)** as secondary authoritative state PDF reference, with **forecasting feature eligibility disabled (`EXCLUDED_PENDING_VERIFICATION`)**.

---

## 27. Final Dataset Source Selection

```text
PREFERRED_AGRICULTURAL_STATISTICS_SOURCE: upag_crop_apy (https://upag.gov.in/)
SELECTED_AREA_SOURCE: upag_crop_apy (fallback reference: karnataka_des_crop_apy FRE + TRS PDFs)
SELECTED_PRODUCTION_SOURCE: upag_crop_apy (fallback reference: karnataka_des_crop_apy FRE PDFs)
SELECTED_YIELD_SOURCE: upag_crop_apy (fallback reference: karnataka_des_crop_apy FRE + Hobli CIS PDFs)
SELECTED_PUBLICATION_VINTAGE_SOURCE: NONE_VERIFIED_AT_DISTRICT_LEVEL (national release dates only via official_crop_production_estimates)
SECONDARY_REFERENCE_SOURCE: karnataka_des_crop_apy (https://des.karnataka.gov.in/29/reports/en)
ACQUISITION_METHOD: OPTIONAL_MANUAL_WEB_EXPORT_EXCEL_AND_REFERENCE_PDF
GEOGRAPHIC_GRANULARITY: KARNATAKA_DISTRICT_LEVEL (with state totals only as macro context)
AUTHENTICATION_REQUIRED: false (for optional web Excel & public PDFs; OAuth2 registration required only for data.upag.gov.in API)
VINTAGE_REPRODUCIBILITY: LATEST_REVISED_VALUES_ONLY
RETROSPECTIVE_ANALYSIS_ELIGIBILITY: ELIGIBLE
FORECAST_FEATURE_ELIGIBILITY: EXCLUDED_PENDING_VERIFICATION
SELECTION_STATUS: SELECTED_FOR_OPTIONAL_RETROSPECTIVE_CONTEXT_ONLY
```

---

## 28. Future Dataset Acquisition Specification

- **Official Source Name**: UPAg — District Area, Production & Yield (`https://upag.gov.in/`) + Karnataka DES FRE Reference PDFs (`https://des.karnataka.gov.in/29/reports/en`).
- **Required Filters**: State = `Karnataka`; Crops = `Cotton`, `Groundnut`, and `Chillies / Red Chillies (Dried)` (Horticulture); Years = `2018-19` to `2025-26` (covering 3 pre-window years + primary window); Seasons = all listed (`Kharif`, `Rabi`, `Summer`, plus `Total` kept strictly separated).
- **Units Preserved**: `hectares` / `thousand hectares`, `tonnes` / `bales (170 kg lint)` for Cotton, `kg/ha`.
- **Execution Timing**: Deferred / optional — zero blocking impact on primary mandi price and NASA POWER weather ingestion.

---

## 29. Proposed Agricultural Statistics Dataset Structure

Logical schema for future retrospective analytical Parquet table (do NOT implement in Step 31):
- **Original Source Fields**: `source_id`, `state_name`, `district_name`, `source_crop_name`, `agricultural_year`, `season`, `estimate_stage`, `area_original_value`, `area_original_unit`, `production_original_value`, `production_original_unit`, `yield_original_value`, `yield_original_unit`.
- **Normalised Measurement Fields**: `state_id`, `district_id`, `commodity_id`, `area_hectares`, `production_tonnes` (null for Cotton `170 kg` lint bales unless marked lint-only; never merged with `kapas`), `yield_kg_per_hectare`.
- **Temporal & Provenance Fields**: `reference_period_start`, `reference_period_end`, `publication_vintage_id`, `publication_date`, `published_at`, `first_seen_at`, `available_at`, `availability_basis`, `revision_id`, `source_document_url`, `ingested_at`, `quality_status`.
- **Conceptual Uniqueness Key**: `(source_id, state_id, district_id, commodity_id, agricultural_year, season, estimate_stage, publication_vintage_id)`.

---

## 30. Future Optional Feature Candidates

All strictly optional and **blocked pending reproducible point-in-time historical vintages**:
- District `area_hectares` YoY change & 3-year share of Karnataka acreage.
- District `production` YoY change (`tonnes` or `bales_170kg_lint`, kept unit-isolated per commodity) & `yield_kg_per_hectare` deviation from rolling historical district median.
- Future controlled ablations must compare identical chronological test sets across:
  1. Price + calendar baseline features.
  2. Price + calendar + NASA POWER weather features.
  3. Price + calendar + weather + strictly PIT-eligible (`available_at <= forecast_origin`) agricultural statistics.

---

## 31. Agricultural Dataset Integration Strategy

```text
Official UPAg Excel exports & Karnataka DES reference PDFs
        |
        v
Immutable raw storage (data/raw/agricultural_statistics/) + acquisition manifests
        |
        v
Validation (units, Cotton 170 kg lint vs kapas check, season sum exclusion, district split map)
        |
        +---> [LATEST_REVISED_VALUES_ONLY] ---> Retrospective EDA & Dashboard Context ONLY
        |
        +---> [If PIT vintages verified later & available_at <= forecast_origin]
                   ---> Optional Ablation Feature Experiment (never mandatory)
```

---

## 32. Licensing and Attribution

- **UPAg (`upag.gov.in`)**: Copyright Policy requires **email permission before free-of-charge reproduction**, accurate non-misleading context, and prominent source attribution to Department of Agriculture & Farmers Welfare (DA&FW), Government of India. Automated API access requires authorized OAuth2 registration via `Connect to UPAg`.
- **Karnataka DES (`des.karnataka.gov.in`)**: Footer legal policy routes returned HTTP `500`/`404` during verification (`UNVERIFIED`); keep downloaded PDFs strictly local and cite Directorate of Economics and Statistics, Government of Karnataka in analytical reports.
- **No confidential farm-level microdata** is sought or permitted.

---

## 33. Manual Downloads Required From the User

**No agricultural statistics downloads are currently required.** KCCPI's primary mandi price (AGMARKNET CSVs already acquired) and weather (NASA POWER Daily API) pipelines can proceed immediately without downloading agricultural statistics.

If you optionally want Karnataka retrospective EDA tables later (`OPTIONAL_ANALYTICAL_DATASET`):

| Download ID | Dataset | Crop | Agricultural Years | Official Link | Format | Status |
|---|---|---|---|---|---|---|
| `CROP-OPT-001` | UPAg District Area, Production & Yield | `Cotton`, `Groundnut` (`Dry Chillies` via Horticulture report) | `2018-19` to `2025-26` | `https://upag.gov.in/` | `.xlsx` (`Download Excel`, `VISIBLE_NOT_TESTED`) | Optional |
| `CROP-OPT-002` | Karnataka DES Fully Revised Estimates (`FRE`) Reports | All principal Karnataka crops | `2021-22`, `2022-23`, `2023-24` (`3` PDFs) | `https://des.karnataka.gov.in/29/reports/en` | `.pdf` (`EXPORT_VERIFIED`) | Optional Reference |

- **Storage Guidance (for future optional downloads only)**: Save under `data/raw/agricultural_statistics/upag/` and `data/raw/agricultural_statistics/karnataka_des/` (directories NOT created in Step 31).

---

## 34. API Credentials Required From the User

- **No API keys or `.env` additions are required now.**
- `KCCPI_DATA_GOV_IN_API_KEY` cannot authenticate `data.upag.gov.in` (which uses OAuth2 account registration + approval), and `KCCPI_WEATHER_API_KEY` is unrelated. Do NOT modify `.env`, `.env.example`, or `settings.py`.

---

## 35. Raw Data Storage and Naming Plan

Do not create these directories during Step 31; future optional acquisitions should follow:
```text
data/raw/agricultural_statistics/
├── upag/
│   ├── apy/          # e.g., upag_karnataka_district_apy_2018_19_to_2025_26.xlsx
│   └── metadata/
└── karnataka_des/
    ├── fre/          # e.g., karnataka_des_fre_2023_24.pdf
    └── trs_ics/
```
Preserve original bytes untouched, never edit units inside raw files, record SHA-256 checksums and retrieval timestamps in sidecar manifests, and never commit raw files to Git.

---

## 36. Dataset Acquisition Readiness

- Primary price + weather dataset engineering is **UNBLOCKED** (`CORE_FORECASTING_DEPENDENCY: OPTIONAL`).
- Optional agricultural statistics are ready for retrospective manual collection once UPAg Excel exports are interactively tested.

---

## 37. Forecast Feature Eligibility

- **Current Status**: **`EXCLUDED_PENDING_VERIFICATION`** under Usage Policy Cases B & C (`LATEST_REVISED_VALUES_ONLY` at district granularity, `PUBLICATION_DATES_UNVERIFIED`, and Cotton `170 kg` lint vs seed cotton incompatibility).

---

## 38. Risks and Unresolved Questions

1. Exact interactive column headers, Karnataka crop label spellings (`Dry Chillies` vs `Red Chillies`), and `uomkey` defaults in UPAg Excel exports (`VISIBLE_NOT_TESTED` without `chrome-devtools-mcp`).
2. Whether UPAg `data.upag.gov.in` OAuth2 approval grants district-level historical revision/vintage timestamps (currently unverified).
3. Karnataka DES website footer policy routes returning `HTTP 500`/`404` (`UNVERIFIED` redistribution license).
4. Karnataka district boundary harmonization (`Ballari` vs `Vijayanagara` split in `2020-21`) and `170 kg` cotton lint vs APMC `kapas` weight basis.

---

## 39. Next Actions

1. Continue core KCCPI dataset pipeline using the verified AGMARKNET mandi CSVs + `nasa_power_daily` without blocking on annual crop statistics.
2. When later scheduling optional retrospective EDA, test `Download Excel` on `https://upag.gov.in/` in a desktop browser for `Karnataka` (`Cotton`, `Groundnut`, `Chillies`) and reconcile against `2021-22..2023-24` Karnataka DES FRE PDFs.

---

## 40. Official References

1. UPAg — Unified Portal for Agricultural Statistics: [https://upag.gov.in/](https://upag.gov.in/)
2. UPAg Open API Documentation & OpenAPI v1.0.0 Schema: [https://data.upag.gov.in/docs](https://data.upag.gov.in/docs) (`https://data.upag.gov.in/api/v1/openapi.json`)
3. Central DES Legacy APY Portal (Timed out `2026-12-08`): `https://data.desagri.gov.in/website/crops-apy-report-web`
4. Directorate of Economics & Statistics, Govt. of Karnataka — Agricultural Statistics Reports (`FRE`, `TRS`, `ICS`): [https://des.karnataka.gov.in/29/reports/en](https://des.karnataka.gov.in/29/reports/en)
5. Directorate of Economics & Statistics, Govt. of Karnataka — Crop Insurance Scheme / Hobli Yield: [https://des.karnataka.gov.in/31/reports/en](https://des.karnataka.gov.in/31/reports/en)
6. Directorate of Economics & Statistics, Govt. of Karnataka — Economic Survey: [https://des.karnataka.gov.in/48/economics-survey/en](https://des.karnataka.gov.in/48/economics-survey/en)
7. Press Information Bureau (DA&FW Production Estimates): `PRID=2070834` (`2024-11-05`), `PRID=2194726` (`2025-11-26`), `PRID=2237560` (`2026-03-10`), `PRID=2342093` (`2026-11-26`) via [https://www.pib.gov.in/](https://www.pib.gov.in/)
