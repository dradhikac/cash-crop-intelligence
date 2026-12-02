# Product Charter — Karnataka Cash Crop Price Intelligence (KCCPI)

## 1. Document Information

| Attribute | Description |
|---|---|
| Project Name | Karnataka Cash Crop Price Intelligence |
| Project Acronym | KCCPI |
| Document Version | 1.0 |
| Project Type | Applied Machine Learning and Agricultural Price Intelligence |
| Geographic Scope | Karnataka, India |
| Primary Domain | Agriculture and Commodity Market Analytics |
| Forecast Horizon | One calendar week ahead |
| Development Approach | CPU-first, production-oriented ML engineering |
| Project Status | Planning and Development |

## 2. Business Background

Agricultural commodity prices fluctuate due to several interacting factors, including market arrivals, seasonal production patterns, rainfall, weather conditions, demand, government policies and regional market conditions.

Farmers may have limited access to consolidated historical price information, understandable market analysis and reliable short-term price estimates.

Although agricultural market information is available through various platforms, converting fragmented historical records into understandable and reliable price intelligence remains a practical challenge.

KCCPI aims to address this challenge through a data-driven system that combines historical market information, statistical analysis, machine learning and transparent uncertainty estimation.

## 3. Problem Statement

Farmers require accessible information about recent agricultural commodity prices, historical price movements and potential short-term market conditions.

Historical prices alone may not adequately represent future market conditions because agricultural markets are influenced by seasonal, environmental, economic and operational factors.

The project investigates whether historical mandi prices and defensible external variables can provide useful short-term predictive information for selected Karnataka cash crops.

The system must also communicate uncertainty and recognise situations where insufficient or unreliable data prevents a meaningful forecast.

## 4. Product Vision

To develop a reliable, explainable, accessible and reproducible agricultural price intelligence platform that helps farmers understand historical price behaviour and potential short-term mandi price movements without presenting uncertain predictions as guaranteed outcomes.

The product will prioritise:

- Data reliability over data quantity.
- Forecast transparency over unnecessary model complexity.
- Measurable predictive performance over unsupported accuracy claims.
- Farmer accessibility over technical complexity.
- Responsible information delivery over automated financial recommendations.

## 5. Primary Business Question

Can historical mandi prices, market arrivals, seasonal patterns, weather conditions and other verifiable explanatory variables improve one-week-ahead cash crop price forecasts compared with simple historical price baselines?

## 6. Target Users

### 6.1 Primary Users

Farmers cultivating selected cash crops in Karnataka who require understandable information about agricultural market prices.

Their information needs include:

- Recent observed mandi prices.
- Historical price trends.
- Estimated prices for the upcoming week.
- Potential price variability.
- Data freshness and forecast reliability.
- Understandable explanations of relevant market factors.

### 6.2 Secondary Users

- Farmer Producer Organisations (FPOs).
- Agricultural researchers.
- Agricultural extension officers.
- Agricultural market analysts.
- Students and academic evaluators.

The product will primarily be designed around farmer requirements rather than professional commodity trading requirements.

## 7. Decision Supported

The system supports informed agricultural market awareness and short-term planning by allowing users to:

- Understand recent price movements.
- Compare historical prices across supported mandis.
- Examine potential upcoming price conditions.
- Understand the uncertainty associated with forecasts.
- Identify markets that may require further independent investigation.
- Recognise situations where available information is insufficient.

The system does not make selling, purchasing, storage or transportation decisions on behalf of farmers.

Farmers must independently consider transportation costs, storage costs, crop quality, liquidity requirements and prevailing market conditions.

## 8. Product Objectives

### 8.1 Business Objectives

- Improve accessibility to agricultural price information.
- Provide understandable short-term market intelligence.
- Reduce the effort required to examine fragmented historical market data.
- Communicate forecast uncertainty and data limitations.
- Support informed decision-making without prescribing financial actions.

### 8.2 Analytical Objectives

- Investigate historical cash crop price behaviour.
- Identify recurring seasonal patterns.
- Analyse price volatility.
- Examine associations between prices and market arrivals.
- Investigate relationships between weather conditions and prices.
- Evaluate regional market price relationships.
- Assess the predictive usefulness of external variables.

Statistical relationships must not be interpreted as evidence of causation without an appropriate causal research methodology.

### 8.3 Machine Learning Objectives

- Develop a reproducible short-horizon regression pipeline.
- Establish simple historical forecasting baselines.
- Evaluate syllabus-relevant and CPU-efficient ML algorithms.
- Engineer leakage-safe temporal and contextual features.
- Compare candidate models through chronological backtesting.
- Estimate and evaluate forecast uncertainty.
- Detect unreliable and out-of-distribution inputs.
- Support baseline fallback and forecast abstention.

### 8.4 Engineering Objectives

- Develop a modular and maintainable Python codebase.
- Ensure reproducibility of datasets, features and model training.
- Implement automated data validation and testing.
- Maintain version-controlled project documentation.
- Develop a lightweight prediction API.
- Develop a farmer-facing dashboard.
- Implement basic monitoring, model versioning and rollback mechanisms.
- Operate without requiring GPU infrastructure.

## 9. Geographic and Commodity Scope

### 9.1 Geographic Scope

The initial product will focus exclusively on selected agricultural markets within Karnataka, India.

Forecasts will be generated for identifiable market-crop-variety combinations with sufficient historical data.

### 9.2 Candidate Crops

The initial candidate commodities include:

| Commodity | Selection Status |
|---|---|
| Cotton | Candidate |
| Groundnut | Candidate |
| Dry Chilli | Candidate |

These commodities are provisional candidates and are not confirmed pilot selections.

The final selection of approximately two to three crops will depend on:

- Historical data availability.
- Reporting frequency.
- Missing-data levels.
- Price-unit consistency.
- Market and variety coverage.
- Agricultural relevance.
- Suitability for chronological model evaluation.

Final crop selection must be supported by an actual data coverage audit.

## 10. Forecast Definition

| Attribute | Definition |
|---|---|
| ML Problem Type | Supervised regression |
| Forecast Horizon | Next calendar week |
| Prediction Granularity | Market-crop-variety |
| Target Variable | Weekly median of observed daily modal mandi prices |
| Currency | Indian Rupee (INR) |
| Standard Price Unit | INR per quintal |
| Time Zone | Asia/Kolkata |
| Calendar Convention | Monday to Sunday |

The system will estimate the median of reported daily modal mandi prices for the next target calendar week.

The weekly median is selected to reduce sensitivity to isolated extreme daily observations.

Missing price observations must not be interpreted as zero-valued prices.

Only information available at the forecast cutoff may be used as model input.

The exact forecast issuance schedule, reporting-latency rules and target alignment will be formally specified in `docs/forecast_contract.md`.

A forecast issued after the target week has started must not be misrepresented as a full one-week-ahead forecast.

## 11. Planned Data Inputs

| Data Category | Intended Purpose | Priority |
|---|---|---|
| Historical modal prices | Primary forecasting signal | Mandatory |
| Minimum and maximum prices | Market price dispersion | Conditional |
| Market arrivals | Supply-related information | Conditional |
| Calendar information | Seasonal patterns | Mandatory |
| Rainfall | Environmental context | Conditional |
| Temperature | Weather-related context | Conditional |
| Crop calendars | Sowing and harvest season context | Conditional |
| Regional market prices | Cross-market price relationships | Conditional |
| Minimum Support Price | Applicable policy context | Conditional |
| Area, production and yield | Agricultural production context | Optional |
| Data freshness and quality | Forecast reliability assessment | Mandatory |

### 11.1 Candidate Data Sources

- AGMARKNET.
- Open Government Data Platform India.
- National Agriculture Market (e-NAM).
- Rashtriya e Market Services (ReMS).
- India Meteorological Department (IMD).
- NASA POWER.
- Directorate of Economics and Statistics.
- Official government agricultural policy publications.

Data source accessibility, historical coverage, reporting delays, licensing conditions and field availability must be verified before integration.

Unavailable or unverifiable variables must not be fabricated.

## 12. Expected Product Outputs

### 12.1 Farmer-Facing Outputs

The dashboard is expected to provide:

- Selected crop, market and variety.
- Latest observed mandi price and observation date.
- Historical price trend.
- Next-week estimated price.
- Estimated prediction interval, when validated and available.
- Expected price direction, where meaningful.
- Recent price volatility.
- Data freshness information.
- Forecast reliability indicator.
- Understandable explanatory factors.
- Warnings and limitations.

### 12.2 Illustrative Forecast

The following example uses fictional values for demonstration only.

| Field | Example |
|---|---|
| Crop | Groundnut |
| Market | Illustrative Market |
| Latest Weekly Price | ₹6,200/quintal |
| Next-Week Estimated Price | ₹6,350/quintal |
| Estimated Price Interval | ₹6,050–₹6,650/quintal |
| Estimated Change | +2.42% |
| Data Reliability | Moderate |
| Forecast Status | MODEL |

These values do not represent actual market observations, measured model performance or a real forecast.

### 12.3 Engineering Outputs

- Validated and versioned datasets.
- Data quality reports.
- Exploratory data analysis reports.
- Feature engineering pipelines.
- Historical backtesting reports.
- Baseline and candidate model comparisons.
- Versioned model artifacts.
- Forecast uncertainty reports.
- Model cards and data cards.
- Prediction API.
- Interactive dashboard.
- Monitoring and operational documentation.

## 13. Forecast Reliability Policy

The system will support three forecast states:

| State | Description |
|---|---|
| MODEL | An eligible ML model generates the forecast after passing reliability checks. |
| BASELINE | A simpler eligible historical forecasting method is used when the ML model is unsuitable. |
| ABSTAIN | No forecast is issued because available information is insufficient or unreliable. |

The system must not generate a misleading price estimate merely to ensure that every dashboard request returns a prediction.

Reliability assessment will consider:

- Data freshness.
- Historical coverage.
- Missing observations.
- Source quality.
- Conflicting records.
- Unseen market or variety combinations.
- Unusual feature values.
- Historical model performance.

Data reliability and forecast uncertainty must be presented as separate concepts.

## 14. Product Scope

### 14.1 In Scope

- Historical mandi price collection.
- Data cleaning and validation.
- Cash crop price analysis.
- Seasonal and volatility analysis.
- Weather and market-arrival integration where supported.
- Time-series feature engineering.
- Short-term price forecasting.
- Baseline model development.
- CPU-efficient machine learning.
- Chronological model evaluation.
- Forecast uncertainty estimation.
- Explainable predictive analysis.
- Reliability-aware forecasting.
- Farmer-facing visualisation.
- API-based forecast delivery.
- Reproducibility and basic MLOps.

### 14.2 Out of Scope and Non-Goals

- Guaranteed agricultural price predictions.
- Automated buy or sell recommendations.
- Commodity futures trading.
- Automated agricultural transactions.
- Personalised investment advice.
- Long-term crop profitability forecasting.
- Farm-specific yield prediction.
- Crop disease detection.
- Fertiliser and pesticide recommendations.
- Loan or insurance recommendations.
- Real-time high-frequency commodity trading.
- Nationwide agricultural market coverage.
- Causal claims based solely on observational correlations.
- GPU-dependent deep learning infrastructure.
- Commercial production certification.

## 15. Success Principles

The project will be considered useful when it demonstrates:

- Adequate and documented historical data coverage.
- Reliable and reproducible data processing.
- Correct temporal feature construction.
- Absence of identified future-data leakage.
- Fair comparison against naive forecasting baselines.
- Transparent reporting of forecasting errors.
- Evaluated prediction interval coverage.
- Appropriate handling of unreliable data.
- Understandable farmer-facing outputs.
- Reproducible execution on CPU-only hardware.

A complex ML model must not be selected solely because of its complexity.

If a simple baseline performs better than an advanced model, the baseline should remain eligible for deployment.

Detailed quantitative acceptance thresholds will be established separately in `docs/success_criteria.md`.

No forecasting accuracy or performance target is considered achieved until validated using actual data.

## 16. Product Constraints

| Constraint | Description |
|---|---|
| Hardware | CPU-only development and execution |
| Infrastructure | Local-first and lightweight |
| Data | Accessible and verifiable agricultural data |
| Budget | Prefer free and open-source tools |
| Forecast Horizon | One calendar week |
| Geographic Coverage | Selected Karnataka mandis |
| Model Complexity | Justified by measured predictive performance |
| Language | Simple English with reviewed Kannada support where practical |
| Reproducibility | Version-controlled code and traceable artifacts |
| Privacy | No unnecessary collection of farmer personal information |

## 17. Risks and Mitigation

| Risk | Proposed Mitigation |
|---|---|
| Insufficient historical data | Conduct coverage audits before selecting crops. |
| Missing price observations | Preserve missingness and apply reliability checks. |
| Delayed market reporting | Enforce point-in-time availability rules. |
| Inconsistent commodity names | Maintain reviewed canonical mappings. |
| Inconsistent price units | Validate and standardise units. |
| Future-data leakage | Implement chronological evaluation and leakage tests. |
| Model overfitting | Use regularisation and historical backtesting. |
| Poor performance during market shocks | Communicate uncertainty and enable abstention. |
| Misleading causal interpretations | Clearly distinguish association from causation. |
| Excessive computational requirements | Apply bounded CPU-friendly training configurations. |
| External data source failure | Preserve verified snapshots and controlled fallback paths. |
| Model performance degradation | Monitor performance and require reviewed model promotion. |
| Farmer overreliance on predictions | Display limitations and responsible-use warnings. |

## 18. Assumptions and Limitations

The project operates under the following assumptions and limitations:

- Historical price behaviour may contain useful predictive information but may not repeat in the future.
- Official datasets may contain missing, delayed, inconsistent or incorrect records.
- Reported modal mandi prices may differ from individual farmer transaction prices.
- Weather observations may represent regional conditions rather than individual farms.
- Market arrivals may not fully represent total supply or demand.
- Unexpected government policies, transportation disruptions and market shocks may not be predictable.
- Unobserved economic and behavioural factors may influence prices.
- Model explanations describe predictive associations rather than proven causal effects.
- Prediction intervals represent estimated uncertainty and do not guarantee future price coverage.
- Performance may vary significantly across crops, markets, varieties and seasons.
- Real-world farmer usability must be evaluated before claiming practical adoption.

## 19. Responsible AI and Ethical Principles

KCCPI will follow these principles:

1. Never fabricate source data or experimental results.
2. Never hide important model limitations.
3. Never present forecasts as guaranteed outcomes.
4. Never use unavailable future information during training or prediction.
5. Never claim causation from correlation alone.
6. Never expose credentials or unnecessary personal information.
7. Never deploy an unvalidated model solely because training completed successfully.
8. Clearly communicate uncertainty and data freshness.
9. Allow the system to abstain from forecasting.
10. Preserve human decision-making authority.

## 20. Product Positioning

KCCPI is designed as a production-oriented agricultural machine learning prototype rather than a conventional standalone academic prediction notebook.

Its distinguishing engineering capabilities are intended to include:

- Point-in-time feature engineering.
- Leakage-tested forecasting pipelines.
- Data reliability assessment.
- Baseline-aware model selection.
- Forecast uncertainty estimation.
- Reliability-aware forecast abstention.
- Immutable data and model provenance.
- CPU-efficient model development.
- Reproducible and monitored forecast delivery.

These capabilities are planned deliverables and must not be described as implemented until their respective acceptance tests pass.

## 21. Disclaimer

Karnataka Cash Crop Price Intelligence provides agricultural market information, statistical analysis and experimental machine learning forecasts for educational and informational purposes.

**This system provides analysis, not investment advice.**

Forecasts are estimates derived from available historical and contextual information. They do not guarantee future market prices, profits or agricultural outcomes.

Users should independently verify prevailing market conditions and consider their individual circumstances before making agricultural or financial decisions.

## 22. Charter Governance

This document establishes the initial product scope and intended use of KCCPI.

Material changes to the target users, forecasting horizon, geographic scope, prediction target or intended product behaviour must be documented and reviewed through version-controlled changes.

Technical implementation details, quantitative success criteria and forecasting contracts will be maintained in their respective project documents.

---

**End of Product Charter**
