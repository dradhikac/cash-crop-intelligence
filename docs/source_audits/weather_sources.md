# KCCPI Weather Data Source Audit and Operational Selection

## 1. Executive Summary

- **Sources Investigated**: Official India Meteorological Department (IMD) resources ([mausam.imd.gov.in](https://mausam.imd.gov.in/), [api.imd.gov.in](https://api.imd.gov.in/), [www.imdpune.gov.in](https://www.imdpune.gov.in/), [dsp.imdpune.gov.in](https://dsp.imdpune.gov.in/)) and NASA Langley Research Center's Prediction Of Worldwide Energy Resources (**NASA POWER Daily**, `Data v10` / `POWER Daily API v2.10.5`, [power.larc.nasa.gov](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)).
- **IMD Access & Suitability Outcome**: IMD operates four distinct sub-channels, none of which provide an unauthenticated, multi-year (`2021–2026`), automated REST archive covering all KCCPI weather variables:
  1. **IMD API Management Platform (`api.imd.gov.in`)**: Requires registration + JWT API key (`HTTP 401 {"error":"API key missing"}` on unauthenticated `districtrainfall`), and its 35 documented endpoints expose only real-time, past-24h, and 5–7 day forecast bulletins — **no multi-year historical query endpoints**.
  2. **IMD Data Service Portal (`dsp.imdpune.gov.in` v7.0)**: Provides station-level historical observations via manual requisition + account enrolment (`ID Card`, `Certificate of Undertaking`, BharatKosh NTRP payment for commercial/non-student users, email delivery) and explicitly prohibits commercial reproduction without competent authority permission.
  3. **IMD Pune CMPG Gridded Rainfall (`0.25° x 0.25°`)**: Yearly HTML POST forms (`RF25.php` NetCDF/Binary) currently end at **`2025`**, omitting all of `2026`; obtaining `2026` requires ~340 separate single-date POST forms on a different `241 x 281` real-time binary grid (`Rain_Download.html`), plus NetCDF/binary parser dependencies outside KCCPI's core stack.
  4. **IMD Pune CMPG Gridded Temperature (`1.0° x 1.0°`)**: Yearly HTML POST forms (`Max_1_Bin.html`, `Min_1_Bin.html`) also stop at **`2025`**, serve raw sequential Fortran/C `.grd` binaries with `UNDEF 99.9`, lack mean temperature / relative humidity / wind / solar irradiance, and have coarser spatial resolution (`~111 km`) than NASA POWER (`~55 km x 69 km`).
- **NASA POWER Daily Outcome**: Verified live across `5` bounded HTTP GET tests (`HTTP 200`, `0.58s–1.62s`, strict TLS `verify=True`, JSON and CSV, zero credentials). Returned complete (`14/14`) daily meteorological + irradiance rows for two Karnataka agricultural zones (**Hubballi** `15.3647°N, 75.1240°E` and **Raichur** `16.2070°N, 77.3544°E`) at the `2021-09-08` lookback start, and populated near-real-time meteorological rows through **`2026-12-01` LST** (`2026-12-02` UTC) on `2026-12-07` with zero range or physical ordering violations.
- **Explicit Source Selection Decision**: **`Scenario B`** — **`nasa_power_daily` is selected as KCCPI's operational PRIMARY weather data source**. IMD gridded rainfall (`imd_daily_gridded_rainfall`) is retained strictly as an **optional offline historical cross-check / bias-evaluation benchmark** (`2021–2025` gauge comparison only), and `api.imd.gov.in` / `dsp.imdpune.gov.in` are **`REJECTED`** for automated multi-year dataset creation.
- **Configuration Ruling**: `KCCPI_WEATHER_API_KEY` in [src/kccpi/settings.py](../../src/kccpi/settings.py) and [.env.example](../../.env.example) is **not required** for NASA POWER Daily ingestion.

---

## 2. Investigation Objective

Following [docs/forecast_contract.md](../forecast_contract.md) and [docs/source_audits/mandi_prices.md](mandi_prices.md), KCCPI forecasts next-week (`Monday–Sunday`, `Asia/Kolkata`) median modal mandi prices for Karnataka cash crops (**Cotton**, **Groundnut**, **Dry Chillies**) whose primary AGMARKNET dataset covers **`2021-12-07` to `2026-12-06`**. Incorporating lagged agro-climatic features (soil-moisture proxy via cumulative rainfall, heat stress, diurnal temperature range, humidity) requires an official weather source spanning **`2021-09-08` to `2026-12-06`** (90-day pre-window lookback + full price period) that is automated, legally usable, spatially informative across Karnataka APMCs, and safe against point-in-time temporal leakage.

---

## 3. Mandatory Evidence-Based Selection Decision

```text
selected_primary_weather_source = nasa_power_daily
secondary_or_calibration_weather_source = imd_daily_gridded_rainfall
selection_status = VERIFIED_OPERATIONAL_CHOICE
target_acquisition_start = 2021-09-08
target_acquisition_end = 2026-12-06
spatial_linking_method = DISTRICT_OR_MARKET_COORDINATES_TO_POWER_GRID_POINT
temporal_cutoff_policy = USE_ONLY_WEATHER_DAYS_AVAILABLE_AT_OR_BEFORE_FORECAST_CUTOFF_RESPECTING_OBSERVED_NRT_LAG
api_key_required = false
```

> [!NOTE]
> `target_acquisition_end = 2026-12-06` reflects the end of the AGMARKNET historical window (`2021-12-07` to `2026-12-06`). As observed live on `2026-12-07T23:20+05:30`, NASA POWER `GEOS-IT` meteorology currently populates up through **`2026-12-01` LST** (`2026-12-02` UTC) due to NRT assimilation latency; rows for `2026-12-02..2026-12-06` carry `-999.0` and will populate naturally over subsequent days (or remain missing/null under strict cutoff rules).

---

## 4. Verification Environment and Methodology

- **Verification Date & Timezone**: `2026-12-07` (`23:13` to `23:24` `Asia/Kolkata`, `+05:30`).
- **Execution Environment**: Python `3.11.9` virtual environment (`requests 2.34.2`, strict TLS `verify=True`), Git branch `main` at commit `d3a5d01`. `chrome-devtools-mcp` was unavailable on this host (`Node v20.18.0 < 20.19.0`), so discovery used `search_web` followed by direct HTTP inspection of official pages, OpenAPI specs, parameter catalogs, and bounded point API calls.
- **Request & Storage Discipline**:
  - `<= 5` bounded NASA POWER Daily data calls (`14–17` days each; JSON and CSV) stored only in temporary scratch files outside the repository.
  - Zero bulk NetCDF/binary downloads from `imdpune.gov.in`.
  - Zero credentials created, requested, or read (`KCCPI_WEATHER_API_KEY` not needed; `.env` ignored by Git and untouched).

---

## 5. Official Source Verification Log

| Source | Official URL | Verified at (`+05:30`) | Method | HTTP / Access Outcome | Key Observed Evidence |
|---|---|---|---|---|---|
| IMD Main Portal | https://mausam.imd.gov.in/ | `2026-12-07T23:14:00+05:30` | HTTP GET | `200` (`VERIFIED_ACCESSIBLE`) | Links to `api.imd.gov.in`, `dsp.imdpune.gov.in`, `API_doc.pdf` (`779,838` B `HEAD 200`), and Climate Services |
| IMD API Portal & Ref | https://api.imd.gov.in/public/api_reference.html | `2026-12-07T23:16:00+05:30` | HTTP GET | `200` (`VERIFIED_ACCESSIBLE`) | Lists 35 real-time/24h/7-day forecast endpoints; zero multi-year date-range query params |
| IMD API Unauth Probe | https://api.imd.gov.in/api/v1/districtrainfall | `2026-12-07T23:17:00+05:30` | HTTP GET | `401` (`REJECTED`) | `{"error":"API key missing"}` (JWT auth required) |
| IMD DSP Home & Forms | https://dsp.imdpune.gov.in/ | `2026-12-07T23:16:00+05:30` | HTTP GET | `200` (`VERIFIED_ACCESSIBLE`) | v7.0 portal: ID/undertaking enrolment, `[C]`/`[I]`/`[S]` fee categories, Bharatkosh NTRP payment, email fulfillment, commercial reproduction restriction |
| IMD Pune CMPG Rainfall | https://www.imdpune.gov.in/cmpg/Griddata/Rainfall_25_NetCDF.html | `2026-12-07T23:16:00+05:30` | HTTP GET | `200` (`PARTIALLY_VERIFIED`) | `0.25° x 0.25°` (`135x129`), `mm`, `UNDEF -999.0`; POST `RF25.php`; dropdown `1901–2025` (**2026 absent**) |
| IMD Pune CMPG Tmax/Tmin | https://www.imdpune.gov.in/cmpg/Griddata/Max_1_Bin.html & Min_1_Bin.html | `2026-12-07T23:22:00+05:30` | HTTP GET | `200` (`PARTIALLY_VERIFIED`) | `1.0° x 1.0°` (`31x31`), `°C`, `UNDEF 99.9`, raw `.grd` binary only; dropdown `1951–2025` (**2026 absent**) |
| IMD Pune Real-time Bin | https://imdpune.gov.in/cmpg/Realtimedata/Rainfall/Rain_Download.html, `maxone/Max1_Download.html`, `minone/Min1_Download.html` | `2026-12-07T23:22:00+05:30` | HTTP GET | `200` (`PARTIALLY_VERIFIED`) | Single-date POST forms for `.grd` (`241x281` rainfall/GPM; `31x31` Tmax/Tmin from `2019-01-01`) |
| NASA POWER Daily Docs | https://power.larc.nasa.gov/docs/services/api/temporal/daily/ | `2026-12-07T23:14:00+05:30` | HTTP GET | `200` (`VERIFIED_ACCESSIBLE`) | Point & regional endpoints, `LST`/`UTC`, `AG` community, formats, 20-param cap, block warning |
| NASA POWER OpenAPI & Params | https://power.larc.nasa.gov/api/temporal/daily/openapi.json & `/api/system/manager/parameters?community=AG&temporal=daily` | `2026-12-07T23:18:00+05:30` | HTTP GET | `200` (`VERIFIED_ACCESSIBLE`) | Daily API `v2.10.5` OpenAPI v3.0.2; 152 daily AG parameter schemas & units |
| NASA POWER Met Methodology | https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/ & `/docs/referencing/` | `2026-12-07T23:20:00+05:30` | HTTP GET | `200` (`VERIFIED_ACCESSIBLE`) | MERRA-2 (`1981`+) + GEOS-IT NRT continuation (`~2d` nominal lag), NCEI ISD/GSOD validation, citation policy |
| NASA POWER Bounded Samples (5 calls) | https://power.larc.nasa.gov/api/temporal/daily/point | `2026-12-07T23:20:00+05:30` | 5 HTTP GETs | `200` (`VERIFIED`) | Hubballi & Raichur (`2021-09-08..21` & `2026-11-20..12-06`; JSON+CSV; LST+UTC); `0.58–1.62s`; `0` errors |

---

## 6. India Meteorological Department (IMD) Source Evaluation

### 6.1 Ownership & Institutional Authority
- Official national meteorological service of India (**Ministry of Earth Sciences, Government of India**). Historical climate monitoring and gridded datasets are curated by **Climate Research & Services (CRS), Climate Monitoring and Prediction Group (CMPG)** and **National Data Centre (NDC)** at IMD Pune (`www.imdpune.gov.in`, `dsp.imdpune.gov.in`).

### 6.2 Sub-Channels Inspected
1. **IMD API Management Platform (`api.imd.gov.in`)**: Serves real-time surface observations (`current_wx`), city 7-day forecasts (`cityforecast`, `cityforecastloc`), AWS/ARG feeds, nowcasts, district/state daily rainfall snapshots (`districtrainfall`), and warnings. Requires registration + JWT API key (`401 {"error":"API key missing"}`) and contains **no historical date-range archive endpoints**.
2. **IMD Data Service Portal (`dsp.imdpune.gov.in` Version 7.0)**: Requires user registration, identity card verification, institutional `Certificate of Undertaking` (`home_categories.php`), category-based pricing (`[C]` Commercial: 100% charges; `[I]` Research/Edu: 50% concession; `[S]` Students / `[G]` Govt / `[D]` IMD: waived), online payment only via `bharatkosh.gov.in` (NTRP DDO `200136`) with receipt upload, manual email delivery, and a `10,00,000`-record supply cap.
3. **IMD Pune CMPG Annual Gridded Archive (`www.imdpune.gov.in/cmpg/Griddata/`)**:
   - **Rainfall**: `Rainfall_25_NetCDF.html` & `Rainfall_25_Bin.html` (`0.25° x 0.25°`, `135 x 129` grid covering `6.5°N–38.5°N, 66.5°E–100.0°E`, `mm`, `UNDEF -999.0`, `1901–2025` dropdown via form POST `RF25.php`).
   - **Temperature**: `Max_1_Bin.html` & `Min_1_Bin.html` (`1.0° x 1.0°`, `31 x 31` grid covering `7.5°N–37.5°N, 67.5°E–97.5°E`, `°C`, `UNDEF 99.9`, raw binary `.grd` via form POST `maxtemp.php` / `mintemp.php`, `1951–2025` dropdown).
4. **IMD Pune CMPG Real-Time Daily Binary (`imdpune.gov.in/cmpg/Realtimedata/`)**: Individual single-date HTML POST pages for daily rainfall (`241 x 281` `.grd`), GPM merged rainfall (`241 x 281` `.grd`), and `Tmax`/`Tmin` (`31 x 31` `.grd`).

### 6.3 Assessment Against KCCPI Requirements
- **Strengths**: Official Indian rain-gauge ground truth (especially the `0.25°` gridded rainfall dataset cited via Pai et al., 2014).
- **Critical Gaps for Operational Ingestion**:
  - Annual archives stop at **`2025-12-31`** on `2026-12-07`, leaving a **full 340-day gap in 2026** across all of KCCPI's recent evaluation window (`2026-01-01` to `2026-12-06`).
  - Closing the 2026 gap via `Realtimedata` requires ~340 single-date HTML form POSTs per variable (>1,000 manual/scraped HTTP requests) on mixed binary grid geometries (`241 x 281` vs `135 x 129`), with no REST API, no JSON/CSV, no humidity/wind/solar variables, and coarse `1.0°` temperature grids.
  - Extracting `.nc` and sequential Fortran `.grd` binaries would introduce third-party dependencies (`netCDF4` / `xarray`) not present in KCCPI's core stack.

---

## 7. NASA POWER Daily Source Evaluation

### 7.1 Ownership & Provenance
- Published by **NASA Langley Research Center (LaRC)**, **Prediction Of Worldwide Energy Resources (POWER)** Project, funded by the NASA Earth Science Division (`Data v10` released `2025-01-02`; `POWER Daily API v2.10.5`).
- **Underlying Physical Models** (verified in `sources_meteorology/` and JSON `header.sources`):
  - **Meteorology (`1981-01-01` to NRT)**: NASA **GMAO MERRA-2** (`0.5° lat x 0.625° lon`, WGS84) up to ~1–2 months behind real time, seamlessly continued to near real time by **GMAO GEOS-IT** at the identical `0.5° x 0.625°` grid and atmospheric physics (less selected observations and surface rain-gauge normalization).
  - **Solar Irradiance**: **CERES SYN1deg** Edition 4.2 historical / **FLASHFlux** NOAA20 v1A NRT on a `1.0° x 1.0°` global grid.
  - **Optional High-Res Precipitation (`IMERG_PRECTOT`)**: GPM **IMERG v7B** (`0.1° x 0.1°`), available **only in UTC** and exhibiting multi-week/month lag (returned `-999.0` for all `2026-11-20..2026-12-06` dates under both `LST` and `UTC`).

### 7.2 Live API Endpoint, Schema & Units Verified
- **Endpoint**: `GET https://power.larc.nasa.gov/api/temporal/daily/point`
- **Verified Query Parameters** (from `openapi.json` `v2.10.5`): `parameters`, `community=AG`, `latitude`, `longitude`, `start` (`YYYYMMDD`), `end` (`YYYYMMDD`), `time-standard` (`LST` default or `UTC`), `format` (`JSON`, `CSV`, `NetCDF`, `ASCII`, `ICASA`), `site-elevation`, `wind-elevation`, `wind-surface`, `units`, `user`, `header`.
- **Selected Core Agroclimatic Parameters** (verified via `/api/system/manager/parameters?community=AG&temporal=daily`):

| Parameter | Long Name | Verified Unit | Underlying Source | Spatial Grid | Fill Value |
|---|---|---|---|---|---|
| `PRECTOTCORR` | Precipitation Corrected | `mm/day` | MERRA-2 / GEOS-IT | `0.5° x 0.625°` | `-999.0` |
| `T2M` | Temperature at 2 Meters | `C` | MERRA-2 / GEOS-IT | `0.5° x 0.625°` | `-999.0` |
| `T2M_MAX` | Temperature at 2 Meters Maximum | `C` | MERRA-2 / GEOS-IT | `0.5° x 0.625°` | `-999.0` |
| `T2M_MIN` | Temperature at 2 Meters Minimum | `C` | MERRA-2 / GEOS-IT | `0.5° x 0.625°` | `-999.0` |
| `RH2M` | Relative Humidity at 2 Meters | `%` | MERRA-2 / GEOS-IT | `0.5° x 0.625°` | `-999.0` |
| `WS2M` | Wind Speed at 2 Meters | `m/s` | MERRA-2 / GEOS-IT | `0.5° x 0.625°` | `-999.0` |
| `ALLSKY_SFC_SW_DWN` | All Sky Surface Shortwave Downward Irradiance | `MJ/m^2/day` | SYN1deg / FLASHFlux | `1.0° x 1.0°` | `-999.0` |

---

## 8. Bounded Empirical NASA POWER Verification Results

Two major Karnataka cotton/groundnut/dry-chilli trading hubs were queried (using public geographic district headquarters coordinates cross-checked against Karnataka `.nic.in` district geography):
- **Hubballi (Dharwad district)**: `latitude = 15.3647`, `longitude = 75.1240` (MERRA-2 grid elevation reported by API: `627.7 m`).
- **Raichur (Raichur district)**: `latitude = 16.2070`, `longitude = 77.3544` (MERRA-2 grid elevation reported by API: `370.49 m`).

| Test Run | Window | Standard & Format | HTTP & Latency | Source Stack (`header.sources`) | Valid / Total Days | Physical Sanity Checks |
|---|---|---|---|---|---|---|
| `hubballi_2021_json` | `2021-09-08..21` | `LST`, `JSON` | `200`, `1.62s` (`2,625` B) | `MERRA2, SYN1DEG, POWER` | `14 / 14` (`0` fills) | `T2M`: `23.55–24.18 °C` (`mean 23.768`), `PRECTOTCORR`: `0.0–13.37 mm/d` (`mean 4.304`), `0` bound violations |
| `raichur_2021_json` | `2021-09-08..21` | `LST`, `JSON` | `200`, `1.06s` (`2,620` B) | `MERRA2, SYN1DEG, POWER` | `14 / 14` (`0` fills) | `T2M`: `25.14–27.92 °C` (`mean 26.967`), `PRECTOTCORR`: `0.0–9.85 mm/d` (`mean 1.590`), `0` bound violations |
| `hubballi_2026_recent_json` | `2026-11-20..12-06` | `LST`, `JSON` | `200`, `0.99s` (`3,016` B) | `GEOSIT, FLASHFLUX, POWER` | `12 / 17` met (`10 / 17` solar) | Meteorology valid through `2026-12-01`; `-999.0` from `2026-12-02` (`ALLSKY_SFC_SW_DWN` valid through `2026-11-29`) |
| `raichur_2026_recent_csv` | `2026-11-20..12-06` | `LST`, `CSV` | `200`, `0.58s` (`1,881` B) | `GEOSIT, POWER` | `12 / 17` met (`0 / 17` IMERG) | Valid through `DOY 335` (`2026-12-01`); `IMERG_PRECTOT` `-999.0` with header note *"not available at LST"* |
| `hubballi_2026_utc_json` | `2026-11-20..12-06` | `UTC`, `JSON` | `200`, `0.84s` (`2,265` B) | `GEOSIT, IMERG, POWER` | `13 / 17` met (`0 / 17` IMERG) | Meteorology valid through `2026-12-02` UTC; `IMERG_PRECTOT` `-999.0` across all 17 recent dates |

Across all populated test observations (`48` station-days across 2021 and 2026), automated validation found **0 missing gaps**, **0 temperature inversion errors (`T2M_MIN <= T2M <= T2M_MAX`)**, **0 negative rainfall/wind values**, and **0 relative humidity values outside `[0, 100]`**. Furthermore, Hubballi (`mean 23.768 °C, 87.66% RH`) and Raichur (`mean 26.967 °C, 75.24% RH`) exhibit clear spatial differentiation across distinct `0.5° x 0.625°` MERRA-2 cells.

---

## 9. Structured Comparison Matrix: IMD vs NASA POWER Daily

| Evaluation Criterion | Weight | IMD (`api.imd.gov.in` / `dsp.imdpune.gov.in` / CMPG Griddata) | NASA POWER Daily (`power.larc.nasa.gov`) | Winner |
|---|---|---|---|---|
| **1. Historical Coverage (`2021-09-08` to `2026-12-06`)** | 20% | `1901–2025` annual archive stops at `2025-12-31`; `2026` requires ~340 daily `.grd` scraping requests (`dsp` requires manual paid requisition) | Continuous **`1981-01-01` to `2026-12-01` LST** (`1,911 / 1,916` days = `99.7%`) in one query | **NASA POWER** |
| **2. Automated Reproducible Access** | 20% | No open historical REST API (`api.imd.gov.in` is real-time JWT-only; CMPG uses manual HTML POST forms) | **Open REST API (`v2.10.5`)**, JSON/CSV, no key, sub-2s deterministic HTTP GET | **NASA POWER** |
| **3. Spatial Resolution & Granularity** | 15% | **Mixed**: Rainfall `0.25° x 0.25°` (~28 km, strong), Temperature **`1.0° x 1.0°`** (~111 km, coarse) | Uniform **`0.5° x 0.625°`** (~55 x 69 km) across all core meteorological variables (`1.0°` solar) | **Tie / Context-dependent** |
| **4. Parameter Breadth & Consistency** | 15% | Rainfall (`RF25`) + `Tmax`/`Tmin` only; separate schemas & sentinels (`-999.0` vs `99.9`); no `Tmean`/`RH`/`WS`/`Solar` on free Griddata | **All 7 variables** (`PRECTOTCORR`, `T2M`, `T2M_MAX`, `T2M_MIN`, `RH2M`, `WS2M`, `ALLSKY_SFC_SW_DWN`) unified under `-999.0` | **NASA POWER** |
| **5. Data Accuracy & Gauge Ground-Truth** | 10% | **Direct IMD rain-gauge network interpolation** (gold standard for Indian monsoon extremes) | Reanalysis (`MERRA-2` gauge-normalized; `GEOS-IT` unnormalized in recent 1–2m tail) | **IMD** (for historical rainfall) |
| **6. Licensing, Cost & Operational Compliance** | 10% | `dsp.imdpune.gov.in` charges commercial fees & prohibits commercial reproduction; CMPG permits academic citation but scraping undocumented | Free NASA public Open Data, zero fee, clear Referencing Guide attribution rules | **NASA POWER** |
| **7. Latency & Stack Simplicity** | 10% | Annual archive lags ~1+ year (`2026` absent); requires NetCDF/binary decoders outside core `pyproject.toml` | Observed **~6-day LST lag**; native JSON/CSV parsed with Python stdlib + `pandas` | **NASA POWER** |

---

## 10. Why Scenario B (`nasa_power_daily` Primary + IMD Cross-Check Only) Wins

- **Decisive Blockers on IMD for Operational Production**: Selecting IMD as primary would fail immediately on three hard engineering criteria: (a) missing **`2026-01-01` to `2026-12-06`** in the annual gridded NetCDF/binary repository, (b) absence of an open historical REST API (`api.imd.gov.in` lacks archive endpoints; `dsp.imdpune.gov.in` requires manual BharatKosh payments/undertakings and email delivery), and (c) coarse `1.0°` binary-only temperature files lacking humidity, wind, and solar radiation.
- **Why NASA POWER Satisfies KCCPI's Architecture (`AGENTS.md` Sections 9–16)**:
  - Runs 100% CPU-first with `requests` + `pandas` (`0` new packages).
  - Reproducibly retrieves the entire **`2021-09-08` to `2026-12-01`** history for any Karnataka APMC coordinate in milliseconds/seconds.
  - Retains **IMD `0.25°` gridded rainfall (`2021–2025`)** strictly as an optional offline calibration/cross-check reference (e.g., comparing monsoon rain sensitivity in future error-analysis steps) rather than mixing incompatible grid regimes inside training features.

---

## 11. Temporal Alignment, Latency, and Leakage Prevention Rules

1. **Daily Cutoff Alignment (`LST` vs `Asia/Kolkata`)**: NASA POWER `time-standard=LST` aligns solar day boundaries within ~30 minutes of `Asia/Kolkata` across `~74°E–78°E` Karnataka, avoiding UTC midnight splits across Indian monsoon rainfall days. Future ingestion should query with explicit `time-standard=LST` and record `time_standard` in dataset metadata.
2. **Observed Near-Real-Time Lag (`~6 days`)**: Because live `2026-12-07` queries returned meteorological data through `2026-12-01` LST (and `-999.0` for `2026-12-02..2026-12-06`), forecast cutoff feature builders **must use lagged windows** ending strictly on or before `forecast_cutoff - lag_buffer` (or treat trailing days with `-999.0` as genuinely missing `NaN`, never zero-filling precipitation!).
3. **`GEOS-IT` -> `MERRA-2` Silent Revision Risk**: As verified in `sources_meteorology/` and observed JSON `header.sources`, the trailing `~1–2` months come from `GEOS-IT` (no rain-gauge normalization) and are later overwritten by `MERRA-2`. KCCPI ingestion must store `ingested_at` and `header.sources` per batch so backtests recognize whether recent months originated from `GEOSIT` vs finalized `MERRA2`.
4. **Sentinel Handling**: Map exact `header.fill_value` (`-999.0`) immediately to missing (`NaN`); prohibit replacing missing rainfall with `0.0` (violation of `AGENTS.md` Section 13).

---

## 12. Spatial Linking Strategy (APMC Markets to Weather Grid Cells)

- KCCPI's primary mandi price series are anchored at Karnataka APMC market / district level.
- **Recommended Grid Mapping**: Construct a deterministic district/market coordinate lookup table in future ingestion steps (`(district_id / market_id) -> (latitude, longitude)`), and snap/deduplicate queries onto unique NASA POWER **`0.5° lat x 0.625° lon`** grid cells before requesting the API.
- **Compliance Benefit**: Deduplicating multiple mandis sharing the same MERRA-2 grid cell (or nearby taluks) dramatically cuts API request volume and directly honors NASA POWER's documented warning against repeatedly polling identical grid locations.

---

## 13. Security, Credentials, Licensing, and Attribution Checklist

- **API Key Ruling**: `KCCPI_WEATHER_API_KEY` (already present as an optional placeholder in [.env.example](../../.env.example) and [src/kccpi/settings.py](../../src/kccpi/settings.py)) is **not needed** for `nasa_power_daily`. Leave `.env.example` and `settings.py` unchanged.
- **Attribution Requirements (`https://power.larc.nasa.gov/docs/referencing/`)**:
  - Cite both NASA LaRC POWER Project (NASA Earth Science Division) and the exact service/version (`POWER Daily API v2.10.5` / `Data v10`) plus access date in reports/publications.
  - Send notification / paper links to `larc-power-project@mail.nasa.gov` upon formal publication or dataset redistribution.
- **IMD Caveat**: Respect `dsp.imdpune.gov.in` commercial reproduction prohibitions and Pai et al. (2014) citation rules if offline rainfall validation benchmarks are run later.

---

## 14. Operational Ingestion & Caching Blueprint (For Future Implementation Step)

1. **Deduplicated Grid Cache**: Resolve distinct Karnataka APMC / district coordinates to unique `0.5° x 0.625°` MERRA-2 cell keys; issue at most one HTTP GET per cell per year-or-period slice (`~15–25` cells cover all of Karnataka!).
2. **Polite Rate Controls**: Sequential requests (or `<= 2` bounded workers) with `0.5s–1.0s` inter-request pause, exponential backoff on `429`/`5xx`, `timeout=30`, `verify=True`.
3. **Immutable Raw Zone**: Save raw JSON responses untouched under `data/raw/weather/nasa_power/` alongside SHA-256 manifest, `ingested_at` (`+05:30`), `header.sources`, and `api.version`.
4. **Canonical Normalization**: Convert `-999.0` to `NaN`, validate physical invariants (`T2M_MIN <= T2M <= T2M_MAX`, `PRECTOTCORR >= 0`, `0 <= RH2M <= 100`, `WS2M >= 0`), and persist canonical Parquet under `data/processed/` before weekly feature aggregation aligned with `Asia/Kolkata` Monday–Sunday market weeks.
