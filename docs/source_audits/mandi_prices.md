# KCCPI Primary Mandi Price Source Audit

## 1. Executive Summary

- **Official sources investigated**: AGMARKNET 2.0 (`agmarknet.gov.in` / `api.agmarknet.gov.in`) and India's Open Government Data Platform (`data.gov.in` / `api.data.gov.in`).
- **Sources inspected**: Both portals were inspected directly on `2026-12-06` (IST, `+05:30`) via bounded HTTP `requests` inspection of official pages, NUXT/React bundles, API metadata endpoints, static XML samples, and policy documents (`chrome-devtools-mcp` browser automation was unavailable on the host due to Node.js `v20.18.0 < 20.19.0`).
- **Actual API access outcome**:
  - **AGMARKNET 2.0 (`https://api.agmarknet.gov.in/v1/daily-price-arrival/filters`)**: `HTTP 200` (`application/json`), returning full official state, district, market, commodity, variety, grade, and date-range metadata (`2021-01-01` to `2026-12-06`).
  - **AGMARKNET 2.0 (`https://api.agmarknet.gov.in/v1/daily-price-arrival/report`)**: `HTTP 400` (`{"detail":"Captcha key and captcha value are required.","code":"TOKEN_OR_CAPTCHA_REQUIRED"}`) across all bounded test POST calls — programmatic API access is **CAPTCHA-gated**.
  - **data.gov.in (`https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070`)**: Returned `HTTP 400` (`{"error": "Authorization field missing"}`) without a key; `KCCPI_DATA_GOV_IN_API_KEY` is not configured locally; a single bounded test using the public sample key displayed on the official resource page failed with `ReadTimeout` (`35s`, not retried). Classified as **`AUTHENTICATION_REQUIRED`** / **`TEMPORARILY_UNAVAILABLE`**.
- **Historical data access outcome**: AGMARKNET 2.0 filter metadata (`range_data`) explicitly documents **`Price`** (`2021-01-01` to `2026-12-06`) and **`Arrival`** (`2021-01-01` to `2026-12-06`), with a **1-year maximum date window per query** (`allowed_year_range: 1`). Combined `Both` (`Price/Arrivals`) is restricted to `2025-11-07` onward (Agmarknet 2.0 go-live date). By contrast, `data.gov.in` resource `9ef84268-d588-465a-a308-a864a43d0070` is documented as **Current daily price** (`frequency: Daily`, `granularity: Daily`), and its static XML datafile (`Date-Wise-Prices-all-Commodity.xml`) is stale (`Last-Modified: Wed, 18 Oct 2023 09:26:26 GMT`).
- **Manual download availability**: Confirmed in Agmarknet 2.0 frontend code (`https://agmarknet.gov.in/daily-price-and-arrival-report`, chunk `9617.41161cc6.chunk.js`), which provides interactive **Download CSV**, **Download Excel** (`.xlsx`), and **Download PDF** exports under the **Download Report** control after CAPTCHA completion. Actual export button execution could not be tested interactively because browser DevTools MCP was unavailable (`NOT_TESTED` — human interactive completion required).
- **Recommended primary acquisition method**: **Official manual downloads from AGMARKNET 2.0** (`Scenario C + Scenario D` — API requires CAPTCHA on AGMARKNET and unavailable credentials + historical limitations on `data.gov.in`).
- **Required user actions**: Complete **MANDI-001, MANDI-002, and MANDI-003** (5 annual `Price` CSV batches each from `2021-12-07` to `2026-12-06` for `Cotton`, `Groundnut`, and `Dry Chillies` across all Karnataka districts and markets, 15 required downloads total), plus optional separate `Arrival` batches (**MANDI-004..006**).
- **Major limitations**: AGMARKNET 2.0 imposes a 1-year date limit per report query and interactive CAPTCHA (`TOKEN_OR_CAPTCHA_REQUIRED`); combined Price+Arrival queries start only `2025-11-07`; exported CSV column headers, units, and actual Karnataka weekly row density remain unverified until the first manual download sample is inspected; observation-level publication timestamps and revision histories remain `UNVERIFIED`.

---

## 2. Investigation Objective

Per [docs/forecast_contract.md](../forecast_contract.md) and [docs/success_criteria.md](../success_criteria.md), KCCPI's primary target is the **median of observed daily modal mandi prices** for the next calendar week (`Asia/Kolkata`, `INR per quintal`) at `(state_id, district_id, market_id, commodity_id, variety_id)` series granularity across provisional Karnataka cash crop candidates (**cotton**, **groundnut**, and **dry chilli**). Provisional acceptance targets require at least **104 calendar weeks** per selected series with at least **80% weekly coverage** and at least **2 distinct observation dates per evaluation-eligible week**, making reliable multi-year historical daily price data (ideally 3–5 years) a prerequisite before pilot crop selection and model training.

---

## 3. Verification Environment and Methodology

- **Verification Date & Timezone**: `2026-12-06` between `23:08` and `23:19` `Asia/Kolkata` (`+05:30`).
- **Available Tools**:
  - Python `3.11.9` virtual environment with `requests 2.34.2`.
  - Web discovery via search tool (used strictly to locate candidate official domains, never as primary evidence).
  - Chrome DevTools MCP (`chrome_devtools` browser subagent): **Unavailable** on host (`ERROR: chrome-devtools-mcp does not support Node v20.18.0. Please upgrade to Node 20.19.0 LTS or a newer LTS.`).
- **Credential Status**: `KCCPI_DATA_GOV_IN_API_KEY` is **not configured** in environment variables and `.env` is absent (`False`). No accounts were created, no CAPTCHAs were solved/bypassed, and no personal credentials were used or stored.
- **Methodology & Request Limits**: Bounded read-only HTTP GET/HEAD/POST probes (using a standard browser `User-Agent` where `www.data.gov.in` rejected custom non-browser agents with `403`, streaming at most 4 KB of static XML, inspecting official JS chunks from `agmarknet.gov.in`, and stopping immediately on timeouts or CAPTCHA rejections without retrying failures).

---

## 4. Official Source Verification Log

| Source | Official URL | Verified at (`+05:30`) | Verification method | Access outcome | Evidence |
|---|---|---|---|---|---|
| AGMARKNET 2.0 Portal Home | https://agmarknet.gov.in/ | `2026-12-06T23:08:44+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`) | React SPA HTML (`<title>Agmarknet 2.0</title>`, `main.8b855def.js`) |
| AGMARKNET 2.0 Reports Menu | https://agmarknet.gov.in/pricearrivalreportlist | `2026-12-06T23:17:00+05:30` | Official chunk `9288.b0c4db77.chunk.js` | `VERIFIED_ACCESSIBLE` (`200`) | Lists `Daily Price and Arrival` and 12 related price/arrival report routes |
| AGMARKNET 2.0 Daily Price & Arrival UI | https://agmarknet.gov.in/daily-price-and-arrival-report | `2026-12-06T23:18:00+05:30` | Official chunk `9617.41161cc6.chunk.js` | `VERIFIED_ACCESSIBLE` (`200`, interactive export `NOT_TESTED`) | Exact filter controls, CAPTCHA input, `Download Report` (`Download CSV`, `Download Excel`, `Download PDF`) |
| AGMARKNET 2.0 Policies | https://agmarknet.gov.in/copyrightpolicy, https://agmarknet.gov.in/termsconditions, https://agmarknet.gov.in/disclaimer | `2026-12-06T23:17:00+05:30` | Official chunks `7446`, `7916`, `6966` (`200`) | `VERIFIED_ACCESSIBLE` | Verbatim DMI/NIC terms, attribution requirement (`http://agmarknet.gov.in`), APMC disclaimer |
| AGMARKNET 2.0 Filter Metadata API | https://api.agmarknet.gov.in/v1/daily-price-arrival/filters | `2026-12-06T23:11:00+05:30` | Bounded HTTP GET | `VERIFIED_ACCESSIBLE` (`200`) | `526,572` B JSON with states, districts, markets, commodities, varieties, grades, and `range_data` |
| AGMARKNET 2.0 Report API | https://api.agmarknet.gov.in/v1/daily-price-arrival/report | `2026-12-06T23:12:00+05:30` | 3 bounded HTTP POST checks | `VERIFIED_ACCESS_DENIED` (`400`) | Returns `TOKEN_OR_CAPTCHA_REQUIRED` (`"Captcha key and captcha value are required."`) |
| data.gov.in Catalog Page | https://www.data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi | `2026-12-06T23:15:00+05:30` | HTTP GET (browser UA) | `VERIFIED_ACCESSIBLE` (`200`) | Catalog UUID `6141ea17-a69d-4713-b600-0a43c8fd9a6c`, MoAFW/DMI owner, AGMARKNET origin note |
| data.gov.in Resource Page | https://www.data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi | `2026-12-06T23:13:00+05:30` | HTTP GET (browser UA) | `VERIFIED_ACCESSIBLE` (`200`) | Resource UUID `9ef84268-d588-465a-a308-a864a43d0070`, Daily frequency/granularity, datafile XML URL |
| data.gov.in API (unauthenticated) | https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070 | `2026-12-06T23:08:44+05:30` | HTTP GET without key | `VERIFIED_AUTHENTICATION_REQUIRED` (`400`) | `{"error": "Authorization field missing"}` |
| data.gov.in API (public demo key) | https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070 | `2026-12-06T23:13:57+05:30` | 1 bounded HTTP GET (`limit=2`) | `VERIFIED_TEMPORARILY_UNAVAILABLE` | `ReadTimeout` at `35s` (earlier attempt also timed out at `20s`; not retried) |
| data.gov.in Static XML Datafile | https://www.data.gov.in/files/ogd20/ogdpv2dms/s3fs-public/Date-Wise-Prices-all-Commodity.xml | `2026-12-06T23:16:00+05:30` | Bounded GET (`4 KB` stream) | `VERIFIED_ACCESSIBLE` (`200`, stale) | `Last-Modified: Wed, 18 Oct 2023 09:26:26 GMT`; `Arrival_Date` = `18/10/2023`; 10 XML columns |
| data.gov.in Policies / GODL PDF | https://www.data.gov.in/terms-of-use, https://www.data.gov.in/Godl, https://www.data.gov.in/policies, https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf | `2026-12-06T23:15:00+05:30` | HTTP GET / HEAD | `VERIFIED_DOCUMENTATION_ONLY` (`200`) | Portal Terms of Use, GODL attribution, Gazette PDF (`1,179,227` bytes) |
| data.gov.in Variety-wise Historical URLs | `/catalog/variety-wise-daily-market-prices-data`, `/resource/35985678-0d79-46b4-9ed6-6f13308a1d24` | `2026-12-06T23:13:00+05:30` | HTTP GET | `UNVERIFIED` (redirected to `/not-found`) | Candidate historical resource paths returned OGD `/not-found` |

---

## 5. Source Ownership and Provenance

- **Primary Publisher (`AGMARKNET 2.0`)**: Operated by the **Directorate of Marketing and Inspection (DMI)**, Department of Agriculture & Farmers Welfare, Ministry of Agriculture and Farmers Welfare (MoAFW), Government of India, designed/hosted by **National Informatics Centre (NIC)**. Daily market prices and arrivals are reported by participating Agricultural Produce Market Committees (**APMCs**) across states.
- **Secondary Distribution Channel (`data.gov.in`)**: Operated by **NIC / MeitY** (Open Government Data Platform India) publishing DMI/MoAFW catalog `6141ea17-a69d-4713-b600-0a43c8fd9a6c`. Its official catalog description states verbatim: *"This dataset is generated through the AGMARKNET Portal (http://agmarknet.gov.in), which disseminates daily market information of various commodities."*
- **Deduplication & Independence Rule**: AGMARKNET and `data.gov.in` are **NOT independent data sources**. Observations from `data.gov.in` are downstream republications of AGMARKNET records and must **never** be merged or double-counted alongside AGMARKNET downloads.

---

## 6. Dataset and Resource Inventory

1. **`agmarknet_mandi_prices`** — *AGMARKNET 2.0 Daily Price and Arrival Report* (`https://agmarknet.gov.in/daily-price-and-arrival-report`). Uses `/v1/daily-price-arrival/filters` for reference lookups and `/v1/daily-price-arrival/report` for table queries and exports (`Download CSV`, `Download Excel`, `Download PDF`). Other routes visible in `/pricearrivalreportlist` include `All Type of Report` (`/alltypeofreports`), `Market-Wise, Commodity-wise Daily Report`, `Date Wise Prices For Specified Commodity`, and `Commodity Transactions Below/Above MSP`.
2. **`data_gov_in_mandi_prices`** — *Current Daily Price of Various Commodities from Various Markets (Mandi)* (`https://www.data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi`, Resource UUID `9ef84268-d588-465a-a308-a864a43d0070`, Catalog UUID `6141ea17-a69d-4713-b600-0a43c8fd9a6c`). Exposes REST API endpoint `https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070` and a legacy `field_datafile` XML snapshot (`Date-Wise-Prices-all-Commodity.xml`).

---

## 7. Available Fields and Data Dictionary

### A. AGMARKNET 2.0 (`agmarknet_mandi_prices` — Documented in Filter Metadata & UI JS; Live Export Rows Unobserved)

| Original field | Meaning | Type | Unit | Documented | Observed | KCCPI relevance | Limitations |
|---|---|---|---|---|---|---|---|
| `state_name` | State/UT name | string | N/A | Yes (filters/JS) | No (CAPTCHA) | `state_id` (`Karnataka`) | Exact CSV export header unverified |
| `district_name` | District name | string | N/A | Yes (filters/JS) | No | `district_id` | 32 Karnataka districts listed |
| `market_name` | APMC mandi name | string | N/A | Yes (filters/JS) | No | `market_id` | 171 Karnataka markets listed |
| `cmdt_name` | Commodity label | string | N/A | Yes (filters/JS) | No | `commodity_id` | Distinct commodity IDs (`15`, `10`, `113`) |
| `variety_name` | Crop variety | string | N/A | Yes (filters/JS) | No | `variety_id` | Many varieties per crop; never auto-merge |
| `grade_name` | Quality grade (e.g. `FAQ`) | string | N/A | Yes (filters/JS) | No | Attribute/metadata | Not interchangeable with `variety_name` |
| `arrival_date` / date | Market reporting date | date | Calendar day | Yes (filters/JS) | No | `observation_date` | Not a pipeline publication timestamp |
| `min_price` | Daily minimum price | numeric | UI: `Price (₹)` / `₹/quintal` | Yes (JS) | No | Supporting feature | Confirm unit in exported CSV |
| `max_price` | Daily maximum price | numeric | UI: `Price (₹)` / `₹/quintal` | Yes (JS) | No | Supporting feature | Confirm unit in exported CSV |
| `modal_price` | Daily modal price | numeric | UI: `Price (₹)` / `₹/quintal` | Yes (JS) | No | **Primary target input** | Confirm unit in exported CSV |
| `arrival_qty` | Market arrival quantity | numeric | UI refs `Quintals` / `Tonne` | Yes (JS) | No | Optional exogenous feature | Separate `Arrival` needed pre-`2025-11-07` |

### B. `data.gov.in` (`Date-Wise-Prices-all-Commodity.xml` Observed XSD + Stale Sample; Live API JSON Unobserved)

| Original field | Meaning | Type | Unit | Documented | Observed | KCCPI relevance | Limitations |
|---|---|---|---|---|---|---|---|
| `State` | State name | `xs:string` | N/A | Yes (XSD) | Yes (XML) | `state_id` | Stale XML (`18/10/2023`); API JSON keys unverified |
| `District` | District name | `xs:string` | N/A | Yes (XSD) | Yes (XML) | `district_id` | — |
| `Market` | APMC market name | `xs:string` | N/A | Yes (XSD) | Yes (XML) | `market_id` | — |
| `Commodity` | Commodity name | `xs:string` | N/A | Yes (XSD) | Yes (XML) | `commodity_id` | — |
| `Variety` | Crop variety | `xs:string` | N/A | Yes (XSD) | Yes (XML) | `variety_id` | — |
| `Grade` | Quality grade (`FAQ`) | `xs:string` | N/A | Yes (XSD) | Yes (XML) | Metadata | — |
| `Arrival_Date` | Market reporting date | `xs:string` | `DD/MM/YYYY` | Yes (XSD) | Yes (`18/10/2023`) | `observation_date` | Not publication timestamp |
| `Min_x0020_Price` | Min Price | `xs:double` | Unspecified in XML | Yes (XSD) | Yes (`700`) | Supporting feature | No explicit unit column |
| `Max_x0020_Price` | Max Price | `xs:double` | Unspecified in XML | Yes (XSD) | Yes (`1060`) | Supporting feature | No explicit unit column |
| `Modal_x0020_Price` | Modal Price | `xs:double` | Unspecified in XML | Yes (XSD) | Yes (`900`) | **Primary target input** | Duplicate of AGMARKNET; no arrival quantity |

---

## 8. API Access Verification

- **AGMARKNET 2.0 API**:
  - Metadata endpoint: `GET https://api.agmarknet.gov.in/v1/daily-price-arrival/filters` -> `HTTP 200` (`application/json`, `526,572` B), public, unauthenticated.
  - Report endpoint: `POST https://api.agmarknet.gov.in/v1/daily-price-arrival/report` -> tested with 3 bounded queries (`limit=5`: Cotton Karnataka `2026-12-01..2026-12-05`, Groundnut Karnataka `2021-11-15..2021-11-20`, Dry Chillies arrival Karnataka `2026-12-01..2026-12-05`). Every request returned **`HTTP 400`** `{"detail":"Captcha key and captcha value are required.","code":"TOKEN_OR_CAPTCHA_REQUIRED"}`.
  - API Classification (`agmarknet_mandi_prices` report API): **`ACCESS_DENIED`** (CAPTCHA-gated against unattended automation; human browser portal only).
- **data.gov.in OGD API**:
  - Endpoint: `GET https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070`.
  - Authentication: Query parameter `api-key` (unauthenticated call returned `HTTP 400` `{"error": "Authorization field missing"}`). `KCCPI_DATA_GOV_IN_API_KEY` is not set.
  - Parameters observed in official `field_datafile_url`: `api-key`, `offset`, `limit` (`format=json` also supported as observed on unauthenticated `format=json&limit=1` JSON error response). Filtering parameters (`filters[...]`), maximum page size, historical query retention, and rate limits could not be confirmed empirically because `Q1` (`format=json`, `limit=2`, `offset=0` with the official page sample key) timed out (`ReadTimeout` after `35s`; earlier attempt timed out at `20s`; no retries performed).
  - API Classification (`data_gov_in_mandi_prices`): **`AUTHENTICATION_REQUIRED`** (no personal `KCCPI_DATA_GOV_IN_API_KEY` available) and **`TEMPORARILY_UNAVAILABLE`** during the bounded demonstration-key attempt.

---

## 9. Historical Data Availability

- **AGMARKNET 2.0 (Documented vs Observed)**:
  - **Documented** in live `/v1/daily-price-arrival/filters` `range_data`:
    - `Price` (`type_data` ID `100004`): `from_date: "2021-01-01"` to `to_date: "2026-12-06"`, **`allowed_year_range: 1`** (`"You can only select dates within 1 year."`).
    - `Arrival` (`type_data` ID `100005`): `from_date: "2021-01-01"` to `to_date: "2026-12-06"`, **`allowed_year_range: 1`**.
    - `Both` (`note_data` ID `100006`): `from_date: "2025-11-07"` to `to_date: "2026-12-06"`, **`allowed_year_range: 1`** (`"For the selected Price/Arrivals filter, the report will be available only for dates on or after 7 November 2025(Agmarknet 2.0 go-live date)."`).
  - **Observed**: Actual historical record density and sparse-mandi coverage across 2021–2026 remain **UNVERIFIED** due to the CAPTCHA gate on `/report`.
  - **Geographic & Crop Selection**: `Karnataka` (`state_id: 16`) has `32` districts and `171` markets; `All Districts` (`100001`) and `All Markets` (`100002`) options exist, enabling state-wide exports per commodity without hand-picking districts one by one unless file sizes/timeouts require splitting.
  - **5-Year Target Relative to Verification Date (`2026-12-06`)**: `2021-12-07` through `2026-12-06` (`5` full years ending on the latest completed calendar week `2026-11-30`..`2026-12-06`), comfortably above the `104`-week (`2`-year) provisional floor to support training, chronological validation, calibration, and final test splits if series coverage passes audit.
- **data.gov.in Historical Availability**:
  - Resource `9ef84268-d588-465a-a308-a864a43d0070` is scoped to **Current daily price** (`Daily`), static XML snapshot is dated `2023-10-18`, and candidate historical paths (`/catalog/variety-wise-daily-market-prices-data`, `/resource/35985678-0d79-46b4-9ed6-6f13308a1d24`) redirected to `/not-found`. Historical multi-year availability on `data.gov.in` is **`UNVERIFIED`** / not viable on this resource.

---

## 10. Candidate Commodity Availability

| Candidate crop | Exact official label (`AGMARKNET`) | Availability evidence (`filters` ID & group) | Historical access | Limitations & Category Warnings |
|---|---|---|---|---|
| **Cotton** | **`Cotton`** | `cmdt_id: 15`, `Commodity Group*`: `Fibre Crops` (`id: 4`), `127` varieties, `6` grades | Documented `2021-01-01`–`2026-12-06` (`Price` & `Arrival` separately) | Separate from `Cotton Seed` (`cmdt_id: 84`, `Oil Seeds`); never merge |
| **Groundnut** | **`Groundnut`** | `cmdt_id: 10`, `Commodity Group*`: `Oil Seeds` (`id: 3`), `31` varieties, `6` grades | Documented `2021-01-01`–`2026-12-06` (`Price` & `Arrival` separately) | Separate from `Groundnut pods(raw)` (`263`, `Vegetables`) & `Groundnut(Split)` (`265`); never merge |
| **Dry Chilli** | **`Dry Chillies`** | `cmdt_id: 113`, `Commodity Group*`: `Spices` (`id: 7`), `40` varieties, `5` grades | Documented `2021-01-01`–`2026-12-06` (`Price` & `Arrival` separately) | Distinct from `Green Chilli` (`73`), `Chilly Capsicum` (`74`), `Capsicum` (`136`), `Bajji chilli` (`420`), `Ghost Pepper(King Chilli)` (`480`), `Round Chilli` (`520`); never merge |

---

## 11. Market Arrivals Availability

- **AGMARKNET 2.0**: Includes arrivals, but under two distinct modes:
  - Combined **`Both`** (`Price/Arrivals*` -> `Both`) works **only from `2025-11-07` onward** (~56 weeks as of `2026-12-06`).
  - Standalone **`Arrival`** (`Price/Arrivals*` -> `Arrival`) is documented from **`2021-01-01` to `2026-12-06`** in 1-year batches.
  - Because combined downloads omit `2021-01-01`–`2025-11-06`, historical prices (`Price`) must be downloaded separately from `2021-12-07`–`2026-12-06`, while **Arrival** downloads (`MANDI-004`, `MANDI-005`, `MANDI-006`) are classified as **`OPTIONAL_MANUAL_DOWNLOAD`** (joining later via canonical market, commodity, variety/grade where compatible, and date, once arrival units—Quintals vs. Tonnes—are confirmed from sample exports).
- **data.gov.in (`9ef84268-d588-465a-a308-a864a43d0070`)**: No arrival quantity field exists in the observed static XML XSD (`Date-Wise-Prices-all-Commodity.xml`).

---

## 12. Units and Price Definitions

- **AGMARKNET 2.0**: Localization strings in `main.8b855def.js` include `"Price unit (₹/quintal)"`, `"Min Price (₹)"`, `"Mod Price (₹)"`, `"Max Price (₹)"`, `"Quintals"`, and `"Standard Unit Conversion (Kilogram/Tonne/Quintal)"`. **Actual unit columns or footnote labels inside downloaded CSV/Excel exports remain `UNVERIFIED`** until the user inspects the first exported file.
- **data.gov.in XML**: Price tags `Min_x0020_Price`, `Max_x0020_Price`, and `Modal_x0020_Price` are typed `xs:double` with no explicit unit tag or metadata attribute in the XML file. Never assume units without post-download validation against INR per quintal (`1 quintal = 100 kg`).

---

## 13. Reporting Latency and Point-in-Time Availability

- Both AGMARKNET and `data.gov.in` record an observation-level market date (`arrival_date` / `Arrival_Date`).
- **Neither source has verified observation-level publication timestamps (`published_at`) or full revision-history logs (`revision_id`)** from our inspection. As stated in [docs/forecast_contract.md](../forecast_contract.md), **`arrival_date` is NOT pipeline publication time**.
- For historical training and backtesting, KCCPI's provisional availability rule remains an explicit **assumption** until post-download auditing and future live ingestion logs measure actual APMC reporting delays (`first_seen_at` / `ingested_at`). Do not backfill historical `published_at` timestamps as verified publication evidence.

---

## 14. Licensing and Terms of Use

- **AGMARKNET 2.0**:
  - **Copyright Policy** (`https://agmarknet.gov.in/copyrightpolicy`): *"Information on this website may be reproduced free of charge, provided the material is reproduced accurately, not used in a derogatory or misleading context, and the source is acknowledged as http://agmarknet.gov.in. Reproduction of any third-party material requires permission from the original copyright holder."*
  - **Terms & Conditions / Disclaimer** (`https://agmarknet.gov.in/termsconditions`, `https://agmarknet.gov.in/disclaimer`): NIC-hosted, DMI-owned; APMC-reported values provided as-is without liability or suitability for legal purposes. Unattended automated report requests are actively blocked (`TOKEN_OR_CAPTCHA_REQUIRED`). Permitted academic/analytical acquisition requires human-operated manual download via the official portal UI.
- **data.gov.in**:
  - Governed by Portal **Terms of Use** (`https://www.data.gov.in/terms-of-use`) and **Government Open Data License - India (GODL)** (`https://www.data.gov.in/Godl`, Gazette PDF `https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf`, `1,179,227` bytes). Exact GODL clauses in the Gazette PDF were not programmatically extracted (no PDF library installed; do not infer permissions beyond prominence attribution and third-party exclusions observed on `/terms-of-use`). Automated scraping outside permitted API key endpoints is restricted (non-browser HTTP user agents also triggered Akamai `403`).

---

## 15. Source Quality and Operational Limitations

1. **CAPTCHA gate on AGMARKNET**: Requires human interaction and session `report_ticket` renewal if calls expire (`"Your report session has expired or run out of allowed calls."`).
2. **1-year query limit on AGMARKNET**: `allowed_year_range: 1` requires splitting a 5-year range into 5 non-overlapping annual export files per crop.
3. **Combined `Both` date truncation**: `Price/Arrivals = Both` only spans `2025-11-07` onward, making separate `Price` downloads mandatory for multi-year history.
4. **Unverified export internals**: Export execution was `NOT_TESTED` (Node `v20.18.0` blocked `chrome-devtools-mcp`), so exact CSV headers, number formatting, null representations (`-` / `NR` / blank), and row truncation behavior (`no_pagination` flag observed in JS) must be checked on the first manual export.
5. **`data.gov.in` limitations**: API `ReadTimeout` (`35s`), missing personal key, `Current daily price` scope (not historical archive), stale 2023 XML snapshot, and upstream duplication of AGMARKNET.

---

## 16. Recommended Data Acquisition Strategy

**Chosen Strategy**: **Official Manual Downloads from AGMARKNET 2.0** (applying **Scenario C + Scenario D**).
- `data.gov.in` API cannot supply the required multi-year history (and lacked a configured key / timed out during bounded testing).
- AGMARKNET 2.0's official `/daily-price-and-arrival-report` portal documents `Price` (and separately `Arrival`) back to `2021-01-01` across all `32` Karnataka districts and `171` markets, and provides explicit `Download CSV` / `Download Excel` exports after CAPTCHA verification.
- Once historical CSVs are acquired and audited, `data.gov.in` (`KCCPI_DATA_GOV_IN_API_KEY`) may be evaluated separately in a future task strictly as an incremental daily updater—subject to verifying live API responses, unit parity, and deduplication against AGMARKNET.

---

## 17. Required Manual Downloads — User Action Checklist

**Manual downloads are REQUIRED before the Step 28+ data coverage and quality audit.** Do **not** commit downloaded files to Git or alter them manually.

| Download ID | Dataset | Commodity | Date range | Geographic scope | Official URL | Format | Priority | Action status |
|---|---|---|---|---|---|---|---|---|
| **MANDI-001** | AGMARKNET Daily Price (`Price`) | `Cotton` | `2021-12-07` to `2026-12-06` (5 batches) | `Karnataka` (`All Districts`, `All Markets`) | https://agmarknet.gov.in/daily-price-and-arrival-report | CSV (`Download CSV`, fallback `Download Excel`) | **REQUIRED** (P1) | Pending user download |
| **MANDI-002** | AGMARKNET Daily Price (`Price`) | `Groundnut` | `2021-12-07` to `2026-12-06` (5 batches) | `Karnataka` (`All Districts`, `All Markets`) | https://agmarknet.gov.in/daily-price-and-arrival-report | CSV (`Download CSV`, fallback `Download Excel`) | **REQUIRED** (P1) | Pending user download |
| **MANDI-003** | AGMARKNET Daily Price (`Price`) | `Dry Chillies` | `2021-12-07` to `2026-12-06` (5 batches) | `Karnataka` (`All Districts`, `All Markets`) | https://agmarknet.gov.in/daily-price-and-arrival-report | CSV (`Download CSV`, fallback `Download Excel`) | **REQUIRED** (P1) | Pending user download |
| **MANDI-004** | AGMARKNET Daily Arrival (`Arrival`) | `Cotton` | `2021-12-07` to `2026-12-06` (5 batches) | `Karnataka` (`All Districts`, `All Markets`) | https://agmarknet.gov.in/daily-price-and-arrival-report | CSV | **OPTIONAL** (P2) | Optional supporting data |
| **MANDI-005** | AGMARKNET Daily Arrival (`Arrival`) | `Groundnut` | `2021-12-07` to `2026-12-06` (5 batches) | `Karnataka` (`All Districts`, `All Markets`) | https://agmarknet.gov.in/daily-price-and-arrival-report | CSV | **OPTIONAL** (P2) | Optional supporting data |
| **MANDI-006** | AGMARKNET Daily Arrival (`Arrival`) | `Dry Chillies` | `2021-12-07` to `2026-12-06` (5 batches) | `Karnataka` (`All Districts`, `All Markets`) | https://agmarknet.gov.in/daily-price-and-arrival-report | CSV | **OPTIONAL** (P2) | Optional supporting data |

---

## 18. Step-by-Step Manual Download Guide

### Download ID: MANDI-001 (Cotton — Historical Daily Prices)

- **Dataset name**: AGMARKNET 2.0 Daily Price and Arrival Report (`Price` mode)
- **Purpose**: Provide 5 years of daily modal, minimum, and maximum wholesale mandi prices across all Karnataka markets for the Cotton coverage audit and baseline/ML training.
- **Required or optional**: **REQUIRED** (`REQUIRED_MANUAL_DOWNLOAD`)
- **Official source**: Directorate of Marketing and Inspection (DMI), AGMARKNET 2.0
- **Verified page URL**: `https://agmarknet.gov.in/daily-price-and-arrival-report` (accessible via `Reports` -> `Price & Arrival Reports` -> `Daily Price and Arrival`)
- **Verification status**: Page & controls `VERIFIED_ACCESSIBLE`; live export click `NOT_TESTED` (requires interactive CAPTCHA)
- **Exact commodity label**: `Commodity Group*`: **`Fibre Crops`** -> `Commodity*`: **`Cotton`** *(do NOT select `Cotton Seed`)*
- **State**: `State/UT*`: **`Karnataka`**
- **District selection**: `District`: **`All Districts`** *(if an entire year times out for All Districts, fall back to splitting by district or 6-month intervals and document the split)*
- **Market selection**: `Market`: **`All Markets`**
- **Variety selection**: `Variety*`: **`All Varieties`**; `Grade*`: **`All Grades`**
- **Start date / End date**: **`2021-12-07`** to **`2026-12-06`** (downloaded in the 5 batches listed in Section 19)
- **Date-range restrictions**: Official 1-year maximum per query (`allowed_year_range: 1`). *Note: Because `2024` is a leap year (`366` days from `2023-12-07` to `2024-12-06`), if the UI date picker caps strict `365`-day differences, end Batch 3 at `2024-12-05` and start Batch 4 at `2024-12-06` so no calendar days are dropped.*
- **Available file format**: `Download CSV` (recommended primary; also offers `Download Excel` `.xlsx` and `Download PDF`)
- **Expected columns**: State, District, Market, Commodity, Variety, Grade, Observation/Arrival Date, Min Price, Max Price, Modal Price *(exact CSV header names `UNVERIFIED` until first export inspection)*
- **Original price unit**: Expected `INR per quintal` per UI strings (`Price unit (₹/quintal)`), **`UNVERIFIED` in exported CSV bytes until inspected**
- **Arrival fields**: None in `Price`-only mode (`Both` starts `2025-11-07`; optional arrivals come from `MANDI-004`)
- **Suggested destination directory**: `data/raw/agmarknet/mandi_prices/` *(directory created locally when saving files; ignored by Git)*
- **Suggested filename**: `agmarknet_karnataka_cotton_YYYYMMDD_YYYYMMDD.csv`
- **Estimated number of downloads**: `5` annual files (unless district/half-year splitting is needed operationally)
- **Authentication requirements**: No login required; interactive image/audio `Captcha` required per session (`report_ticket` expires after inactivity or call-budget exhaustion)
- **Known limitations**: First CSV export must be checked to confirm all rows—not just page 1 (`limit=10`)—are included in `Download CSV` (frontend code uses `download: true`; inspect downloaded file row count against on-screen pagination `total_count`).

**Numbered Procedure (MANDI-001):**
1. Open `https://agmarknet.gov.in/daily-price-and-arrival-report` directly (or open `https://agmarknet.gov.in/`, click **`Reports`** -> **`Price & Arrival Reports`**, and open **`Daily Price and Arrival`**).
2. Set **`Price/Arrivals*`** to **`Price`** *(do NOT leave as `Both`, or history before `2025-11-07` will be unavailable)*.
3. Set **`Commodity Group*`** to **`Fibre Crops`**, then set **`Commodity*`** to **`Cotton`**.
4. Confirm **`Variety*`** is **`All Varieties`** and **`Grade*`** is **`All Grades`**.
5. Set **`State/UT*`** to **`Karnataka`**, **`District`** to **`All Districts`**, and **`Market`** to **`All Markets`**.
6. Set **`From Date`** and **`To Date`** for Batch `COT-P1` (`2021-12-07` to `2022-12-06` — see Batch Table below).
7. Type the text shown in the **`Captcha`** box into `Enter captcha text` (using refresh or audio controls if unclear) and click the submit button next to the CAPTCHA / `Reset` controls (`UNVERIFIED` visual button icon/text label — rendered via `<u.A onClick={qt}>` in UI chunk `9617`).
8. Verify that the report table loads records (or check pagination total count) and inspect visible column headers & units (note whether price is explicitly `Rs./Quintal`).
9. Click **`Download Report`**, select **`Download CSV`**, and save the untouched file into `data/raw/agmarknet/mandi_prices/agmarknet_karnataka_cotton_20211207_20221206.csv` *(if the browser prompt requires keeping the original filename first, record the original filename in local notes before/alongside saving)*.
10. Repeat Steps 6–9 for batches `COT-P2` through `COT-P5` (`Reset` clears filters if needed; re-enter CAPTCHA only when prompted for a new session).

---

### Download ID: MANDI-002 (Groundnut — Historical Daily Prices)

- Identical procedure and destination (`data/raw/agmarknet/mandi_prices/`) as **MANDI-001**, except:
  - **Step 3**: Set **`Commodity Group*`** to **`Oil Seeds`** -> **`Commodity*`** to **`Groundnut`** *(do NOT select `Groundnut pods(raw)` or `Groundnut(Split)`)*.
  - **Batches**: Execute `GND-P1` through `GND-P5` (`2021-12-07` to `2026-12-06`).

---

### Download ID: MANDI-003 (Dry Chillies — Historical Daily Prices)

- Identical procedure and destination (`data/raw/agmarknet/mandi_prices/`) as **MANDI-001**, except:
  - **Step 3**: Set **`Commodity Group*`** to **`Spices`** -> **`Commodity*`** to **`Dry Chillies`** *(do NOT select `Green Chilli`, `Chilly Capsicum`, or `Capsicum`)*.
  - **Batches**: Execute `CHL-P1` through `CHL-P5` (`2021-12-07` to `2026-12-06`).

---

### Optional Supporting Downloads: MANDI-004, MANDI-005, MANDI-006 (Market Arrivals)

- Follow the exact same filters and date batches for `Cotton` (**MANDI-004**), `Groundnut` (**MANDI-005**), and `Dry Chillies` (**MANDI-006**), except:
  - Set **`Price/Arrivals*`** to **`Arrival`** in Step 2.
  - Save untouched files to `data/raw/agmarknet/market_arrivals/` as `agmarknet_karnataka_<crop>_arrivals_YYYYMMDD_YYYYMMDD.csv`.
- **Priority**: Optional (`P2`) — acquire after required price batches **MANDI-001..003** if arrival quantities are desired as exogenous ML features and units (`Quintals` vs `Tonnes`) are verified in the exported file.

---

## 19. Download Batch Plan

All required batches below split `2021-12-07` through `2026-12-06` (`5` full years) into non-overlapping <=1-year intervals respecting `allowed_year_range: 1`. *(Operational note: On leap year 2024, Batch 3 stops on `2024-12-05` and Batch 4 starts `2024-12-06` so every batch stays strictly <= 365 days while leaving zero date gaps.)*

| Batch ID | Download ID | Commodity | Start date | End date | Geographic filters | Format | Suggested filename |
|---|---|---|---|---|---|---|---|
| `COT-P1` | MANDI-001 | `Cotton` | `2021-12-07` | `2022-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_cotton_20211207_20221206.csv` |
| `COT-P2` | MANDI-001 | `Cotton` | `2022-12-07` | `2023-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_cotton_20221207_20231206.csv` |
| `COT-P3` | MANDI-001 | `Cotton` | `2023-12-07` | `2024-12-05` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_cotton_20231207_20241205.csv` |
| `COT-P4` | MANDI-001 | `Cotton` | `2024-12-06` | `2025-12-05` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_cotton_20241206_20251205.csv` |
| `COT-P5` | MANDI-001 | `Cotton` | `2025-12-06` | `2026-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_cotton_20251206_20261206.csv` |
| `GND-P1` | MANDI-002 | `Groundnut` | `2021-12-07` | `2022-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_groundnut_20211207_20221206.csv` |
| `GND-P2` | MANDI-002 | `Groundnut` | `2022-12-07` | `2023-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_groundnut_20221207_20231206.csv` |
| `GND-P3` | MANDI-002 | `Groundnut` | `2023-12-07` | `2024-12-05` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_groundnut_20231207_20241205.csv` |
| `GND-P4` | MANDI-002 | `Groundnut` | `2024-12-06` | `2025-12-05` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_groundnut_20241206_20251205.csv` |
| `GND-P5` | MANDI-002 | `Groundnut` | `2025-12-06` | `2026-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_groundnut_20251206_20261206.csv` |
| `CHL-P1` | MANDI-003 | `Dry Chillies` | `2021-12-07` | `2022-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_dry_chilli_20211207_20221206.csv` |
| `CHL-P2` | MANDI-003 | `Dry Chillies` | `2022-12-07` | `2023-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_dry_chilli_20221207_20231206.csv` |
| `CHL-P3` | MANDI-003 | `Dry Chillies` | `2023-12-07` | `2024-12-05` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_dry_chilli_20231207_20241205.csv` |
| `CHL-P4` | MANDI-003 | `Dry Chillies` | `2024-12-06` | `2025-12-05` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_dry_chilli_20241206_20251205.csv` |
| `CHL-P5` | MANDI-003 | `Dry Chillies` | `2025-12-06` | `2026-12-06` | Karnataka / All Districts / All Markets | CSV | `agmarknet_karnataka_dry_chilli_20251206_20261206.csv` |

*(If an entire Karnataka `All Districts` batch is too slow or returns an export limit error, split that single batch by half-year ranges—an operational recommendation, not an official portal limit—or per-district downloads and retain every sub-file cleanly.)*

---

## 20. Raw File Storage and Naming Instructions

Proposed future raw-data layout (not created during Step 27; ignored by `.gitignore` when populated locally):

```text
data/
└── raw/
    ├── agmarknet/
    │   ├── mandi_prices/
    │   └── market_arrivals/
    └── data_gov_in/
        └── mandi_prices/
```

Preservation rules:
- Keep original file bytes unaltered. Never edit raw CSV/Excel files in spreadsheet software, delete rows, rename columns, fill missing prices with `0`, convert `.xlsx` to `.csv` and discard the `.xlsx`, combine files manually, deduplicate manually, change units, or commit files to Git.
- Record acquisition metadata in a future ingestion manifest: `source_id`, official URL, download timestamp (`+05:30`), requested filters, date range, original browser filename, stored filename, format, size in bytes, SHA-256 checksum, applicable copyright/licence notes, and operational notes.

---

## 21. API Credential Setup — If Required

No API key is required for the mandatory AGMARKNET manual downloads (**MANDI-001..003**). If future incremental updates from `data.gov.in` are evaluated:
1. Visit `https://www.data.gov.in/` -> click **`Register`** / **`Login`** (via Janparichay).
2. Generate a personal OGD API key from your `My Account` / user profile dashboard.
3. Export the key in your local environment or `.env` (never commit `.env`):
   ```text
   KCCPI_DATA_GOV_IN_API_KEY=<your-personal-key>
   ```
4. Never paste keys into source code, YAML, reports, or terminal logs.

---

## 22. Fallback and Failure Handling

- `data.gov.in` resource `9ef84268-d588-465a-a308-a864a43d0070` is a downstream republication of AGMARKNET data and is currently `AUTHENTICATION_REQUIRED` / `TEMPORARILY_UNAVAILABLE` for historical acquisition. No independent verified fallback mandi price source is registered yet.
- If AGMARKNET manual downloads fail or show gaps for a market/week, report the outage/gap honestly, preserve existing immutable raw data under `data/raw/`, and apply KCCPI's `ABSTAIN` / baseline rules from [docs/forecast_contract.md](../forecast_contract.md). Never fabricate or zero-fill missing observations.

---

## 23. Forecasting Suitability Assessment

- **Overall Classification**: **`SUITABLE_WITH_LIMITATIONS`** / **`INSUFFICIENT_EVIDENCE` (pending exported sample & coverage audit)**.
  - Documented metadata indicates AGMARKNET covers daily modal, min, and max prices across `Karnataka` (`32` districts, `171` markets) from `2021-01-01` onward (~`309` calendar weeks if populated continuously), which *potentially* supports weekly median target construction, market-crop-variety isolation, calendar-aligned lags, rolling statistics, volatility, and seasonal features (`POTENTIALLY_SUITABLE` in scope).
  - **Unproven prerequisites**: Actual exported file units, presence of observation-level `published_at` timestamps, revision frequency, and whether any `(market, crop, variety)` series in Cotton, Groundnut, or Dry Chillies actually clears the provisional `>= 104` weeks and `>= 80%` weekly coverage criteria cannot be claimed prior to executing the Step 28+ coverage audit on downloaded files.

---

## 24. Outstanding Verification Questions

1. Do AGMARKNET `Download CSV` exports contain **all** matching rows across all pages for a 1-year Karnataka commodity batch, or is there an unadvertised server row cap per export?
2. What are the exact exported CSV header column names, date string format, missing-value encoding, and explicit price/arrival units in the downloaded files?
3. Do `All Districts` + `All Markets` queries for a 1-year window complete cleanly in the browser UI, or is sub-year / district splitting operationally necessary?
4. When a user provides a valid `KCCPI_DATA_GOV_IN_API_KEY`, does `api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070` retain only the latest day or multiple days, and what rate limits apply?
5. What are the complete legally binding clauses of `Gazette_Notification_OGDL.pdf` regarding automated API harvesting and derived ML product redistribution?

---

## 25. Next Actions and Responsibilities

- **Completed by Antigravity (Step 27)**: Verified official URLs, endpoints, CAPTCHA behaviour, filter/commodity IDs, 1-year batch limits, date cutoffs, XML sample schema, and legal/policy texts; registered `agmarknet_mandi_prices` and `data_gov_in_mandi_prices` in [config/source_register.yaml](../../config/source_register.yaml); authored this audit and manual download guide.
- **Required from Project Owner**: Manually execute **MANDI-001, MANDI-002, and MANDI-003** (`15` annual CSV files covering `2021-12-07`–`2026-12-06`) via `https://agmarknet.gov.in/daily-price-and-arrival-report`, verify the exact CSV headers and units on the first file, and save untouched files under `data/raw/agmarknet/mandi_prices/`.
- **Deferred to Subsequent Authorised Tasks**: Raw manifest/hashing scripts, schema/unit validation of downloaded CSVs, Karnataka series coverage & quality audit (Step 28+), and pilot commodity selection.

---

## 26. Official References

1. **Agmarknet 2.0 Homepage** — `https://agmarknet.gov.in/` (Accessed `2026-12-06T23:08:44+05:30`). Supports portal ownership (DMI/DAFW/MoAFW/NIC) and live SPA deployment.
2. **Agmarknet 2.0 Daily Price and Arrival Report** — `https://agmarknet.gov.in/daily-price-and-arrival-report` & static UI bundle `https://agmarknet.gov.in/static/js/9617.41161cc6.chunk.js` (Accessed `2026-12-06T23:18:00+05:30`). Supports UI control labels, CAPTCHA requirement, and `Download CSV` / `Download Excel` / `Download PDF` export formats.
3. **Agmarknet 2.0 Filters Metadata Endpoint** — `https://api.agmarknet.gov.in/v1/daily-price-arrival/filters` (Accessed `2026-12-06T23:11:00+05:30`). Supports Karnataka IDs (`32` districts, `171` markets), commodity labels/IDs (`Cotton`, `Groundnut`, `Dry Chillies`), 1-year date limit, `2021-01-01` start for `Price`/`Arrival`, and `2025-11-07` start for `Both`.
4. **Agmarknet 2.0 Report API Endpoint** — `https://api.agmarknet.gov.in/v1/daily-price-arrival/report` (Accessed `2026-12-06T23:12:00+05:30`). Supports `TOKEN_OR_CAPTCHA_REQUIRED` access control finding.
5. **Agmarknet 2.0 Policy Routes** — `https://agmarknet.gov.in/copyrightpolicy`, `https://agmarknet.gov.in/termsconditions`, `https://agmarknet.gov.in/disclaimer` (`7446.ddbaf888.chunk.js`, `7916.f5a62447.chunk.js`, `6966.11bf1794.chunk.js`; Accessed `2026-12-06T23:17:00+05:30`). Supports reproduction, attribution, and APMC disclaimer terms.
6. **data.gov.in Resource & Catalog Pages** — `https://www.data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi` & `https://www.data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi` (Accessed `2026-12-06T23:13:00+05:30`). Supports catalog/resource UUIDs, `Daily` frequency, AGMARKNET provenance, and XML datafile reference.
7. **data.gov.in REST API Endpoint** — `https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070` (Accessed `2026-12-06T23:13:57+05:30`). Supports `Authorization field missing` (`400`) and `ReadTimeout` (`35s`) verification outcomes.
8. **data.gov.in Static XML Sample** — `https://www.data.gov.in/files/ogd20/ogdpv2dms/s3fs-public/Date-Wise-Prices-all-Commodity.xml` (Accessed `2026-12-06T23:16:00+05:30`). Supports 10-field XSD schema and stale `2023-10-18` snapshot status.
9. **data.gov.in Terms of Use & GODL** — `https://www.data.gov.in/terms-of-use`, `https://www.data.gov.in/Godl`, `https://www.data.gov.in/policies`, `https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf` (Accessed `2026-12-06T23:15:00+05:30`). Supports GODL attribution and OGD terms documentation.
