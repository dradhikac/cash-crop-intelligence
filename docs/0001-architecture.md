# ADR 0001 — Core System Architecture and Technology Stack

## 1. Decision Metadata

| Attribute | Value |
|---|---|
| ADR Number | 0001 |
| Title | Core System Architecture and Technology Stack |
| Project | Karnataka Cash Crop Price Intelligence (KCCPI) |
| Status | Accepted — Implementation Pending |
| Decision Version | 1.0.0 |
| Architecture Style | Modular, local-first, batch-oriented architecture |
| Primary Language | Python 3.11 |
| Execution Environment | CPU-only |
| Primary ML Task | Supervised time-series regression |
| Deployment Scope | Production-oriented academic prototype |

## 2. Context

Karnataka Cash Crop Price Intelligence is an agricultural data analytics and machine learning system intended to investigate factors associated with cash crop price movements and generate short-term mandi price forecasts.

The system must support:

- Agricultural market data ingestion.
- Historical data preservation.
- Data validation and standardisation.
- Weather and agricultural data integration.
- Exploratory data analysis.
- Point-in-time feature engineering.
- Chronological machine learning evaluation.
- Baseline forecasting.
- Supervised regression.
- Prediction uncertainty estimation.
- Forecast reliability assessment.
- Model versioning.
- Prediction serving.
- Farmer-facing visualisation.
- Reproducible experimentation.
- Operational monitoring.

The architecture must remain consistent with the following project documents:

- `README.md`
- `docs/product_charter.md`
- `docs/success_criteria.md`
- `docs/forecast_contract.md`

The project is being developed under academic, hardware and resource constraints.

A dedicated GPU, paid cloud infrastructure and distributed computing clusters must not be mandatory requirements.

The architecture must provide meaningful software engineering and machine learning experience without introducing infrastructure that is disproportionate to the project requirements.

## 3. Architectural Drivers

The following factors influence the architectural decision.

### 3.1 CPU-First Execution

All mandatory data processing, feature engineering, model training, evaluation and inference workflows must operate on a conventional CPU-based computer.

### 3.2 Limited Computational Resources

The system must support bounded memory consumption, controlled parallelism and explicitly limited hyperparameter search.

### 3.3 Tabular Time-Series Data

The expected datasets primarily consist of structured agricultural market observations, calendar information, weather measurements and derived historical features.

The architecture should prioritise technologies suitable for tabular and time-indexed data.

### 3.4 Temporal Integrity

The architecture must prevent future information from influencing historical forecasts.

Data availability, source revisions, forecast cutoffs and label maturity must remain traceable.

### 3.5 Reproducibility

Experiments must be reproducible through version-controlled code, configuration, dependency versions, dataset fingerprints and model manifests.

### 3.6 Maintainability

Individual system components must have clearly defined responsibilities and testable interfaces.

### 3.7 Cost Efficiency

The core system must not require paid cloud services, commercial databases or proprietary machine learning platforms.

### 3.8 Responsible Forecasting

The architecture must support baseline fallback, forecast abstention, prediction intervals, data freshness reporting and transparent limitations.

## 4. Decision

KCCPI shall adopt a modular, local-first, batch-oriented architecture implemented primarily in Python 3.11.

The system shall use:

- Python for application and machine learning development.
- pandas and NumPy for data transformation and numerical operations.
- PyArrow and Parquet for analytical dataset storage.
- DuckDB for embedded analytical querying.
- scikit-learn for baseline-compatible machine learning workflows and evaluation.
- XGBoost as an advanced CPU-compatible regression candidate.
- FastAPI for prediction serving.
- Streamlit for the farmer-facing dashboard.
- pytest for automated testing.
- Ruff for linting and formatting.

Supporting libraries may be introduced when they address clearly defined requirements.

The architecture shall favour modular application boundaries over independently deployed microservices.

Distributed processing, streaming infrastructure and container orchestration are excluded from the initial implementation.

## 5. Architecture Overview

The system shall consist of the following logical layers:

1. External data source layer.
2. Data ingestion layer.
3. Data validation and transformation layer.
4. Analytical storage layer.
5. Feature engineering layer.
6. Model training and evaluation layer.
7. Model artifact and registry layer.
8. Prediction service layer.
9. Dashboard layer.
10. Quality assurance and operational monitoring layer.

Each layer must expose clear interfaces to dependent components.

The layers represent logical software boundaries rather than mandatory independently deployed services.

The initial implementation may run on a single computer.

## 6. Logical Architecture Diagram

```mermaid
flowchart TD
    A[External Agricultural Data Sources]
    B[Data Ingestion]
    C[Immutable Raw Data]
    D[Validation and Transformation]
    E[Canonical Parquet Datasets]
    F[DuckDB Analytical Queries]
    G[Point-in-Time Feature Engineering]
    H[Training and Evaluation Datasets]
    I[Baseline Forecasting]
    J[Candidate ML Models]
    K[Chronological Evaluation]
    L[Uncertainty and Reliability Validation]
    M[Manual Model Promotion]
    N[Versioned Model Artifacts]
    O[FastAPI Prediction Service]
    P[Streamlit Dashboard]
    Q[Monitoring and Quality Reports]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    I --> K
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    G --> O
    F --> O
    O --> P
    D --> Q
    K --> Q
    O --> Q
```

The diagram describes the intended logical architecture.

It does not indicate that the components have already been implemented.

## 7. Technology Stack

### 7.1 Core Technologies

| Technology | Architectural Responsibility |
|---|---|
| Python 3.11 | Primary programming language |
| pandas | Tabular data processing |
| NumPy | Numerical operations |
| PyArrow | Columnar data interoperability and Parquet operations |
| Apache Parquet | Persistent analytical dataset format |
| DuckDB | Embedded analytical database |
| scikit-learn | ML pipelines, models, preprocessing and evaluation |
| XGBoost | Advanced gradient-boosted tree regression candidate |
| FastAPI | Prediction and analytical API |
| Streamlit | Interactive dashboard |
| pytest | Automated software testing |
| Ruff | Python linting and formatting |

### 7.2 Supporting Technologies

| Technology | Intended Responsibility |
|---|---|
| Requests | HTTP-based data acquisition |
| Tenacity | Bounded retry handling |
| Pandera | Tabular dataset validation |
| Pydantic | Configuration and API schema validation |
| Uvicorn | ASGI application server |
| Plotly | Interactive dashboard visualisations |
| Joblib | Trusted scikit-learn artifact persistence where appropriate |
| pytest-cov | Test coverage reporting |
| HTTPX | API integration testing |
| Git | Source code version control |
| GitHub | Repository hosting and collaboration |
| GitHub Actions | Continuous integration |
| Python logging | Structured operational logging |

Exact dependency versions shall be selected and locked during environment setup.

This ADR does not claim that dependency compatibility has already been verified.

## 8. Programming Language Decision

### Selected Technology

Python 3.11.

### Rationale

Python provides a mature ecosystem for data engineering, numerical computing, machine learning, API development and testing.

Using one primary language reduces integration complexity across the system.

Python 3.11 is selected as the initial runtime because it provides a suitable balance of modern language features and compatibility with the intended scientific Python ecosystem.

The project shall verify dependency compatibility before locking the environment.

### Alternatives Considered

- R.
- Java.
- Scala.
- Julia.
- Newer Python runtime versions.

R provides strong statistical capabilities but would introduce additional integration considerations for the selected application stack.

Java and Scala provide mature engineering ecosystems but would increase development complexity for this project.

Julia provides numerical computing capabilities but is not necessary for the expected workload.

Newer Python versions may be considered when dependency compatibility and project reproducibility can be preserved.

### Consequences

Positive consequences:

- Consistent language across system components.
- Access to established machine learning libraries.
- Reduced development complexity.
- Strong testing and automation support.

Negative consequences:

- Python interpreter overhead for some workloads.
- Potential dependency compatibility issues.
- Memory overhead when processing large datasets.

Vectorised operations, columnar storage and bounded workloads shall mitigate these limitations.

## 9. Data Processing Decision

### Selected Technologies

pandas and NumPy.

### Rationale

The expected datasets contain structured observations with dates, market identifiers, commodity identifiers, prices and explanatory variables.

pandas supports:

- Tabular transformations.
- Date and time processing.
- Grouped calculations.
- Missing-value handling.
- Joins.
- Rolling statistics.
- Lag feature generation.
- Exploratory data analysis.

NumPy supports efficient numerical operations and interoperability with machine learning libraries.

### Alternatives Considered

- Polars.
- Apache Spark.
- Dask.
- Manual Python loops.

Polars is a credible alternative for high-performance tabular processing but is not required before the project demonstrates a measurable pandas performance limitation.

Spark and Dask introduce additional execution and debugging complexity.

Manual Python loops are unsuitable for many operations that can be performed efficiently through vectorised transformations.

### Consequences

pandas provides a familiar and flexible data processing environment.

However, large intermediate DataFrames may consume substantial memory.

The project shall mitigate memory pressure through:

- Column selection.
- Explicit data types.
- Chunked ingestion where necessary.
- Avoidance of unnecessary DataFrame copies.
- Vectorised operations.
- DuckDB query pushdown where supported.
- Bounded feature generation.

## 10. Analytical Storage Decision

### Selected Technologies

PyArrow and Apache Parquet.

### Rationale

Parquet is a columnar file format suitable for analytical workloads.

It provides:

- Typed data storage.
- Compression.
- Efficient column selection.
- Interoperability with analytical tools.
- Support for partitioned datasets.
- Reduced parsing overhead compared with repeatedly loading text-based files.

PyArrow provides the interface required to read, write and exchange columnar datasets.

### Storage Zones

The system shall distinguish the following storage zones.

| Zone | Responsibility |
|---|---|
| Raw | Immutable source data and acquisition metadata |
| Interim | Cleaned and partially transformed datasets |
| Processed | Canonical validated analytical datasets |
| Artifacts | Trained models and associated metadata |
| Reports | Generated evaluation and operational reports |

The raw zone shall preserve original source payloads where permitted by source licensing.

Processed analytical datasets shall primarily use Parquet.

### Alternatives Considered

- CSV-only storage.
- JSON-only storage.
- SQLite-only storage.
- Remote object storage.

CSV remains useful for source exchange and small human-readable exports but is not the preferred canonical analytical storage format.

JSON is useful for metadata and API responses but is less suitable for large tabular analytical datasets.

SQLite is appropriate for many transactional applications but is not selected as the primary analytical dataset format.

Remote object storage may be introduced later if deployment requirements justify it.

### Consequences

Parquet improves analytical interoperability and reduces repeated text parsing.

However:

- Files are not directly human-readable.
- Schema evolution requires explicit handling.
- Excessive partitioning can create inefficient small files.
- Parquet does not provide transactional database semantics by itself.

Dataset versioning, schema validation and controlled writes shall address these limitations.

## 11. Analytical Database Decision

### Selected Technology

DuckDB.

### Rationale

DuckDB is an embedded analytical database designed for analytical SQL workloads.

It can query Parquet datasets directly without requiring a separate database server.

DuckDB shall support:

- Historical price queries.
- Data coverage analysis.
- Analytical joins.
- Aggregations.
- Exploratory analysis.
- Feature extraction where appropriate.
- Dashboard analytical queries through the service layer.

The initial authoritative analytical datasets shall remain versioned Parquet files.

DuckDB shall provide an analytical access layer rather than an independent, conflicting source of truth.

### Alternatives Considered

- PostgreSQL.
- SQLite.
- MySQL.
- Cloud data warehouses.
- pandas-only analytical querying.

PostgreSQL is a strong alternative when multi-user transactional workloads or concurrent writes become necessary.

SQLite is suitable for lightweight transactional storage but is less directly aligned with the intended columnar analytical workload.

Cloud data warehouses introduce infrastructure and potential cost requirements.

A pandas-only approach would require more data to be loaded into application memory for some analytical operations.

### Consequences

Positive consequences:

- No dedicated database server.
- SQL-based analytical access.
- Direct Parquet interoperability.
- Reduced infrastructure complexity.

Negative consequences:

- Limited suitability for highly concurrent transactional workloads.
- Concurrent writes require careful coordination.
- Operational access patterns must be controlled.

The initial system shall use a controlled writer model and read-oriented analytical access.

Training and ingestion processes must not expose partially written datasets to the prediction service.

## 12. Data Ingestion Architecture

The initial ingestion system shall use scheduled or manually triggered batch workflows.

Potential data sources include:

- AGMARKNET.
- Government open-data portals.
- eNAM.
- Karnataka agricultural market sources.
- IMD.
- NASA POWER.
- Other verified agricultural and meteorological sources.

All sources are candidates until accessibility, licensing, coverage and field semantics have been verified.

### Ingestion Responsibilities

The ingestion layer shall:

- Retrieve source records.
- Apply bounded network timeouts.
- Retry transient failures using controlled backoff.
- Preserve original payloads.
- Record source metadata.
- Record acquisition timestamps.
- Generate dataset fingerprints.
- Support incremental ingestion where source capabilities permit.
- Prevent duplicate processing.
- Report ingestion failures.

The ingestion layer must not silently fabricate missing source records.

Source-specific logic shall be implemented through adapters with documented interfaces.

## 13. Data Validation Architecture

### Selected Technologies

Pandera and Pydantic.

Pandera shall be used where appropriate for DataFrame-level validation.

Pydantic shall be used for structured configuration, application metadata and API request-response validation.

### Validation Responsibilities

The system shall validate:

- Required columns.
- Data types.
- Canonical identifiers.
- Observation dates.
- Price units.
- Price validity.
- Duplicate records.
- Conflicting records.
- Missing values.
- Source metadata.
- Temporal availability fields.

Invalid records must be quarantined or rejected according to documented rules.

The system must distinguish validation failures from genuine missing agricultural observations.

Data quality reports shall record the number of accepted, rejected and quarantined records.

## 14. Feature Engineering Architecture

Feature engineering shall be implemented as a dedicated, reusable module.

Feature generation must comply with the forecast contract.

### Planned Feature Categories

- Historical price lags.
- Rolling price averages.
- Rolling price medians.
- Historical volatility.
- Price momentum.
- Seasonal indicators.
- Market arrivals.
- Weather observations.
- Harvest and crop calendar indicators.
- Related-market information.
- Data availability indicators.
- Missing-value indicators.

External features shall be included only when their meaning, availability and relevance can be justified.

### Point-in-Time Requirements

Every feature must be generated using information available at the forecast cutoff.

The system shall preserve:

- Canonical series identity.
- Observation timestamps.
- Information availability timestamps.
- Calendar-based lag semantics.
- Missing intermediate weeks.
- Source revision information where available.

Training and inference shall use equivalent feature definitions.

The feature engineering layer must not depend on future target values.

## 15. Machine Learning Framework Decision

### Selected Technology

scikit-learn.

### Rationale

scikit-learn provides established implementations of:

- Regression algorithms.
- Preprocessing transformations.
- Machine learning pipelines.
- Evaluation metrics.
- Hyperparameter search.
- Feature importance techniques.
- Time-series-compatible validation utilities.

The framework is suitable for structured tabular forecasting when time-series observations are converted into point-in-time feature vectors.

KCCPI shall use explicit chronological validation logic where standard library splitters do not fully satisfy the forecast contract.

### Planned Responsibilities

scikit-learn shall support:

- Ridge Regression.
- Elastic Net Regression.
- Random Forest Regression.
- Histogram-based Gradient Boosting Regression.
- Training-fitted preprocessing.
- Model evaluation.
- Pipeline construction.
- Bounded hyperparameter search.
- Permutation importance.

Simple forecasting baselines may use dedicated Python implementations with compatible interfaces.

### Alternatives Considered

- TensorFlow.
- PyTorch.
- Automated machine learning frameworks.
- Statistical forecasting libraries.

Statistical forecasting libraries may be introduced later for justified comparison experiments.

Automated machine learning frameworks may increase computational cost and obscure experiment decisions.

TensorFlow and PyTorch are not required for the initial tabular regression architecture.

### Consequences

scikit-learn provides a consistent framework for multiple candidate models.

However, its general-purpose estimators do not automatically enforce temporal integrity.

KCCPI must explicitly implement and test chronological splitting, label maturity, point-in-time feature construction and cross-series isolation.

## 16. Advanced Model Decision

### Selected Technology

XGBoost.

### Rationale

XGBoost provides gradient-boosted decision trees suitable for structured tabular data.

It can represent:

- Nonlinear relationships.
- Interactions between explanatory variables.
- Threshold-based behaviour.
- Complex seasonal and historical patterns.
- Missing feature values under documented model-specific rules.

XGBoost supports CPU-based histogram tree construction.

### Initial CPU Configuration

The initial XGBoost configuration shall use:

- `tree_method="hist"`
- `device="cpu"`
- `n_jobs=2`
- An explicitly configured random seed.
- Bounded tree depth.
- Bounded estimator count.
- Regularisation.
- Validation-based early stopping where applicable.

The selected dependency version must support the configured parameters.

Exact model hyperparameters shall be determined during chronological validation.

### Alternatives Considered

- LightGBM.
- CatBoost.
- Deep neural networks.
- Random Forest as the only advanced model.

LightGBM and CatBoost are credible tabular learning alternatives.

They are not mandatory because maintaining multiple external boosting frameworks would increase dependency and experimental complexity.

Random Forest shall remain a candidate through scikit-learn.

### Consequences

XGBoost introduces a capable advanced regression candidate without requiring GPU infrastructure.

However:

- Hyperparameter tuning can be computationally expensive.
- Complex trees can overfit.
- Feature importance can be misleading.
- Performance may deteriorate under distribution shifts.
- Advanced models may fail to outperform naive baselines.

XGBoost is selected as an architectural capability, not as a predetermined winning model.

The final forecasting method must be selected using documented validation evidence.

## 17. Model Candidate Strategy

The project shall evaluate models in increasing order of complexity.

| Order | Candidate | Purpose |
|---|---|---|
| 1 | Persistence baseline | Establish the simplest meaningful forecast |
| 2 | Rolling median baseline | Evaluate recent historical smoothing |
| 3 | Seasonal naive baseline | Evaluate historical seasonal recurrence |
| 4 | Ridge Regression | Establish a regularised linear benchmark |
| 5 | Elastic Net Regression | Evaluate combined L1 and L2 regularisation |
| 6 | Random Forest | Evaluate nonlinear bagged trees |
| 7 | Histogram Gradient Boosting | Evaluate efficient boosted trees |
| 8 | XGBoost | Evaluate advanced regularised gradient boosting |

This order represents the planned experimentation sequence rather than a ranking of expected performance.

No candidate is guaranteed to outperform another.

## 18. Model Training Architecture

Model training shall execute as an offline batch process.

Training must remain separate from API request handling.

### Training Workflow

1. Load a versioned canonical dataset.
2. Validate dataset integrity.
3. Construct point-in-time features.
4. Construct mature forecasting labels.
5. Create chronological data partitions.
6. Evaluate mandatory baselines.
7. Train candidate models.
8. Perform bounded hyperparameter tuning.
9. Evaluate generalisation.
10. Calibrate prediction intervals where appropriate.
11. Validate reliability and fallback behaviour.
12. Generate evaluation reports.
13. Persist candidate model artifacts.
14. Review release acceptance criteria.
15. Manually promote an eligible forecasting method.

The final test dataset must not be used for repeated model selection.

The prediction service must never train a model in response to a user request.

## 19. Evaluation Architecture

The evaluation layer shall implement the project success criteria.

Required evaluation capabilities include:

- Chronological train-validation-test partitions.
- Rolling-origin validation.
- Label maturity enforcement.
- Temporal leakage prevention.
- Baseline comparison.
- Mean Absolute Error.
- Root Mean Squared Error.
- Weighted Absolute Percentage Error.
- Baseline skill score.
- Commodity-level evaluation.
- Market-level evaluation.
- Forecast coverage analysis.
- Prediction interval evaluation.
- Resource usage measurement.

The same forecast semantics must apply to every candidate model.

Evaluation outputs shall be persisted as versioned reports.

## 20. Prediction Uncertainty Architecture

The system shall support prediction intervals around eligible point forecasts.

A suitable calibration approach, such as residual-based or conformal prediction, may be evaluated using chronological calibration data.

The calibration method must account for the limitations of time-dependent agricultural data.

The project shall not claim guaranteed distribution-free coverage when the assumptions required for such guarantees are not established.

Prediction interval evaluation shall consider:

- Empirical coverage.
- Interval width.
- Calibration sample size.
- Commodity-level behaviour.
- Market-level behaviour.
- Temporal distribution changes.

Unvalidated prediction intervals must not be released as calibrated estimates.

## 21. Model Registry and Artifact Architecture

The initial system shall use a lightweight local model registry.

A dedicated external model registry service is not mandatory.

Each model release shall have a unique artifact identifier.

### Required Artifact Contents

- Trained model.
- Preprocessing artifact where required.
- Feature configuration.
- Feature schema.
- Training manifest.
- Dataset fingerprint.
- Model hyperparameters.
- Evaluation metrics.
- Calibration metadata.
- Reliability configuration.
- Forecast contract version.
- Dependency information.
- Git commit identifier.
- Model card.
- Artifact checksums.

### Serialization Policy

XGBoost models should use the framework's supported native model format, such as JSON or UBJSON.

Trusted scikit-learn artifacts may use Joblib where appropriate.

Joblib and pickle-based artifacts must never be loaded from untrusted sources.

Artifact compatibility must be validated before loading.

### Model Promotion

A model shall not become active merely because training has completed.

Promotion requires documented evaluation and manual approval.

Previously released artifacts shall remain available for rollback according to the retention policy.

The active model reference must be updated through a controlled operation.

## 22. API Architecture Decision

### Selected Technology

FastAPI.

### Rationale

FastAPI supports:

- Typed request and response schemas.
- Automatic OpenAPI documentation.
- Input validation.
- Python-native application development.
- Integration testing.
- Structured HTTP error handling.

It provides a suitable boundary between forecasting logic and user-facing applications.

### Planned API Responsibilities

The API shall expose operations for:

- Service health.
- Service readiness.
- Supported markets and commodities.
- Historical price retrieval.
- Latest observed price retrieval.
- Forecast retrieval.
- Model metadata.
- Data freshness information.

Exact endpoint paths and response schemas shall be defined during API implementation.

### Serving Policy

The service shall load approved forecasting artifacts and compatible data snapshots.

The initial release shall favour precomputed weekly forecasts or bounded inference using prepared features.

Prediction requests must not trigger:

- Model training.
- Full dataset ingestion.
- External source downloads.
- Unbounded feature generation.
- Hyperparameter tuning.

### Alternatives Considered

- Flask.
- Django.
- Direct dashboard-to-model integration.

Flask is a lightweight alternative but would require additional explicit integration for some schema validation and documentation capabilities.

Django provides a comprehensive web application framework but introduces capabilities that are unnecessary for the initial service.

Direct dashboard-to-model integration would weaken the separation between presentation and forecasting logic.

### Consequences

FastAPI introduces a clear service contract and testable application boundary.

It also introduces an additional process and HTTP interface that must be configured and maintained.

The initial service may run locally using Uvicorn.

## 23. Dashboard Architecture Decision

### Selected Technologies

Streamlit and Plotly.

### Rationale

Streamlit supports rapid development of interactive Python-based analytical applications.

Plotly supports interactive charts suitable for historical price analysis and uncertainty visualisation.

The combination allows the project to prioritise agricultural insights and forecasting quality without requiring a separate frontend engineering stack.

### Dashboard Responsibilities

The dashboard shall display:

- Commodity selection.
- Market selection.
- Historical price trends.
- Latest observed price.
- Forecast target period.
- Predicted weekly price.
- Prediction interval when validated.
- Forecast output state.
- Reliability information.
- Data freshness.
- Relevant explanatory factors.
- Warnings and limitations.

### Integration Policy

The dashboard shall consume the prediction service interface.

Forecasting business logic must not be duplicated inside dashboard code.

The dashboard must not load untrusted model artifacts or independently redefine forecast semantics.

### Alternatives Considered

- React.
- Angular.
- Vue.
- Dash.
- Custom HTML and JavaScript.

React, Angular and Vue provide greater frontend flexibility but introduce additional development and maintenance requirements.

Dash is a credible Python-based dashboard alternative.

Streamlit is selected for the initial implementation because it reduces frontend development complexity.

### Consequences

Streamlit supports rapid dashboard development.

However:

- Advanced interface customisation may be limited.
- Large-scale concurrent user workloads may require a different deployment strategy.
- Application reruns require careful caching.
- Mobile usability must be explicitly tested.

Caching shall use appropriate dataset and artifact version identifiers to avoid stale forecast displays.

## 24. Testing Architecture Decision

### Selected Technology

pytest.

### Rationale

pytest supports:

- Unit tests.
- Integration tests.
- End-to-end smoke tests.
- Reusable fixtures.
- Parameterised test cases.
- Exception testing.
- Temporary test environments.
- Coverage integration.

### Test Pyramid

The project shall maintain:

- A broad base of fast unit tests.
- Focused integration tests.
- A smaller set of end-to-end smoke tests.

### Critical Test Areas

- Data schema validation.
- Unit conversion.
- Duplicate handling.
- Calendar boundaries.
- Weekly median calculations.
- Missing-week semantics.
- Feature availability.
- Temporal leakage.
- Cross-series isolation.
- Training-inference consistency.
- Model artifact loading.
- API validation.
- Baseline fallback.
- Forecast abstention.
- Dashboard integration.

Tests shall primarily use small synthetic datasets and controlled fixtures.

The standard test suite must not require internet access or real external data downloads.

Tests requiring external services shall be separately identified.

### Alternatives Considered

- Python unittest.
- Manual testing only.

Python unittest remains a valid standard-library testing framework.

pytest is selected because its fixture and parameterisation capabilities suit the expected data and ML testing requirements.

Manual testing alone is insufficient for reproducible quality assurance.

## 25. Code Quality Decision

### Selected Technology

Ruff.

### Rationale

Ruff provides fast Python linting and formatting.

It reduces the need to configure multiple overlapping code quality tools.

Ruff shall support:

- Import organisation.
- Unused import detection.
- Common Python error detection.
- Selected code quality rules.
- Consistent formatting.

### Alternatives Considered

- Flake8.
- Black.
- isort.
- Pylint.

These tools remain valid alternatives.

Ruff is selected to reduce tooling complexity and execution overhead.

### Consequences

The project gains consistent automated code quality checks.

However, linting does not establish application correctness, data integrity or machine learning validity.

Automated tests and technical reviews remain mandatory.

Static type checking may be introduced separately using mypy where appropriate.

## 26. CPU-First Architecture

CPU efficiency is a mandatory architectural constraint.

### Initial Resource Policy

| Resource | Initial Target |
|---|---|
| GPU dependency | None |
| Default model-processing threads | 2 |
| Maximum configurable processing threads | 4 |
| Peak pilot training memory | 4 GB |
| Single final-model training run | 30 minutes |
| Hyperparameter search | Bounded |
| Paid cloud services | Not required |

Numerical resource targets are provisional and consistent with the project success criteria.

Actual resource usage must be benchmarked.

### CPU Optimisation Strategy

The project shall use:

- Vectorised numerical operations.
- Columnar data storage.
- Efficient analytical queries.
- Bounded dataset loading.
- Controlled model complexity.
- Limited hyperparameter trials.
- Early stopping where appropriate.
- Cached deterministic transformations.
- Offline training.
- Precomputed analytical outputs where beneficial.

### Parallelism Policy

The project shall avoid uncontrolled nested parallelism.

When a model uses multiple CPU threads, outer hyperparameter search parallelism should remain restricted.

BLAS, OpenMP and other native thread pools must be controlled where necessary.

DuckDB and PyArrow thread usage shall also be considered in the total resource budget.

The resource budget document shall define the detailed configuration and benchmarking procedure.

## 27. Decision to Exclude Deep Learning

Deep learning is excluded from the mandatory initial architecture.

This includes mandatory use of:

- LSTM.
- GRU.
- Transformer-based forecasting models.
- Deep neural network regression.
- TensorFlow-based forecasting pipelines.
- PyTorch-based forecasting pipelines.

### Rationale

The expected project datasets are primarily structured tabular observations.

Tree-based and regularised linear models provide credible approaches for such data.

Deep learning may introduce:

- Increased training complexity.
- Larger computational requirements.
- Additional tuning requirements.
- Greater data requirements for some architectures.
- More difficult debugging.
- Additional deployment dependencies.

Deep learning is not inherently unsuitable for agricultural forecasting.

It is excluded because its incremental value has not been established for the initial KCCPI workload.

### Reconsideration Conditions

Deep learning may be evaluated later if:

- Sufficient historical data becomes available.
- Existing models demonstrate identifiable limitations.
- A specific neural architecture addresses those limitations.
- The experiment fits the computational budget.
- The comparison can be conducted without temporal leakage.
- Expected benefits justify additional complexity.

## 28. Decision to Exclude Apache Kafka

Apache Kafka is excluded from the initial architecture.

### Rationale

KCCPI primarily processes agricultural observations through periodic batch ingestion.

The forecast horizon is weekly.

The system does not currently require:

- High-throughput continuous event ingestion.
- Distributed event streaming.
- Real-time event processing.
- Multiple independent streaming consumers.
- Sub-second forecasting updates.

Kafka would introduce broker management, topic configuration, event serialization, consumer coordination and operational monitoring requirements.

These requirements are disproportionate to the initial workload.

### Selected Alternative

The project shall use:

- Scheduled batch ingestion.
- Immutable source snapshots.
- Incremental processing where appropriate.
- Versioned datasets.
- Structured ingestion logs.
- Idempotent processing.

### Reconsideration Conditions

Kafka or another event-streaming platform may be reconsidered if future requirements introduce sustained real-time event volumes, multiple consumers or independently scalable streaming pipelines.

## 29. Decision to Exclude Kubernetes

Kubernetes is excluded from the initial architecture.

### Rationale

The initial system is intended to operate on a single CPU-based computer.

It does not currently require:

- Distributed container orchestration.
- Automatic horizontal scaling.
- Multi-node workload scheduling.
- Cluster-level service discovery.
- Complex deployment coordination.

Kubernetes would introduce cluster configuration, networking, deployment manifests, resource scheduling and operational overhead.

### Selected Alternative

The initial system shall use:

- A Python virtual environment.
- Version-controlled dependencies.
- Documented local execution commands.
- Uvicorn for API serving.
- Streamlit for dashboard serving.
- Local filesystem-based datasets and artifacts.

Docker may be considered later as an optional packaging mechanism.

Docker is not a mandatory prerequisite for initial development.

### Reconsideration Conditions

Container orchestration may be reconsidered if verified deployment requirements introduce multiple nodes, independent scaling, high availability or complex operational workloads.

## 30. Other Architectural Alternatives

| Alternative | Decision | Reason |
|---|---|---|
| Apache Spark | Deferred | Distributed processing is not currently justified |
| Dask | Deferred | Additional parallel execution complexity |
| Airflow | Deferred | Initial batch workflows can use simpler scheduling |
| MLflow server | Deferred | Local manifests and artifact registry are sufficient initially |
| Dedicated feature store | Deferred | Point-in-time feature modules and versioned datasets are sufficient initially |
| Redis | Deferred | No demonstrated requirement for distributed caching |
| PostgreSQL | Deferred | No demonstrated multi-user transactional workload |
| React frontend | Deferred | Streamlit satisfies initial dashboard requirements |
| Cloud-only architecture | Rejected for initial scope | Conflicts with local-first and cost constraints |
| GPU-dependent architecture | Rejected for initial scope | Conflicts with mandatory CPU-only execution |

Deferred technologies may be reconsidered through future ADRs when evidence establishes a concrete requirement.

## 31. Module Organisation

The application shall use a modular Python package under `src/kccpi`.

Planned logical modules include:

- Configuration.
- Data ingestion.
- Source adapters.
- Data validation.
- Data transformation.
- Analytical storage.
- Feature engineering.
- Baseline forecasting.
- Model training.
- Model evaluation.
- Prediction uncertainty.
- Reliability assessment.
- Model registry.
- Prediction service.
- Monitoring.
- Dashboard integration.

The exact package structure shall be defined during the repository scaffolding phase.

This ADR does not authorise the creation of implementation modules.

## 32. Dependency and Configuration Management

The project shall use `pyproject.toml` as the primary Python project configuration file.

Dependency versions shall be resolved and recorded through a reproducible dependency management process.

The Python runtime version shall be explicitly documented.

Application configuration shall be separated from implementation logic.

Configuration may include:

- Data directories.
- Source endpoints.
- CPU thread limits.
- Model parameters.
- Forecast settings.
- Validation thresholds.
- Logging levels.
- Artifact locations.

Secrets must not be hardcoded.

Local environment variables and ignored configuration files may be used for credentials where required.

## 33. Version Control and AI-Assisted Development

Git shall be used as the authoritative source code version control system.

GitHub may be used for repository hosting, collaboration and continuous integration.

Antigravity and GitHub Copilot may assist with implementation, review and debugging.

AI-generated code must remain subject to:

- Explicit task scope.
- Manual or independent review.
- Automated testing.
- Temporal leakage checks.
- Security checks.
- Resource budget checks.
- Git diff inspection.
- Documented acceptance criteria.

AI coding agents must not fabricate test results, dataset availability or model performance.

Changes must be committed using meaningful, atomic commit messages.

Automatic commits may be permitted when explicitly authorised and when the relevant success gate passes.

Automatic pushes are not permitted without explicit authorisation.

## 34. Continuous Integration Architecture

GitHub Actions shall be used for lightweight continuous integration.

The planned CI workflow shall verify:

- Supported Python environment.
- Dependency installation.
- Ruff linting.
- Ruff formatting checks.
- Unit tests.
- Selected integration tests.
- Test coverage.
- Critical forecasting contract tests.

CI shall primarily use synthetic or small approved test fixtures.

CI must not depend on:

- Full historical dataset downloads.
- Paid services.
- GPU resources.
- Long-running model training.
- Unavailable private credentials.

The exact CI configuration shall be implemented in a later step.

## 35. Security Architecture

The system shall apply basic security and data protection practices appropriate to its deployment scope.

Requirements include:

- No hardcoded credentials.
- No committed secrets.
- Validated external inputs.
- Bounded network requests.
- Trusted model artifact loading.
- Controlled filesystem access.
- Dependency version management.
- Sanitised operational logs.
- Documented source licensing.
- Minimal collection of personal information.

The initial application shall be treated as a local prototype.

Public deployment would require additional security review, authentication and access control decisions, HTTPS configuration and operational safeguards.

## 36. Operational Architecture

The system shall support lightweight operational monitoring without requiring enterprise monitoring infrastructure.

### Monitoring Categories

- Ingestion success and failure.
- Source availability.
- Data freshness.
- Missing observations.
- Validation failures.
- Feature distribution changes.
- Forecast coverage.
- Baseline fallback frequency.
- Abstention frequency.
- Prediction latency.
- Model performance after labels mature.

Monitoring outputs may initially be stored as structured logs and versioned reports.

Alerts may be introduced when justified by operational requirements.

### Retraining Policy

Retraining shall be a controlled offline operation.

A newly trained model must not automatically replace the active model.

Manual promotion and rollback shall remain mandatory.

## 37. Architecture Consequences

### 37.1 Positive Consequences

The selected architecture provides:

- CPU-compatible execution.
- Low infrastructure overhead.
- Clear separation of responsibilities.
- Reproducible machine learning workflows.
- Efficient local analytical storage.
- Testable data processing components.
- Multiple forecasting model candidates.
- Explicit temporal integrity requirements.
- A documented prediction service boundary.
- Rapid dashboard development.
- Incremental development opportunities.
- Reduced mandatory operating cost.

### 37.2 Negative Consequences

The selected architecture also introduces limitations:

- Single-machine processing capacity.
- Potential pandas memory pressure.
- Limited concurrent transactional workloads.
- Additional API and dashboard process management.
- Manual model promotion responsibilities.
- Limited initial horizontal scalability.
- Dependency compatibility maintenance.
- Streamlit interface customisation constraints.
- Local storage backup responsibilities.

### 37.3 Accepted Trade-Off

KCCPI prioritises correctness, reproducibility, maintainability and resource efficiency over premature scalability.

The architecture accepts limited initial deployment scale in exchange for reduced implementation complexity.

## 38. Architectural Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Large datasets exceed memory | Column selection, bounded processing and DuckDB queries |
| Source schema changes | Source adapters and explicit validation |
| Missing or delayed observations | Availability tracking, fallback and abstention |
| Temporal leakage | Point-in-time features and contract tests |
| Advanced models overfit | Chronological validation and regularisation |
| Model fails to outperform baseline | Retain an eligible baseline |
| Model artifacts become incompatible | Version metadata and compatibility validation |
| Dataset corruption | Immutable raw data and checksums |
| Concurrent writes expose partial data | Controlled writers and atomic publication |
| Dashboard displays stale information | Version-aware caching and freshness indicators |
| Dependency conflicts | Locked dependencies and clean environment tests |
| AI-generated implementation errors | Scoped tasks, independent review and automated tests |
| CPU oversubscription | Explicit thread budgets and bounded parallelism |

## 39. Architecture Evolution Policy

The architecture shall evolve through documented decisions rather than uncontrolled technology additions.

A new ADR shall be considered when introducing changes to:

- Primary programming language.
- Storage technology.
- Forecasting architecture.
- Model serving strategy.
- Distributed processing.
- Deployment topology.
- Model registry.
- Scheduling infrastructure.
- Security boundaries.
- Major external dependencies.

Every architectural change should document:

- Context.
- Problem being addressed.
- Proposed decision.
- Alternatives.
- Supporting evidence.
- Resource implications.
- Migration requirements.
- Positive consequences.
- Negative consequences.

Existing ADRs must remain available as historical decision records.

Superseded decisions shall reference their replacement ADRs.

## 40. Acceptance Criteria

ADR 0001 is considered complete when:

- Architectural context is documented.
- The selected architecture is explicit.
- The core technology stack is defined.
- Technology choices are justified.
- Relevant alternatives are evaluated.
- Positive and negative consequences are documented.
- CPU-first execution is mandatory.
- Deep learning exclusion is justified.
- Kafka exclusion is justified.
- Kubernetes exclusion is justified.
- Data engineering and ML responsibilities are separated.
- Training and inference boundaries are defined.
- Temporal integrity requirements are preserved.
- Testing and reproducibility are architectural requirements.
- Model fallback and abstention are supported.
- Future architectural evolution is documented.

Acceptance of this ADR authorises the architecture as the initial implementation direction.

It does not establish that the architecture has already been implemented, benchmarked or validated.

## 41. Related Documents

- `README.md`
- `docs/product_charter.md`
- `docs/success_criteria.md`
- `docs/forecast_contract.md`

Future supporting documents shall include:

- Resource budget.
- Data source register.
- Data schema specification.
- Feature registry.
- Model evaluation specification.
- Model cards.
- Data cards.
- API contract.
- Operational runbook.

## 42. Official Technology References

- Python: https://docs.python.org/3.11/
- pandas: https://pandas.pydata.org/docs/
- NumPy: https://numpy.org/doc/
- Apache Arrow: https://arrow.apache.org/docs/python/
- Apache Parquet: https://parquet.apache.org/docs/
- DuckDB: https://duckdb.org/docs/
- scikit-learn: https://scikit-learn.org/stable/
- XGBoost: https://xgboost.readthedocs.io/
- FastAPI: https://fastapi.tiangolo.com/
- Streamlit: https://docs.streamlit.io/
- pytest: https://docs.pytest.org/
- Ruff: https://docs.astral.sh/ruff/

These references identify the official documentation for the selected technologies.

Exact version-specific behaviour shall be verified during implementation.

## 43. Final Decision Statement

KCCPI shall use a modular, CPU-first, local-first and batch-oriented architecture based on Python 3.11 and established open-source data engineering and machine learning technologies.

The architecture shall prioritise reliable data, point-in-time correctness, baseline-driven model evaluation, reproducibility, maintainability and responsible forecast delivery.

Infrastructure complexity shall be introduced only when supported by demonstrated project requirements.

The project shall not select technologies merely because they are popular or associated with large-scale production systems.

The architecture supports a production-oriented academic prototype rather than claiming enterprise-scale production readiness.

**KCCPI provides analysis, not investment advice.**