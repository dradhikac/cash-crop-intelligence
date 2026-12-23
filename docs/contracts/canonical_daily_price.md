Contract: KCCPI Canonical Daily Price Contract
Contract version: 1.0.0
Status: DEFINED — IMPLEMENTATION PENDING
Record grain: Daily market-crop-variety price observation
Canonical currency: INR
Canonical price unit: INR/quintal
Canonical arrivals unit: kilogram
Observation calendar: Asia/Kolkata
Timestamp storage: UTC
Storage format: Apache Parquet
Query engine: DuckDB
Source mapping status: Subject to verified source evidence

# KCCPI Canonical Daily Price Contract

## 1. Document Metadata

This document defines the **KCCPI Canonical Daily Price Contract (`v1.0.0`)**.

- **Authoritative scope**: Cross-source canonical data representation for daily Karnataka agricultural market (`mandi`) modal wholesale prices, associated min/max prices, optional market arrivals, record revisions, and point-in-time provenance.
- **Architectural stack**: Apache Parquet physical storage, DuckDB analytical queries, pandas / PyArrow processing (`docs/adr/0001-architecture.md`, `docs/resource_budget.md`).
- **Canonical arrivals unit**: `kilogram` (`kg`) is adopted as a proposed initial engineering convention because no prior canonical arrivals unit was frozen in existing contracts; downstream ingestion contracts must verify unit labels per source before conversion.
- **Implementation disclaimer**: Defining and versioning this specification does **not** mean Pydantic/Pandera/PyArrow schemas, DuckDB tables, ingestion adapters, or source-specific field mappings have been implemented or validated against every portal.

## 2. Purpose and Scope

The contract establishes a single source-independent schema capable of ingesting records from official portals (initially AGMARKNET 2.0 and `data.gov.in`, with extensibility to e-NAM and Karnataka ReMS once verified) while guaranteeing:

- Strict separation between immutable raw payloads, historical revision logs, and resolved point-in-time views.
- Preservation of original values, original measurement units, and source commodity/variety/grade text.
- Deterministic duplicate/revision resolution and quarantine of defective or conflicting rows.
- Exact alignment with `docs/forecast_contract.md` (`v1.0.0`) for weekly median modal-price targets and leakage-free forecasting (`available_at <= forecast_as_of`).

## 3. Design Principles

1. **Immutability of raw sources**: Raw downloaded CSVs, XML/JSON payloads, and manifests remain untouched in `data/raw/`.
2. **Separation of revisions and resolved views**: Preserving historical revisions (`Normalised Revision Layer`) is kept structurally separate from deterministic point-in-time snapshots (`Resolved Canonical Daily Layer`).
3. **Never zero-fill or guess missingness**: Missing prices, arrivals, units, grades, and publication timestamps remain explicit nulls with descriptive status/flag metadata.
4. **Canonical units only when verified**: Unit conversion runs solely from verified unit metadata (`INR/quintal`, `kg`); unverified units are quarantined.
5. **Reproducible lineage**: Every accepted row traces cleanly back to raw bytes via `snapshot_hash` (`SHA-256`) and `raw_record_locator` without exposing secrets or local private filesystem paths.

## 4. Data Layer Responsibilities

| Layer | Purpose | Storage / Mutability | Duplicate & revision state |
|---|---|---|---|
| **Raw layer** (`data/raw/`) | Original downloaded CSV/Excel/JSON/XML payloads, original column names, raw strings/bytes, original units, acquisition manifests, SHA-256 checksums | Immutable snapshots | Exact raw payloads as retrieved |
| **Normalised revision layer** (`data/interim/` / staged Parquet) | Source records mapped to canonical column names, original values/units preserved alongside parsed `observation_date`, `published_at`/`retrieved_at`/`first_seen_at`/`available_at`, normalised metrics, validation flags, and `revision_id` | Append-versioned | Multiple sources and multiple revisions per `(series_id, observation_date)` may coexist |
| **Resolved canonical daily layer** (`data/processed/` Parquet + DuckDB views) | Deterministic point-in-time resolved daily price dataset built for a defined `dataset_version` and `as_of` cutoff | Versioned analytical snapshots | **At most one** `ACCEPTED` row per `(series_id, observation_date)` within `(dataset_version, as_of)` |

Historical revisions needed for retrospective point-in-time reconstruction must remain in the Normalised Revision Layer and never be overwritten or deleted simply to enforce uniqueness in the Resolved Canonical Daily Layer.

## 5. Canonical Record Grain

A resolved canonical daily price record represents:

> One Karnataka APMC market, one commodity, one compatible variety and grade definition, and one local calendar `observation_date` under `Asia/Kolkata`, resolved at a defined `(dataset_version, as_of)` snapshot.

- **Compatibility with existing series identity**: `docs/forecast_contract.md`, `docs/pilot_selection_rules.md`, and `src/kccpi/coverage_audit.py` identify forecasting series using `(state, district, market, commodity, variety)`.
- **`commodity` vs. `crop`**: In project business prose (`product_charter.md`), *"crop"* refers to agricultural commodities. This contract standardises on **`commodity`** as the canonical field name (`crop` must not exist as an independent column that could contradict `commodity`).
- **Grade preservation**: `grade` and `grade_id` are preserved explicitly. Where differing grades (such as `FAQ` vs. `Local`) produce materially different daily modal prices on the same `(market, commodity, variety, observation_date)`, ingestion must **never** silently average or merge them merely because `series_id` currently omits `grade`. Conflicting unmapped grades must be quarantined (`UNRESOLVED_GRADE_CONFLICT`) until either a verified variety-grade mapping or an approved contract revision including grade in series identity resolves them.

## 6. Complete Field Dictionary

The canonical contract specifies **`63` fields** across eight domains:
- **`30` always-required fields** (`Required` across both processed layers).
- **`18` conditionally required fields** (nullable only on staged/quarantined revision records; **Required non-null** on `ACCEPTED` / Resolved Daily rows).
- **`15` always-optional/nullable fields**.

*(Storage abbreviations in the table below: `S` = String / Parquet `string` / DuckDB `VARCHAR`; `D` = Calendar Date / Parquet `date32` / DuckDB `DATE`; `T` = UTC Timestamp / Parquet `timestamp[us, tz=UTC]` / DuckDB `TIMESTAMPTZ`; `F` = IEEE-754 Float64 / Parquet `float64` / DuckDB `DOUBLE`; `LS` = List of Strings / Parquet `list<string>` / DuckDB `VARCHAR[]`. Layers: `NR` = Normalised Revision, `RD` = Resolved Daily, `Both` = Both processed layers.)*

| # | Field name | Description | Logical type (Pandas / Parquet / DuckDB) | Nullability | Validation constraint | Example | Layer |
|---:|---|---|---|---|---|---|---|
| 1 | `schema_version` | Canonical schema SemVer | `S` (`str` / `string` / `VARCHAR`) | Required | Matches `^\d+\.\d+\.\d+$` (`1.0.0`) | `"1.0.0"` | Both |
| 2 | `source_id` | Registered source key | `S` | Required | Non-empty ID from `config/source_register.yaml` | `"agmarknet_mandi_prices"` | Both |
| 3 | `source_record_id` | Logical source-record ID | `S` | Required | Non-empty; stable per Section 7 rules | `"agm_ka_hubballi_dch_kaddi_20250106"` | Both |
| 4 | `source_record_id_basis` | Method deriving `source_record_id` | `S` | Required | Enum: `SOURCE_NATIVE`, `DETERMINISTIC_DERIVED` | `"DETERMINISTIC_DERIVED"` | Both |
| 5 | `revision_id` | Fingerprint/ID of specific record revision | `S` | Required | Non-empty content/version identifier | `"rev_sha256_9a1b2c..."` | Both |
| 6 | `series_id` | Canonical forecasting-series ID | `S` | Cond. Required (`RD` / `ACCEPTED`) | Non-empty for accepted/resolved rows | `"ka_dharwad_hubballi_dry_chillies_kaddi"` | Both |
| 7 | `source_snapshot_id` | Immutable raw snapshot identifier | `S` | Required | Non-empty ID linking to acquisition manifest | `"snap_agm_20261209_001"` | Both |
| 8 | `state` | Normalised state name | `S` | Required | Non-empty; `"Karnataka"` in pilot scope | `"Karnataka"` | Both |
| 9 | `district` | Normalised district name | `S` | Required | Non-empty canonical name | `"Dharwad"` | Both |
| 10 | `market` | Normalised mandi / APMC name | `S` | Required | Non-empty canonical name | `"APMC Hubballi"` | Both |
| 11 | `commodity` | Normalised commodity name (business term: crop) | `S` | Required | Non-empty verified form label | `"Dry Chillies"` | Both |
| 12 | `variety` | Normalised variety name | `S` | Required | Non-empty; preserved distinct | `"Kaddi"` | Both |
| 13 | `grade` | Normalised grade name | `S` | Nullable | Non-empty if present; distinct from variety | `"FAQ"` | Both |
| 14 | `state_id` | Canonical state ID | `S` | Cond. Required (`RD` / `ACCEPTED`) | Non-empty canonical code | `"KA"` | Both |
| 15 | `district_id` | Canonical district ID | `S` | Cond. Required (`RD` / `ACCEPTED`) | Non-empty canonical code | `"ka_dharwad"` | Both |
| 16 | `market_id` | Canonical market ID | `S` | Cond. Required (`RD` / `ACCEPTED`) | Unique within district; homonyms separate | `"ka_dharwad_apmc_hubballi"` | Both |
| 17 | `commodity_id` | Canonical commodity ID | `S` | Cond. Required (`RD` / `ACCEPTED`) | Form-safe ID (`seed` != `lint`, `dry` != `green`) | `"dry_chillies"` | Both |
| 18 | `variety_id` | Canonical variety ID | `S` | Cond. Required (`RD` / `ACCEPTED`) | Non-empty for accepted/resolved rows | `"kaddi"` | Both |
| 19 | `grade_id` | Canonical grade ID | `S` | Nullable | Non-empty if `grade` is verified | `"faq"` | Both |
| 20 | `original_state` | Raw source state label | `S` | Required | Non-empty verbatim trimmed source string | `"Karnataka"` | Both |
| 21 | `original_district` | Raw source district label | `S` | Required | Non-empty verbatim trimmed source string | `"Dharwad"` | Both |
| 22 | `original_market` | Raw source market label | `S` | Required | Non-empty verbatim trimmed source string | `"APMC Hubballi"` | Both |
| 23 | `original_commodity` | Raw source commodity label | `S` | Required | Non-empty verbatim trimmed source string | `"Dry Chillies"` | Both |
| 24 | `original_variety` | Raw source variety label | `S` | Required | Non-empty verbatim trimmed source string | `"Kaddi"` | Both |
| 25 | `original_grade` | Raw source grade label | `S` | Nullable | Verbatim source string if present | `"FAQ"` | Both |
| 26 | `observation_date` | Local `Asia/Kolkata` market date | `D` (`datetime64[us]` / `date32` / `DATE`) | Required | Valid unambiguous calendar date (input alias: `observed_date`) | `2025-01-06` | Both |
| 27 | `published_at` | Source publication UTC timestamp | `T` (`datetime64[us, UTC]` / `timestamp[us, tz=UTC]` / `TIMESTAMPTZ`) | Nullable | Verified source timestamp only; never fabricated | `null` | Both |
| 28 | `retrieved_at` | Raw snapshot acquisition UTC timestamp | `T` | Required | Valid UTC timestamp (`Z`) | `2026-12-09T15:30:00Z` | Both |
| 29 | `first_seen_at` | Earliest retrieval UTC timestamp of this `revision_id` | `T` | Required | Immutable across subsequent retrievals (`<= retrieved_at`) | `2026-12-09T15:30:00Z` | Both |
| 30 | `ingested_at` | Pipeline processing UTC timestamp | `T` | Required | Processing time; never proof of public availability | `2026-12-09T15:35:00Z` | Both |
| 31 | `available_at` | Earliest forecasting-eligible UTC timestamp | `T` | Cond. Required (`RD` / forecasting) | Computed per Section 10 policy; `available_at <= forecast_as_of` | `2025-01-13T18:30:00Z` | Both |
| 32 | `availability_basis` | Rule establishing `available_at` | `S` | Required | Enum: `VERIFIED_PUBLICATION_AND_FIRST_SEEN`, `FIRST_SEEN_ONLY`, `ASSUMED_HISTORICAL_LATENCY`, `UNVERIFIED` | `"ASSUMED_HISTORICAL_LATENCY"` | Both |
| 33 | `as_of` | Cutoff UTC timestamp used to materialise resolved view | `T` | Cond. Required (`RD` only) | Cutoff applied at view construction (`available_at <= as_of`); null in raw-revision storage | `2026-01-04T12:30:00Z` | Both (`NR` null / `RD` req) |
| 34 | `original_min_price` | Source-reported minimum price before unit conversion | `F` (`float64` / `float64` / `DOUBLE`) | Nullable | Finite if present | `62.0` | Both |
| 35 | `original_max_price` | Source-reported maximum price before unit conversion | `F` | Nullable | Finite if present | `75.0` | Both |
| 36 | `original_modal_price` | Source-reported modal price before unit conversion | `F` | Cond. Required (`ACCEPTED` / `RD`) | Finite (`> 0` for valid market price) | `72.0` | Both |
| 37 | `original_price_unit` | Verbatim/mapped source price unit | `S` | Cond. Required (`ACCEPTED` / `RD`) | Non-empty verified unit string for acceptance | `"INR/kg"` | Both |
| 38 | `original_currency` | Verbatim/mapped source currency | `S` | Cond. Required (`ACCEPTED` / `RD`) | Valid ISO-4217 currency code | `"INR"` | Both |
| 39 | `min_price` | Normalised minimum price | `F` | Nullable | Strictly positive & finite if present; `min_price <= modal_price` | `6200.0` | Both |
| 40 | `max_price` | Normalised maximum price | `F` | Nullable | Strictly positive & finite if present; `modal_price <= max_price` | `7500.0` | Both |
| 41 | `modal_price` | Normalised daily modal wholesale price | `F` | Cond. Required (`ACCEPTED` / `RD`) | Strictly `> 0`, finite, no NaN/Inf | `7200.0` | Both |
| 42 | `price_unit` | Canonical price unit constant | `S` | Cond. Required (`ACCEPTED` / `RD`) | Exact constant `"INR/quintal"` when normalised | `"INR/quintal"` | Both |
| 43 | `currency` | Canonical currency constant | `S` | Cond. Required (`ACCEPTED` / `RD`) | Exact constant `"INR"` when normalised | `"INR"` | Both |
| 44 | `price_conversion_factor` | Deterministic multiplier from original unit to `INR/quintal` | `F` | Cond. Required (`ACCEPTED` / `RD`) | Strictly `> 0` finite factor (`1.0`, `100.0`, `0.1`) | `100.0` | Both |
| 45 | `price_conversion_rule_id` | Versioned unit conversion rule identifier | `S` | Cond. Required (`ACCEPTED` / `RD`) | Traceable rule ID (e.g., `"inr_per_kg_to_inr_per_quintal_v1"`) | `"inr_per_kg_to_inr_per_quintal_v1"` | Both |
| 46 | `original_arrival_quantity` | Source arrival quantity before conversion | `F` | Nullable | Non-negative & finite if present | `120.5` | Both |
| 47 | `original_arrival_unit` | Source arrival quantity unit | `S` | Nullable | Required when `original_arrival_quantity` is non-null and `AVAILABLE` | `"Quintals"` | Both |
| 48 | `arrival_quantity` | Normalised arrival quantity | `F` | Nullable | `>= 0` & finite when `AVAILABLE`; null when unverified/missing | `12050.0` | Both |
| 49 | `arrival_unit` | Canonical arrival unit constant | `S` | Nullable | Constant `"kg"` whenever `arrival_quantity` is non-null | `"kg"` | Both |
| 50 | `arrival_conversion_factor` | Multiplier from original arrival unit to `kg` | `F` | Nullable | `> 0` finite (`100.0` for quintal, `1000.0` for tonne) | `100.0` | Both |
| 51 | `arrival_conversion_rule_id` | Versioned arrival unit conversion rule ID | `S` | Nullable | Non-empty when normalised | `"quintal_to_kg_v1"` | Both |
| 52 | `arrival_measurement_status` | Explicit state of optional arrival measurement | `S` | Required | Enum: `AVAILABLE`, `MISSING`, `NOT_REPORTED`, `UNIT_UNVERIFIED`, `SEMANTICS_UNVERIFIED`, `NOT_APPLICABLE` | `"NOT_REPORTED"` | Both |
| 53 | `provenance_uri` | Stable, secret-free official/raw URI | `S` | Required | Non-empty; zero API keys, tokens, or local user paths | `"source://agmarknet_mandi_prices/..."` | Both |
| 54 | `snapshot_hash` | Exact SHA-256 digest of raw payload bytes | `S` | Required | Exact regex `^[0-9a-f]{64}$` | `"e3b0c442..."` *(illustrative 64-hex)* | Both |
| 55 | `snapshot_hash_algorithm` | Cryptographic hash algorithm constant | `S` | Required | Constant `"SHA-256"` | `"SHA-256"` | Both |
| 56 | `raw_record_locator` | Address of row inside raw snapshot | `S` | Required | Deterministic coordinate (e.g., `"csv_row:142"`) | `"csv_row:142"` | Both |
| 57 | `source_schema_version` | Source schema version identifier | `S` | Nullable | Documented when portal provides schema version | `"agmarknet_v2_csv"` | Both |
| 58 | `mapping_version` | Source-to-canonical field mapping version | `S` | Required | Matches mapping SemVer (`1.0.0`) | `"1.0.0"` | Both |
| 59 | `unit_conversion_version` | Unit normalisation table version | `S` | Cond. Required (`ACCEPTED` / `RD`) | Required whenever values are normalised | `"1.0.0"` | Both |
| 60 | `dataset_version` | Build/materialisation version of processed dataset | `S` | Cond. Required (`RD`) | Unique immutable build identifier for resolved tables | `"kccpi_daily_20261217_v1"` | Both |
| 61 | `validation_status` | Validation outcome state | `S` | Required | Enum: `PENDING_VALIDATION`, `ACCEPTED`, `QUARANTINED` | `"ACCEPTED"` | Both |
| 62 | `quality_flags` | Non-fatal warnings or validation annotations | `LS` (`list[str]` / `list<string>` / `VARCHAR[]`) | Required | Non-null list (empty `[]` if clean; allowed codes only) | `["ASSUMED_HISTORICAL_AVAILABILITY"]` | Both |
| 63 | `quarantine_reason_codes` | Critical rejection/quarantine codes | `LS` | Required | Empty `[]` iff `validation_status == "ACCEPTED"`; non-empty iff `"QUARANTINED"` | `[]` | Both |

## 7. Source and Record Identity

- **`source_record_id_basis`**:
  - `SOURCE_NATIVE`: Primary choice whenever an authoritative source API/export supplies an explicit immutable record ID.
  - `DETERMINISTIC_DERIVED`: Deterministic digest over stable non-price natural keys when a portal (such as AGMARKNET 2.0 CSV exports) omits native row IDs.
- **Conceptual derivation rules**:
  - Derive from `source_id`, `original_state`, `original_district`, `original_market`, `original_commodity`, `original_variety`, `original_grade`, `observation_date` (plus trading-session / sequence key if present).
  - Never generate random UUIDs per ingestion run, never use DataFrame integer row indices as permanent logical record identities, and never rely solely on mutable price values for logical record identity.
  - Use `revision_id` (derived from changed content fields such as prices/arrivals/status, excluding retrieval time) separately so repeated downloads of identical rows map to the exact same `(source_id, source_record_id, revision_id)`.
  - Where a source lacks native IDs and can emit identical multi-session rows without a disambiguating discriminator, flag that limitation rather than claiming complete revision tracking.

## 8. Geographic and Commodity Identity

- Geographic scope is initially Karnataka; homonymous markets across districts must remain separate via `(state_id, district_id, market_id)`.
- Original raw labels (`original_*`) are preserved verbatim alongside canonical names and IDs.
- Distinct agricultural forms (`seed cotton` vs. `cotton lint`, `groundnut in shell` vs. `groundnut kernels`, `dry chilli` vs. `green chilli`) must never be merged or assigned shared `commodity_id` values. Missing `grade` never implies `"FAQ"` or any default grade.

## 9. Temporal Field Semantics

- **`observation_date` vs. `observed_date`**: Canonical name is **`observation_date`**, matching `docs/forecast_contract.md` and `src/kccpi/coverage_audit.py`. External inputs or documentation using `observed_date` map strictly to `observation_date` during ingestion without persisting duplicate date columns.
- **`published_at`**: Verified source publication time in UTC (`null` when unverified/unavailable, e.g., AGMARKNET CSVs).
- **`retrieved_at`**: UTC time the raw snapshot containing this record was downloaded/queried.
- **`first_seen_at`**: Earliest UTC time KCCPI observed this exact `(source_id, source_record_id, revision_id)`; immutable across re-downloads.
- **`ingested_at`**: UTC time the record entered downstream transformation; never evidence of historical public availability.
- **`available_at`**: Earliest timestamp at which the record becomes eligible for forecasting features/targets under approved point-in-time policy.
- **`as_of`**: Query/view cutoff applied when materialising a resolved daily snapshot. The same immutable revision may qualify under many later `as_of` views; revisions must never carry a single permanent `as_of`.

## 10. Point-in-Time Availability

Consistent with `docs/forecast_contract.md` (Section 14–16):

1. **Completed-day gate**: An observed daily record cannot enter forecasting before the end of its local `Asia/Kolkata` observation day (`observation_day_end_exclusive`).
2. **Verified publication time**: When `published_at` is verified:
   ```text
   available_at = max(published_at, first_seen_at, observation_day_end_exclusive)
   ```
   (`availability_basis = VERIFIED_PUBLICATION_AND_FIRST_SEEN`, aligning with `max(published_at, first_seen_at)` plus completed-day enforcement).
3. **First-seen without publication time (live ingestion)**:
   ```text
   available_at = max(first_seen_at, observation_day_end_exclusive)
   ```
   (`availability_basis = FIRST_SEEN_ONLY`).
4. **Provisional historical simulation assumption** (retrospective archives lacking publication timestamps and historical snapshots):
   ```text
   assumed_available_at = observation_day_end_exclusive + 7 calendar days
   ```
   (`availability_basis = ASSUMED_HISTORICAL_LATENCY`, `quality_flags` includes `ASSUMED_HISTORICAL_AVAILABILITY`).
5. **Unverified availability**: Marked `availability_basis = UNVERIFIED` (`available_at = null`); permitted for retrospective audits only, strictly blocked from point-in-time forecasting (`available_at <= forecast_as_of`).

> [!IMPORTANT]
> Never fabricate `published_at`, backdate `retrieved_at`/`first_seen_at`, or claim retrospective simulations prove true historical point-in-time availability. Live operational pipelines must additionally verify that records are operationally ingested before `forecast_as_of`.

### Timestamp Representation

- `observation_date`: Date-only (`YYYY-MM-DD`, `Asia/Kolkata` market calendar). Never store as arbitrary `00:00:00Z`.
- Timestamp columns: Timezone-aware UTC (`TIMESTAMPTZ` / `timestamp[us, tz=UTC]`, formatted ISO 8601 `Z`).
- Example boundary mapping:
  - `observation_date`: `2025-01-06`
  - Local day start (`IST`): `2025-01-06T00:00:00+05:30` = `2025-01-05T18:30:00Z`
  - Local day end exclusive (`IST`): `2025-01-07T00:00:00+05:30` = `2025-01-06T18:30:00Z`
  - Assumed historical `available_at` (`+7` days): `2025-01-14T00:00:00+05:30` = `2025-01-13T18:30:00Z`

## 11. Original Price Representation

Preserve `original_min_price`, `original_max_price`, `original_modal_price`, `original_price_unit`, and `original_currency` before normalisation (with raw source formatting preserved via raw snapshots). Never substitute average/mean/weighted-average price or policy MSP for missing `modal_price`; rows missing `modal_price` cannot be `ACCEPTED` into the primary canonical price dataset.

## 12. Canonical Price Representation

Canonical constants: `price_unit = "INR/quintal"`, `currency = "INR"`.

- **Accepted validity**: `modal_price` must be finite and strictly `> 0`. When present, `min_price` and `max_price` must be finite, strictly `> 0`, and satisfy `min_price <= modal_price <= max_price` (otherwise flag `INVALID_PRICE_ORDERING` and quarantine).
- **Analytical precision policy**: Analytical columns (`min_price`, `max_price`, `modal_price`, `arrival_quantity`, conversion factors) use IEEE-754 **`float64` (`DOUBLE`)** for seamless compatibility with scikit-learn, XGBoost, NumPy, and pandas, while forbidding intermediate display rounding and retaining exact original reported quantities/units in `original_*` and immutable raw bytes.

## 13. Price Unit Normalisation

One quintal equals `100` kilograms. Conversions require verified source unit metadata and explicit `price_conversion_rule_id`:

| Verified original unit | Conversion to `INR/quintal` | Numerical example |
|---|---|---|
| `INR/quintal` | `original_value * 1` | `7,200 INR/quintal -> 7,200.0 INR/quintal` |
| `INR/kg` | `original_value * 100` | `72 INR/kg -> 7,200.0 INR/quintal` |
| `INR/tonne` (`1,000 kg`) | `original_value / 10` | `72,000 INR/tonne -> 7,200.0 INR/quintal` |

Conversions must never be guessed from price magnitude, unverified local units (`bag`, `bale`), or unapproved FX rates. Unknown or incompatible units must be quarantined (`UNKNOWN_PRICE_UNIT` / `INCOMPATIBLE_PRICE_UNIT`).

## 14. Optional Market Arrivals

Arrivals remain optional (`arrival_measurement_status` tracks explicit meaning; missing optional arrivals never invalidate an otherwise valid modal price record):

- **Proposed canonical unit**: `kg` (`1 quintal = 100 kg`, `1 metric tonne = 1,000 kg`), finite and `>= 0` when `AVAILABLE` (explicit verified zero arrivals permitted; missing stays `null`).
- **Semantic & grain separation**: Never treat traded/sold/lot counts as arrivals. When arrivals are reported at market-crop grain while prices are reported at variety grain, arrivals must not be replicated across varieties and summed downstream; grain-specific aggregation or deferral is mandatory.
- **Independent availability**: Independently acquired arrivals retain their own `available_at` and provenance and cannot silently share price availability timestamps.

## 15. Provenance and Snapshot Integrity

Every row records `provenance_uri` (secret-free resource/snapshot reference, zero credentials or private host paths), `snapshot_hash` (64 lowercase hex digits of `SHA-256` over raw bytes), `snapshot_hash_algorithm = "SHA-256"`, `raw_record_locator`, `mapping_version`, `unit_conversion_version`, and `dataset_version`. Raw snapshot hash (`snapshot_hash`), logical record ID (`source_record_id`), revision ID (`revision_id`), and processed dataset build ID (`dataset_version`) remain distinct.

## 16. Primary Keys and Uniqueness

| Layer | Logical uniqueness key | Rule |
|---|---|---|
| Normalised revision layer | `(source_id, source_record_id, revision_id)` | Same revision re-downloaded updates no values and keeps original `first_seen_at` |
| Resolved canonical daily layer | `(series_id, observation_date)` *(or `(series_id, observation_date, as_of)` when multi-cutoff views share one table)* | At most `1` `ACCEPTED` row per key within a dataset build |

`source_record_id` is scoped per `source_id`, not assumed globally unique across providers.

## 17. Duplicate and Revision Handling

Future resolution executes deterministically:

1. Collapse exact duplicate `(source_id, source_record_id, revision_id)` observations.
2. Preserve all revisions in the Normalised Revision Layer.
3. Filter revisions to `available_at <= as_of` and `validation_status == "ACCEPTED"` (excluding unvalidated/quarantined rows).
4. Apply the approved authoritative source precedence policy (e.g., `agmarknet_mandi_prices` over downstream republication `data_gov_in_mandi_prices`, never double-counting shared portals).
5. Select the latest eligible revision deterministically where revision order is verified; quarantine unresolved conflicts (`CONFLICTING_DAILY_OBSERVATION`, `UNRESOLVED_GRADE_CONFLICT`).
6. Never blindly average modal prices, pick min/max arbitrarily, backdate later corrections before `as_of`, or collapse unverified trading sessions as exact duplicates.

## 18. Nullability and Missing Data

- Missing prices, arrivals, grades, units, and timestamps stay `null` (`None` / `NaN` / `SQL NULL`) — never `0`, empty strings (`""`), or forward-filled daily surrogates.
- Calendar gaps produce zero synthetic daily records; regular Monday–Sunday weekly indexing happens downstream during target/feature construction.

## 19. Validation and Quarantine Rules

- `validation_status`: `PENDING_VALIDATION`, `ACCEPTED`, `QUARANTINED`.
- Quarantined records remain diagnosable in staging/quarantine storage and **never** enter the `ACCEPTED` Resolved Canonical Daily Layer.
- Documented `quality_flags` / `quarantine_reason_codes`:
  `MISSING_REQUIRED_FIELD`, `INVALID_OBSERVATION_DATE`, `AMBIGUOUS_DATE_FORMAT`, `UNKNOWN_MARKET_IDENTITY`, `UNKNOWN_COMMODITY_IDENTITY`, `UNKNOWN_VARIETY_IDENTITY`, `UNRESOLVED_GRADE_CONFLICT`, `UNKNOWN_PRICE_UNIT`, `INCOMPATIBLE_PRICE_UNIT`, `MISSING_MODAL_PRICE`, `NON_FINITE_PRICE`, `NON_POSITIVE_PRICE`, `INVALID_PRICE_ORDERING`, `INVALID_ARRIVAL_QUANTITY`, `UNKNOWN_ARRIVAL_UNIT`, `ARRIVAL_SEMANTICS_UNVERIFIED`, `DUPLICATE_SOURCE_RECORD`, `CONFLICTING_DAILY_OBSERVATION`, `AVAILABILITY_UNVERIFIED`, `ASSUMED_HISTORICAL_AVAILABILITY`, `PROVENANCE_INCOMPLETE`.
- Non-critical provenance disclosures (such as `ASSUMED_HISTORICAL_AVAILABILITY`) appear in `quality_flags` with `validation_status = ACCEPTED`, whereas critical defects populate `quarantine_reason_codes` with `validation_status = QUARANTINED`. Genuine unusual price spikes are not automatically quarantined.

## 20. Physical Storage Types

| Logical type | Pandas representation | PyArrow / Parquet representation | DuckDB representation |
|---|---|---|---|
| String | `string` / `str` | `string` | `VARCHAR` |
| Calendar date | `datetime64[us]` (date-normalized) or Arrow `date32` | `date32` | `DATE` |
| UTC timestamp | `datetime64[us, UTC]` | `timestamp[us, tz=UTC]` | `TIMESTAMPTZ` |
| Boolean | `boolean` | `bool` | `BOOLEAN` |
| Canonical analytical numeric | `float64` | `float64` | `DOUBLE` |
| Count | `Int64` | `int64` | `BIGINT` |
| String flags / arrays | `object` / `list[str]` | `list<string>` | `VARCHAR[]` |

## 21. CPU and Storage Considerations

- Processed datasets use column-oriented **Apache Parquet** queried via **DuckDB** with strict column projection and predicate pushdown (`series_id`, `observation_date`, `as_of`).
- Processing respects `docs/resource_budget.md` (`2` default / `4` max CPU threads, no GPU dependency, avoiding unnecessary DataFrame copies or raw payload blob duplication per row).
- Partitioning/compression defaults defer to data-volume benchmarking so small Karnataka datasets (`~35k`–`100k` rows) do not fracture into excessive tiny Parquet files.

## 22. Source-Specific Mapping Requirements

Only directly inspected fields from `config/source_register.yaml`, `docs/source_audits/mandi_prices.md`, and `docs/source_audits/pilot_coverage_audit.md` are mapped below; uninspected portals stay `UNVERIFIED`:

| Source | Verified original field | Canonical field | Transformation | Verification status |
|---|---|---|---|---|
| `agmarknet_mandi_prices` | `State/UT` (CSV) / `state_name` (API filters) | `original_state`, `state`, `state_id` | Trim whitespace; verify `"Karnataka"` -> `"KA"` | Observed CSV (`state_id` mapping pending) |
| `agmarknet_mandi_prices` | `District` / `district_name` | `original_district`, `district`, `district_id` | Trim; preserve district context | Observed CSV (`district_id` pending) |
| `agmarknet_mandi_prices` | `Market` / `market_name` | `original_market`, `market`, `market_id` | Disambiguate within district | Observed CSV (`market_id` pending) |
| `agmarknet_mandi_prices` | `Commodity` / `cmdt_name` | `original_commodity`, `commodity`, `commodity_id` | Preserve physical form; keep `"Cotton"`, `"Groundnut"`, `"Dry Chillies"` separate | Observed CSV (`commodity_id` pending) |
| `agmarknet_mandi_prices` | `Variety` / `variety_name` | `original_variety`, `variety`, `variety_id` | Preserve verbatim (`Kaddi`, `Gejje`, etc.) | Observed CSV (`variety_id` pending) |
| `agmarknet_mandi_prices` | `Grade` / `grade_name` | `original_grade`, `grade`, `grade_id` | Retain distinct grade (`FAQ`, `Local`, etc.) | Observed CSV (conflict policy pending) |
| `agmarknet_mandi_prices` | `Price Date` (`DD-MM-YYYY` CSV) | `observation_date` | Strict `%d-%m-%Y` parse to `Asia/Kolkata` `date32` | Observed CSV (`published_at` missing) |
| `agmarknet_mandi_prices` | `Min Price`, `Max Price`, `Modal Price`, `Price Unit` | `original_*`, `min_price`, `max_price`, `modal_price`, `price_unit` | Strip commas -> float64; `"Rs./Quintal"` -> `INR/quintal` (`* 1.0`) | Observed CSV (formal `Rs./Quintal` equivalence & `205` order checks pending) |
| `agmarknet_mandi_prices` | `arrival_qty` (API metadata; separate Arrival CSVs unparsed) | `arrival_quantity`, `arrival_unit` | Verify unit (`Quintals` vs `Tonnes`) before `* 100` / `* 1000` | `UNVERIFIED` (separate Arrival exports uninspected) |
| `data_gov_in_mandi_prices` | `State`, `District`, `Market`, `Commodity`, `Variety`, `Grade`, `Arrival_Date`, `Min_x0020_Price`, `Max_x0020_Price`, `Modal_x0020_Price` (2023 XML sample) | Canonical identity, `observation_date`, `min_price`, `max_price`, `modal_price` | Parse `DD/MM/YYYY`; deduplicate against AGMARKNET (`price_unit` missing in XML) | `PARTIALLY_VERIFIED` (`Price Unit` `UNVERIFIED`, stale XML, API live schema `UNVERIFIED`) |
| `e-NAM` | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` (no audit document or source entry present on `main`) |
| `Karnataka ReMS` | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` (no audit document or source entry present on `main`) |

## 23. Downstream Forecast Compatibility

- **Coverage audit (`src/kccpi/coverage_audit.py`)**: Reads `state`, `district`, `market`, `commodity`, `variety`, `observation_date` cleanly from either layer without schema conflict.
- **Weekly target construction**: Resolved `ACCEPTED` daily `modal_price` values feed Monday–Sunday (`Asia/Kolkata`) median target aggregation (`>= 2` distinct valid observation days required for `ELIGIBLE` targets under `DATA-04` and `14`-day label maturity under `docs/forecast_contract.md`).
- **Feature engineering & forecasting**: Supports calendar lags, rolling statistics, missingness flags, optional arrivals joins, and point-in-time forecasting gated strictly by `available_at <= forecast_as_of`.

## 24. Synthetic Contract Examples

All examples below use **strictly SYNTHETIC data** and placeholder checksums (`0000...` patterns) solely to illustrate contract behaviour.

### Example A — SYNTHETIC Valid Daily Price (`INR/kg` to `INR/quintal`)

```text
state: "Karnataka", district: "Synthetic District A", market: "Synthetic Market A",
commodity: "Groundnut", variety: "Synthetic Variety G", grade: "FAQ",
observation_date: 2025-01-06,
published_at: 2025-01-06T13:30:00Z, retrieved_at: 2025-01-06T14:00:00Z,
first_seen_at: 2025-01-06T14:00:00Z, available_at: 2025-01-06T18:30:00Z,
availability_basis: "VERIFIED_PUBLICATION_AND_FIRST_SEEN",
original_modal_price: 72.0, original_price_unit: "INR/kg", original_currency: "INR",
modal_price: 7200.0, price_unit: "INR/quintal", currency: "INR",
price_conversion_factor: 100.0, price_conversion_rule_id: "inr_per_kg_to_inr_per_quintal_v1",
validation_status: "ACCEPTED", quarantine_reason_codes: []
```

*(Note: `available_at` equals `2025-01-06T18:30:00Z`, enforcing both `published_at`/`first_seen_at` and completion of local `2025-01-06` (`2025-01-07T00:00:00+05:30`).)*

### Example B — SYNTHETIC Valid Price With Missing Arrivals

```text
modal_price: 7200.0, price_unit: "INR/quintal",
original_arrival_quantity: null, original_arrival_unit: null,
arrival_quantity: null, arrival_unit: null,
arrival_conversion_factor: null, arrival_conversion_rule_id: null,
arrival_measurement_status: "NOT_REPORTED",
validation_status: "ACCEPTED"
```

Missing optional arrivals keep null numerical fields and remain `ACCEPTED`.

### Example C — SYNTHETIC Unknown Price Unit Quarantined

```text
original_modal_price: 7200.0, original_price_unit: "UNVERIFIED", original_currency: "INR",
modal_price: null, price_unit: "INR/quintal", price_conversion_factor: null,
validation_status: "QUARANTINED",
quarantine_reason_codes: ["UNKNOWN_PRICE_UNIT"]
```

Quarantined staging rows remain outside the Resolved Canonical Daily Layer.

### Example D — SYNTHETIC Historical Revision & As-Of Resolution

```text
Revision R1: source_record_id="syn_rec_1", revision_id="rev_1",
  observation_date=2025-01-06, published_at=2025-01-06T19:00:00Z,
  available_at=2025-01-06T19:00:00Z, modal_price=7200.0
Revision R2: source_record_id="syn_rec_1", revision_id="rev_2",
  observation_date=2025-01-06, published_at=2025-01-08T10:00:00Z,
  available_at=2025-01-08T10:00:00Z, modal_price=7350.0
```

- Forecast cutoff `as_of = 2025-01-07T18:30:00Z`: Only `R1` satisfies `available_at <= as_of` -> resolves `modal_price = 7200.0`.
- Forecast cutoff `as_of = 2025-01-09T18:30:00Z`: Both `R1` and `R2` satisfy `available_at <= as_of` -> latest verified eligible revision `R2` resolves `modal_price = 7350.0`.

### Example E — SYNTHETIC Missing Modal Price Quarantined

```text
original_min_price: 6800.0, original_max_price: 7400.0, original_modal_price: null,
min_price: 6800.0, max_price: 7400.0, modal_price: null,
validation_status: "QUARANTINED",
quarantine_reason_codes: ["MISSING_MODAL_PRICE"]
```

Min/max prices cannot manufacture or substitute for `modal_price`.

### Example F — SYNTHETIC Different Arrival Grain Guardrail

Suppose `"Synthetic Market B"` reports `10,000 kg` total daily Groundnut arrivals at market-commodity grain, while prices report two separate varieties (`Variety A`: `6,800.0`, `Variety B`: `7,100.0`). Storing `10,000.0` blindly on both variety rows without preserving market-commodity grain attribution would double-count daily arrivals to `20,000 kg` when aggregated by market. Instead, variety-level price rows carry `arrival_quantity: null` and `arrival_measurement_status: "NOT_APPLICABLE"` (or link via an explicit market-commodity arrivals table) until grain-safe feature joins are built.

## 25. Planned Validation Tests

Future implementation tasks must implement automated offline tests (all currently **UNIMPLEMENTED / PLANNED**) covering:

- Required vs. nullable schema constraints and PyArrow/DuckDB/pandas type round-trips.
- Strict `observation_date` parsing (`Asia/Kolkata`), UTC timestamp normalisation, and rejection of ambiguous dates or missing timezones.
- Geographic homonym isolation (`district` + `market`), commodity-form separation, variety isolation, and unmapped `grade` conflict quarantine.
- Unit conversion accuracy (`INR/kg`, `INR/tonne`, `INR/quintal`, `kg` arrivals) and quarantine of unknown units or non-positive/non-finite/misordered prices.
- Deterministic `source_record_id` / `revision_id` stability, cross-portal deduplication precedence, point-in-time `as_of` revision resolution, future-record exclusion, and `ASSUMED_HISTORICAL_AVAILABILITY` labelling.
- Secret-free `provenance_uri` checks, `64`-hex SHA-256 `snapshot_hash` checks, raw file immutability, arrival-grain anti-double-counting checks, and deterministic Parquet outputs.

## 26. Contract Versioning

- **Initial version**: `1.0.0` (Semantic Versioning):
  - **MAJOR** (`2.0.0`): Incompatible changes to record grain, key uniqueness, required fields, unit semantics, or point-in-time availability rules.
  - **MINOR** (`1.1.0`): Backward-compatible new optional fields, status enums, or verified source mappings.
  - **PATCH** (`1.0.1`): Editorial clarifications preserving schema and rule semantics.
- Incompatible versions require impact analysis, affected downstream dataset regeneration, project-owner approval, and updated validation tests. Existing processed datasets must never be silently reinterpreted.

## 27. Current Implementation Status

- **Specification**: Complete (`v1.0.0`).
- **Implemented**: None (documentation contract only — Pandera/Pydantic/PyArrow schemas, DuckDB DDL, unit normalisers, deduplication resolvers, and snapshot storage builders remain `NOT_IMPLEMENTED`).

## 28. Outstanding Decisions and Limitations

1. Canonical mapping tables (`state_id`, `district_id`, `market_id`, `commodity_id`, `variety_id`, `grade_id`) are not yet built, leaving `Rs./Quintal` equivalence, Groundnut shell-vs-kernel separation, and AGMARKNET grade-conflict policy (`FAQ` vs `Local`) pending downstream validation.
2. Separate AGMARKNET arrival exports (`data/raw/agmarknet/market_arrivals/`), `data.gov.in` live JSON API fields, `e-NAM`, and `Karnataka ReMS` remain `UNVERIFIED` on `main`.
3. Historical AGMARKNET CSVs lack `published_at` and historical revision logs, constraining retrospective evaluations to explicitly labelled `ASSUMED_HISTORICAL_AVAILABILITY` simulations.
