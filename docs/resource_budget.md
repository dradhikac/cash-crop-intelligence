# KCCPI — Runtime and Resource Budget

## Document Status

Initial runtime requirements defined.

Detailed resource budgets and enforcement mechanisms will be specified in a subsequent authorised development task.

## 1. Purpose

This document defines the development runtime and computational assumptions for Karnataka Cash Crop Price Intelligence (KCCPI).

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

Detailed thread limits, memory budgets, training-duration targets and resource measurement procedures will be documented in the next authorised resource-budget task, consistent with the approved architecture and success criteria.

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

The runtime declaration does not establish:

- Installed dependency compatibility.
- Complete environment reproducibility.
- Measured memory consumption.
- Measured training duration.
- Verified CPU resource enforcement.
- Model performance.
- Production readiness.

These properties require separate implementation and verification.

## 7. Related Documents

- AGENTS.md
- README.md
- docs/success_criteria.md
- docs/adr/0001-architecture.md

KCCPI provides analysis, not investment advice.
