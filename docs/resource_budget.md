# KCCPI — Runtime and Resource Budget

## Document Status

CPU resource budget and computational efficiency policy defined.

Runtime enforcement utilities and empirical benchmark verification remain pending implementation in subsequent authorised tasks.

## 1. Purpose

This document defines the development runtime, CPU resource budget, memory-efficiency rules, and computational assumptions for Karnataka Cash Crop Price Intelligence (KCCPI).

The project is designed to operate on ordinary CPU-based development machines without requiring specialised GPU infrastructure or mandatory paid cloud computing services.

## 2. Python Runtime

The approved project runtime is Python 3.11.x.

The repository declares its intended Python runtime using the root-level `.python-version` file.

The runtime declaration is:

```text
3.11
```

Python 3.11 was selected as part of the approved architecture to establish a consistent development environment for data engineering, machine learning, API development, dashboard development and automated testing.

Compatibility with specific dependency versions must be verified during dependency configuration and installation.

The `.python-version` file is a runtime declaration for compatible development tools. It does not install Python, enforce interpreter selection independently or guarantee dependency reproducibility.

## 3. CPU-Only Execution

All mandatory project workflows must support CPU-only execution.

This requirement applies to:

- Data ingestion.
- Data validation.
- Data transformation.
- Feature engineering.
- Exploratory data analysis.
- Baseline forecasting.
- Machine learning training.
- Model evaluation.
- Prediction interval estimation.
- Forecast inference.
- API execution.
- Dashboard execution.
- Automated testing.
- Continuous integration.

The project must not require:

- NVIDIA CUDA.
- GPU acceleration.
- GPU-only dependencies.
- Distributed computing clusters.
- Mandatory paid cloud infrastructure.

The availability of a GPU on a development machine must not be a prerequisite for successful project execution.

## 4. Resource Efficiency Principles

The implementation shall prioritise:

- Bounded CPU parallelism.
- Efficient memory usage.
- Appropriate analytical storage formats.
- Bounded model complexity.
- Controlled hyperparameter optimisation.
- Efficient data transformations.
- Lightweight automated tests.
- Reproducible execution.

Detailed thread limits, memory budgets, training-duration targets and resource measurement procedures are defined in the sections below, consistent with the approved architecture and success criteria.

## 5. Runtime Verification

Verify the active Python interpreter using:

```bash
python --version
```

Expected output:

```text
Python 3.11.x
```

Here, x represents an installed Python 3.11 patch release.

This is an expected output pattern, not an observed execution result.

A stricter runtime check may be performed using:

```bash
python -c "import sys; assert sys.version_info[:2] == (3, 11), sys.version; print('Python 3.11 runtime verified')"
```

Actual verification results must be recorded in the task handoff.

## 6. Current Limitations

The runtime declaration and resource budget policy do not establish:

- Installed dependency compatibility.
- Complete environment reproducibility.
- Implemented runtime enforcement.
- Measured memory consumption.
- Measured training duration.
- Verified CPU thread compliance.
- Model performance.
- Production readiness.

These properties require separate implementation and verification.

## 7. Resource Budget Summary

| Resource | Default or Target | Maximum or Constraint |
|---|---|---|
| Python runtime | Python 3.11.x | Python 3.11 series |
| CPU threads | 2 | Configurable maximum of 4 |
| GPU requirement | None | No mandatory GPU dependency |
| Pilot training peak memory | Provisional 4 GB target | Subject to benchmarking |
| Single final-model training duration | Provisional 30-minute target | Subject to benchmarking |
| Concurrent model-training jobs | 1 | No uncontrolled concurrent training |
| Hyperparameter search | Small and bounded | Explicit search budget required |
| Cloud infrastructure | Local-first | No mandatory paid cloud services |
| Automated tests | Lightweight synthetic fixtures | No mandatory large dataset processing |

**Policy vs. Targets**: Runtime selection, GPU exclusion, thread caps (`2` default, `4` maximum), sequential training, and bounded search are mandatory configuration policies. Peak memory (`4 GB`) and single final-model duration (`30 minutes`) are provisional performance targets, not achieved measurements.

## 8. CPU Thread Management

The default model-training configuration is **two CPU threads**, with a **configurable maximum of four CPU threads**.

When executing on a machine with fewer available CPU cores or constrained capacity, the implementation must use fewer threads and must never assume that four threads are always available.

Mandatory thread-management requirements:

- Centralised thread configuration across modules.
- Validation of configured thread limits before execution (rejecting values below 1 or above 4).
- No unrestricted parallelism.
- No uncontrolled nested parallelism.
- Sequential model experiments by default.
- Explicit resource configuration for applicable libraries.
- Consistent CPU thread limits across training and evaluation.
- Lightweight CPU usage during ordinary API and dashboard requests.

Unrestricted defaults are prohibited, including:

```python
n_jobs = -1
```

Configuring each library independently to use two threads does not guarantee a total two-thread workload across the process. Future implementation must account for nested parallelism, native numerical libraries (OpenMP, BLAS/MKL), and concurrently executing processes or database engines.

## 9. Library-Specific Resource Controls

All library-specific controls below are planned implementation requirements and are not implemented during this documentation task.

### 9.1 scikit-learn

- Pass configured `n_jobs` values explicitly for estimators that support parallel execution.
- Do not pass `n_jobs` to estimators that do not support that parameter.
- Avoid parallelising both hyperparameter search and individual model training simultaneously.
- Prefer sequential outer search when individual estimators use multiple threads.
- Bound model complexity (e.g., tree depth, estimator counts, and feature expansion).

### 9.2 XGBoost

Illustrative future CPU configuration (not an implemented model):

```python
XGBRegressor(
    device="cpu",
    tree_method="hist",
    n_jobs=2,
    random_state=42,
)
```

- `device="cpu"` selects CPU execution.
- `tree_method="hist"` uses histogram-based tree construction.
- `n_jobs` controls applicable XGBoost parallelism.
- `random_state` supports reproducibility but does not guarantee complete bitwise determinism across platforms or thread counts.

The actual implementation must obtain thread limits and random seeds from approved centralised configuration, bound tree depth, estimator count, and hyperparameter search, and use early stopping when appropriate and supported by the selected chronological evaluation design.

### 9.3 NumPy and Native Numerical Libraries

Plan explicit thread controls for native numerical backends used directly or transitively:

- OpenMP (`OMP_NUM_THREADS`).
- OpenBLAS (`OPENBLAS_NUM_THREADS`).
- Intel MKL (`MKL_NUM_THREADS`).
- NumExpr (`NUMEXPR_NUM_THREADS`), if applicable.
- Other native numerical libraries used by the project.

`threadpoolctl` may be used where appropriate to inspect or bound supported runtime thread pools. Environment-based thread variables may need to be set before importing numerical libraries. Do not assume or claim that any single environment variable controls every numerical library.

### 9.4 DuckDB

- Configurable query thread limits.
- Appropriate memory limits.
- Selective column projection.
- Early predicate filtering.
- Efficient direct Parquet queries.
- Avoidance of unnecessary full-table materialisation.
- Controlled single-writer database writes.

Illustrative SQL thread configuration:

```sql
SET threads = 2;
```

Actual total process memory consumption may exceed an individual DuckDB memory setting because Python objects, native libraries, and other processes also consume memory.

### 9.5 PyArrow

- Read only required columns.
- Apply predicate pushdown filtering where supported.
- Use batch-oriented dataset scanning for large tables.
- Configure appropriate CPU and I/O concurrency limits.
- Avoid unnecessary conversions between Arrow tables and pandas DataFrames.
- Use efficient Parquet compression and storage layouts.

## 10. Memory-Aware pandas Usage

Planned pandas data-processing practices:

- Load only necessary columns.
- Filter observations early.
- Use appropriate data types.
- Avoid unnecessary DataFrame copies.
- Avoid repeatedly loading identical datasets.
- Avoid unnecessary row-wise Python loops.
- Prefer vectorised operations where appropriate.
- Process large datasets in manageable batches when necessary.
- Release references to large intermediate objects when no longer required.
- Use categorical types for suitable repeated identifiers.
- Avoid unnecessary conversion to `object` dtype.
- Inspect memory consumption before optimising.

Illustrative DataFrame memory inspection:

```python
memory_bytes = df.memory_usage(deep=True).sum()
memory_mib = memory_bytes / (1024 ** 2)
```

DataFrame memory usage reported by `memory_usage` is not equivalent to total OS process memory.

**Correctness Guardrails**:

- Do not downcast numerical values indiscriminately.
- Price precision (`INR per quintal`), canonical identifiers, timestamps, and forecast calculations must remain accurate.
- Chunked or batched processing must preserve chronological ordering, canonical series isolation, and rolling-window correctness across chunk boundaries.
- Resource optimisation must never introduce temporal leakage or alter forecast semantics.

## 11. Parquet Storage Strategy

Apache Parquet is the preferred analytical storage format for processed datasets due to:

- Column-oriented storage.
- Built-in compression.
- Efficient selective column reads.
- Predicate filtering where supported.
- Preservation of structured data types.
- Direct interoperability with pandas, PyArrow, and DuckDB.

Illustrative selective read (path and columns are illustrative only; no dataset is created here):

```python
df = pd.read_parquet(
    "data/processed/example.parquet",
    columns=[
        "series_id",
        "observation_date",
        "modal_price",
    ],
)
```

Storage rules:

- Preserve immutable raw source payloads (`data/raw/`).
- Store validated canonical analytical datasets in appropriate Parquet files (`data/processed/`).
- Avoid repeatedly parsing large CSV files when validated Parquet equivalents exist.
- Use directory partitioning only when justified by actual access patterns.
- Avoid creating excessive numbers of tiny Parquet files.
- Preserve schema consistency across dataset versions.
- Record dataset versions and provenance metadata.
- Keep all generated datasets outside Git.

Do not prescribe an arbitrary Parquet partitioning strategy before the initial data coverage audit.

## 12. Memory Budget

The provisional pilot-training peak memory target is **4 GB**. This is a project performance target, not a guaranteed hard OS memory limit.

Memory planning must account for:

- Operating system memory overhead.
- Other concurrently running applications.
- Native library allocations outside pandas/Python objects.
- Potential data duplication across parallel workers.
- Intermediate training allocations (feature matrices, splits, tree buffers).
- Complete process-tree memory (parent process plus any child processes).

Future benchmarking must record:

- Available system memory.
- Dataset size on disk and in memory.
- Number of observations.
- Number of features.
- Model configuration.
- Peak process-tree memory where measurable.
- CPU thread configuration.
- Training duration.
- Measurement method.
- Operating system and hardware specifications.

Report memory measurements using consistent units and explicitly specify whether values use decimal GB ($10^9$ bytes) or binary GiB ($2^{30}$ bytes).

If the provisional 4 GB target cannot be satisfied, investigate unnecessary columns, excessive data duplication, oversized feature matrices, unnecessary parallel workers, excessive model complexity, and inefficient intermediate transformations. Do not silently discard valid observations or essential features merely to satisfy the memory budget; any sampling strategy must preserve temporal integrity and be explicitly documented.

## 13. Model Complexity Budget

KCCPI follows a baseline-first modelling progression:

1. Persistence baseline.
2. Rolling median baseline.
3. Seasonal naive baseline.
4. Ridge Regression.
5. Elastic Net Regression.
6. Random Forest Regression.
7. Histogram Gradient Boosting Regression.
8. XGBoost Regression.

This list represents approved candidates rather than a requirement to train every candidate in every experiment:

- Baselines establish minimum useful forecasting performance.
- Linear models provide computationally inexpensive regularised benchmarks.
- Tree-based models can capture nonlinear feature interactions.
- Histogram-based boosting improves CPU training efficiency over exact split search.
- More complex models must justify their additional computational cost through actual chronological evaluation evidence.

Model complexity must remain bounded. GPU-dependent training and deep learning pipelines are excluded, and XGBoost must not be pre-selected as the final model prior to comparative evaluation.

## 14. Hyperparameter Search Budget

Hyperparameter tuning must remain small, bounded, and chronologically valid.

Preferred practices:

- Small manually justified parameter grids.
- Bounded randomised search.
- Chronological validation folds.
- Sequential candidate evaluation.
- Early stopping where appropriate.
- Reproducible random seeds.
- Reuse of validated point-in-time feature datasets.

Prohibited practices:

- Exhaustive large parameter grids.
- Unbounded optimisation loops.
- Unrestricted parallel search.
- Repeated tuning against the final test dataset.
- Expensive experiments without a defined hypothesis or objective.

| Parameter | Initial Provisional Budget |
|---|---|
| Candidate configurations | Maximum 10 per tunable model family |
| Chronological validation folds | 3 for the initial search, subject to data sufficiency |
| Concurrent candidate evaluations | 1 |
| CPU threads per training job | Default 2; configurable maximum 4 |
| Final test use during tuning | Prohibited |

**Computational Cost Implication**: Evaluating 10 candidate configurations across 3 chronological folds requires up to 30 candidate-fold fits for a single model family, excluding final refitting and separate experiments. Total compute planning must account for all evaluated model families, folds, refits, and repeated runs.

These limits are provisional starting budgets rather than measured optimal values. Never degrade required chronological evaluation rigor merely to reduce runtime. Expanding search budgets requires explicit approval and documented justification.

## 15. Training Duration Budget

The provisional target for a **single final-model training run** on pilot data is **30 minutes**.

This 30-minute target does **not** represent:

- Total project development time.
- Total data ingestion time.
- Total feature engineering time.
- Total hyperparameter search time.
- Total evaluation time.

Future experiments must separately measure and record:

- Data loading duration.
- Feature preparation duration.
- Hyperparameter search duration.
- Model fitting duration.
- Evaluation duration.
- Artifact generation duration.

Use a monotonic elapsed-time timer such as `time.perf_counter()` where appropriate. Do not claim the 30-minute target is satisfied until actual benchmarking has been executed and recorded.

## 16. Resource-Aware Experimentation

Follow this controlled experimentation sequence:

1. Validate data quality.
2. Prepare a small synthetic smoke-test dataset.
3. Verify feature correctness and temporal integrity.
4. Establish mandatory baseline performance.
5. Verify chronological evaluation splits.
6. Train an initial low-complexity candidate.
7. Measure actual CPU, memory, and duration consumption.
8. Perform bounded hyperparameter optimisation.
9. Compare all candidates on equivalent evaluation rows.
10. Select an eligible model (or retain a baseline) using documented criteria.
11. Record actual resource measurements.
12. Preserve full reproducibility manifests and evidence.

Do not use synthetic smoke-test results as evidence of real agricultural forecasting performance, and do not launch expensive training runs before validating data quality and feature correctness.

## 17. API and Dashboard Resource Policy

User-facing API and dashboard requests must **never** trigger:

- Model training.
- Hyperparameter optimisation.
- Full historical data ingestion.
- Unbounded feature generation.
- Large external dataset downloads.

Serving should instead rely on:

- Prepared analytical datasets.
- Preloaded compatible model artifacts where applicable.
- Precomputed forecasts or approved bounded inference.
- Efficient analytical queries.
- Bounded response sizes.
- Version-aware caching.
- Lightweight dashboard visualisations.

All serving paths must preserve approved forecast issuance schedules and point-in-time cutoffs. No API or dashboard code is implemented during this task.

## 18. Testing and CI Resource Policy

Ordinary automated tests and CI checks must:

- Use small synthetic fixtures.
- Execute completely without a GPU.
- Avoid mandatory external network access.
- Avoid downloading real agricultural datasets.
- Avoid expensive model training.
- Use small model configurations where training is tested.
- Remain deterministic where practical.
- Respect the configured CPU thread budget.

Ordinary unit/integration verification is distinct from separately authorised resource benchmarking. Not every test needs to execute a full model-training run. No test files or CI workflows are created during this documentation task.

## 19. Resource Measurement and Reporting

Future benchmarking runs must populate the following reusable template (all values below are placeholders, not observed benchmark data):

| Field | Observed Value |
|---|---|
| Experiment ID | NOT_MEASURED |
| Python version | NOT_MEASURED |
| Operating system | NOT_MEASURED |
| CPU model | NOT_MEASURED |
| Available system memory | NOT_MEASURED |
| Configured CPU threads | NOT_MEASURED |
| Dataset version | NOT_MEASURED |
| Dataset size | NOT_MEASURED |
| Number of observations | NOT_MEASURED |
| Number of features | NOT_MEASURED |
| Model algorithm | NOT_MEASURED |
| Hyperparameter configurations evaluated | NOT_MEASURED |
| Peak memory | NOT_MEASURED |
| Training duration | NOT_MEASURED |
| Total experiment duration | NOT_MEASURED |
| Measurement method | NOT_MEASURED |
| Resource compliance | NOT_EVALUATED |

## 20. Resource Budget Enforcement Plan

Future implementation steps will introduce concrete engineering controls for:

- Centralised resource settings.
- Thread-limit validation.
- CPU-only model configuration.
- Native thread-pool management.
- Bounded search configuration.
- Resource measurement utilities.
- Resource-aware data processing.
- Lightweight test configuration.
- CI resource controls.

These lifecycle stages must remain strictly distinguished:

- **Documented policy**: Written engineering specification (current stage).
- **Implemented enforcement**: Code and configuration enforcing limits.
- **Verified enforcement**: Tests confirming limits reject invalid settings and control threads.
- **Measured resource consumption**: Observed memory, CPU, and timing evidence from real runs.

No enforcement code or settings modules exist or are claimed implemented at this stage.

## 21. Resource Budget Exceptions

Any exception to this resource policy requires:

- A documented engineering justification.
- Identification of the affected workflow.
- Explanation of the expected computational cost.
- Assessment of potential risks (OOM, CPU contention, runtime).
- Explicit user approval before execution.
- Preservation of forecasting correctness and temporal integrity.
- Recording of the exception in the task handoff.

Agents must never silently increase CPU thread limits or expand hyperparameter search budgets.

## 22. Resource Budget Acceptance Criteria

Future implementation and benchmarking will evaluate the following resource criteria:

- Mandatory workflows execute without a GPU.
- Default CPU thread configuration is 2.
- Configurable CPU thread maximum is 4.
- Invalid thread settings are rejected.
- Unrestricted parallelism (`n_jobs=-1`) is avoided.
- Hyperparameter search remains bounded within approved budgets.
- Data processing uses memory-aware pandas, PyArrow, and DuckDB practices.
- Resource measurements are reproducible where practical.
- Provisional 4 GB memory and 30-minute training targets are evaluated using actual measurements.
- Resource optimisation preserves forecasting correctness and temporal integrity.

All criteria above remain `NOT_EVALUATED` until corresponding code, benchmarks, and verification tests exist.

## 23. Final Operating Principle

- Correctness before optimisation.
- Baselines before complexity.
- CPU-first execution.
- Bounded parallelism.
- Memory-aware data processing.
- Small, justified experiments.
- Measured performance rather than assumed performance.
- Reproducibility over uncontrolled experimentation.
- No mandatory GPU infrastructure.

## 24. Related Documents

- `AGENTS.md`
- `README.md`
- `.python-version`
- `docs/product_charter.md`
- `docs/success_criteria.md`
- `docs/forecast_contract.md`
- `docs/adr/0001-architecture.md`
- `docs/git_workflow.md`

**KCCPI provides analysis, not investment advice.**
