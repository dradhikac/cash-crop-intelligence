# KCCPI Karnataka ReMS / UMP Source Audit

## 1. Executive Summary

- **Source role decision**: **`CROSS_CHECK_ONLY`** (default secondary reference role retained).
- **Official resources investigated**: `remsl.in` / `www.remsl.in` corporate/UMP pages, **`https://ka54.remsl.in/UMPeMandi/`** (active HTTPS UMP portal), `https://trader.remsl.in/`, `https://ka.remsl.in/Login/LoginHome.aspx`, Karnataka `krishimaratavahini` URLs, and official **PIB MoAFW Press Release `PRID=1620050`** (`2020-05-01`).
- **TLS & Portal Access Finding**: All five HTTPS URLs on `www.remsl.in` / `remsl.in` failed strict TLS certificate verification (`SSLCertVerificationError: self-signed certificate`), and `https://krishimaratavahini.karnataka.gov.in/` failed TLS (`unable to get local issuer certificate`), while `http://krishimaratavahini.kar.nic.in/reports/Main_Rep.aspx` failed DNS (`getaddrinfo failed`). Plaintext `http://www.remsl.in/index.php/price-d` shows only static placeholder text (`PriceDashboard TUR`) with no live table or export. By contrast, **`https://ka54.remsl.in/UMPeMandi/`** responded `HTTP 200` over **valid verified HTTPS** and hosts the public **`Consolidated Daily Arrivals`** ticker modal alongside stakeholder login.
- **Export status**: **`NO_EXPORT_FOUND`**. Active AngularJS `ui-grid` settings in `NewLoggedInController.js` explicitly disable exports (`enableGridMenu: false`), and no CSV/Excel/PDF dataset export buttons exist on any inspected public ReMS/UMP page.
- **API status**: **`UNVERIFIED` / `NOT_DOCUMENTED`**. No public REST API or researcher-access documentation was found; internal AngularJS `CommonService` backend requests are browser-internal and must not be reverse-engineered.
- **Historical availability**: **`UNVERIFIED`**. The public UMP ticker modal uses a single `todaysDate` input without multi-year batch queries, and `price-d` shows placeholder text only.
- **Data acquisition readiness & required downloads**: **`NOT_REQUIRED` / `PARTIALLY_VERIFIED`**. **No ReMS manual downloads are currently required** (all `30` AGMARKNET primary historical CSVs are already acquired locally, and ReMS exposes no machine-readable export).
- **API credential decision**: **`NOT_REQUIRED`** (API authentication remains `UNVERIFIED` / unestablished; do **not** add `KCCPI_REMS_API_KEY` to `.env`, `.env.example`, or `settings.py`).

---

## 2. Investigation Objective

Determine whether Karnataka **Rashtriya e Market Services Private Limited (ReMSL)** and its **Unified Market Platform (UMP)** provide verifiable, machine-readable, permitted, and semantically compatible daily mandi prices, market arrivals, trading activity, or market reference information for Karnataka cash crops (**Cotton**, **Groundnut**, **Dry Chilli**), or whether ReMS should remain **`CROSS_CHECK_ONLY`**.

---

## 3. Verification Methodology

- **Verification Date & Timezone**: `2026-12-07` between `22:43` and `22:47` `Asia/Kolkata` (`+05:30`).
- **Tools Used**: Bounded Python `3.11.9` (`requests 2.34.2`) HTTP/TLS inspection and `search_web` discovery; Chrome DevTools MCP (`chrome_devtools`) remains unavailable on host (`Node v20.18.0 < 20.19.0`).
- **Security & Integrity Controls**: Strict TLS verification was preserved on HTTPS requests (`verify=False` was never used). Self-signed HTTPS endpoints (`https://www.remsl.in/...`, `https://remsl.in/...`) were recorded honestly as TLS failures, while plaintext `http://` responses on `www.remsl.in` / `remsl.in` were inspected read-only and clearly labelled plaintext HTTP. No accounts were created, no CAPTCHAs were solved, and no private AJAX endpoints were invoked.

---

## 4. Official Resource Verification Log

| Resource | Official URL | Verified at (`+05:30`) | Method | HTTP / TLS outcome | Expected content & decision |
|---|---|---|---|---|---|
| ReMSL Home (HTTPS) | https://www.remsl.in/ | `2026-12-07T22:44:07+05:30` | HTTPS GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` (`SSLCertVerificationError`: self-signed cert) | TLS verification failed |
| ReMSL Price Dashboard (HTTPS) | https://www.remsl.in/index.php/price-d | `2026-12-07T22:44:08+05:30` | HTTPS GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` (self-signed cert) | TLS verification failed |
| ReMSL UMP Markets (HTTPS) | https://remsl.in/index.php/ump-market | `2026-12-07T22:44:08+05:30` | HTTPS GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` (self-signed cert) | TLS verification failed |
| ReMSL Online Markets (HTTPS) | https://www.remsl.in/wordpress/online-market/ | `2026-12-07T22:44:09+05:30` | HTTPS GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` (self-signed cert) | TLS verification failed |
| ReMSL Registration Guidelines (HTTPS) | https://remsl.in/index.php/registration-guideline/registration-guideline | `2026-12-07T22:44:09+05:30` | HTTPS GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` (self-signed cert) | TLS verification failed |
| UMP e-Mandi Portal | https://ka54.remsl.in/UMPeMandi/ | `2026-12-07T22:45:30+05:30` | Verified HTTPS GET | **`VERIFIED_ACCESSIBLE`** (`200`, `33,463` B; trader login + public ticker modal) | `NewLoggedInController.js` verified (`enableGridMenu: false`, 7 columns) |
| Trader & KA Redirects | https://trader.remsl.in/, https://ka.remsl.in/Login/LoginHome.aspx | `2026-12-07T22:44:55+05:30` | Verified HTTPS GET | **`VERIFIED_ACCESSIBLE`** (`200`) | Redirect shells to `/UMPeMandi/` on `ka54.remsl.in` |
| Krishi Marata Vahini | https://krishimaratavahini.karnataka.gov.in/, http://krishimaratavahini.kar.nic.in/reports/Main_Rep.aspx | `2026-12-07T22:44:55+05:30` | HTTPS / HTTP GET | `VERIFIED_TEMPORARILY_UNAVAILABLE` / `UNVERIFIED` | `krishimaratavahini.karnataka.gov.in` failed local issuer TLS; `.kar.nic.in` failed DNS |
| ReMSL Price Page (HTTP) | http://www.remsl.in/index.php/price-d | `2026-12-07T22:44:56+05:30` | Plaintext HTTP GET | `VERIFIED_ACCESSIBLE` (`200`, placeholder only) | Shows `PriceDashboard TUR`; no live data table, filters, or exports |
| ReMSL UMP Markets & District Pages (HTTP) | http://remsl.in/index.php/ump-market | `2026-12-07T22:44:56+05:30` | Plaintext HTTP GET | `VERIFIED_DOCUMENTATION_ONLY` (`200`) | Static Karnataka division & APMC tables (`belgaum-market-details`, `dharwar-market-details`) |
| ReMSL Registration & Privacy (HTTP) | http://remsl.in/index.php/registration-guideline/registration-guideline, http://www.remsl.in/index.php/about-us/privacy-policy | `2026-12-07T22:44:57+05:30` | Plaintext HTTP GET | `VERIFIED_DOCUMENTATION_ONLY` (`200`) | Trader Form 37A licence rules & Privacy Policy referencing Terms of Use |
| PIB e-NAM ↔ UMP Release | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1620050&lang=2&reg=48 | `2026-12-07T22:44:10+05:30` | Verified HTTPS GET | **`VERIFIED_DOCUMENTATION_ONLY`** (`200`) | Confirms 01 May 2020 SSO integration between e-NAM & Karnataka ReMS UMP |

---

## 5. Ownership and Platform Provenance

- **Operator**: **Rashtriya e Market Services Private Limited (ReMSL)** (`No. 16, 2nd Floor, Karnataka State Agricultural Marketing Board Building, 2nd Raj Bhavan Road, Bangalore 560001`), established as a **50:50 joint venture between the Government of Karnataka and NCDEX e-Markets Limited (`NeML`)** (verified on `http://www.remsl.in/` and `https://ka54.remsl.in/UMPeMandi/`).
- **UMP ↔ e-NAM Provenance**: Official **MoAFW PIB Release (`PRID=1620050`, `2020-05-01`)** confirms that Karnataka's UMP (promoted by the Karnataka State Agricultural Marketing Board / ReMS) was integrated with **e-NAM** via a Single-Sign-On framework for inter-state trading (highlighting live Kurnool–Hubli groundnut and maize trades). Step 28 separately verified `https://enam.gov.in/dashboard/rems` (`#karnatakaGrid`), confirming e-NAM disseminates ReMS data downstream. Upstream sharing between Karnataka UMP/ReMS and AGMARKNET Karnataka APMC reports remains `UNVERIFIED`; independence must not be assumed.

---

## 6. Verified Price and Trading Pages

1. **`https://ka54.remsl.in/UMPeMandi/`** (`REMSL({{point}})`, Version `7.0.0.146`): Valid HTTPS trading portal with public footer modal **`Consolidated Daily Arrivals`** (`Local Market` and `Unified Market` tabs, Ticker selector, Market selector, `todaysDate` picker, AngularJS `ui-grid` tables `dailyArrivalsGrid` / `dailyArrivalsGridMKT`) plus authenticated trader/APMC login (`UserId`, `Password`, CAPTCHA).
2. **`http://www.remsl.in/index.php/price-d`** (`Price`, plaintext HTTP): Contains only static `PriceDashboard TUR` text without data rows or export features.
3. **`http://remsl.in/index.php/ump-market`** (`ump market`, plaintext HTTP): Division index (`Bangalore`, `Mysore`, `Belgaum`, `Gulbarga`) linking to static APMC market directory tables (`Market`, `Major Commodities`, `Major Trade days`, `Address`, `Phone`).
4. **`http://www.remsl.in/wordpress/online-market/`** (`Online Markets – rems`, plaintext HTTP): Legacy WordPress map/template (`Copyright©2019`) with placeholder links (`Link 7 Link 8 Link 9`).

---

## 7. Dataset Availability Inventory

| Dataset | Status | Supporting evidence |
|---|---|---|
| **Dataset A — Daily mandi prices** | **`VISIBLE_NOT_DOWNLOADABLE`** (requires interactive browser) | Public `Consolidated Daily Arrivals` modal on `https://ka54.remsl.in/UMPeMandi/` defines `minPrice`, `maxPrice`, `modalPrice`, `uom` (`enableGridMenu: false`); `price-d` shows placeholder text only |
| **Dataset B — Market arrivals** | **`VISIBLE_NOT_DOWNLOADABLE`** (units unverified) | Public modal defines `totalArrival` (`TH_TotalArrivalQtl`) + `uom`; single-date UI only, no CSV export |
| **Dataset C — Trading activity** | **`AUTHENTICATION_REQUIRED`** (partial `Sold` metric `VISIBLE_NOT_DOWNLOADABLE`) | Public grid shows `sold` (`TH_SOLD`), while full lot-level / bid / transaction / trade-value reports reside behind UMP trader/APMC login (`Form 37A` licence) |
| **Dataset D — Market reference information** | **`PARTIALLY_AVAILABLE`** (`VISIBLE_NOT_DOWNLOADABLE`) | Static HTML tables on `http://remsl.in/index.php/ump-market` district pages give market names, major commodities, trade days, addresses, phones (plaintext HTTP, `©2016`; no coordinates or official machine IDs exported) |
| **Dataset E — Source availability metadata** | **`UNVERIFIED`** / **`UNSUITABLE`** | No observation publication timestamp, revision timestamp, historical revision trail, or documented reporting delay exists |

---

## 8. Source Field Dictionary

### A. `rems_public_prices` (`https://ka54.remsl.in/UMPeMandi/` — Observed in `NewLoggedInController.js` `columnDefs`)

| Original field | Meaning | Data type | Original unit | Observed | Documented | Exported | Proposed canonical mapping | Limitation |
|---|---|---|---|---|---|---|---|---|
| `commodity` | Commodity label | string | N/A | JS `columnDefs` | JS UI | No | `commodity_id` | No `Variety` or `Grade` columns |
| `uom` | Unit of measurement | string | N/A | JS `columnDefs` | JS UI | No | `UNVERIFIED` | Live unit strings unobserved |
| `totalArrival` | Total arrival qty (`TH_TotalArrivalQtl`) | numeric | Per `uom` | JS `columnDefs` | JS UI | No | `UNVERIFIED` | Confirm unit vs AGMARKNET `Metric Tonnes` |
| `sold` | Platform quantity sold (`TH_SOLD`) | numeric | Per `uom` | JS `columnDefs` | JS UI | No | `UNVERIFIED` | Platform sold qty != total mandi arrivals |
| `minPrice` | Minimum price (`TH_MINPRICE`) | numeric | Per `uom` | JS `columnDefs` | JS UI | No | `UNVERIFIED` | Unit/currency unobserved in live rows |
| `maxPrice` | Maximum price (`TH_MaxPrice`) | numeric | Per `uom` | JS `columnDefs` | JS UI | No | `UNVERIFIED` | Unit/currency unobserved in live rows |
| `modalPrice` | Modal price (`TH_ModelPrice`) | numeric | Per `uom` | JS `columnDefs` | JS UI | No | `modal_price` | Auction vs APMC modal price comparability `UNVERIFIED` |

*(Plus `consolidatedDailyArrivals.marketDate` and `marketCodeDesc` market selector in controller UI.)*

### B. `rems_market_reference` (`http://remsl.in/index.php/ump-market` district HTML tables)

| Original field | Meaning | Data type | Original unit | Observed | Documented | Exported | Proposed canonical mapping | Limitation |
|---|---|---|---|---|---|---|---|---|
| `Market` | APMC market name | string | N/A | Yes (HTTP HTML) | HTML table | No | `market_id` | Spelling differs from AGMARKNET (`Hubli` vs `APMC Hubballi`) |
| `Major Commodities` | Major crops traded | string | N/A | Yes (HTTP HTML) | HTML table | No | `UNVERIFIED` | Comma text (`Dry Chilly` vs `Dry Chillies`), not exhaustive |
| `Major Trade days` | Scheduled market days | string | N/A | Yes (HTTP HTML) | HTML table | No | `UNVERIFIED` | Static HTML (`©2016`), currency unverified |
| `Address` / `Phone` | APMC yard contact info | string | N/A | Yes (HTTP HTML) | HTML table | No | `UNVERIFIED` | Reference only |

---

## 9. Karnataka Market Coverage

- `http://remsl.in/index.php/ump-market` lists **4 Karnataka administrative divisions**: Bangalore (`9` districts listed), Mysore (`7`), Belgaum (`7`), and Gulbarga (`6`).
- Inspected Belagavi (`belgaum-market-details`: Bailahongal, Gokak, Athani, Kudachi, Nandagada, Nippani) and Dharwad (`dharwar-market-details`: Dharwad, Annigeri, Hubli, Kalaghatagi, Kundagola) district tables list specific APMCs and trade days.
- On `https://ka54.remsl.in/UMPeMandi/`, `marketCodeDesc` and `ParentMarketCode` populate client-side; `Variety` and `Grade` filters are **absent** from the public Consolidated Daily Arrivals modal, and multi-date range filtering (`To date`) is **absent**.

---

## 10. Candidate Commodity Availability

| Candidate crop | Exact ReMS label | Market availability | Price availability | Arrival availability | Trading availability | Historical availability |
|---|---|---|---|---|---|---|
| **Cotton** | Static directory: `Cotton`; Ticker UI: `UNVERIFIED` | Listed in Dharwad, Annigeri, Hubli, Kalaghatagi, Kundagola, Bailahongal, Gokak | `VISIBLE_NOT_DOWNLOADABLE` (ticker schema; live rows `UNVERIFIED`) | `VISIBLE_NOT_DOWNLOADABLE` (`totalArrival`; live `UNVERIFIED`) | `sold` public; full trading `AUTHENTICATION_REQUIRED` | **`UNVERIFIED`** |
| **Groundnut** | Static directory: `Groundnut`; PIB: `groundnuts`; Ticker UI: `UNVERIFIED` | Listed in Hubli, Kundagola, Athani (plus Hubli in PIB `PRID=1620050`) | `VISIBLE_NOT_DOWNLOADABLE` (live rows `UNVERIFIED`) | `VISIBLE_NOT_DOWNLOADABLE` (live `UNVERIFIED`) | `sold` public; full trading `AUTHENTICATION_REQUIRED` | **`UNVERIFIED`** |
| **Dry Chilli** | Static directory: `Dry Chilly`; Ticker UI: `UNVERIFIED` | Listed in Hubli (`dharwar-market-details`) | `VISIBLE_NOT_DOWNLOADABLE` (live rows `UNVERIFIED`) | `VISIBLE_NOT_DOWNLOADABLE` (live `UNVERIFIED`) | `sold` public; full trading `AUTHENTICATION_REQUIRED` | **`UNVERIFIED`** |

---

## 11. Verified Export Facilities

- **Classification**: **`NO_EXPORT_FOUND`** across all public ReMS/UMP pages inspected:
  - `https://ka54.remsl.in/UMPeMandi/`: Controller `NewLoggedInController.js` explicitly configures `enableGridMenu: false` on both `$scope.dailyArrivalsGrid` and `$scope.dailyArrivalsGridMKT` and omits `uiGridExporter`, CSV, and Excel export modules.
  - `http://www.remsl.in/index.php/price-d` and `http://remsl.in/index.php/ump-market`: No export or download dataset controls exist (`PriceDashboard TUR` static text / static HTML tables).
  - PDF documents linked under `Reports` (`FORM37A.pdf`, `Bankguarantee.pdf`, `UnifiedTraderLicense.pdf`) are administrative guidelines/forms, not market datasets.
- **Sample file inspection**: **No downloadable file existed to test or inspect.**

---

## 12. API and Machine-Access Verification

- **Classification**: **`UNVERIFIED` / `NOT_DOCUMENTED`**.
- **Findings**: Neither `remsl.in` nor `ka54.remsl.in/UMPeMandi/` publishes a public REST API specification, OpenAPI doc, developer portal, bulk CSV/JSON feed, or researcher API program. No bounded API tests could be executed because no official API endpoint is documented (internal AngularJS `CommonService` calls were intentionally not invoked or treated as a public API).

---

## 13. API Credential Requirements

- **Credential Decision**: **`NOT_REQUIRED`** (while official ReMS API-key authentication remains **`UNVERIFIED`** / not demonstrated).
- **Answers to the mandatory credential questions**:
  1. **Do I need a ReMS API key?** No — no public ReMS API exists, and ReMS remains `CROSS_CHECK_ONLY`.
  2. **Where do I obtain it?** Not applicable (no API portal exists; institutional inquiries go to `contact@remsl.in` / `+080-22864833`, `+080-22864844`; trader logins require Form 37A APMC licensing, which should **not** be obtained merely for analytical data collection).
  3. **Is registration required?** Only for licensed traders/APMC officials trading on UMP (`Form 37A`), not for KCCPI's current scope.
  4. **Is access free or paid?** Official UMP trader licence costs `Rs. 200/year` + `Rs. 1,000` bank guarantee on `Rs. 100` stamp paper per `registration-guideline`, which applies to commercial trading, not analytical API access; analytical API pricing is `UNVERIFIED` (`NOT_DOCUMENTED`).
  5. **What exact environment variable should I use?** **None — do not add `KCCPI_REMS_API_KEY`.** Existing settings define only `KCCPI_DATA_GOV_IN_API_KEY=` and `KCCPI_WEATHER_API_KEY=` ([.env.example](../../.env.example)).
  6. **Should I put anything in `.env` now?** **No.**
  7. **Will the current `settings.py` load `.env` automatically?** **No** — [src/kccpi/settings.py](../../src/kccpi/settings.py) reads process environment variables (`os.environ`) directly and does not auto-load `.env`.
  8. **Is a future settings implementation task required?** Not unless an official permitted ReMS API credential mechanism is verified in a future task.
  9. **Can I continue dataset creation without this credential?** **Yes** — all `30` primary AGMARKNET historical CSVs (`2021-12-07`–`2026-12-06`) are already downloaded locally.

---

## 14. Environment Configuration Requirements

- Verified via `git check-ignore --no-index -q`:
  - `.env` -> exit code `0` (**ignored** by `.gitignore`).
  - `.env.example` -> exit code `1` (**tracked**, not ignored).
- Verified [src/kccpi/settings.py](../../src/kccpi/settings.py) defines only `data_gov_in_api_key` (`KCCPI_DATA_GOV_IN_API_KEY`) and `weather_api_key` (`KCCPI_WEATHER_API_KEY`), reads `os.environ` directly without loading `.env`, and has not been modified.

---

## 15. Historical Data Availability

- **`DOCUMENTED_HISTORY`**: **`UNVERIFIED`**.
- **`OBSERVED_HISTORY`**: **`UNVERIFIED`** (`Consolidated Daily Arrivals` displays a single `todaysDate` input without multi-date range export; `price-d` shows placeholder text).
- **`COMPLETE_COVERAGE`**: **`UNVERIFIED`** (not established as a multi-year historical data source).

---

## 16. Sample Data Inspection and Quality Findings

- **Classification**: **`NOT_RUN`** — no downloadable ReMS/UMP sample export or API response exists without login/reverse-engineering, and browser DevTools execution was blocked on Node `v20.18.0`. No data-quality numbers are fabricated.

---

## 17. Price and Quantity Definitions

- **Prices (`minPrice`, `maxPrice`, `modalPrice`)**: Represent UMP e-auction / market prices paired with `uom`, but whether `modalPrice` reflects only UMP auction lots or whole-mandi transactions (and how it compares numerically to AGMARKNET daily modal prices) remains **`UNVERIFIED`**. Never treat UMP winning bids, average prices, or transaction prices as automatically equivalent to AGMARKNET modal prices.
- **Quantities (`totalArrival` vs `sold`)**: Kept strictly separate in `columnDefs` (`TH_TotalArrivalQtl` vs `TH_SOLD`). Platform `sold` quantity is **not** total physical market arrivals; `totalArrival` unit compatibility with AGMARKNET `Metric Tonnes` remains **`UNVERIFIED`**.

---

## 18. Comparison With AGMARKNET and e-NAM

*Evidence sourced strictly from [docs/source_audits/mandi_prices.md](mandi_prices.md), [docs/source_audits/enam.md](enam.md), and this Step 29 audit:*

| Dimension | AGMARKNET / data.gov.in | e-NAM | ReMS / UMP | Compatibility | Evidence |
|---|---|---|---|---|---|
| Ownership | DMI, MoAFW (data.gov.in via NIC/MeitY) | SFAC / MoAFW | ReMSL (50% Govt. of Karnataka / 50% NeML) | `POTENTIALLY_COMPATIBLE` | Official sites & PIB `PRID=1620050` |
| Provenance & independence | APMC-reported (data.gov.in mirrors AGMARKNET) | e-NAM auction + `/dashboard/agmarknet` + `/dashboard/rems` | UMP platform; SSO-integrated with e-NAM (`2020-05-01`) | `UNVERIFIED` (not independent) | PIB `1620050`; `enam.gov.in/dashboard/rems` |
| Market identifiers | `District` + `Market` (`32` districts, `171` KA markets) | `State`, `APMC's` (no `District` on `/trade-data`) | `marketCodeDesc` + static HTML `Market` (`Hubli` vs `APMC Hubballi`) | `POTENTIALLY_COMPATIBLE` (needs crosswalk) | District HTML tables vs AGMARKNET CSVs |
| Commodity labels | Exact (`Cotton`, `Groundnut`, `Dry Chillies`) | Dropdown (`UNVERIFIED` live list) | Static (`Cotton`, `Groundnut`, `Dry Chilly`); ticker `UNVERIFIED` | `POTENTIALLY_COMPATIBLE` | Label normalisation required |
| Variety and grade | Both `Variety` and `Grade` in Price CSVs | Absent on `/trade-data` & `/rems` | Absent in `dailyArrivalsGrid` `columnDefs` | **`NOT_COMPARABLE`** | Price CSVs vs JS `columnDefs` |
| Price definitions & units | Daily `Min/Max/Modal Price`, explicit `Rs./Quintal` | `Min/Modal/Max Price` + `Unit` (`UNVERIFIED`) | `minPrice/maxPrice/modalPrice` + `uom` (`UNVERIFIED`) | `UNVERIFIED` | Needs overlap sample |
| Arrivals vs Trading | Separate `Arrival Quantity` (`Metric Tonnes`, no variety) | `/trade-data`: `Commodity Traded`; `/rems`: `Sold(Qty)` & `Total Arrival(Qty)` | `totalArrival` & `sold` in `columnDefs` (`uom` `UNVERIFIED`) | **`NOT_COMPARABLE`** (`sold` != `Arrival`) | JS `columnDefs` vs Arrival CSVs |
| Historical coverage | `2021-12-07`–`2026-12-06` (`30` CSVs acquired) | `UNVERIFIED` (`/rems` single date) | `UNVERIFIED` (`todaysDate` single-date modal) | **`NOT_COMPARABLE`** | `30` local CSVs vs single-date UI |
| Machine access & exports | AGMARKNET CAPTCHA CSVs (`30` downloaded); `data.gov.in` gated/timeout | No native export on e-NAM/ReMS pages; no public API | `enableGridMenu: false` (`NO_EXPORT_FOUND`); API `UNVERIFIED` | **`NOT_COMPARABLE`** (AGMARKNET primary) | JS source inspection |
| Licensing | AGMARKNET free w/ attribution; GODL on `data.gov.in` | `©Copyright 2023`; Privacy Policy only | `Copyright©2016/2019`; Terms URL unverified | `UNVERIFIED` | Official policy pages |

---

## 19. Proposed Dataset Integration Strategy

| Dataset | Verified access | Required fields | Proposed role | Join keys | Unit compatibility | Availability constraints | Integration decision |
|---|---|---|---|---|---|---|---|
| `rems_public_prices` (`ka54.remsl.in/UMPeMandi/`) | Interactive modal only (`NO_EXPORT_FOUND`) | `commodity`, `uom`, `modalPrice`, `marketDate` | `SECONDARY_PRICE_CROSS_CHECK` | Mapped `market_id`, `commodity_id`, `observation_date` (no `Variety`/`Grade` — 1:many risk vs AGMARKNET variety rows) | `UNVERIFIED` | Single-date UI; no `published_at`; no API | **`EXCLUDED_PENDING_VERIFICATION`** (visual `CROSS_CHECK_ONLY`) |
| `rems_public_prices` arrivals (`totalArrival`) | Interactive modal only (`NO_EXPORT_FOUND`) | `commodity`, `uom`, `totalArrival`, `marketDate` | `ARRIVAL_FEATURE_CANDIDATE` | `market_id`, `commodity_id`, `observation_date` | `UNVERIFIED` (`TH_TotalArrivalQtl` vs `Metric Tonnes`) | Single-date UI; unverified coverage | **`EXCLUDED_PENDING_VERIFICATION`** |
| UMP trading details (`sold`, lots, bids) | `sold` UI only; lot/bids `AUTHENTICATION_REQUIRED` | Trade value, lots, transactions | `TRADING_ACTIVITY_FEATURE_CANDIDATE` | `market_id`, `commodity_id`, `observation_date` | `UNVERIFIED` | Authenticated portal / no export | **`EXCLUDED_PENDING_VERIFICATION`** |
| `rems_market_reference` (`ump-market`) | Plaintext HTTP static HTML | `Market`, `Major Commodities`, `Major Trade days` | `MARKET_REFERENCE_INFORMATION` | Fuzzy/curated `market_id` crosswalk (market names are not globally unique) | N/A | Static CMS (`©2016`); self-signed HTTPS | **`RETROSPECTIVE_ANALYSIS_ONLY`** |

*Join risk warning*: Because ReMS ticker columns omit `Variety` and `Grade` while AGMARKNET Price CSVs report at `Market × Commodity × Variety × Grade × Date`, joining ReMS directly onto AGMARKNET without aggregating or matching compatible definitions risks **1:many fan-out** and mixed varieties. Never average sources, overwrite AGMARKNET rows, or register ReMS as a fallback.

---

## 20. Point-in-Time Availability and Leakage Risks

ReMS/UMP provides **no verified observation-level `published_at` timestamp, `revision_id`, historical revision log, or documented reporting delay** (`publication_timestamp_available: false`). Treating UMP trade dates as guaranteed real-time pipeline availability timestamps—or retroactively importing revised/late entries without `first_seen_at`/`ingested_at` gating—would introduce temporal leakage under [docs/forecast_contract.md](../forecast_contract.md). All ReMS references remain restricted to retrospective diagnostic cross-checking.

---

## 21. Licensing and Terms of Use

- **ReMSL Copyright Notices**: `Copyright©2016 REMS Pvt.Ltd. All rights reserved.` (`remsl.in` CMS) and `Copyright©2019 REMS Pvt.Ltd. All rights reserved` (`wordpress`).
- **Privacy Policy** (`http://www.remsl.in/index.php/about-us/privacy-policy`, `HTTP 200` plaintext): States *"Your use of ReMSL Services are subject to this Privacy Policy and the Terms of Use"*, while **no standalone public Terms of Use URL or Open Data Licence (GODL)** was located. Automated scraping and redistribution permissions remain **`UNVERIFIED`**; `data.gov.in` GODL terms do not apply.

---

## 22. Manual Downloads Required From the User

**No ReMS manual downloads are currently required.** Neither `https://ka54.remsl.in/UMPeMandi/` (`enableGridMenu: false`) nor `http://www.remsl.in/index.php/price-d` provides CSV/Excel exports (`NO_EXPORT_FOUND`), trading portals require Form 37A trader licensing, and all `30` AGMARKNET primary historical files (`2021-12-07`–`2026-12-06`) are already acquired locally.

---

## 23. Exact Download Instructions

No file download procedure exists to execute because **no genuine machine-readable dataset export was found** on ReMS/UMP public pages. If you later wish to visually spot-check a single day's Karnataka APMC modal price (optional cross-check only, no file saved):
1. Open https://ka54.remsl.in/UMPeMandi/ in a modern browser (valid HTTPS).
2. Under **`Reports & links`**, click **`Consolidated Daily Arrivals`**.
3. Switch between **`Local Market`** / **`Unified Market`** (`LB_LocalMarket` / `LB_UnifiedMarket` — *exact rendered label & data population UNVERIFIED without headless Chrome DevTools MCP*).
4. Select a Karnataka APMC from the market dropdown and enter a single target date in **`todaysDate`**.
5. Compare visible `Commodity`, `UOM`, `Total Arrival`, `Sold`, `Min Price`, `Max Price`, and `Modal Price` manually without assuming independence from AGMARKNET.

---

## 24. Raw Data Storage and Naming Plan

Do **not** create `data/raw/rems/` during Step 29. Only if an authorised future step acquires approved ReMS files (never from unauthorised scraping), store untouched files under:

```text
data/raw/rems/{mandi_prices,market_arrivals,trading_reports,market_reference}/
```

following `rems_karnataka_<crop>_<type>_YYYYMMDD_YYYYMMDD.<ext>` and recording `source_id`, URL, timestamp (`+05:30`), filters, date range, original/stored filenames, size, SHA-256 hash, and licence notes without editing or committing raw data.

---

## 25. Risks and Outstanding Verification Questions

1. Why do `https://www.remsl.in/` and `https://remsl.in/` present a self-signed TLS certificate (`ka54.remsl.in` and `trader.remsl.in` have valid certificates), and are Karnataka price dashboards migrating away from `price-d`?
2. What live market codes, commodities, `UOM` strings, and historical date limits appear inside `#dailyArrivalsModal` on `https://ka54.remsl.in/UMPeMandi/` when operated interactively in Chrome?
3. Does ReMSL offer an institutional/academic data feed upon formal request to `contact@remsl.in`, and under what exact Terms of Use?
4. To what extent do Karnataka UMP/ReMS records duplicate or differ numerically from Karnataka APMC rows in `data/raw/agmarknet/mandi_prices/`?

---

## 26. Final Source Qualification Decision

**Decision: `CROSS_CHECK_ONLY`**

Public pages confirm ReMS/UMP (`ka54.remsl.in/UMPeMandi/`) exposes a public single-date modal schema and static Karnataka market directories (`remsl.in`), while **`NO_EXPORT_FOUND`** and **`API UNVERIFIED`** prevent automated or reproducible batch acquisition.

---

## 27. Data Acquisition Readiness

**Audit Status:** `SOURCE_AUDIT_COMPLETE` | **ReMS Acquisition Status:** `NOT_REQUIRED` / `PARTIALLY_VERIFIED` *(Primary historical acquisition is already satisfied locally by the `30` AGMARKNET CSVs; ReMS adds no required pipeline download.)*

| Dataset | Access verified | Export/API verified | History verified | Units verified | Licence established | User action | Readiness |
|---|---|---|---|---|---|---|---|
| Daily mandi prices (`rems_public_prices`) | `PARTIAL` (valid HTTPS portal; live modal rows `UNVERIFIED`) | `NO` (`NO_EXPORT_FOUND`; API `UNVERIFIED`) | `NO` (`UNVERIFIED`) | `NO` (`uom` `UNVERIFIED`) | `PARTIAL` (Copyright/Privacy only) | None (`NOT_REQUIRED`) | **`NOT_REQUIRED`** (`PARTIALLY_VERIFIED`) |
| Market arrivals (`totalArrival`) | `PARTIAL` (modal schema only) | `NO` | `NO` | `NO` | `PARTIAL` | None | **`PARTIALLY_VERIFIED`** |
| Trading activity (`sold`, lots, bids) | `BLOCKED` (`AUTHENTICATION_REQUIRED` for full trading) | `NO` | `NO` | `NO` | `PARTIAL` | None (do not seek trader licence) | **`BLOCKED`** / **`NOT_REQUIRED`** |
| Market reference (`rems_market_reference`) | `PARTIAL` (plaintext HTTP HTML only; HTTPS self-signed) | `NO` (`VISIBLE_NOT_DOWNLOADABLE`) | `NOT_APPLICABLE` | `NOT_APPLICABLE` | `PARTIAL` (`©2016`) | None | **`READY_FOR_MANUAL_CROSS_CHECK`** |
| Supporting docs (PIB `1620050`, FAQs, guidelines) | `YES` | `YES` (HTML/PDF) | `NOT_APPLICABLE` | `NOT_APPLICABLE` | `YES` | None | **`NOT_REQUIRED`** |

---

## 28. Next Actions and Responsibilities

- **Completed by Antigravity (Step 29)**: Verified official PIB release `1620050`, tested TLS/HTTP across all discovery URLs and subdomains (`ka54.remsl.in/UMPeMandi/`, `trader.remsl.in`, `krishimaratavahini`), verified `NewLoggedInController.js` `columnDefs` and disabled grid exports (`enableGridMenu: false`), verified `.env` ignore state, registered `rems_public_prices` and `rems_market_reference` in [config/source_register.yaml](../../config/source_register.yaml), and authored [docs/source_audits/rems_ump.md](rems_ump.md).
- **User actions**: None required for ReMS (`No ReMS downloads`, `No ReMS API key` in `.env`).
- **Deferred tasks**: Step 30+ weather source audit (`IMD`, `NASA POWER`) and raw-data manifest / Karnataka coverage audit across the `30` local AGMARKNET CSVs.

---

## 29. Official References

1. **UMP Portal (`ka54.remsl.in`)** — `https://ka54.remsl.in/UMPeMandi/` and `NewLoggedInController.js?ver=43` (`HTTP 200`, accessed `2026-12-07T22:45:30+05:30`). Supports valid HTTPS, stakeholder login, `Consolidated Daily Arrivals` modal, 7 `columnDefs`, and `enableGridMenu: false`.
2. **PIB MoAFW Press Release (`PRID=1620050`)** — `https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1620050&lang=2&reg=48` (`HTTP 200`, accessed `2026-12-07T22:44:10+05:30`). Supports 01 May 2020 e-NAM ↔ Karnataka ReMS/UMP SSO interoperability and Hubli–Kurnool groundnut trading.
3. **ReMSL Plaintext CMS & Subpages** — `http://www.remsl.in/`, `http://www.remsl.in/index.php/price-d`, `http://remsl.in/index.php/ump-market`, `http://remsl.in/index.php/belgaum-division/belgaum-market-details`, `http://remsl.in/index.php/belgaum-division/dharwar-market-details`, `http://remsl.in/index.php/registration-guideline/registration-guideline`, `http://www.remsl.in/index.php/about-us/privacy-policy` (`HTTP 200` over plaintext HTTP; corresponding `https://` endpoints failed self-signed TLS check at `2026-12-07T22:44:07–09+05:30`). Supports 50:50 GoK/NeML ownership, Form 37A licence rules, Privacy Policy, static Karnataka market tables, and absence of live price exports.
4. **Trader / KA Portal Redirects** — `https://trader.remsl.in/`, `https://ka.remsl.in/Login/LoginHome.aspx` (`HTTP 200`, accessed `2026-12-07T22:44:55+05:30`). Supports UMP entry point consolidation onto `ka54.remsl.in/UMPeMandi/`.
5. **Krishi Marata Vahini Attempts** — `https://krishimaratavahini.karnataka.gov.in/` (TLS issuer error) and `http://krishimaratavahini.kar.nic.in/reports/Main_Rep.aspx` (DNS failure), accessed `2026-12-07T22:44:55+05:30`.
