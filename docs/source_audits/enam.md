# KCCPI e-NAM Secondary Source Audit

## 1. Executive Summary

- **Official resources investigated**: National Agriculture Market (**e-NAM**) portal (`https://enam.gov.in/`), including `Trade Details` (`/dashboard/trade-data`), `Live Price Information` (`/dashboard/live_price`), `ReMS Price Dissemination` (`/dashboard/rems`), `Agmarknet Price Dashboard` (`/dashboard/agmarknet`), `eNAM vs AGMARKNET Price Dashboard` (`/dashboard/Agm_Enam_ctrl`), `e-NAM Mandis` (`/eNam-mandi-status`), `NAM Report` (`/NAMREPORT/faces/infrastructure/SLogin.jsf`), `Live Trade` (`https://www.enam.gov.in/NAMV2/screen-board/index.html`), `FAQs of e-NAM`, and `Privacy Policy`.
- **Machine-access & export outcome**: **`INTERACTIVE_PORTAL_ONLY` / `NO_DOCUMENTED_MACHINE_ACCESS_FOUND`**. No documented public REST API or self-serve API key portal was found on `enam.gov.in`. Neither `/dashboard/trade-data`, `/dashboard/live_price`, nor `/dashboard/rems` provides any CSV, Excel, or PDF data export button. Only `/dashboard/agmarknet` includes an `Export to Excel` control, and that dashboard explicitly mirrors AGMARKNET rather than independent e-NAM transactions.
- **Role & qualification decision**: **`CROSS_CHECK_ONLY`** (applying Scenario A: interactive public price/trading pages exist, while reproducible machine access, Karnataka APMC overlap, and exact units remain unverified without live browser rendering).
- **Required user downloads**: **No e-NAM manual downloads are currently required.** All `30` AGMARKNET primary historical CSVs (`MANDI-001`..`006`) are already acquired locally, and e-NAM public dashboards lack native CSV/Excel exports for e-NAM/ReMS tables. Any future cross-check will use optional browser visual spot-checks or a separately inspected Karnataka ReMS/e-NAM sample only if overlapping markets are established.

---

## 2. Investigation Objective

Evaluate whether official e-NAM (`enam.gov.in`) resources can serve KCCPI as a secondary mandi price cross-check source, supplementary trading-volume indicator (`Commodity Traded` / `Sold(Qty)`), or reproducible supplementary historical dataset for Karnataka cash crops (**Cotton**, **Groundnut**, **Dry Chilli**), without compromising AGMARKNET primary provenance, point-in-time safety, or unit consistency.

---

## 3. Verification Methodology

- **Verification Date & Timezone**: `2026-12-07` between `21:33` and `21:36` `Asia/Kolkata` (`+05:30`).
- **Methods Used**:
  - Web discovery (`search_web`) used strictly to locate candidate official `enam.gov.in` pages before personal verification.
  - Direct bounded HTTP `GET` inspection of official HTML pages, inline UI scripts, form controls, table headers, and policy text via Python `3.11.9` (`requests 2.34.2`).
- **Key Limitations**:
  - **Chrome DevTools MCP unavailable**: `chrome-devtools-mcp` requires Node `>= 20.19.0`, whereas the host has Node `v20.18.0`. Consequently, client-side AJAX/AngularJS dropdown options (live Karnataka APMCs, commodity labels, and populated table rows) could not be rendered interactively in a headless browser.
  - **No reverse engineering**: Internal jQuery/AngularJS `ajax_ctrl` calls embedded in dashboard scripts were observed in page source solely to identify dashboard architecture, and were **not** invoked or treated as a public API (per Step 28 rules).
  - **No authentication / accounts**: No e-NAM stakeholder accounts were created, and login-gated `NAMREPORT` (`SLogin.jsf`) was not entered.

---

## 4. Official Resource Verification Log

| Resource | Official URL | Verified at (`+05:30`) | Method | Access outcome | Evidence |
|---|---|---|---|---|---|
| e-NAM Home | https://enam.gov.in/ | `2026-12-07T21:33:29+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`) | Title `eNam \| Home`; identifies MoAFW + SFAC + links to all dashboards and Privacy Policy |
| Trade Details | https://enam.gov.in/dashboard/trade-data | `2026-12-07T21:33:46+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`, interactive UI only) | Title `e-NAM \| Trade Details`; filters (`State`, `APMC's`, `Commodity`, `From date`, `To date`, `Refresh`); 9 price/traded headers; no CSV/Excel export |
| Live Price Information | https://enam.gov.in/dashboard/live_price | `2026-12-07T21:33:46+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`, interactive UI only) | State-wise and commodity-wise tables defaulting to `2026-12-07`; zero-price exclusion filter; `created_at` formatter; no export button |
| ReMS Price Dissemination | https://enam.gov.in/dashboard/rems | `2026-12-07T21:35:00+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`, interactive UI only) | AngularJS table `#karnatakaGrid`; `From date` (`dd/mm/yy`) only; `Max/Min/Modal Price(Rs.)`, `Sold(Qty)`, `Total Arrival(Qty)`, `Unit`; no export button |
| Agmarknet Price Dashboard | https://enam.gov.in/dashboard/agmarknet | `2026-12-07T21:35:00+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`, AGMARKNET mirror) | Includes `e-NAM or Non e-NAM`, `District`, `Commodity Variety`, `Commodity Arrivals`, and `<button id="excel_export">` (`Export to Excel`) |
| eNAM vs AGMARKNET Dashboard | https://enam.gov.in/dashboard/Agm_Enam_ctrl | `2026-12-07T21:35:00+05:30` | HTTP GET | `UNVERIFIED` (empty shell `200`) | `<title>eNam</title>`, zero form selects, zero table headers |
| Search-discovered `/web/dahsboard/live_price_view` & `/web/surveys_new/trading_details` | https://enam.gov.in/web/dahsboard/live_price_view | `2026-12-07T21:33:30+05:30` | HTTP GET | `UNVERIFIED` (empty shell `200`) | `31,243` B shell `<title>eNam</title>` with no selects or table headers |
| e-NAM Mandis Status | https://enam.gov.in/eNam-mandi-status | `2026-12-07T21:33:46+05:30` | HTTP GET | `VERIFIED_ACCESSIBLE` (`200`, dynamic UI) | Menu shell (`e-NAM Coverage`, `Contact Details`, `Trading Details`); populated client-side |
| NAM Report (MIS) | https://enam.gov.in/NAMREPORT/faces/infrastructure/SLogin.jsf | `2026-12-07T21:35:00+05:30` | HTTP GET | `VERIFIED_AUTHENTICATION_REQUIRED` (`200` portal shell / login route) | Separate JSF reporting subsystem linked as `NAM Report` |
| Live Trade Screen-Board | https://www.enam.gov.in/NAMV2/screen-board/index.html | `2026-12-07T21:34:00+05:30` | HTTP GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` | `SSLCertVerificationError: certificate has expired` |
| Privacy Policy & FAQs | https://enam.gov.in/Privacy-Policy, https://enam.gov.in/resources/FAQs-of-eNam | `2026-12-07T21:35:00+05:30` | HTTP GET | `VERIFIED_DOCUMENTATION_ONLY` (`200`) | Confirms NIC hosting, GoI non-warranty disclaimer, and SFAC/NFCL operating model |

---

## 5. Ownership and Data Provenance

- **Government Department**: **Department of Agriculture, Cooperation & Farmers' Welfare, Ministry of Agriculture and Farmers' Welfare (MoAFW)**, Government of India (`©Copyright 2023 National Agriculture Market Project. All rights reserved`).
- **Lead Implementing Agency**: **Small Farmers' Agribusiness Consortium (SFAC)** operates and maintains e-NAM under MoAFW, with Strategic Partner **NFCL**, as explicitly documented on https://enam.gov.in/ and https://enam.gov.in/resources/FAQs-of-eNam.
- **Platform Mechanism**: e-NAM acts as an electronic trading and auction plug-in across participating State APMC yards.
- **Relationship with AGMARKNET & ReMS**:
  - `/dashboard/agmarknet` on `enam.gov.in` explicitly redistributes AGMARKNET data (`e-NAM or Non e-NAM` flag + `Commodity Variety`), proving those records are **not independent** of AGMARKNET.
  - `/dashboard/rems` (`#karnatakaGrid`) disseminates data from **ReMS (Rashtriya e-Market Services)** alongside e-NAM.
  - Whether native e-NAM `/dashboard/trade-data` and `/dashboard/rems` observations are shared upstream with AGMARKNET Karnataka APMC reports remains **`UNVERIFIED`**. Consequently, statistical independence between e-NAM and AGMARKNET must **not** be assumed.

---

## 6. Available Price and Trading Resources

1. **Trade Details (`https://enam.gov.in/dashboard/trade-data`)**: Primary public price and electronic trading dashboard (`State`, `APMC's`, `Commodity`, `From date`, `To date`, `Min/Modal/Max Price`, `Commodity Traded`, `Unit`, `Date`).
2. **Live Price Information (`https://enam.gov.in/dashboard/live_price`)**: Same-day/recent dual-panel price dashboard (`created_at` timestamp, `Min/Modal/Max Price`, zero-price suppression).
3. **ReMS Price Dissemination (`https://enam.gov.in/dashboard/rems`)**: AngularJS single-date dissemination view containing `<table id="karnatakaGrid">` (`Max/Min/Modal Price(Rs.)`, `Sold(Qty)`, `Total Arrival(Qty)`, `Unit`).
4. **Agmarknet Price Dashboard (`https://enam.gov.in/dashboard/agmarknet`)**: AGMARKNET-sourced comparison dashboard with `Export to Excel` (`not` an independent e-NAM dataset).

---

## 7. Available Fields and Data Dictionary

### A. `enam_market_prices` (`https://enam.gov.in/dashboard/trade-data` & `/live_price`)

| Original field name | Meaning | Data type | Unit | Documented | Observed | Canonical mapping | Limitations |
|---|---|---|---|---|---|---|---|
| `State` | State name | string | N/A | HTML header | No live rows | `state_id` | Populated dynamically in browser JS |
| `APMC's` | Participating APMC mandi | string | N/A | HTML header | No live rows | `market_id` | District column absent |
| `Commodity` | Commodity name | string | N/A | HTML header | No live rows | `commodity_id` | Variety & Grade absent on `/trade-data` |
| `Min Price` | Minimum price (`Price in Rs.`) | numeric | In `Unit` col | HTML header | No live rows | `UNVERIFIED` | Unit unverified on live rows |
| `Modal Price` | Modal price (`Price in Rs.`) | numeric | In `Unit` col | HTML header | No live rows | `modal_price` | Verify electronic-auction vs APMC modal definition |
| `Max Price` | Maximum price (`Price in Rs.`) | numeric | In `Unit` col | HTML header | No live rows | `UNVERIFIED` | Unit unverified on live rows |
| `Commodity Traded` | Platform traded volume | numeric | In `Unit` col | HTML header | No live rows | `UNVERIFIED` | Not equivalent to total mandi arrivals |
| `Unit` | Measurement unit | string | N/A | HTML header | No live rows | `UNVERIFIED` | Exact unit values `UNVERIFIED` |
| `Date` | Trading date (`/live_price` also renders `created_at`) | date | N/A | HTML header / JS | No live rows | `observation_date` | Not a guaranteed publication timestamp |

*Note*: `<!-- Commodity Arrivals -->` is commented out in `/dashboard/trade-data` HTML (`<!-- <th rowspan="2">Commodity Arrivals</th> -->`), so arrivals are **not** shown on `/dashboard/trade-data`.

### B. `enam_rems_prices` (`https://enam.gov.in/dashboard/rems` — `#karnatakaGrid`)

| Original field name | Meaning | Data type | Unit | Documented | Observed | Canonical mapping | Limitations |
|---|---|---|---|---|---|---|---|
| `Commodity` | Commodity label | string | N/A | HTML header | No live rows | `commodity_id` | No `Variety` or `Grade` column |
| `Max Price(Rs.)` | Maximum price in INR | numeric | Per `Unit` | HTML header | No live rows | `UNVERIFIED` | `Unit` string unverified |
| `Min Price(Rs.)` | Minimum price in INR | numeric | Per `Unit` | HTML header | No live rows | `UNVERIFIED` | `Unit` string unverified |
| `Modal Price(Rs.)` | Modal price in INR | numeric | Per `Unit` | HTML header | No live rows | `modal_price` | Same-source overlap with AGMARKNET `UNVERIFIED` |
| `Sold(Qty)` | Platform quantity sold | numeric | Per `Unit` | HTML header | No live rows | `UNVERIFIED` | Not total mandi arrivals |
| `Total Arrival(Qty)` | Total reported arrival qty | numeric | Per `Unit` | HTML header | No live rows | `UNVERIFIED` | Single-date picker only; no CSV export |
| `Unit` | Measurement unit | string | N/A | HTML header | No live rows | `UNVERIFIED` | Unverified live values |

---

## 8. Karnataka Market Coverage

- `/dashboard/trade-data` (`min_max_state`, `min_max_apmc`) and `/dashboard/rems` (`stateId`, `apmcNameId`, plus explicit `<table id="karnatakaGrid">`) both expose `State` and `APMC's` dropdown filters in HTML.
- Because dropdown options load dynamically via browser JavaScript and headless Chrome DevTools could not initialize on Node `v20.18.0`, the exact list of Karnataka APMCs active on e-NAM vs ReMS (and whether Karnataka-wide `-- All --` retrieval works cleanly) remains **`UNVERIFIED`**. No pilot markets are selected here.

---

## 9. Candidate Commodity Availability

- Filter controls `Commodity` (`min_max_commodity`, `commodityId`) exist on `/dashboard/trade-data`, `/dashboard/live_price`, and `/dashboard/rems`.
- Because client-side JS dropdown options were not rendered interactively without DevTools MCP, exact e-NAM/ReMS commodity strings for **Cotton**, **Groundnut**, and **Dry Chilli** (and whether distinct products/grades appear separately) remain **`UNVERIFIED`**. Do not assume label equivalence across portals without inspecting live records.

---

## 10. Price Definitions and Measurement Units

- `/dashboard/trade-data` groups prices under **`Price in Rs.`** (`Min Price`, `Modal Price`, `Max Price`) paired with a **`Unit`** column and **`Commodity Traded`**; `/dashboard/rems` uses **`Max Price(Rs.)`**, **`Min Price(Rs.)`**, **`Modal Price(Rs.)`**, **`Sold(Qty)`**, **`Total Arrival(Qty)`**, and **`Unit`**.
- **Critical semantic safeguards**:
  - e-NAM platform/ReMS auction modal prices may reflect only lots traded electronically on the platform rather than total mandi arrivals, and must **not** be treated as automatically identical to AGMARKNET daily modal prices without overlap verification.
  - `Commodity Traded` / `Sold(Qty)` is **not** equivalent to AGMARKNET `Arrival Quantity` (`Metric Tonnes`).
  - Specific weight units (`Quintal`, `Kg`, `Metric Tonnes`) in live rows remain **`UNVERIFIED`**.

---

## 11. Machine-Access Verification

- **Open API Documentation**: **None found** on `https://enam.gov.in/`. Internal jQuery/AngularJS dashboard endpoints (`Ajax_ctrl/...`, `Liveprice_ctrl/...`) exist only for browser UI rendering and are **not** approved public APIs.
- **Export Buttons Observed**:
  - `/dashboard/trade-data`: **None**
  - `/dashboard/live_price`: **None**
  - `/dashboard/rems`: **None**
  - `/dashboard/agmarknet`: `<button id="excel_export">Export to Excel</button>` (AGMARKNET data mirror, not independent e-NAM data).
- **Authenticated / Broken Endpoints**:
  - `https://enam.gov.in/NAMREPORT/faces/infrastructure/SLogin.jsf`: Stakeholder login portal (`VERIFIED_AUTHENTICATION_REQUIRED`).
  - `https://www.enam.gov.in/NAMV2/screen-board/index.html`: `SSLCertVerificationError: certificate has expired` (`VERIFIED_TEMPORARILY_UNAVAILABLE`).
- **Machine-Access Classification**:
  - `enam_market_prices`: **`INTERACTIVE_PORTAL_ONLY`** and **`NO_DOCUMENTED_MACHINE_ACCESS_FOUND`**.
  - `enam_rems_prices`: **`INTERACTIVE_PORTAL_ONLY`** and **`NO_DOCUMENTED_MACHINE_ACCESS_FOUND`**.

---

## 12. Historical Data Availability

- **Documented history**: `/dashboard/trade-data` exposes `From date` and `To date` controls (with an unused/legacy hidden input `#previous_date = 2021-01-29` in HTML), while `/dashboard/rems` exposes only a single `From date` (`dd/mm/yy`) control and `/dashboard/live_price` defaults to current day (`2026-12-07`).
- **Observed history**: Earliest and latest actually populated Karnataka historical dates, max permitted date span, and series coverage remain **`UNVERIFIED`**. Because `15` Price + `15` Arrival CSVs (`2021-12-07`–`2026-12-06`) from AGMARKNET are already acquired locally, a duplicate 5-year e-NAM bulk retrieval is neither feasible nor needed.

---

## 13. Reproducible Ingestion Assessment

| Criterion | Assessment | Notes |
|---|---|---|
| Official access mechanism | `FAIL / INTERACTIVE_ONLY` | No documented API; no CSV/Excel export on native e-NAM/ReMS dashboards |
| Permitted use | `UNVERIFIED` | Copyright notice (`©Copyright 2023 National Agriculture Market Project. All rights reserved`); no OGD licence |
| Repeatable acquisition | `NOT_VERIFIED` | Requires manual browser rendering; unsuited for reproducible batch pipelines |
| Stable fields & units | `PARTIAL / UNVERIFIED` | HTML columns observed; actual unit strings and variety/grade granularity missing |
| Historical access | `UNVERIFIED` | `/dashboard/rems` lacks a `To date` range; retention unverified |

**Readiness Classification**: **`CROSS_CHECK_ONLY`** (default secondary diagnostic role only; **not** a `REPRODUCIBLE_INGESTION_CANDIDATE`).

---

## 14. Comparison With AGMARKNET/data.gov.in

*Comparison uses only verified findings from [docs/source_audits/mandi_prices.md](mandi_prices.md) and this Step 28 audit:*

| Dimension | AGMARKNET/data.gov.in | e-NAM (`/trade-data`, `/rems`) | Compatibility assessment | Evidence |
|---|---|---|---|---|
| Data owner | DMI, MoAFW (data.gov.in via NIC/MeitY) | SFAC / MoAFW (plus ReMS dissemination) | `POTENTIALLY_COMPATIBLE` | Official portal headers & FAQs |
| Upstream provenance | APMC-reported (data.gov.in mirrors AGMARKNET) | e-NAM auction/ReMS + mirrors AGMARKNET (`/dashboard/agmarknet`) | `UNVERIFIED` (independence unproven) | `enam.gov.in/dashboard/agmarknet` |
| Market identifiers | `State/UT`, `District`, `Market` (`171` KA markets verified) | `State`, `APMC's` (no `District` on `/trade-data`) | `POTENTIALLY_COMPATIBLE` | Verified CSVs vs HTML headers |
| Commodity labels | Exact IDs (`Cotton`, `Groundnut`, `Dry Chillies`) | `Commodity` dropdown (`UNVERIFIED` live list) | `UNVERIFIED` | Filters JSON vs unrendered JS |
| Variety and grade | Both `Variety` and `Grade` in Price CSVs | Absent on `/trade-data` and `/rems` | **`NOT_COMPARABLE`** (granularity mismatch) | Verified Price CSVs vs HTML headers |
| Price definitions | Daily `Min/Max/Modal Price` (`Rs./Quintal`) | `Min/Modal/Max Price` (`Price in Rs.`); auction scope unverified | `POTENTIALLY_COMPATIBLE` | Needs market-level overlap check |
| Currency & Units | INR; explicit `Rs./Quintal` & `Metric Tonnes` | `Rs.` header + separate `Unit` col (`UNVERIFIED`) | `UNVERIFIED` | Verified CSVs vs HTML headers |
| Arrivals vs Traded | `Arrival Quantity` (`Metric Tonnes`, no variety) | `/trade-data`: `Commodity Traded` only; `/rems`: `Sold(Qty)` & `Total Arrival(Qty)` | **`NOT_COMPARABLE`** (`Traded` != `Arrival`) | Commented-out Arrivals vs ReMS cols |
| Historical depth | `2021-12-07`–`2026-12-06` CSVs acquired locally | `UNVERIFIED` (`/rems` single-date only) | `UNVERIFIED` | `30` local CSVs vs JS widgets |
| API / Downloads | AGMARKNET CAPTCHA CSVs (`30` acquired); `data.gov.in` gated/timeout | Interactive HTML only (no native CSV/Excel; no public API) | **`NOT_COMPARABLE`** (AGMARKNET superior) | Official portal code inspection |
| Licensing | AGMARKNET free reproduction w/ attribution; GODL on `data.gov.in` | `©Copyright 2023 National Agriculture Market Project`; no OGD licence | `UNVERIFIED` | `/copyrightpolicy` vs `/Privacy-Policy` |

---

## 15. Secondary Cross-Check Strategy

If comparable Karnataka e-NAM/ReMS observations are later verified in a live browser session, e-NAM may be used strictly for diagnostic cross-checking:
1. Match candidate markets present in both AGMARKNET CSVs and e-NAM/ReMS, matching commodity and `observation_date` (`Asia/Kolkata`). *(Account explicitly for missing `Variety`/`Grade` in e-NAM by comparing against comparable market-commodity-date ranges rather than assuming variety identity.)*
2. Verify price definition, currency (`INR`), and `Unit` parity before comparing; convert units only when mathematically defensible.
3. Compute diagnostic differences without overwriting primary AGMARKNET rows or averaging sources:
   - `absolute_difference = abs(enam_price - primary_price)`
   - `relative_difference_pct = 100 * absolute_difference / primary_price` (only when `primary_price` is finite and strictly positive).
4. Flag discrepancies for human explanation (e.g., e-auction subset vs whole-mandi modal price, variety mix, or reporting cutoff differences) without inventing arbitrary failure thresholds.

---

## 16. Market Arrivals Versus Traded Quantities

- `/dashboard/trade-data` reports **`Commodity Traded`** and explicitly hides **`Commodity Arrivals`** (`<!-- Commodity Arrivals -->`). Platform traded volume measures only electronic trades closed on e-NAM, **not** total daily physical arrivals entering the APMC yard.
- `/dashboard/rems` shows both **`Sold(Qty)`** and **`Total Arrival(Qty)`** in HTML, but neither unit nor Karnataka availability is verified yet. Never merge `Commodity Traded` or `Sold(Qty)` into AGMARKNET `Arrival Quantity`.

---

## 17. Reporting Latency and Point-in-Time Availability

- `/dashboard/trade-data` exposes a `Date` column and `/dashboard/live_price` displays a client-formatted `created_at` string, while `/dashboard/rems` shows a single queried `From date` with no timestamp column.
- Historical observation-level publication timestamps and revision trails are **`UNVERIFIED`** / absent. Never assume historical e-NAM trading dates equal pipeline availability timestamps, never extrapolate AGMARKNET's provisional latency assumptions onto e-NAM, and never feed future e-NAM values into historical backtest features.

---

## 18. Licence and Terms of Use

- **Copyright Notice** (footer on all inspected `enam.gov.in` pages): `©Copyright 2023 National Agriculture Market Project. All rights reserved`.
- **Privacy Policy** (`https://enam.gov.in/Privacy-Policy`): Covers NIC-hosted e-NAM applications; states contents *"may not have any legal sanctity and are for general reference only"* and NIC/GoI disclaim responsibility for accuracy.
- **Missing Policies**: No standalone Terms of Use, API usage policy, or Open Government Data License (GODL) URL exists on `enam.gov.in`. Do **not** assume GODL applies to e-NAM or that public dashboard viewing permits automated scraping.

---

## 19. Manual Download Requirements — User Action Checklist

**No e-NAM manual downloads are currently required.** Native e-NAM/ReMS dashboards (`/dashboard/trade-data`, `/dashboard/live_price`, `/dashboard/rems`) have **no CSV/Excel export controls**, and all `30` primary historical CSVs from AGMARKNET (`MANDI-001`..`006`) are already downloaded locally.

| Download ID | Dataset / View | Crop | Market | Exact date range | Official link | Format | Priority | Action status |
|---|---|---|---|---|---|---|---|---|
| **ENAM-001** | `e-NAM \| Trade Details` / `ReMS Price Dissemination` (Visual cross-check only) | `Cotton` / `Groundnut` / `Dry Chillies` (`UNVERIFIED` live labels) | Karnataka overlapping APMC (`UNVERIFIED` live list) | Optional 4–12 week overlap sample (within `2021-12-07`–`2026-12-06`, e.g., `2026-09-14`–`2026-12-06`) | https://enam.gov.in/dashboard/trade-data & https://enam.gov.in/dashboard/rems | Interactive HTML view only (no CSV/Excel export) | **`NOT_REQUIRED`** (`OPTIONAL_CROSS_CHECK_DOWNLOAD` / spot-check only) | Optional after Step 29+ coverage audit identifies pilot markets |

---

## 20. Step-by-Step Download Instructions

*(No file download is required because native e-NAM/ReMS dashboards lack export buttons. If you later perform an optional interactive visual spot-check on overlapping pilot markets identified during the coverage audit:)*
1. Open https://enam.gov.in/dashboard/trade-data (or https://enam.gov.in/dashboard/rems for Karnataka ReMS dissemination).
2. In **`State`**, check whether **`Karnataka`** appears; if empty/unlisted on `/trade-data`, switch to https://enam.gov.in/dashboard/rems (`UNVERIFIED` in headless mode).
3. Select an overlapping **`APMC's`** yard and candidate **`Commodity`** (`UNVERIFIED` exact label).
4. Choose a target **`From date`** / **`To date`** (on `/trade-data`) or single **`From date`** (on `/rems`) matching a completed week present in `data/raw/agmarknet/mandi_prices/`, and click **`Refresh`**.
5. Compare displayed `Min Price`, `Modal Price`, `Max Price`, `Unit`, and quantities without copying `/dashboard/agmarknet` (which already mirrors AGMARKNET).

---

## 21. Raw File Storage Recommendations

Because e-NAM dashboards provide no native raw CSV/Excel downloads, do **not** create `data/raw/enam/` unless a future authorised step adds a permitted ReMS/e-NAM file export. If any approved manual sample files are saved later, store them immutably under:

```text
data/raw/enam/{mandi_prices,trading_reports}/
```

and record `source_id`, official URL, retrieval timestamp (`+05:30`), filters, date range, SHA-256 checksum, and licence notes in an automated manifest without editing or committing raw data.

---

## 22. Risks and Limitations

1. **No machine-readable API or native CSV/Excel export** on e-NAM/ReMS dashboards (`INTERACTIVE_PORTAL_ONLY`).
2. **Missing `Variety` and `Grade` dimensions** on `/dashboard/trade-data` and `/dashboard/rems`, preventing 1:1 variety-level joins against AGMARKNET Price CSVs.
3. **Host Node version (`v20.18.0`) blocked Chrome DevTools MCP**, leaving dynamic JS dropdown options (`Karnataka` APMCs, `Cotton`/`Groundnut`/`Dry Chillies` labels) and live row values `UNVERIFIED`.
4. **Certificate expiration on `www.enam.gov.in/NAMV2/screen-board/index.html`** (`SSLCertVerificationError`).
5. **Unclear upstream independence** relative to AGMARKNET and ReMS Karnataka feeds.

---

## 23. Final Source Qualification Decision

**Decision: `CROSS_CHECK_ONLY`**

Retain `enam_market_prices` and `enam_rems_prices` strictly as secondary diagnostic cross-check references (`PARTIALLY_VERIFIED` in [config/source_register.yaml](../../config/source_register.yaml)). Do **not** configure e-NAM as an ingestion pipeline or automatic fallback for `agmarknet_mandi_prices`.

---

## 24. Next Actions and Responsibilities

- **Completed by Antigravity (Step 28)**: Inspected official `enam.gov.in` pages, forms, table headers, ReMS dissemination view, AGMARKNET cross-dashboard, Privacy Policy, FAQs, and TLS/login constraints; registered `enam_market_prices` and `enam_rems_prices` in [config/source_register.yaml](../../config/source_register.yaml); authored [docs/source_audits/enam.md](enam.md).
- **User actions**: None required for e-NAM right now (`30` AGMARKNET CSVs are already collected). Optionally upgrade Node.js to `>= 20.19.0 LTS` if automated browser inspection is needed later.
- **Deferred to later tasks**: Step 29 weather source audit (IMD / NASA POWER) and raw-data manifest / Karnataka coverage audit on the `30` local AGMARKNET CSVs.

---

## 25. Official References

1. **e-NAM Portal Home** — `https://enam.gov.in/` (`eNam | Home`, accessed `2026-12-07T21:33:29+05:30`). Supports MoAFW/SFAC ownership, `©Copyright 2023 National Agriculture Market Project`, and dashboard navigation.
2. **e-NAM Trade Details** — `https://enam.gov.in/dashboard/trade-data` (`e-NAM | Trade Details`, accessed `2026-12-07T21:33:46+05:30`). Supports filter controls, price/traded columns, commented-out arrivals, and absence of export controls.
3. **e-NAM Live Price Information** — `https://enam.gov.in/dashboard/live_price` (`e-NAM | Trade Details`, accessed `2026-12-07T21:33:46+05:30`). Supports zero-price exclusion and `created_at` formatting.
4. **e-NAM ReMS Price Dissemination** — `https://enam.gov.in/dashboard/rems` (`e-NAM | Trade Details`, accessed `2026-12-07T21:35:00+05:30`). Supports `#karnatakaGrid`, single `From date` filter, `Sold(Qty)` vs `Total Arrival(Qty)`, and absence of export controls.
5. **e-NAM Agmarknet Price Dashboard** — `https://enam.gov.in/dashboard/agmarknet` (`e-NAM | Agmarknet Price Dashboard`, accessed `2026-12-07T21:35:00+05:30`). Supports AGMARKNET mirror attribution and `Export to Excel` button.
6. **e-NAM FAQs & Privacy Policy** — `https://enam.gov.in/resources/FAQs-of-eNam` and `https://enam.gov.in/Privacy-Policy` (accessed `2026-12-07T21:35:00+05:30`). Supports SFAC operating role, NIC hosting, and non-warranty disclaimer.
7. **e-NAM MIS Login & Live Trade Endpoints** — `https://enam.gov.in/NAMREPORT/faces/infrastructure/SLogin.jsf` and `https://www.enam.gov.in/NAMV2/screen-board/index.html` (accessed `2026-12-07T21:34:00–21:35:00+05:30`). Supports `NAMREPORT` authentication boundary and `Live Trade` expired TLS certificate finding.
