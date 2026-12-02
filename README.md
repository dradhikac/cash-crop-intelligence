# Karnataka Cash Crop Price Intelligence (KCCPI)

A production-oriented machine learning system for analysing and
forecasting cash crop prices across agricultural markets in Karnataka.

## Project Overview

Agricultural commodity prices fluctuate due to seasonality, market
arrivals, weather conditions, supply-demand dynamics, government
policies, and regional market behaviour.

KCCPI aims to transform historical agricultural market data into
reliable, explainable, and actionable price intelligence through
machine learning and data engineering.

The system is designed to help farmers understand market trends,
anticipated price movements, and forecast uncertainty.

## Project Objectives

- Collect and integrate agricultural market data from reliable sources.
- Analyse historical cash crop price movements.
- Investigate factors associated with price fluctuations.
- Engineer leakage-safe temporal and contextual features.
- Develop CPU-efficient machine learning models.
- Forecast next-week mandi prices with uncertainty estimates.
- Evaluate models against statistical and naive baselines.
- Detect unreliable data and abstain from unsupported predictions.
- Deliver insights through a farmer-facing dashboard.
- Establish a reproducible and maintainable ML pipeline.

## Forecasting Objective

Predict the next calendar week's median daily modal mandi price
for a specific market, crop, and variety.

- Problem type: Time-series regression
- Forecast horizon: One week ahead
- Target variable: Weekly median modal price
- Price unit: INR per quintal
- Geographical scope: Karnataka, India

Final crops and markets will be selected based on historical
data availability, quality, and coverage.

## Planned Data Sources

- AGMARKNET
- Open Government Data Platform India
- National Agriculture Market (e-NAM)
- Karnataka Rashtriya e Market Services (ReMS)
- India Meteorological Department (IMD)
- NASA POWER
- Official agricultural production and MSP publications

All data sources will be verified for accessibility, reliability,
historical coverage, reporting latency, and usage restrictions
before integration.

## Planned Machine Learning Approach

### Baseline Models

- Last observed price
- Rolling median
- Seasonal naive forecasting

### Machine Learning Models

- Ridge Regression
- ElasticNet Regression
- Random Forest Regressor
- Histogram Gradient Boosting Regressor
- XGBoost Regressor

XGBoost is the primary advanced model candidate, but final model
selection will depend on chronological backtesting, computational
efficiency, forecast reliability, and improvement over baselines.

All models will be trained using CPU-compatible implementations.

## Planned Feature Engineering

- Historical price lags
- Rolling means and medians
- Rolling standard deviation
- Price momentum and percentage changes
- Historical price volatility
- Seasonal and cyclical features
- Market arrival features
- Rainfall and temperature features
- Crop calendar features
- Minimum Support Price features
- Regional market price spreads
- Data freshness and reliability indicators

External features will only be included when their availability,
quality, and predictive usefulness can be demonstrated.

## Planned Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Data Processing | pandas, NumPy |
| Data Storage | Apache Parquet |
| Analytical Database | DuckDB |
| Data Validation | Pandera, Pydantic |
| Machine Learning | scikit-learn, XGBoost |
| Model Explainability | Permutation Importance, SHAP |
| Backend API | FastAPI |
| Dashboard | Streamlit, Plotly |
| Testing | pytest |
| Code Quality | Ruff |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |
| Computing Environment | CPU |

## Engineering Principles

- Reproducible data and model pipelines
- Point-in-time data correctness
- Prevention of temporal data leakage
- Chronological model validation
- Baseline-driven model selection
- Immutable raw data snapshots
- Dataset and model versioning
- Forecast uncertainty estimation
- Data-quality-aware prediction
- Graceful failure and forecast abstention
- Automated testing and continuous integration
- CPU-efficient computation
- Explainable and maintainable implementations

## Development Roadmap

- [ ] Repository initialisation
- [ ] Business understanding and requirements
- [ ] System architecture design
- [ ] Development environment configuration
- [ ] Data source research and verification
- [ ] Data collection and ingestion
- [ ] Data validation and cleaning
- [ ] Exploratory data analysis
- [ ] Feature engineering
- [ ] Data leakage prevention and testing
- [ ] Baseline model development
- [ ] Machine learning model training
- [ ] Hyperparameter optimisation
- [ ] Chronological backtesting
- [ ] Model evaluation and selection
- [ ] Forecast uncertainty estimation
- [ ] Model explainability
- [ ] Data reliability and abstention mechanisms
- [ ] Model registry and versioning
- [ ] Backend API development
- [ ] Farmer-facing dashboard development
- [ ] Automated testing and CI/CD
- [ ] Deployment and monitoring
- [ ] Technical documentation

## Development Status

**Current Phase:** Repository Initialisation

This project is under active development. The technologies,
features, and models described above represent the planned
implementation and are subject to empirical validation.

No model performance or forecast accuracy has been established yet.

## Disclaimer

This project is intended for agricultural price analysis,
educational research, and decision-support purposes.

Forecasts are estimates and do not guarantee future market prices.
Statistical associations do not establish causal relationships.

The system does not provide investment or trading advice.
