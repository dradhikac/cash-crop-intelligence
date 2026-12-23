# KCCPI Minimum Support Price Source Audit and Timing Rules

## 1. Executive Summary

- **Selected MSP Dataset Strategy (`SELECTED_COMPLEMENTARY_OFFICIAL_STRATEGY`)**: KCCPI should obtain its optional historical Minimum Support Price (MSP) supporting dataset via a **complementary official multi-source workflow** combining:
  1. **Press Information Bureau (`pib_msp_announcements`)** (`https://www.pib.gov.in/PressReleasePage.aspx?PRID=<id>&lang=1`) as **`PRIMARY_APPROVED_MSP_SOURCE`** and **`PRIMARY_ANNOUNCEMENT_DATE_SOURCE`** — verified `HTTP 200` across all `7` consecutive Kharif Marketing Season (KMS) Cabinet/CCEA announcements (`2020-21` through `2026-27`), providing approved INR/quintal rates and exact minute-level `Asia/Kolkata` (`+05:30`) `Posted On:` publication timestamps.
  2. **Commission for Agricultural Costs and Prices (`cacp_price_policy_reports`)** (`https://cacp.da.gov.in/Home/MSP` & `https://cacp.da.gov.in/json.json`) as **`STRUCTURED_HISTORICAL_MSP_SOURCE`** and **`COMMODITY_DEFINITION_SOURCE`** — verified `HTTP 200` (`60,938` bytes JSON, `504` rows covering `2010-11` to `2027-28`), used strictly for structured multi-year reconciliation, separating CACP-recommended prices (`reco_price`) from Government-approved prices (`fixed_price`), and methodology/staple footnotes (`n` and `o`). **CACP `/json.json` contains zero announcement dates and must never be used alone as a point-in-time forecasting source.**
  3. **Cotton Corporation of India (`cci_cotton_msp_schedules`)** (`https://cotcorp.org.in/hi/msp-prices` & `/storage/files/msp-order-2026-27-english.pdf`) plus **DA&FW PM-AASHA / MSP Policy Portal (`dafw_historical_msp`)** (`https://agriwelfare.gov.in/`) as **`COMMODITY_DEFINITION_SOURCE`** and **`SECONDARY_VALIDATION_SOURCE`** — supplying the `15`-variety Textile Commissioner Cotton staple schedule (essential for Karnataka varieties such as `Jayadhar` and `DCH-32`), `Groundnut (Pod)` vs `Groundnut (Kernel)` definitions, and Market Intervention Scheme (MIS) governance for non-MSP horticultural crops.
- **Candidate Crop Applicability**:
  - **Cotton**: `APPLICABLE_WITH_GRADE_MAPPING` (`Cotton (Medium Staple)` & `Cotton (Long Staple)` benchmarks on PIB/CACP; `15` staple-length variety classes across `5` staple categories on CCI for **unginned seed cotton / `kapas`** only; `(Ginned)` lint and generic `Other`/`Local` series are incompatible / unverified).
  - **Groundnut**: `APPLICABLE_WITH_GRADE_MAPPING` (`Groundnut` in PIB/CACP; DA&FW PM-AASHA/PSS establishes procurement strictly as **Groundnut-in-shell / pods**; shelled kernels such as `Bold Kernel` or `Shelled (Bunch)` are incompatible).
  - **Dry Chilli**: `NOT_APPLICABLE` — absent from all `22` mandated central MSP crops on DA&FW (`agriwelfare.gov.in`) and all `28` commodity rows (`504` records) in CACP `/json.json`. Covered only via ad-hoc state-requested **Market Intervention Scheme (MIS)**, which is **not** regular MSP. Dry Chilli must retain `msp_value = null`, `msp_applicable = false`, `msp_status = NOT_APPLICABLE`.
- **Historical Announcement Coverage**: `ANNOUNCEMENT_HISTORY_VERIFIED` for `2020-21` through `2026-27` KMS (`7` consecutive seasons covering KCCPI's complete `2021-12-07`–`2026-12-06` primary mandi window plus preceding season). Explicit calendar `effective_from`/`effective_to` dates are **`UNVERIFIED`** across all seasons in PIB/CACP releases alone.
- **Acquisition Method, Manual Downloads, and Credentials**: **Automated reproducible fetch / curated extraction from open official HTML/JSON/PDF documents** in a future authorised step; **no manual downloads are currently required** (only optional if offline verification of Textile Commissioner Cotton orders for `2021-22`/`2022-23` or `2026-27` PDF parsing is desired later), and **zero API credentials or `.env` changes are required** (`AUTHENTICATION_REQUIRED: false`).
- **Forecasting Eligibility (`CORE_FORECASTING_DEPENDENCY: OPTIONAL`)**:
  - `latest_announced_msp`: `CONDITIONALLY_ELIGIBLE_OPTIONAL` for Groundnut and verified Cotton benchmark/staple series once ingested with `available_at <= forecast_as_of`.
  - `current_applicable_msp`: `EXCLUDED_PENDING_EFFECTIVE_PERIOD_AND_GRADE_MAPPING` until marketing-season effective windows and AGMARKNET variety-to-staple/pod-to-kernel mappings are explicitly verified.
  - Core KCCPI mandi price + NASA POWER weather forecasting remains completely unblocked and independent of MSP.

---

## 2. Investigation Objective

Per [docs/product_charter.md](../product_charter.md), [docs/forecast_contract.md](../forecast_contract.md), [docs/success_criteria.md](../success_criteria.md), and [docs/source_audits/mandi_prices.md](mandi_prices.md), KCCPI investigates weekly (`Monday–Sunday`, `Asia/Kolkata`) median daily modal mandi prices (`INR/quintal`) across Karnataka candidate crops (**Cotton**, **Groundnut**, **Dry Chilli**) over a preferred 5-year historical window (`2021-12-07` to `2026-12-06`, well above the 104-week provisional floor). Step 32 audits official Indian Minimum Support Price (MSP) sources to determine authoritative acquisition channels, crop/grade applicability, historical announcement timestamps, marketing-season semantics, unit normalisation rules, point-in-time availability safeguards (`available_at <= forecast_as_of`), and credential/manual-download requirements before any MSP ingestion or feature engineering is authorised.

---

## 3. MSP Policy and Agricultural Relevance

Per DA&FW's official MSP Unit documentation (`agriwelfare.gov.in`) and CACP's Mandate (`cacp.da.gov.in/Home/mandate`), Minimum Support Price (MSP) is a **national government policy reference price** fixed annually for `22` mandated agricultural crops (plus Fair and Remunerative Price [FRP] for sugarcane) based on recommendations of the Commission for Agricultural Costs and Prices (CACP), views of State Governments/UTs and Central Ministries, and approval by the Cabinet Committee on Economic Affairs (CCEA).

### Critical Policy & Measurement Distinctions

| Concept | Official Definition & Authority | Comparable to Mandi Modal Price? |
|---|---|---|
| **Government-Approved MSP** | Price formally approved by the CCEA and notified by DA&FW / Ministry of Textiles (`fixed_price` in CACP tables; headline rates in PIB Cabinet releases). | **No** — policy reference floor for eligible FAQ procurement, not an observed mandi transaction price. |
| **CACP-Recommended MSP** | Advisory price recommended by CACP in its Price Policy Reports (`reco_price` in CACP `/json.json`) before CCEA review. | **No** — advisory input only; historically diverged from approved `fixed_price` (e.g., `+₹200` Groundnut bonus in `2017-18`). |
| **Actual Mandi Modal Price** | Most frequently occurring transaction price observed on a specific trading day in a specific Karnataka APMC yard (`AGMARKNET` `modal_price`). | Primary KCCPI target variable (weekly median of observed daily modal prices). |
| **Minimum / Maximum Observed Mandi Price** | Lowest / highest transaction price observed on a mandi day (`min_price` / `max_price`). | Separate dispersion metrics; never interchangeable with modal price or MSP. |
| **Procurement Price / Operational Agency Purchase** | Price paid by nodal agencies (CCI for cotton, NAFED/NCCF under PSS for pulses/oilseeds/copra, FCI for foodgrains) for **Fair Average Quality (FAQ)** produce from pre-registered farmers during stipulated procurement windows. | Operational policy execution; occurs at MSP only for FAQ-compliant lots under active state/central procurement. |
| **State Government Bonus** | Additional state-funded incentive above central MSP (verified historically in CACP footnotes `b`, `c`, `g`–`k` at national/scheme level; Karnataka-specific bonus history unverified here). | Separate policy component; never fold into national MSP without full verification. |
| **Market Intervention Price (MIP)** | Ad-hoc intervention price fixed under the **Market Intervention Scheme (MIS)** (a PM-AASHA component) for **perishable/non-MSP horticultural commodities** (such as chillies) on State request when prices fall `>= 10%`, with `50%` (`25%` NE states) loss sharing. | **Not MSP** — temporary distress-sale relief scheme, never a standing MSP series. |

### Mandatory Forecasting Disclaimers

- **MSP does not guarantee that every farmer can sell at that price.** Procurement depends on commodity eligibility, Fair Average Quality (FAQ) standards (moisture, foreign matter, damaged pods/bolls), farmer pre-registration, procurement centre coverage, state requests, and quantitative ceilings (e.g. PSS/MIS percentage caps).
- **Actual mandi prices frequently trade both above and below MSP.** Market arrivals, quality discounts below FAQ, local moisture content, transport friction, and regional supply-demand imbalances routinely push APMC modal prices below or above MSP.
- **MSP is not a guaranteed minimum market transaction price and not a forecasting lower bound.** Models must never clip or floor predicted mandi prices at MSP.
- **MSP does not automatically establish causation.** Any observed co-movement between MSP announcements and subsequent mandi prices in historical backtests represents predictive association only, not proven causal impact.
- **KCCPI provides analysis, not investment, selling, storage, or procurement advice.**

---

## 4. Verification Methodology

- **Verification Date & Timezone**: `2026-12-09` between `09:10` and `09:20` `Asia/Kolkata` (`+05:30`).
- **Execution Environment**: Python `3.11.9` project-local `.venv` (`requests`, standard library `html.parser`, `json`, `re`, `zoneinfo`) on Git branch `main` at starting commit `e2b90cf`.
- **Browser Automation Status**: `chrome-devtools-mcp` was previously recorded unavailable on this host (`Node v20.18.0 < 20.19.0`); therefore all official resources were verified directly via bounded read-only HTTP `GET` and `HEAD` requests (`verify=True` strict TLS) using a standard browser `User-Agent`, storing small temporary JSON/HTML verification outputs strictly in the out-of-repo scratch directory.
- **Evidence Classification Discipline**:
  - `DOCUMENTED`: Explicitly stated in official web text, footnotes, JS bundles, or PDFs.
  - `PERSONALLY_OBSERVED`: Directly retrieved via HTTP `200` response in this session.
  - `SUCCESSFULLY_TESTED`: Programmatically parsed and validated locally (e.g., CACP `/json.json` quality checks).
  - `UNVERIFIED`: Not directly observed or not established in inspected official documents.
- **Discovery vs Verification Control**: `search_web` was used solely to locate candidate official URLs. Notably, several PRIDs returned in search summaries (`1725203`, `1725611`, `1832409`, `1930777`, `2125893`, `2245123`) proved to be completely unrelated press releases when fetched directly via HTTP `GET`; those were discarded and replaced with verified PRIDs (`1628348`, `1725612`, `1832174`, `1930443`, `2026697`, `2131983`, `2260618`) whose actual HTML tables and `Posted On:` timestamps were personally inspected.

---

## 5. Official Resource Verification Log

| Organisation | Publication / Resource Title | Official URL | Final URL | Verified At (`+05:30`) | Method & HTTP Status | Verification Classification | Key Observed Evidence |
|---|---|---|---|---|---|---|---|
| **PIB** | PIB Portal Home | `https://www.pib.gov.in/` | `https://www.pib.gov.in/index.aspx?reg=48&lang=2` | `2026-12-09T09:10:18+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | Live portal; English index at `indexd.aspx?reg=3&lang=1` links to `/allRel.aspx` and `archive.pib.gov.in` |
| **PIB** | KMS 2020-21 Kharif MSP Release (`PRID=1628348`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1628348&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:19:12+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 01 JUN 2020 5:47PM by PIB Delhi`; Groundnut `5275`, Cotton Med `5515`, Long `5825` |
| **PIB** | KMS 2021-22 Kharif MSP Release (`PRID=1725612`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1725612&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:19:11+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 09 JUN 2021 3:45PM by PIB Delhi`; Groundnut `5550`, Cotton Med `5726`, Long `6025` |
| **PIB** | KMS 2022-23 Kharif MSP Release (`PRID=1832174`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1832174&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:17:30+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 08 JUN 2022 4:52PM by PIB Delhi`; Groundnut `5850`, Cotton Med `6080`, Long `6380` |
| **PIB** | KMS 2023-24 Kharif MSP Release (`PRID=1930443`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1930443&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:13:25+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 07 JUN 2023 2:59PM by PIB Delhi`; Groundnut `6377`, Cotton Med `6620`, Long `7020` |
| **PIB** | KMS 2024-25 Kharif MSP Release (`PRID=2026697`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2026697&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:13:26+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 19 JUN 2024 7:55PM by PIB Delhi`; Groundnut `6783`, Cotton Med `7121`, Long `7521` |
| **PIB** | KMS 2025-26 Kharif MSP Release (`PRID=2131983`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131983&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:13:29+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 28 MAY 2025 3:10PM by PIB Delhi`; Groundnut `7263`, Cotton Med `7710`, Long `8110` |
| **PIB** | KMS 2026-27 Kharif MSP Release (`PRID=2260618`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618&lang=1` | `...&lang=2&reg=48` | `2026-12-09T09:13:30+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | `Posted On: 13 MAY 2026 3:25PM by PIB Delhi`; Groundnut `7517`, Cotton Med `8267`, Long `8667` |
| **PIB** | Terms & Conditions and Copyright Policy | `https://www.pib.gov.in/content/101_2_Terms-and-Conditions.aspx`, `102_2_Copyright-Policy.aspx` | `ContentPage.aspx?menuid=101/102` | `2026-12-09T09:17:33+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | Free accurate reproduction without prior approval; attribution required (`WebsitePolicy.aspx` returned `404`) |
| **CACP** | Legacy CACP Domains | `https://cacp.dacnet.nic.in/`, `https://cacp.gov.in/` | — | `2026-12-09T09:10:31+05:30` | HTTP GET (`ConnectionError`) | `PERSONALLY_OBSERVED` | DNS resolution failed (`getaddrinfo failed`); superseded by `https://cacp.da.gov.in/` |
| **CACP** | Active CACP Portal, Mandate & Determinants | `https://cacp.da.gov.in/`, `/Home/mandate`, `/Home/DeterminantsofMSP` | Same | `2026-12-09T09:13:36+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | 22 mandated crops + sugarcane FRP; `cost_concepts.pdf` (`HEAD 200`, `150,060` B) |
| **CACP** | Crop and Year-wise MSP Table & JSON | `https://cacp.da.gov.in/Home/MSP`, `https://cacp.da.gov.in/json.json` | Same | `2026-12-09T09:15:45+05:30` | HTTP GET (`200`) | `SUCCESSFULLY_TESTED` | `60,938` B JSON (`504` rows, `2010`–`2027`, `28` commodities, `reco_price` & `fixed_price`, footnotes `n`/`o`) |
| **CACP** | Kharif & Rabi Price Policy Reports | `https://cacp.da.gov.in/Home/kharifreports`, `/Home/rabireports`, `/Home/archivedreports` | Same | `2026-12-09T09:13:38+05:30` | HTTP GET (`200`) + PDF `HEAD` (`200`) | `PERSONALLY_OBSERVED` | Kharif reports `2004-05`..`2026-27` (`56.5` MB 2026-27 PDF); Rabi `2004-05`..`2027-28` (`64.7` MB) |
| **CACP** | Website Policies & Terms | `https://cacp.da.gov.in/Home/Privacy`, `/Home/TermsandConditions` | Same | `2026-12-09T09:15:50+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | Copyright policy requires email permission before reproduction + prominent acknowledgement |
| **DA&FW** | Department of Agriculture & Farmers Welfare Portal | `https://agriwelfare.gov.in/` (`/assets/index-7Z0CMkPG.js`) | Same | `2026-12-09T09:19:00+05:30` | HTTP GET (`200`) + PDF `HEAD` (`200`) | `PERSONALLY_OBSERVED` | MSP Unit (`22` crops), PM-AASHA (PSS/PSF/PDPS/MIS), `Revised_PM_AASHA_Guidelines_2024_Eng.pdf` (`8.70` MB) |
| **DA&FW / DES** | Legacy DES Portal | `https://desagri.gov.in/` | — | `2026-12-09T09:18:20+05:30` | HTTP GET (`ConnectTimeout`) | `PERSONALLY_OBSERVED` | Timed out at `10s` (consistent with Step 31 `data.desagri.gov.in` timeout) |
| **UPAg** | UPAg Portal & OpenAPI v1.0.0 | `https://upag.gov.in/`, `https://data.upag.gov.in/api/v1/openapi.json` | Same | `2026-12-09T09:12:03+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | Zero MSP paths in OpenAPI spec; zero `"msp"` occurrences in homepage JS |
| **OGD India** | `data.gov.in` MSP Search & Backend | `https://www.data.gov.in/search?title=Minimum+Support+Price`, `/backend/dmspublic/v1/...` | Same | `2026-12-09T09:19:00+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | SSR showed `No Result Found...`; 4 bounded backend probes returned unrelated rows (`UNVERIFIED` / none found) |
| **CCI** | Cotton Corp. of India MSP Prices, Operations & Order | `https://cotcorp.org.in/hi/msp-prices`, `/hi/minimum-support-price-operation`, `/storage/files/msp-order-2026-27-english.pdf` | Same | `2026-12-09T09:18:10+05:30` | HTTP GET (`200`) + PDF `HEAD` (`200`) | `PERSONALLY_OBSERVED` | `15`-variety Cotton MSP (`2023-24`–`2025-26`, citing Textile Comm. Order `17 July 2025`), Karnataka procurement (`0.39`–`34.27` lakh qtl), `kapas` vs lint FAQ, `2026-27` PDF (`310,895` B) |
| **NAFED** | NAFED Portal | `https://www.nafed-india.com/` | Same | `2026-12-09T09:19:15+05:30` | HTTP GET (`200`) | `PERSONALLY_OBSERVED` | Links to `dashboard.nafed-india.com`, `esamridhi.in`, `nafex.in`; no direct MSP table on landing shell |

---

## 6. PIB Announcement Investigation

- **Authoritative Role**: PIB (`https://www.pib.gov.in/`) publishes the official Cabinet / CCEA press releases immediately upon government MSP approval, preserving both the **exact approved MSP table** (`Rs. per quintal`) and the **exact publication date and minute-level IST timestamp** (`Posted On: DD MMM YYYY H:MM PM by PIB Delhi`).
- **Kharif vs Rabi Releases**:
  - **Kharif MSP** is announced once per year (typically May–June ahead of monsoon sowing) for `14` mandated Kharif crops — including **Groundnut** and **Cotton (Medium Staple & Long Staple)** — across all `7` verified releases (`2020-21` through `2026-27`).
  - **Rabi MSP** is announced separately (typically September–October) for `6` mandated Rabi crops (Wheat, Barley, Gram, Lentil, Rapeseed & Mustard, Safflower); none of KCCPI's three candidate cash crops are Rabi MSP crops.
- **Archives & Corrections**: Historical archives link from `https://www.pib.gov.in/indexd.aspx?reg=3&lang=1` to `/allRel.aspx` and `https://archive.pib.gov.in/archive2/erelease.aspx` (`2004 Onwards`). No post-approval corrigenda altering `2020-21`–`2026-27` Groundnut or Cotton headline MSPs were surfaced during searches or cross-checks against CACP `/json.json`, though future ingestion pipelines must monitor for corrigendum PRIDs.
- **Limitation**: PIB CCEA releases do **not** publish the full `15`-variety Textile Commissioner Cotton MSP breakdown (`Jayadhar`, `DCH-32`, etc.) or explicit `effective_from` / `effective_to` calendar boundaries.

---

## 7. CACP Policy and Methodology Investigation

- **Domain Migration**: Both legacy URLs (`cacp.dacnet.nic.in` and `cacp.gov.in`) failed DNS resolution on `2026-12-09`. CACP's active official domain is **`https://cacp.da.gov.in/`** (maintained by DAD/IT, DA&FW).
- **Price Policy Reports**: `/Home/kharifreports` hosts English Price Policy Report PDFs continuously from **`2004-05` through `2026-27`** (`26` entries; e.g., `KharifReports2025-26_20250825125215821.pdf` `17.24 MB`, `Final report KMS 2627_21326 (2)_20260513171026749.pdf` `56.52 MB`). `/Home/rabireports` hosts Rabi reports from `2004-05` through `2027-28`, and `/Home/archivedreports` goes back to `1982-83`.
- **Cost Methodology**: `/Home/DeterminantsofMSP` and `/document/cost_concepts.pdf` (`150,060 B`, `Last-Modified: Thu, 25 Sep 2025`) document cost of production concepts (`A2+FL`, `C2`), demand-supply, domestic/global price trends, inter-crop parity, terms of trade, and the minimum `50%` margin over weighted average cost (`A2+FL`).
- **Structured Historical MSP Table (`/Home/MSP` & `/json.json`)**:
  - Header: `"Minimum Support /Fair & Remunerative Prices Recommended by CACP and Fixed by Government (Crop Year) — (₹/qtl) Updated on 30.09.2026"`.
  - Contains **`504` rows** across `18` seasons (`2010-11` to `2027-28`) and `28` commodity entries, explicitly pairing `reco_price` (CACP recommended) and `fixed_price` (Government approved).
  - Footnotes `n` and `o` specify exact staple/micronaire definitions for the two benchmark Cotton rows.
  - **Critical Limitation**: `/json.json` contains **zero announcement dates** (`announcement_date` / `published_at`) and encodes crop year as an integer (`2024` = `2024-25`). Its HTTP `Last-Modified` header (`Wed, 09 Dec 2026`) reflects current server metadata, not historical availability.

---

## 8. DA&FW and DES Historical MSP Investigation

- **DA&FW (`https://agriwelfare.gov.in/`)**: Personally inspected live React portal and JS bundle (`index-7Z0CMkPG.js`, `888,654` bytes). Documents:
  - The **Minimum Support Price (MSP) Unit**, explicitly enumerating the **`22` mandated crops** (`14` Kharif, `6` Rabi, `2` Commercial: Jute & Copra) and confirming `A2+FL + 50%` policy since `2018-19`.
  - **PM-AASHA** (`Revised_PM_AASHA_Guidelines_2024_Eng.pdf`, `8.70 MB`, `Last-Modified: 2026-10-26`): distinguishes **PSS** (physical FAQ procurement of notified pulses, oilseeds, and copra via NAFED/NCCF), **PDPS** (price deficit payment for notified oilseeds), **PSF** (consumer buffer under Dept. of Consumer Affairs), and **MIS** (ad-hoc intervention for non-MSP perishable horticultural commodities).
  - **Groundnut form distinction**: Embeds conversion/reference table rows distinguishing `Groundnut (Pod)` (`125`) from `Groundnut (Kernel)` (`162.86`).
  - **Spices classification**: Lists `Red Chillies (Dried)` under `Spices` alongside Turmeric, Ginger, Garlic, Coriander, etc., outside the `22` MSP crops.
  - **No structured MSP table/API**: No downloadable CSV/JSON MSP dataset endpoint exists on `agriwelfare.gov.in`; `/v1/documents/?search=MSP` returned `404`.
- **DES (`https://desagri.gov.in/` & `https://data.desagri.gov.in/`)**: Timed out (`ConnectTimeout` at `10s` on `desagri.gov.in`, matching Step 31 `data.desagri.gov.in` timeout). Agricultural Statistics at a Glance reports are linked from `agriwelfare.gov.in`, while APY data migrated to UPAg (`upag.gov.in`).
- **UPAg (`https://upag.gov.in/` & `https://data.upag.gov.in/api/v1/openapi.json`)**: Inspected OpenAPI v1.0.0 spec (`9` paths, all APY/crop production); **zero MSP endpoints** exist on `data.upag.gov.in`.

---

## 9. Structured Dataset and API Investigation

- **OGD Platform (`https://www.data.gov.in/`)**:
  - `GET https://www.data.gov.in/search?title=Minimum+Support+Price` (`HTTP 200` SSR HTML) rendered `"No Result Found..."` without browser JS execution.
  - `4` bounded requests to `/backend/dmspublic/v1/resources` and `/catalogs` (testing `filters[title]`, `query`, `search`, `keyword`, `filters[title][like]`) did not isolate an official multi-year MSP API resource.
  - Classified **`NOT_DOCUMENTED` / `UNVERIFIED`** for MSP; `data.gov.in` is **not** selected for MSP acquisition.
- **CACP Structured JSON (`https://cacp.da.gov.in/json.json`)**:
  - Single unauthenticated static JSON file (`60,938` bytes, `HTTP 200`) used by `/Home/MSP` frontend JS.
  - Reliable for retrospective reconciliation (`2010-11`–`2026-27`), but **cannot** act as a standalone point-in-time API because it lacks `announcement_date` and `effective_from`/`effective_to`.
- **PIB & CCI**: No official JSON/REST APIs exist; PIB provides clean static HTML per `PRID`, and CCI provides clean static HTML (`/hi/msp-prices`) plus annual PDF orders (`/storage/files/msp-order-2026-27-english.pdf`).

---

## 10. Candidate Commodity Applicability

| Candidate crop | Exact official commodity label | MSP applicability | Grade/category | Marketing season | Unit | Official evidence |
|---|---|---|---|---|---|---|
| **Cotton** | PIB/CACP: `Cotton (Medium Staple)`, `Cotton (Long Staple)` / `Medium Staple Cotton`, `Long Staple Cotton`; CCI: `15` variety/staple classes (`Seed Cotton / Kapas`, `FAQ`) | `APPLICABLE_WITH_GRADE_MAPPING` | Basic anchors: Medium Staple (`24.5–25.5 mm`, mic `4.3–5.1`, e.g. `J-34 Raj`), Long Staple (`29.5–30.5 mm`, mic `3.5–4.3`, e.g. `Bunny/Brahma`); plus `13` additional Textile Commissioner classes across Short (`<=20mm`), Medium (`20.5–24.5mm`, incl. `Jayadhar`), Medium Long (`25.0–27.0mm`), Long (`27.5–32.0mm`), and ELS (`>=32.5mm`, incl. `DCH-32`) | Kharif Marketing Season (`KMS`) | `INR/quintal` (`Rs. per quintal` / `₹/qtl`) | PIB `PRID=1628348..2260618`; CACP `/json.json` & footnotes `n`/`o`; CCI `/hi/msp-prices` (citing Textile Comm. Order `17 July 2025`) |
| **Groundnut** | PIB/CACP: `Groundnut`; DA&FW PM-AASHA/PSS: `Groundnut` / `Groundnut (Pod)` (oilseeds under PSS/PDPS, `FAQ` in-shell) | `APPLICABLE_WITH_GRADE_MAPPING` | Fair Average Quality (`FAQ`) **Groundnut-in-shell / pods** (distinct from shelled `Groundnut (Kernel)` / `Split`) | Kharif Marketing Season (`KMS`) | `INR/quintal` (`Rs. per quintal` / `₹/qtl`) | PIB `PRID=1628348..2260618`; CACP `/json.json`; DA&FW `agriwelfare.gov.in` PM-AASHA PSS & Pod/Kernel reference |
| **Dry Chilli** | None in central MSP list (`Red Chillies (Dried)` under DA&FW Spices / Horticulture; non-MSP crop eligible only under state-requested MIS) | `NOT_APPLICABLE` | `NOT_APPLICABLE` | `NOT_APPLICABLE` | `NOT_APPLICABLE` | Absent from all `22` mandated MSP crops on DA&FW (`agriwelfare.gov.in`); `0` rows in CACP `504`-row `/json.json`; DA&FW PM-AASHA explicitly states MIS covers non-MSP horticultural crops |

---

## 11. Cotton Grade and Staple Definitions

Verified directly via **CACP `/Home/MSP` footnotes `n` and `o`** and **CCI `/hi/msp-prices`** (citing *Office of the Textile Commissioner Order No. 1/20/2025-26/MSP/Cotton/26-80 dated 17 July 2025*):

1. **Product Form**: Cotton MSP strictly applies to **unginned seed cotton (`kapas`)** of Fair Average Quality (`FAQ`), **NOT** ginned cotton lint (`170 kg` Full Press bales; confirmed by CCI FAQ distinguishing raw seed cotton `kapas` from separated `lint`).
2. **Two Cabinet/CACP Anchor Categories**:
   - **Medium Staple Cotton** (anchor variety `J-34 (Raj)`): Staple length **`24.5–25.5 mm`**, micronaire **`4.3–5.1`** (`₹7,121` in `2024-25`, `₹7,710` in `2025-26`, `₹8,267` in `2026-27`).
   - **Long Staple Cotton** (anchor variety `Bunny/Brahma`): Staple length **`29.5–30.5 mm`**, micronaire **`3.5–4.3`** (`₹7,521` in `2024-25`, `₹8,110` in `2025-26`, `₹8,667` in `2026-27`).
3. **Full `15`-Variety Textile Commissioner Schedule (Observed on CCI `/hi/msp-prices` for `2023-24`, `2024-25`, `2025-26`)**:
   - *Short Staple (`<= 20 mm`)*: Assam Comilla (`6120 / 6621 / 7210`), Bengal Desi (`6120 / 6621 / 7210`).
   - *Medium Staple (`20.5–24.5 mm`)*: **Jayadhar** (`21.5–22.5 mm`: `6370 / 6871 / 7460`), V-797/G.Cot.13/G.Cot.21 (`6420 / 6921 / 7510`), AK/Y-1/MCU-7/SVPR-2/**PCO-2 (AP & Kar)** (`23.5–24.5 mm`: `6470 / 6971 / 7560`).
   - *Medium Long Staple (`25.0–27.0 mm`)*: **J-34 (Raj)** (`24.5–25.5 mm`: `6620 / 7121 / 7710`), LRA-5166/KC-2 (`6720 / 7221 / 7810`), F-414/H-777/J-34 Hybrid (`6770 / 7271 / 7860`).
   - *Long Staple (`27.5–32.0 mm`)*: F414/H777/J-34 Hyb Pjb (`6920 / 7421 / 8010`), H-4/H-6/MECH/RCH-2 (`6920 / 7421 / 8010`), Shankar-6/10 (`6970 / 7471 / 8060`), **Bunny/Brahma** (`29.5–30.5 mm`: `7020 / 7521 / 8110`).
   - *Extra Long Staple (`>= 32.5 mm`)*: MCU-5/Surabhi (`7220 / 7721 / 8310`), **DCH-32** (`34.0–36.0 mm`: `7420 / 7921 / 8510`), Suvin (`37.0–39.0 mm`: `8220 / 8721 / 9310`).
4. **KCCPI Engineering Implication**: Assigning Cabinet Medium Staple (`J-34`, `₹7,710`) to Karnataka `Jayadhar` (`₹7,460`) or Cabinet Long Staple (`Bunny/Brahma`, `₹8,110`) to Karnataka `DCH-32` (`₹8,510`) would introduce a `₹250–₹400/quintal` policy error, and assigning `kapas` MSP to `(Ginned)` lint mandi series would be dimensionally invalid (`~3x` mismatch due to ginning out-turn).

---

## 12. Groundnut Commodity Definitions

- **Official MSP Commodity**: `Groundnut` under Oilseeds (`Kharif Marketing Season`).
- **Official Form**: DA&FW (`agriwelfare.gov.in`) PM-AASHA / Price Support Scheme (PSS) and PDPS apply to **Fair Average Quality (`FAQ`) Groundnut-in-shell (Groundnut Pods)**, and DA&FW's internal reference explicitly separates `Groundnut (Pod)` from `Groundnut (Kernel)`.
- **AGMARKNET Complexity**: Live `/v1/daily-price-arrival/filters` (`cmdt_id: 10`, `Groundnut`) exposes `31` varieties including shell-explicit labels (`Big (With Shell)`, `Gungri (With Shell)`), kernel/shelled labels (`Bold Kernel`, `Shelled (Bunch)`), cultivar names (`TMV-2`, `JL-24`, `Kadiri-3`, `G20`, `M-13`), and generic labels (`Local`, `Other`, `F.A.Q`, `Seed`), alongside separate commodities `Groundnut pods(raw)` (`263`) and `Groundnut(Split)` (`265`).
- **Mapping Rule**: Groundnut-in-shell MSP must **never** be joined to shelled kernel or split series. Any Karnataka Groundnut variety whose shell-vs-kernel transaction form is unverified in actual APMC data must retain `msp_value = null` (`GRADE_MAPPING_UNVERIFIED` or `INCOMPATIBLE`).

---

## 13. Dry Chilli Applicability

- **Official Central MSP Status**: **`NOT_APPLICABLE`**. Dry Chilli is **not** among the `22` mandated MSP crops listed by DA&FW (`agriwelfare.gov.in`), nor among the `28` commodities in CACP's historical MSP dataset (`cacp.da.gov.in/json.json`).
- **Misleading Secondary Claims**: Secondary portals or news articles occasionally refer loosely to "MSP for chillies" when discussing state requests or **Market Intervention Scheme (MIS)** proposals. Under DA&FW's verified PM-AASHA documentation, chillies (`Red Chillies (Dried)` under Spices) are horticultural commodities **outside the MSP regime**; central support occurs only ad hoc via MIS upon State/UT request (`>= 10%` price fall, `50%` State loss sharing [`25%` NE states], up to `25%` production coverage / DBT differential option).
- **Karnataka-Specific Support**: Any Karnataka-specific state MIS order or procurement announcement for dry chilli is an ad-hoc intervention, **not** an annual central MSP, and remains `UNVERIFIED` as a time-series feature.
- **Mandatory KCCPI Rule**: Dry Chilli (`Dry Chillies` in AGMARKNET) must permanently carry `msp_value = null`, `msp_applicable = false`, `msp_status = NOT_APPLICABLE`. Never substitute Cotton/Groundnut MSP or impute zero.

---

## 14. MSP Measurement Units

- **Verified Units**:
  - **PIB Releases (`PRID=1628348..2260618`)**: `Rs. per quintal` / `₹ per quintal`.
  - **CACP (`/Home/MSP` & `/json.json`)**: `(₹/qtl)` (INR per quintal).
  - **CCI (`/hi/msp-prices`)**: INR per quintal (`₹/quintal` for seed cotton; procurement volume table uses `lakh quintals`).
- **Canonical Alignment**: Every verified Cotton and Groundnut MSP figure is natively expressed in **`INR/quintal`** (`1 quintal = 100 kg`), matching KCCPI's canonical price unit with `1:1` scaling (`unit_conversion = 1.0`).
- **Future Conversion Guardrail**: Preserve `msp_original_value` and `msp_original_unit`. Only apply `INR/kg * 100` or `INR/tonne / 10` if an official future notice or state annexure explicitly states `INR/kg` or `INR/tonne`.

---

## 15. Historical MSP Coverage

Per [docs/source_audits/mandi_prices.md](mandi_prices.md), KCCPI's primary AGMARKNET price window spans **`2021-12-07` to `2026-12-06`** (`5` full years). Because KMS `2021-22` MSP was already announced (`2021-06-09`) and in force on `2021-12-07` (and `2020-21` provides lagged prior-season context for `msp_change_pct`), KCCPI requires Kharif MSP records from **`2020-21` through `2026-27`**.

| Coverage Metric | CACP `/json.json` | PIB CCEA Releases | CCI Cotton Schedule | Classification |
|---|---|---|---|---|
| **Earliest Documented Season** | `2010-11` (`2010`) | Archive `2004 Onwards` (`1947+` archival index) | `2023-24` (table) / `2014-15` (procurement qty) | `DOCUMENTED_HISTORY` |
| **Earliest Personally Retrieved** | `2010-11` (`504` rows verified) | `2020-21` (`PRID=1628348`, `2020-06-01`) | `2023-24` (`15` cotton classes) | `OBSERVED_HISTORY` |
| **Latest Documented Season** | `2027-28` (`-` for Kharif; Rabi `2027-28` populated) | `2026-27` Kharif (`2026-05-13`); `2027-28` Rabi (`2026-09-30` noted) | `2026-27` (`msp-order-2026-27-english.pdf`, `2026-10-05`) | `DOCUMENTED_HISTORY` |
| **Latest Personally Retrieved** | `2026-27` Kharif (`2026`) | `2026-27` (`PRID=2260618`, `2026-05-13`) | `2025-26` (HTML table) / `2026-27` (PDF `HEAD 200`) | `OBSERVED_HISTORY` |
| **Candidate Crop Window (`2020-21..2026-27`)** | `7/7` seasons (`Groundnut`, `Medium Staple Cotton`, `Long Staple Cotton`); `0` Chilli | `7/7` seasons with exact IST timestamps; `0` Chilli | `2023-24..2025-26` (`15` classes); `2026-27` PDF unparsed; `2020-21..2022-23` `UNVERIFIED` | **`ANNOUNCEMENT_HISTORY_VERIFIED`** (for PIB benchmark Groundnut & Cotton); **`COMPLETE_COVERAGE`** for CACP historical table |

---

## 16. Official Announcement Date Inventory

Every row below was directly observed via HTTP `200` on `pib.gov.in` (`Posted On:` timestamp in IST `+05:30`) and reconciled `100%` against CACP `/json.json` `fixed_price`:

| Announcement Date | Announced/Posted At (`+05:30`) | Marketing Season | Commodity | Grade / Category | Approved MSP | Unit | Effective Period | Official Announcement URL | Verification Status |
|---|---|---|---|---|---:|---|---|---|---|
| `2020-06-01` | `2020-06-01T17:47:00+05:30` | `KMS 2020-21` | `Groundnut` | `FAQ (in-shell per PSS)` | `5,275` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1628348&lang=1` | `PERSONALLY_OBSERVED` |
| `2020-06-01` | `2020-06-01T17:47:00+05:30` | `KMS 2020-21` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `5,515` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1628348&lang=1` | `PERSONALLY_OBSERVED` |
| `2020-06-01` | `2020-06-01T17:47:00+05:30` | `KMS 2020-21` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `5,825` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1628348&lang=1` | `PERSONALLY_OBSERVED` |
| `2021-06-09` | `2021-06-09T15:45:00+05:30` | `KMS 2021-22` | `Groundnut` | `FAQ (in-shell per PSS)` | `5,550` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1725612&lang=1` | `PERSONALLY_OBSERVED` |
| `2021-06-09` | `2021-06-09T15:45:00+05:30` | `KMS 2021-22` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `5,726` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1725612&lang=1` | `PERSONALLY_OBSERVED` |
| `2021-06-09` | `2021-06-09T15:45:00+05:30` | `KMS 2021-22` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `6,025` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1725612&lang=1` | `PERSONALLY_OBSERVED` |
| `2022-06-08` | `2022-06-08T16:52:00+05:30` | `KMS 2022-23` | `Groundnut` | `FAQ (in-shell per PSS)` | `5,850` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1832174&lang=1` | `PERSONALLY_OBSERVED` |
| `2022-06-08` | `2022-06-08T16:52:00+05:30` | `KMS 2022-23` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `6,080` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1832174&lang=1` | `PERSONALLY_OBSERVED` |
| `2022-06-08` | `2022-06-08T16:52:00+05:30` | `KMS 2022-23` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `6,380` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1832174&lang=1` | `PERSONALLY_OBSERVED` |
| `2023-06-07` | `2023-06-07T14:59:00+05:30` | `KMS 2023-24` | `Groundnut` | `FAQ (in-shell per PSS)` | `6,377` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1930443&lang=1` | `PERSONALLY_OBSERVED` |
| `2023-06-07` | `2023-06-07T14:59:00+05:30` | `KMS 2023-24` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `6,620` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1930443&lang=1` | `PERSONALLY_OBSERVED` |
| `2023-06-07` | `2023-06-07T14:59:00+05:30` | `KMS 2023-24` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `7,020` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1930443&lang=1` | `PERSONALLY_OBSERVED` |
| `2024-06-19` | `2024-06-19T19:55:00+05:30` | `KMS 2024-25` | `Groundnut` | `FAQ (in-shell per PSS)` | `6,783` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2026697&lang=1` | `PERSONALLY_OBSERVED` |
| `2024-06-19` | `2024-06-19T19:55:00+05:30` | `KMS 2024-25` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `7,121` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2026697&lang=1` | `PERSONALLY_OBSERVED` |
| `2024-06-19` | `2024-06-19T19:55:00+05:30` | `KMS 2024-25` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `7,521` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2026697&lang=1` | `PERSONALLY_OBSERVED` |
| `2025-05-28` | `2025-05-28T15:10:00+05:30` | `KMS 2025-26` | `Groundnut` | `FAQ (in-shell per PSS)` | `7,263` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131983&lang=1` | `PERSONALLY_OBSERVED` |
| `2025-05-28` | `2025-05-28T15:10:00+05:30` | `KMS 2025-26` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `7,710` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131983&lang=1` | `PERSONALLY_OBSERVED` |
| `2025-05-28` | `2025-05-28T15:10:00+05:30` | `KMS 2025-26` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `8,110` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131983&lang=1` | `PERSONALLY_OBSERVED` |
| `2026-05-13` | `2026-05-13T15:25:00+05:30` | `KMS 2026-27` | `Groundnut` | `FAQ (in-shell per PSS)` | `7,517` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618&lang=1` | `PERSONALLY_OBSERVED` |
| `2026-05-13` | `2026-05-13T15:25:00+05:30` | `KMS 2026-27` | `Cotton` | `Medium Staple (24.5–25.5 mm)` | `8,267` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618&lang=1` | `PERSONALLY_OBSERVED` |
| `2026-05-13` | `2026-05-13T15:25:00+05:30` | `KMS 2026-27` | `Cotton` | `Long Staple (29.5–30.5 mm)` | `8,667` | `INR/quintal` | `UNVERIFIED` | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618&lang=1` | `PERSONALLY_OBSERVED` |

*Note on non-benchmark Cotton sub-varieties*: CCI `/hi/msp-prices` cites Textile Commissioner Order No. `1/20/2025-26/MSP/Cotton/26-80` dated **`2025-07-17`** (`~50` days after the `2025-05-28` CCEA headline release), proving that non-benchmark Cotton variety MSPs (`Jayadhar`, `DCH-32`, etc.) can have **later official availability dates** than the CCEA benchmark press release!

---

## 17. Marketing-Season and Effective-Period Definitions

KCCPI must strictly separate six non-equivalent temporal concepts:
1. **Agricultural Crop Year (`July 1 – June 30`)**: Standard Indian statistical year verified in UPAg (`docs/source_audits/crop_statistics.md`).
2. **Financial Year (`April 1 – March 31`)**: Fiscal year (note CACP `/json.json` misleadingly names its crop-year start column `financialyear`).
3. **Calendar Year (`January 1 – December 31`)**: Never assign an annual MSP to January 1.
4. **Marketing Season (`KMS YYYY-YY`)**: Target harvest/marketing cycle named in CCEA announcements (e.g., `KMS 2026-27`).
5. **Announcement / Publication Date (`announcement_date` / `published_at`)**: Date/time CCEA approved and PIB published the MSP — empirically observed in **May–June** (`2020-06-01`, `2021-06-09`, `2022-06-08`, `2023-06-07`, `2024-06-19`, `2025-05-28`, `2026-05-13`), **months before Kharif harvest**.
6. **Effective Period (`effective_from`, `effective_to`) & Procurement Period**: Calendar window during which the new season's MSP becomes legally operative and agencies procure FAQ produce. Neither PIB CCEA releases nor CACP `/json.json` explicitly print `effective_from`/`effective_to` dates (CCI references `w.e.f. 01.10.2026` in its `2026-27` operational notice list, while Groundnut KMS effective start/end dates and `2020`–`2025` effective periods remain **`UNVERIFIED`** until official gazette/procurement circulars are inspected). Accordingly, KCCPI marks `effective_from` and `effective_to` **`UNVERIFIED`** and never invents them from `KMS` labels.

---

## 18. Recommended Versus Approved MSP

Inspection of CACP `/json.json` (`504` rows) provides empirical proof that **CACP-recommended MSP (`reco_price`) is NOT identical to Government-approved MSP (`fixed_price`)**:
- Across `2010`–`2027`, **`46` rows** have `reco_price != fixed_price` (including **`7` rows in `2018-19`** such as Paddy Common `1745` vs `1750`, Ragi `2895` vs `2897`, Sunflower `5385` vs `5388`, Soyabean Yellow `3390` vs `3399`, Sesamum `6230` vs `6249`, Nigerseed `5860` vs `5877`, Copra Milling `9520` vs `9521`, plus **`2` Groundnut rows** in `2016-17` [`4120` vs `4220`, `+₹100` bonus] and `2017-18` [`4250` vs `4450`, `+₹200` bonus]).
- Even when `reco_price == fixed_price` for Groundnut and Cotton from `2018-19` through `2026-27`, CACP Price Policy Reports are submitted prior to CCEA approval (`policy_status = RECOMMENDED`) and do **not** take legal/policy effect until CCEA approves (`policy_status = APPROVED`).
- **Rule**: Forecasting features may use **only** `policy_status = APPROVED` records (`fixed_price` / PIB CCEA releases), never unapproved CACP recommendations.

---

## 19. Announced Versus Effective MSP

KCCPI separates two distinct policy concepts:
1. **Announced MSP (`latest_announced_msp` / `next_season_announced_msp`)**: The officially approved MSP most recently published by CCEA/PIB at or before `forecast_as_of`. Because Kharif MSP is announced in May–June for the upcoming Kharif harvest, `latest_announced_msp` reflects the **newest public policy signal** immediately after `published_at` (`2026-05-13T15:25:00+05:30` for `KMS 2026-27`).
2. **Effective MSP (`current_applicable_msp`)**: The officially approved MSP currently in force for the active marketing season during the target forecast week (`effective_from <= target_week_start` and `target_week_start <= effective_to`).
- **Mandatory Separation Rule**: A May/June announcement for the upcoming `KMS` must **not** overwrite the currently effective prior-season MSP before the new marketing season's verified effective period begins. Because exact `effective_from`/`effective_to` dates across `2020`–`2026` are currently `UNVERIFIED`, `current_applicable_msp` remains **`EXCLUDED_PENDING_VERIFICATION`**, whereas `latest_announced_msp` (for Groundnut and benchmark Cotton) is anchored directly to verified PIB `published_at` timestamps.

---

## 20. Historical Corrections and Revisions

- **Observed Status**: Across `2020-21` to `2026-27`, Groundnut, Cotton (Medium Staple), and Cotton (Long Staple) `fixed_price` values in CACP `/json.json` (`Updated on 30.09.2026`) match the original PIB CCEA announcements (`PRID=1628348..2260618`) `100%` with zero discrepancies, and PIB searches surfaced no corrigenda for those series.
- **Historical Precedent**: Earlier years (`2010`–`2018`) in CACP footnotes (`b`–`k`) document central bonuses added over base MSP (e.g. Groundnut `+₹100` in `2016-17` and `+₹200` in `2017-18`), and CCI's `2025-26` Cotton schedule shows a follow-up Textile Commissioner order (`2025-07-17`) after the CCEA announcement (`2025-05-28`).
- **Revision Policy**: Future MSP tables must be **append-only / versioned** via `revision_id` and `supersedes_announcement_id`. Never overwrite an earlier announcement record; historical forecasts at `forecast_as_of` before a revision's `available_at` must see only the prior version.

---

## 21. Point-in-Time Availability Rules

Consistent with [docs/forecast_contract.md](../forecast_contract.md), every MSP feature in KCCPI must strictly satisfy:

```text
available_at <= forecast_as_of
```

### Required Timing Metadata Definitions

| Field | Definition |
|---|---|
| `announcement_date` | Official local calendar date (`Asia/Kolkata`) on which CCEA/Ministry announced the MSP. |
| `announced_at` | Timezone-aware timestamp of official approval/announcement, where documented. |
| `published_at` | Official source publication timestamp in `Asia/Kolkata` (e.g., PIB `Posted On: 28 MAY 2025 3:10PM by PIB Delhi` -> `2025-05-28T15:10:00+05:30`). |
| `first_seen_at` | Earliest timestamp KCCPI's ingestion pipeline actually retrieved and stored the immutable document locally. |
| `available_at` | Effective timestamp when the record becomes eligible for forecasting (`max(published_at, first_seen_at)` for live ingestion; verified historical `published_at` or conservative rule for historical reconstruction). |
| `availability_basis` | Explicit provenance flag (`VERIFIED_OFFICIAL_TIMESTAMP`, `HISTORICAL_ASSUMED_NEXT_DAY_IST`, or `RETROSPECTIVE_UNVERIFIED`). |
| `effective_from` / `effective_to` | Verified start/end dates when an MSP applies to physical marketing-season transactions (`UNVERIFIED` until official circular/order verification). |
| `marketing_season` | Policy season label (`KMS YYYY-YY`). |
| `ingested_at` | Pipeline execution timestamp of a given ingestion run (never conflated with `published_at`). |
| `revision_id` | Monotonic identifier distinguishing initial announcements from corrigenda/subsequent orders. |

### Historical vs Live Rules

- **Verified PIB Timestamp Case (`VERIFIED_OFFICIAL_TIMESTAMP`)**: Because all `7` PIB Kharif MSP announcements (`2020-21`..`2026-27`) carry exact minute-level IST `Posted On:` timestamps, `available_at = published_at` (with `availability_basis = VERIFIED_OFFICIAL_TIMESTAMP` for retrospective announcement-date reconstruction, while live operational runs enforce `max(published_at, first_seen_at)`).
- **Date-Only Official Publication Case (`HISTORICAL_ASSUMED_NEXT_DAY_IST`)**: Where an official document (such as Textile Commissioner Order `17 July 2025`) provides an official calendar date without a time-of-day timestamp, apply the proposed conservative convention (not a silent edit to `docs/forecast_contract.md`):
  ```text
  historical_assumed_available_at = start of the next calendar day in Asia/Kolkata (YYYY-MM-DD+1T00:00:00+05:30)
  ```
- **Unverified Publication Date Case**: When neither `published_at` nor `announcement_date` is verified (e.g., CACP `/json.json` rows without PIB matching), do **not** apply the next-day convention, do **not** use `ingested_at` as `available_at`, and restrict those records strictly to retrospective analysis (`RETROSPECTIVE_UNVERIFIED`).

---

## 22. Temporal Leakage Prevention Scenarios

| Scenario | Description | Mandatory KCCPI Behaviour & Expected Outcome |
|---|---|---|
| **A — Announcement after forecast origin** | Forecast origin is Sunday `18:00:00 IST` (e.g., `2025-05-25T18:00:00+05:30`); new KMS `2025-26` MSP is announced on Wednesday `2025-05-28T15:10:00+05:30`. | `available_at (2025-05-28 15:10) > forecast_as_of (2025-05-25 18:00)`. The `2025-05-28` announcement is **excluded** from the Sunday `2025-05-25` forecast; only the prior eligible `2024-25` record (`available_at = 2024-06-19 19:55`) is visible. |
| **B — Future marketing season** | `KMS 2026-27` MSP (`₹7,517` Groundnut) is publicly announced on `2026-05-13T15:25:00+05:30` before the `2026-27` Kharif harvest/marketing season begins. | After `2026-05-13T15:25+05:30`, `latest_announced_msp` (and `next_season_announced_msp`) may update to `₹7,517`, **but** it must **not** overwrite `current_applicable_msp` for `2025-26` marketing-season weeks prior to the verified `2026-27` effective period. |
| **C — Historical revised announcement** | An original MSP or variety schedule is later amended or supplemented (e.g., Textile Commissioner variety order dated `2025-07-17` or a hypothetical corrigendum). | Both versions are stored with distinct `revision_id` and `available_at`. Any forecast row with `forecast_as_of < revision.available_at` retrieves only the pre-revision record; corrected values are never backfilled into earlier origins. |
| **D — Historical summary table** | CACP `/json.json` lists `2010-11`–`2026-27` values (`Last-Modified: 2026-12-09`) with zero `announcement_date` fields. | May be used for retrospective EDA and cross-checking `fixed_price` vs `reco_price`, **never** promoted directly to point-in-time forecasting features without joining verified PIB announcement timestamps (`available_at`). |
| **E — Unsupported commodity** | `Dry Chillies` has no central MSP (`NOT_APPLICABLE`). | `msp_value = null`, `msp_applicable = false`, `msp_status = NOT_APPLICABLE`. All derived MSP gap/change features remain `null`; the crop stays fully eligible for price forecasting via price, arrival, calendar, and weather features. |

---

## 23. Unsupported Crop and Missing MSP Rules

Future MSP schema and feature pipelines must enforce the following mandatory null-handling policy (conceptual specification only; not implemented here):

- **Unsupported Crop (Dry Chilli)**:
  ```text
  msp_value = null
  msp_applicable = false
  msp_status = NOT_APPLICABLE
  ```
- **Applicability Unknown**:
  ```text
  msp_value = null
  msp_applicable = null
  msp_status = UNVERIFIED
  ```
- **Covered Crop with Unverified/Incompatible Grade Mapping (e.g., Ginned Cotton, Generic `Other`/`Local` Cotton, Shelled Groundnut)**:
  ```text
  msp_value = null
  msp_applicable = true
  msp_status = GRADE_MAPPING_UNVERIFIED
  ```
- **Covered Crop with Missing Historical Announcement**:
  ```text
  msp_value = null
  msp_applicable = true
  msp_status = ANNOUNCEMENT_UNAVAILABLE
  ```

**Prohibited Practices**: Never replace missing MSP with `0`; never impute MSP from another crop (e.g., Cotton -> Dry Chilli); never backfill current MSP into earlier years; never average Medium/Long/ELS Cotton MSPs without verified justification; never infer MSP from mandi prices; never drop Dry Chilli from the primary forecasting dataset because MSP is null.

---

## 24. Commodity and Grade Mapping

Cross-checked against live AGMARKNET `/v1/daily-price-arrival/filters` (`127` Cotton varieties, `31` Groundnut varieties, `40` Dry Chillies varieties):

| Source Commodity | Source Grade / Class | Mandi Commodity (`AGMARKNET`) | Mandi Variety Examples (`AGMARKNET filters`) | Compatibility | Unit Conversion | Evidence |
|---|---|---|---|---|---|---|
| `Cotton` (CCI/PIB) | `Medium Staple (24.5–25.5 mm, J-34 Raj)` | `Cotton` (`cmdt_id: 15`) | `J-34`, `R.G.J-34 24mm-Fine` (confirm unginned `kapas` in actual rows) | `POTENTIALLY_COMPATIBLE` (verify unginned form) | `1:1` (`INR/quintal`) | CACP `n`, CCI `/hi/msp-prices`, AGMARKNET filters |
| `Cotton` (CCI/PIB) | `Long Staple (29.5–30.5 mm, Bunny/Brahma)` | `Cotton` (`cmdt_id: 15`) | `Bunny`, `Bramha` (confirm unginned `kapas` in actual rows) | `POTENTIALLY_COMPATIBLE` (verify unginned form) | `1:1` (`INR/quintal`) | CACP `o`, CCI `/hi/msp-prices`, AGMARKNET filters |
| `Cotton` (CCI/Textile Comm.) | `Medium Staple (21.5–22.5 mm, Jayadhar)` / `ELS (34.0–36.0 mm, DCH-32)` | `Cotton` (`cmdt_id: 15`) | `Jayadhar(Unginned)`, `Jayadhar`, `DCH-32(Unginned)` | `VERIFIED_COMPATIBLE` (for `2023-24..2025-26` once `kapas` verified; `2020-23` & `2026-27` order pending) | `1:1` (`INR/quintal`) | CCI `/hi/msp-prices` (Order `17 July 2025`), AGMARKNET filters |
| `Cotton` (CCI/PIB) | Any `Seed Cotton (Kapas)` MSP | `Cotton` (`cmdt_id: 15`) | `DCH-32  (Ginned)`, `Jayadhar (Ginned)`, `Cotton (Ginned)`, `Ginned Cotton` | **`INCOMPATIBLE`** (lint vs `kapas`) | None (`NULL`) | CCI FAQ (`kapas` vs `lint`), AGMARKNET filters |
| `Cotton` (CCI/PIB) | Any staple-specific MSP | `Cotton` (`cmdt_id: 15`) / `Cotton Seed` (`84`) | `Local`, `Other`, `Cotton (Unginned)`, `American`, `Desi`, `Cotton Seed` | **`UNVERIFIED` / `INCOMPATIBLE`** (ambiguous staple or wrong commodity) | None (`NULL`) | AGMARKNET filters |
| `Groundnut` (PIB/CACP/PSS) | `FAQ Groundnut-in-shell (Pods)` | `Groundnut` (`cmdt_id: 10`) | `Big (With Shell)`, `Gungri (With Shell)` | `VERIFIED_COMPATIBLE` | `1:1` (`INR/quintal`) | DA&FW PM-AASHA PSS, AGMARKNET filters |
| `Groundnut` (PIB/CACP/PSS) | `FAQ Groundnut-in-shell (Pods)` | `Groundnut` (`cmdt_id: 10`) | `TMV-2`, `JL-24`, `Gejje`, `Local`, `Other`, `Balli/Habbu`, `F.A.Q` | `POTENTIALLY_COMPATIBLE` (must verify pod vs kernel form in Karnataka mandi rows) | `1:1` (`INR/quintal`) | DA&FW Pod vs Kernel, AGMARKNET filters |
| `Groundnut` (PIB/CACP/PSS) | `FAQ Groundnut-in-shell (Pods)` | `Groundnut` (`10`) / `Groundnut(Split)` (`265`) | `Bold Kernel`, `Shelled (Bunch)`, `Groundnut(Split)`, `Groundnut pods(raw)` (`263`, Vegetables) | **`INCOMPATIBLE`** (shelled/split/vegetable form) | None (`NULL`) | DA&FW Pod vs Kernel, AGMARKNET filters |
| `None` | `None` | `Dry Chillies` (`cmdt_id: 113`) | All `40` varieties (`Byadgi`, `Guntur`, `Kaddi`, `Dabbi`, etc.) | **`INCOMPATIBLE` (`NOT_APPLICABLE`)** | None (`NULL`) | DA&FW `22` crops, CACP `/json.json`, PM-AASHA MIS |

---

## 25. Export and Download Verification

| Title | Official URL | Format | Historical Coverage | Filters | Announcement Dates | Auth Required | Download Tested |
|---|---|---|---|---|---|---|---|
| PIB Kharif MSP Releases (`PRID=1628348..2260618`) | `https://www.pib.gov.in/PressReleasePage.aspx?PRID=<id>&lang=1` | HTML (`~99–600 KB`) | `2020-21`..`2026-27` verified (`2004+` archive) | By `PRID` | **Yes** (exact IST `Posted On:`) | None | **Yes** (`HTTP 200` on all `7`) |
| CACP Crop & Year-wise MSP JSON | `https://cacp.da.gov.in/json.json` | JSON (`60,938 B`) | `2010-11`..`2027-28` (`504` rows) | None (full array) | **No** | None | **Yes** (`HTTP 200` saved to scratch) |
| CACP `/Home/MSP` Excel Button | `https://cacp.da.gov.in/Home/MSP` (`fnExcelReport`) | Browser JS `.xls` (HTML table wrapper) | `2010-11`..`2027-28` | None | **No** | None | Inspected JS (`json.json` superior) |
| CACP Kharif Price Policy Reports | `https://cacp.da.gov.in/Home/kharifreports` | PDF (`17–57 MB`) | `2004-05`..`2026-27` | By season page | Report cover/upload only | None | `HEAD 200` (`2025-26`, `2026-27`) |
| CCI Cotton Variety MSP Schedule | `https://cotcorp.org.in/hi/msp-prices` | HTML table | `2023-24`..`2025-26` | None | Cites `17 July 2025` Order | None | **Yes** (`HTTP 200`) |
| CCI Cotton MSP Order `2026-27` | `https://cotcorp.org.in/storage/files/msp-order-2026-27-english.pdf` | PDF (`310,895 B`) | `2026-27` | None | Inside PDF (`UNVERIFIED`) | None | `HEAD 200` |
| DA&FW PM-AASHA Guidelines | `https://agriwelfare.gov.in/public/Documents/Revised_PM_AASHA_Guidelines_2024_Eng.pdf` | PDF (`8.70 MB`, 900s signed GCS redirect) | Current (`Publish Date: 26-09-2025`) | None | Policy guideline only | None | `HEAD 200` |

*Recommendation*: Because PIB releases are low-frequency (`1`/year for Kharif) and CACP serves a clean `61 KB` JSON, future acquisition should preserve raw PIB HTML + CACP `/json.json` + CCI HTML/PDF orders immutably and perform deterministic Python parsing/reconciliation rather than fragile browser scraping or heavy PDF pipelines.

---

## 26. API and Authentication Requirements

- **PIB (`pib.gov.in`)**: No REST API (`NOT_DOCUMENTED`); static HTML GET requires **no authentication** (`NOT_REQUIRED`).
- **CACP (`cacp.da.gov.in/json.json`)**: Unauthenticated static JSON (`WORKING` with `0` auth — `NOT_REQUIRED`), limited by absence of `announcement_date` (`WORKING_WITH_LIMITATIONS` if considered alone).
- **DA&FW / DES (`agriwelfare.gov.in`, `desagri.gov.in`)**: No MSP API (`NOT_DOCUMENTED`; `desagri.gov.in` `ConnectTimeout`); `NOT_REQUIRED`.
- **UPAg (`data.upag.gov.in/api/v1/openapi.json`)**: `AUTHENTICATION_REQUIRED` (`OAuth2`), but **zero MSP endpoints** exist (`NOT_APPLICABLE`).
- **OGD India (`data.gov.in`)**: Resource APIs require `KCCPI_DATA_GOV_IN_API_KEY`, but **no official MSP dataset API** was verified (`NOT_DOCUMENTED` / `UNVERIFIED`).
- **CCI (`cotcorp.org.in`)**: No REST API (`NOT_DOCUMENTED`); public HTML/PDF (`NOT_REQUIRED`).

---

## 27. Environment Configuration Requirements

Inspected [src/kccpi/settings.py](../../src/kccpi/settings.py), [.env.example](../../.env.example), and [.gitignore](../../.gitignore):
- Existing optional credential variables in `Settings` / `.env.example`: `KCCPI_DATA_GOV_IN_API_KEY` and `KCCPI_WEATHER_API_KEY`.
- **MSP Credential Decision**: Because the selected MSP strategy (`PIB + CACP + CCI`) is **100% open and unauthenticated**, **no MSP API key is required**, `KCCPI_DATA_GOV_IN_API_KEY` must **not** be obtained for MSP, `KCCPI_WEATHER_API_KEY` must **not** be reused, and **no `KCCPI_MSP_API_KEY` variable should be introduced** into `.env`, `.env.example`, or `settings.py`.
- **Environment-Loading Limitation**: Per `get_settings()` in [src/kccpi/settings.py](../../src/kccpi/settings.py), KCCPI reads `os.environ` directly (`This function does not load dotenv files`). Saving values into `.env` does **not** automatically populate Python `os.environ` unless supplied by the shell/IDE. (No `python-dotenv` is installed or needed.)
- **Git Ignore Policy Verification**:
  - `git check-ignore --no-index -q -- .env` -> exit code **`0`** (ignored).
  - `git check-ignore --no-index -q -- .env.example` -> exit code **`1`** (tracked example, not ignored).

---

## 28. Sample Data Quality Inspection

Performed programmatic Python inspection on the `60,938`-byte `cacp_msp_sample.json` (`https://cacp.da.gov.in/json.json`) and the `7` retrieved PIB HTML releases (`2020-21`..`2026-27`):
- **Row & Column Counts (`cacp_msp_sample.json`)**: **`504` rows**, **`5` columns** (`seasonname`, `commodityname`, `financialyear`, `reco_price`, `fixed_price`).
- **Cardinality**: **`3` seasons** (`Kharif Crops`, `Rabi Crops`, `Commercial Crops`), **`28` commodities**, **`18` years** (`2010`–`2027`).
- **Uniqueness**: **`0` duplicate `(seasonname, commodityname, financialyear)` keys**.
- **Missing / Placeholder Values**: **`42` rows** in `fixed_price` and **`45` rows** in `reco_price` contain `"-"` (specifically all `28` `2027` rows, `12` `Soyabean Black` rows `2015`–`2026`, and `2` `2026` Copra rows); **zero** `null`/`NaN` JSON values; **zero** non-numeric strings other than `"-"`; **zero** non-positive (`<= 0`) numeric values.
- **Announcement Dates & Units in JSON**: **`504/504` rows lack `announcement_date` and `unit` fields inside the JSON object** (unit `(₹/qtl)` appears only in the HTML heading).
- **Recommended vs Approved Divergences**: **`46` rows** (`2010`–`2018`, including `7` rows in `2018` and Groundnut `2016`/`2017`) have `reco_price != fixed_price` due to bonuses/adjustments.
- **Cross-Source Parity (`2020-21`..`2026-27`)**: `21/21` (`7` seasons × `3` candidate series: Groundnut, Cotton Medium Staple, Cotton Long Staple) `fixed_price` values in CACP `/json.json` match PIB CCEA announcements (`PRID=1628348..2260618`) **exactly**.
- **Unsupported Crop Check**: `0` rows for Chilli / Dry Chillies.

---

## 29. Licensing and Attribution

| Source | Licence / Policy Reference | Academic & Automated Access | Redistribution & Attribution Rules |
|---|---|---|---|
| **PIB (`pib.gov.in`)** | [Copyright Policy](https://www.pib.gov.in/content/102_2_Copyright-Policy.aspx) & [Terms & Conditions](https://www.pib.gov.in/content/101_2_Terms-and-Conditions.aspx) | Academic use permitted (`true`); bounded access (`PARTIALLY_VERIFIED`) | Free reproduction without prior approval if reproduced accurately, not in a derogatory/misleading context, and source prominently acknowledged (`Press Information Bureau / Ministry of Agriculture & Farmers Welfare, Government of India`). Third-party material excluded. |
| **CACP (`cacp.da.gov.in`)** | [Website Policies](https://cacp.da.gov.in/Home/Privacy) & [Terms & Conditions](https://cacp.da.gov.in/Home/TermsandConditions) | Academic reference (`PARTIALLY_VERIFIED`); automated scraping `UNVERIFIED` | Copyright Policy states free reproduction **"after taking proper permission by sending a mail to us"** with accurate, non-misleading reproduction and prominent acknowledgement (`Commission for Agricultural Costs and Prices, DA&FW, Government of India`). Keep raw JSON/PDFs local and never commit to Git. |
| **DA&FW (`agriwelfare.gov.in`)** | Portal policies (`UNVERIFIED` SPA legal text) | Reference use | Attribute `Department of Agriculture & Farmers Welfare, Ministry of Agriculture & Farmers Welfare, Government of India`. |
| **CCI (`cotcorp.org.in`)** | Portal footer (`© 2026 The Cotton Corporation of India Ltd. All rights reserved`) | Reference use (`UNVERIFIED` automated redistribution) | Attribute `The Cotton Corporation of India Ltd. / Office of the Textile Commissioner, Ministry of Textiles, Government of India`. Keep raw files local. |
| **`data.gov.in`** | GODL (`https://www.data.gov.in/Godl`) | Not applicable (not used for MSP) | **Do not apply `data.gov.in` GODL terms to PIB, CACP, DA&FW, or CCI.** |

---

## 30. Source Comparison and Weighted Selection

Scored `0`–`5` only where verified evidence exists; unsupported dimensions marked `UNVERIFIED`:

| Criterion | Weight | PIB (`pib_msp_announcements`) | CACP (`cacp_price_policy_reports`) | DA&FW / DES (`dafw_historical_msp`) | `data.gov.in` (`data_gov_in_msp`) | Preferred Complementary (`PIB + CACP + CCI`) |
|---|---:|---:|---:|---:|---:|---:|
| **Official approved MSP authority** | 25% | `5` (CCEA approvals) | `4` (Recommends; mirrors `fixed_price`) | `5` (Policy authority) | `UNVERIFIED` | **`5`** |
| **Historical announcement-date availability** | 25% | `5` (IST `Posted On:` verified `2020-27`) | `0` (Zero announcement dates in `/json.json`) | `UNVERIFIED` | `UNVERIFIED` | **`5`** |
| **Commodity & grade compatibility** | 15% | `4` (Benchmark Groundnut & 2 Cotton grades) | `4` (+ footnotes `n`/`o` & cost methodology) | `4` (22 crops, Pod vs Kernel, MIS) | `UNVERIFIED` | **`5`** (adds CCI 15-variety Cotton schedule) |
| **Historical coverage** | 10% | `5` (`2020-21..2026-27` verified) | `5` (`2010-11..2026-27` JSON + `2004+` PDFs) | `UNVERIFIED` | `UNVERIFIED` | **`5`** |
| **Reproducible acquisition** | 10% | `4` (Open HTML by PRID; low frequency) | `5` (61 KB static `/json.json`) | `1` (SPA + 900s GCS links; DES timeout) | `UNVERIFIED` | **`4.5`** |
| **Measurement & season clarity** | 10% | `4` (`Rs./qtl` + `KMS`; lacks `effective_from`) | `4` (`₹/qtl` + `Kharif`; integer year key) | `4` (Clear PSS/MIS rules) | `UNVERIFIED` | **`4`** |
| **Cost & implementation simplicity** | 5% | `5` (Free, zero auth) | `5` (Free, zero auth) | `2` (No structured MSP table) | `UNVERIFIED` | **`5`** |
| **Weighted Score (0–5)** | **100%** | **`4.65`** | **`3.25`** | **`UNVERIFIED`** | **`UNVERIFIED`** | **`4.80`** |

**Why Complementary Wins**: Relying on CACP `/json.json` alone fails the `25%` announcement-date criterion (`0/5` -> temporal leakage blocker). Relying on PIB alone omits the `13` non-benchmark Cotton staple classes (e.g., `Jayadhar`, `DCH-32`) needed for Karnataka. Combining **PIB** (approved MSP + IST timestamps) + **CACP `/json.json`** (reconciliation + `reco_price`/`fixed_price` guard) + **CCI/DA&FW** (variety/staple & pod/MIS rules) solves every authority, coverage, and leakage requirement with zero API keys.

---

## 31. Final MSP Dataset Source Selection

```text
PRIMARY_APPROVED_MSP_SOURCE: Press Information Bureau (PIB) Cabinet/CCEA MSP Press Releases (pib_msp_announcements)
PRIMARY_ANNOUNCEMENT_DATE_SOURCE: Press Information Bureau (PIB) Press Releases (exact IST Posted On timestamps, PRID=1628348..2260618)
STRUCTURED_HISTORICAL_MSP_SOURCE: Commission for Agricultural Costs and Prices (CACP) Crop and Year-wise MSP JSON (cacp_price_policy_reports, https://cacp.da.gov.in/json.json; retrospective/reconciliation only)
COMMODITY_DEFINITION_SOURCE: CACP (/Home/MSP footnotes & Kharif reports), Cotton Corporation of India / Textile Commissioner (cci_cotton_msp_schedules), and DA&FW MSP & PM-AASHA Documentation (dafw_historical_msp)
SECONDARY_VALIDATION_SOURCE: CACP /json.json (cross-check fixed_price vs PIB and separate from reco_price) + CCI Cotton MSP Schedule (/hi/msp-prices & msp-order-2026-27-english.pdf)
SELECTED_ACQUISITION_METHOD: Reproducible archival fetch and curated extraction from verified official PIB HTML releases (2020-21..2026-27), reconciled against CACP /json.json and CCI Cotton staple schedules, with immutable raw byte storage and SHA-256 checksums
HISTORICAL_ANNOUNCEMENT_COVERAGE: 2020-21 through 2026-27 Kharif Marketing Seasons (7 consecutive seasons verified on PIB covering 2021-12-07..2026-12-06 plus prior season)
AUTHENTICATION_REQUIRED: false
FORECAST_FEATURE_ELIGIBILITY: CONDITIONALLY_ELIGIBLE_OPTIONAL (latest_announced_msp eligible for Groundnut & verified Cotton classes once ingested with available_at <= forecast_as_of; current_applicable_msp gated on effective_from/effective_to & AGMARKNET variety/form verification; Dry Chilli permanently NOT_APPLICABLE -> NULL)
SELECTION_STATUS: SELECTED_COMPLEMENTARY_OFFICIAL_STRATEGY
```

---

## 32. Future Dataset Acquisition Specification

- **Official Sources & URLs**:
  - `7` PIB Kharif MSP HTML releases (`PRID=1628348`, `1725612`, `1832174`, `1930443`, `2026697`, `2131983`, `2260618` via `https://www.pib.gov.in/PressReleasePage.aspx?PRID=<id>&lang=1`), ~`100–600 KB` each (`~2 MB` total).
  - CACP `/json.json` (`https://cacp.da.gov.in/json.json`, `60,938` bytes, `1` file).
  - CCI `/hi/msp-prices` HTML (`~80 KB`) + `https://cotcorp.org.in/storage/files/msp-order-2026-27-english.pdf` (`310,895` bytes), plus optional check for `2020-21`–`2022-23` Textile Commissioner Cotton orders if Karnataka `Jayadhar`/`DCH-32` series exist in those years.
- **Candidate Crop Scope**: Extract **only** `Groundnut` and `Cotton` (`Medium Staple`, `Long Staple`, and verified Karnataka staple varieties) across `KMS 2020-21` to `2026-27`. Do **not** acquire or fabricate Dry Chilli MSP rows; record Dry Chilli non-applicability in the commodity applicability table.
- **Acquisition Frequency**: Annual / event-driven (`1` Kharif update per year around May–June, plus check for Cotton Textile Commissioner order around July–October).
- **Expected Dataset Size**: Under `5 MB` raw (`~10` small HTML/JSON/PDF files) and `< 100` extracted structured rows (`~10 KB` Parquet/CSV).
- **Future Extraction Procedure**:
  1. Download and preserve raw PIB HTML, CACP JSON, and CCI HTML/PDF bytes untouched with SHA-256 checksums.
  2. Parse only verified Groundnut and Cotton rows from PIB HTML tables alongside `Posted On:` IST timestamps.
  3. Reconcile `msp_inr_per_quintal` against CACP `fixed_price` (flagging any mismatch for human review) and keep CACP `reco_price` strictly separate.
  4. Extract CCI staple-class rates separately with Textile Commissioner order date (`2025-07-17`, etc.).
  5. Preserve revisions as distinct rows with `revision_id` and `supersedes_announcement_id`.

---

## 33. Proposed MSP Dataset Structure

Conceptual schema for future implementation (not implemented in Step 32), keeping crop-level applicability/grade mapping separate from announcement records:

| Field | Group | Type | Description |
|---|---|---|---|
| `source_id` | Provenance | string | Registered source ID (`pib_msp_announcements`, `cci_cotton_msp_schedules`, etc.) |
| `msp_announcement_id` | Key | string | Unique announcement/order identifier (e.g., `pib_1725612`) |
| `commodity_id` | Canonical | string | Canonical commodity (`cotton`, `groundnut`) — no fake rows for `dry_chilli` |
| `source_commodity_name` | Original | string | Exact raw source label (e.g., `Groundnut`, `Cotton (Medium Staple)`) |
| `source_grade` | Original | string | Exact raw grade/variety/staple label (e.g., `24.5-25.5 mm`, `Jayadhar`) |
| `canonical_grade_id` | Mapping | string | Normalised staple/form class (`cotton_medium_staple_anchor`, `groundnut_in_shell_faq`, etc.) |
| `marketing_season` | Policy | string | `KMS 2020-21` .. `KMS 2026-27` |
| `crop_season` | Policy | string | `Kharif` |
| `msp_original_value` | Original | numeric | Exact unscaled source value (`7517`) |
| `msp_original_unit` | Original | string | Verified source unit (`Rs. per quintal`) |
| `msp_inr_per_quintal` | Normalised | numeric | Canonical price in `INR/quintal` |
| `policy_status` | Policy | string | `APPROVED` vs `RECOMMENDED` (only `APPROVED` eligible for forecast features) |
| `geographic_scope` | Policy | string | `ALL_INDIA` (or state name for any verified state-only order) |
| `announcement_date` | Timing | date | Local IST announcement date (`YYYY-MM-DD`) |
| `announced_at` | Timing | datetime | Verified official approval timestamp (`Asia/Kolkata`), if available |
| `published_at` | Timing | datetime | Verified source publication timestamp (`Asia/Kolkata`), e.g. `2026-05-13T15:25:00+05:30` |
| `first_seen_at` | Availability | datetime | Pipeline first acquisition timestamp (`Asia/Kolkata`) |
| `available_at` | Availability | datetime | Point-in-time cutoff timestamp (`available_at <= forecast_as_of`) |
| `availability_basis` | Availability | string | `VERIFIED_OFFICIAL_TIMESTAMP` / `HISTORICAL_ASSUMED_NEXT_DAY_IST` / `RETROSPECTIVE_UNVERIFIED` |
| `effective_from` | Applicability | date | Nullable (`UNVERIFIED` until official circular/order establishes start date) |
| `effective_to` | Applicability | date | Nullable (`UNVERIFIED` until official circular/order establishes end date) |
| `revision_id` | Revision | string | Version identifier (`v1`, corrigendum/order ID) |
| `supersedes_announcement_id` | Revision | string | Nullable reference to superseded `msp_announcement_id` |
| `source_document_url` | Provenance | string | Exact official URL |
| `source_document_sha256` | Provenance | string | SHA-256 digest of immutable raw document |
| `source_record_id` | Provenance | string | PRID / Order No. / row key |
| `ingested_at` | Provenance | datetime | Pipeline ingestion run timestamp |
| `quality_status` | Quality | string | `VALIDATED`, `PENDING_EFFECTIVE_DATES`, or `RETROSPECTIVE_ONLY` |

- **Intended Uniqueness Constraint**: `(source_id, msp_announcement_id, commodity_id, canonical_grade_id, marketing_season, revision_id)`.

---

## 34. Future Optional MSP Features

All features below remain **optional experimental candidates** requiring later controlled ablation on chronological splits with identical evaluation rows:
- **Applicability & Event Indicators**: `msp_applicable` (boolean), `new_msp_announcement_flag` (1 if a new eligible `available_at` occurred in the latest completed week), `days_since_latest_msp_announcement`.
- **Policy Price Levels**: `latest_announced_msp` (INR/quintal), `current_applicable_msp` (only once `effective_from`/`effective_to` verified), `next_season_announced_msp`.
- **Policy Change**: `msp_change_pct = 100 * (current_msp - previous_comparable_msp) / previous_comparable_msp` (only when `previous_comparable_msp > 0` and same commodity/grade).
- **Mandi-vs-MSP Gap Features** (strictly using `eligible_reference_mandi_price` from completed anchor weeks `<= forecast_as_of`, **never** the target week price):
  - `price_msp_gap = eligible_reference_mandi_price - applicable_or_latest_msp`
  - `price_msp_gap_pct = 100 * (eligible_reference_mandi_price - applicable_or_latest_msp) / applicable_or_latest_msp` (only when denominator `> 0`)
  - `mandi_below_msp_flag`
- **Null Preservation**: For Dry Chilli (`NOT_APPLICABLE`), `(Ginned)` Cotton, or unmapped grades, all numerical MSP features remain `null` (never `0`).

---

## 35. Mandi Dataset Integration Strategy

```text
Official MSP announcements (PIB PRIDs + CCI orders + CACP JSON reconciliation)
        |
        v
Immutable raw announcement documents (data/raw/msp/ + SHA-256 manifests)
        |
        v
Verified approved MSP values (INR/quintal) and IST announcement timestamps
        |
        v
Commodity and grade compatibility mapping (Cotton kapas/staple; Groundnut in-shell; Dry Chilli -> NULL)
        |
        v
Marketing-season applicability (separate latest_announced_msp vs effective-period current_applicable_msp)
        |
        v
Point-in-time availability filtering (available_at <= forecast_as_of)
        |
        v
Optional MSP features (null preserved for unsupported/unverified series)
        |
        v
Weekly market-crop-variety forecasting dataset
```

- **Join Safeguards**:
  - Share national MSP rows across eligible Karnataka markets via `(commodity_id, canonical_grade_id)` without duplicating acquisition per mandi.
  - **Never** join solely on calendar year or crop name alone (would cause many-to-many explosions across Cotton staple classes or leak future announcements).
  - Select an MSP record for `current_applicable_msp` **only** when:
    ```text
    commodity_mapping_is_verified
    AND grade_mapping_is_compatible
    AND policy_status_is_approved
    AND available_at <= forecast_as_of
    AND marketing_period_is_applicable
    ```
  - For `latest_announced_msp`, omit `marketing_period_is_applicable` and select the single latest approved revision satisfying `commodity_mapping_is_verified AND grade_mapping_is_compatible AND policy_status_is_approved AND available_at <= forecast_as_of`. If none exists, return `null`.

---

## 36. Manual Downloads Required From the User

**No MSP manual downloads are currently required.** All primary `PIB` announcement pages (`2020-21`..`2026-27`), `CACP /json.json`, and `CCI /hi/msp-prices` + `msp-order-2026-27-english.pdf` are openly accessible via HTTP `GET` without CAPTCHA or login and can be acquired reproducibly in a future authorised ingestion step.

- **Optional Future Downloads (Only if earlier `2020-21`–`2022-23` non-benchmark Cotton staple sub-variety orders are needed later after auditing which Karnataka Cotton varieties actually appear in AGMARKNET CSVs)**:
  - `MSP-OPT-001` (`OPTIONAL_METHODOLOGY_DOWNLOAD`): CACP Kharif Price Policy Reports (`2021-22`–`2026-27` PDFs) from `https://cacp.da.gov.in/Home/kharifreports` (`Kharif Reports` -> click `English` PDF link).
  - `MSP-OPT-002` (`OPTIONAL_ANNOUNCEMENT_ARCHIVE`): CCI `2026-27` Cotton MSP Order PDF (`https://cotcorp.org.in/storage/files/msp-order-2026-27-english.pdf`) and earlier Textile Commissioner Cotton MSP orders if Karnataka `Jayadhar`/`DCH-32` series clear the `104`-week coverage threshold.
- **Core Pipeline Independence**: Primary mandi price (`AGMARKNET`) and weather (`NASA POWER`) dataset creation can continue immediately without MSP downloads.

---

## 37. API Credentials Required From the User

**No MSP API keys, registrations, or `.env` changes are required.**
- `KCCPI_DATA_GOV_IN_API_KEY`: **Do not obtain or configure** for MSP (no MSP resource exists on `data.gov.in` in our audit, and PIB/CACP/CCI are unauthenticated).
- `KCCPI_WEATHER_API_KEY`: Unrelated; never reuse.
- `KCCPI_MSP_API_KEY`: **Do not add** to `.env`, `.env.example`, or `src/kccpi/settings.py`.
- Note: Existing [src/kccpi/settings.py](../../src/kccpi/settings.py) reads process environment variables directly (`os.environ`), not `.env` files automatically.

---

## 38. Raw Data Storage and Naming Plan

Proposed future storage layout (directories **not** created during Step 32; ignored by `.gitignore` when populated locally):

```text
data/
└── raw/
    └── msp/
        ├── official_announcements/   # pib_msp_kharif_2026_27_20260513_prid2260618.html
        ├── historical_tables/        # cacp_msp_2010_11_to_2027_28.json
        ├── commodity_definitions/    # cci_cotton_msp_schedule_2023_26.html, cci_msp_order_2026_27.pdf
        ├── revisions/                # any future official corrigenda
        └── methodology/              # cacp_cost_concepts.pdf, optional kharif report PDFs
```

Preservation rules: store original bytes untouched; never edit raw HTML/JSON/PDF files; record `source_id`, publication title, official URL, retrieval timestamp (`+05:30`), `announcement_date`, `marketing_season`, commodity/grade scope, original/stored filename, format, byte size, SHA-256 checksum, and licence reference in sidecar manifests; never commit `data/raw/` files to Git.

---

## 39. Dataset Acquisition Readiness

- **Approved MSP Values & Announcement Timestamps (`2020-21..2026-27`)**: **`READY`** (`7/7` PIB Kharif HTML announcements + CACP `61 KB` JSON reconciliation verified `HTTP 200`, `0` auth required).
- **Cotton & Groundnut Grade/Form Mapping**: **`CONDITIONALLY_READY`** (requires checking actual downloaded Karnataka AGMARKNET `Variety` & `Grade` distributions to verify `kapas` vs `ginned` and `pod` vs `kernel` coverage, plus extracting `2026-27` / checking `2020-23` Cotton sub-variety orders if `Jayadhar`/`DCH-32` are selected).
- **Core KCCPI Pipeline**: **`UNBLOCKED`** (`CORE_FORECASTING_DEPENDENCY: OPTIONAL`).

---

## 40. Forecast Feature Eligibility

- **`latest_announced_msp` (Groundnut & Benchmark Cotton)**: `CONDITIONALLY_ELIGIBLE_OPTIONAL` (eligible for future ablation experiments once PIB announcements are ingested with verified `available_at <= forecast_as_of` and compatible AGMARKNET `kapas`/`in-shell` variety mapping).
- **`current_applicable_msp`**: `EXCLUDED_PENDING_VERIFICATION` until verified `effective_from`/`effective_to` dates are established from official procurement/marketing-season notifications.
- **Dry Chilli (`Dry Chillies`)**: Permanently `NOT_APPLICABLE` -> `msp_value = null`.
- **CACP `/json.json` Alone**: `EXCLUDED_FOR_PIT_FORECASTING` (`RETROSPECTIVE_ANALYSIS_ONLY`) unless linked to PIB `available_at`.

---

## 41. Risks and Outstanding Questions

1. **Missing `effective_from`/`effective_to` dates in PIB/CACP**: Exact start/end calendar dates of each KMS marketing season (`effective_from`, `effective_to`) for Groundnut and Cotton are not stated in PIB CCEA releases or CACP `/json.json`.
2. **Cotton variety-level sub-schedule coverage (`2020-21`..`2022-23` & `2026-27`)**: CCI `/hi/msp-prices` HTML lists `15` Cotton variety rates for `2023-24..2025-26` (citing Textile Commissioner Order `17 July 2025`), while `2026-27` is in `msp-order-2026-27-english.pdf` (`HEAD 200`, unparsed) and `2020-21..2022-23` Textile Commissioner orders remain unlocated.
3. **AGMARKNET variety/form ambiguity**: Karnataka AGMARKNET `Cotton` includes both `(Ginned)` and `(Unginned)` labels plus generic `Other`/`Local`, and `Groundnut` includes both `With Shell` and `Kernel` varieties alongside cultivar names (`TMV-2`, `JL-24`). Actual Karnataka transaction form must be audited before joining MSP.
4. **CACP reproduction permission wording**: `cacp.da.gov.in/Home/Privacy` mentions emailing for reproduction permission; keeping raw CACP files local and citing PIB (which requires no prior approval) as primary source avoids redistribution friction.
5. **Karnataka state bonus / MIS history**: Whether Karnataka implemented any temporary state-level bonus or dry-chilli MIS during `2021`–`2026` was not exhaustively audited across Karnataka state gazettes (`UNVERIFIED`).

---

## 42. Next Actions

1. Proceed directly with core KCCPI mandi price (`AGMARKNET`) and weather (`NASA POWER`) data auditing/ingestion without blocking on MSP.
2. During the AGMARKNET Karnataka variety/coverage audit, inspect which `Cotton` and `Groundnut` varieties appear in Karnataka mandis (checking `(Unginned)` vs `(Ginned)` and `With Shell` vs `Kernel`) and whether `Dry Chillies` is selected as a pilot crop.
3. In a future authorised MSP ingestion micro-task (only if Cotton or Groundnut is selected and MSP ablation is prioritised), archive the `7` PIB Kharif HTML releases + CACP `/json.json` + CCI `2026-27` PDF locally under `data/raw/msp/`, verify Textile Commissioner orders for any selected non-benchmark Karnataka Cotton varieties (`Jayadhar`, `DCH-32`), and run controlled chronological ablation tests.

---

## 43. Official References

1. **PIB KMS 2020-21 Kharif MSP (`PRID=1628348`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1628348&lang=1` (Accessed `2026-12-09T09:19:12+05:30`).
2. **PIB KMS 2021-22 Kharif MSP (`PRID=1725612`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1725612&lang=1` (Accessed `2026-12-09T09:19:11+05:30`).
3. **PIB KMS 2022-23 Kharif MSP (`PRID=1832174`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1832174&lang=1` (Accessed `2026-12-09T09:17:30+05:30`).
4. **PIB KMS 2023-24 Kharif MSP (`PRID=1930443`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=1930443&lang=1` (Accessed `2026-12-09T09:13:25+05:30`).
5. **PIB KMS 2024-25 Kharif MSP (`PRID=2026697`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2026697&lang=1` (Accessed `2026-12-09T09:13:26+05:30`).
6. **PIB KMS 2025-26 Kharif MSP (`PRID=2131983`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2131983&lang=1` (Accessed `2026-12-09T09:13:29+05:30`).
7. **PIB KMS 2026-27 Kharif MSP (`PRID=2260618`)**: `https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618&lang=1` (Accessed `2026-12-09T09:13:30+05:30`).
8. **PIB Copyright Policy & Terms and Conditions**: `https://www.pib.gov.in/content/102_2_Copyright-Policy.aspx` & `https://www.pib.gov.in/content/101_2_Terms-and-Conditions.aspx` (Accessed `2026-12-09T09:17:33+05:30`).
9. **CACP Official Portal, Crop & Year-wise MSP Table & JSON**: `https://cacp.da.gov.in/Home/MSP` & `https://cacp.da.gov.in/json.json` (Accessed `2026-12-09T09:15:45+05:30`).
10. **CACP Kharif Reports, Mandate, Determinants & Policies**: `https://cacp.da.gov.in/Home/kharifreports`, `/Home/mandate`, `/Home/DeterminantsofMSP`, `/document/cost_concepts.pdf`, `/Home/Privacy`, `/Home/TermsandConditions` (Accessed `2026-12-09T09:13:36–09:15:50+05:30`).
11. **DA&FW Portal & PM-AASHA Revised Guidelines**: `https://agriwelfare.gov.in/` & `https://agriwelfare.gov.in/public/Documents/Revised_PM_AASHA_Guidelines_2024_Eng.pdf` (Accessed `2026-12-09T09:19:00–09:19:55+05:30`).
12. **Cotton Corporation of India (CCI) MSP Prices, Operations, FAQ & 2026-27 Order**: `https://cotcorp.org.in/hi/msp-prices`, `https://cotcorp.org.in/hi/minimum-support-price-operation`, `https://cotcorp.org.in/hi/faq`, `https://cotcorp.org.in/storage/files/msp-order-2026-27-english.pdf` (Accessed `2026-12-09T09:18:10–09:19:55+05:30`).
13. **AGMARKNET 2.0 Filters Metadata**: `https://api.agmarknet.gov.in/v1/daily-price-arrival/filters` (Accessed `2026-12-09T09:20:00+05:30`).
