# KCCPI — Business and Technical Success Criteria

## 1. Document Information

| Attribute | Value |
|---|---|
| Project | Karnataka Cash Crop Price Intelligence (KCCPI) |
| Document | Business and Technical Success Criteria |
| Version | 1.0 |
| Status | Provisional — Pending Validation |
| Project Phase | Business Understanding |
| Execution Environment | CPU-only |
| Intended Audience | Farmers, project developers, evaluators and researchers |

## 2. Purpose

This document defines the measurable criteria used to determine whether KCCPI delivers meaningful business value, reliable machine learning predictions and acceptable engineering quality.

Project success shall not be determined solely by model accuracy.

The system must demonstrate:

- Sufficient and trustworthy data.
- Meaningful predictive performance.
- Improvement over simple forecasting alternatives.
- Reliable handling of uncertainty.
- Safe behaviour when information is insufficient.
- Usability for the intended audience.
- Reproducible machine learning experiments.
- Maintainability and CPU-efficient execution.

All numerical thresholds in this document are provisional. They represent proposed engineering acceptance targets rather than measured or achieved results.

No performance claims shall be made until supported by recorded evaluation evidence.

## 3. Business Success Criteria

### 3.1 Primary Business Objective

Provide farmers and agricultural stakeholders with understandable, data-driven information about potential short-term price movements in selected Karnataka cash crop markets.

The system should improve price awareness without presenting forecasts as guaranteed future outcomes.

### 3.2 Intended Business Value

KCCPI should help users:

- Understand historical mandi price movements.
- Identify seasonal price patterns.
- Compare recent prices with historical trends.
- Understand possible next-week price movements.
- Recognise periods of high price uncertainty.
- Identify factors statistically associated with price movements.
- Understand when available information is insufficient for a reliable forecast.

The system shall not claim to increase farmer income, improve selling outcomes or reduce financial losses without separate supporting evidence.

### 3.3 Business Acceptance Criteria

| ID | Criterion | Acceptance Target |
|---|---|---|
| BUS-01 | Price awareness | Historical and recent prices are clearly displayed |
| BUS-02 | Forecast understanding | Users can understand the forecast value, period and unit |
| BUS-03 | Uncertainty awareness | Users can distinguish estimates from guaranteed outcomes |
| BUS-04 | Transparency | Data sources, freshness and limitations are visible |
| BUS-05 | Responsible usage | Analysis-not-investment-advice disclaimer is displayed |
| BUS-06 | Accessibility | Dashboard uses understandable, non-technical language |
| BUS-07 | Decision safety | System does not issue direct buy, sell or hold instructions |

## 4. Forecasting Objective

The primary machine learning objective is to estimate the next calendar week's median of observed daily modal mandi prices.

The forecast shall use the following granularity:

- State.
- District.
- Market.
- Commodity.
- Variety.

The standard price unit shall be INR per quintal.

Only information available at the forecast issuance cutoff may be used.

A full next-week forecast must be issued before the target calendar week begins.

Missing prices must not be interpreted as zero prices.

The detailed target definition, forecast issuance schedule, reporting latency and temporal rules shall be specified separately in the forecast contract.

## 5. Data Success Criteria

Data quality is a prerequisite for reliable machine learning.

A complex model cannot compensate for fundamentally unreliable, insufficient or incorrectly interpreted data.

### 5.1 Data Availability and Coverage

The following thresholds are provisional and subject to the initial data coverage audit.

| ID | Metric | Provisional Target |
|---|---|---|
| DATA-01 | Historical calendar span | At least 104 weeks per selected series |
| DATA-02 | Weekly price coverage | At least 80% |
| DATA-03 | Pilot commodities | 2–3 eligible cash crops |
| DATA-04 | Minimum daily observations for an evaluation-eligible weekly target | 2 distinct observation dates |
| DATA-05 | Required identifiers in accepted records | 100% complete |
| DATA-06 | Duplicate canonical records in processed data | 0 |
| DATA-07 | Invalid or non-positive prices in accepted records | 0 |
| DATA-08 | Accepted prices in canonical units | 100% |
| DATA-09 | Data source documentation | 100% of active sources |
| DATA-10 | Unresolved critical schema violations in accepted data | 0 |

Weekly price coverage shall be calculated as:

Weekly Coverage (%) = (Weeks with valid price observations / Expected observation weeks) × 100

Expected observation weeks must be defined independently of observed price availability.

Documented market closures may be excluded under a predefined rule. Missing records must not be excluded merely to improve coverage statistics.

The minimum observation requirement determines evaluation eligibility and must not silently change the underlying weekly target definition.

Weeks excluded from evaluation must be counted and reported.

### 5.2 Data Integrity Requirements

The data pipeline must:

- Preserve raw source records.
- Validate required fields.
- Standardise commodity, variety and market identifiers.
- Convert supported price units consistently.
- Detect duplicate observations.
- Distinguish missing values from genuine zero values.
- Record invalid or quarantined records.
- Preserve observation dates and available publication timestamps.
- Document assumptions about reporting latency.
- Maintain traceability between raw and processed datasets.

Outliers must not be removed solely because they are unusually large or small.

Potentially valid extreme price movements should be preserved unless there is documented evidence of data corruption.

### 5.3 External Feature Availability

Potential explanatory variables include:

- Market arrivals.
- Rainfall.
- Temperature.
- Crop seasonality.
- Harvest periods.
- Historical price movements.
- Related market prices.
- Government support prices, where applicable.
- Agricultural production statistics.

External features shall only be included when their source, meaning, coverage, units and temporal availability can be justified.

Unavailable optional features must not prevent the entire system from operating.

## 6. Baseline Success Criteria

Every candidate machine learning model must be compared against simple forecasting alternatives.

### 6.1 Mandatory Baselines

| Baseline | Description |
|---|---|
| Persistence | Uses the latest available completed weekly price |
| Rolling Median | Uses the median of recent available weekly prices |
| Seasonal Naive | Uses a comparable historical seasonal price when available |

Baseline parameters and eligibility rules must be selected using training and validation data.

The final test dataset must not be used to select baseline parameters.

All model and baseline comparisons must use equivalent forecast cutoffs, target definitions and comparable evaluation rows.

A model is not considered successful merely because it generates predictions.

It must demonstrate measurable value over appropriate baseline methods.

## 7. Machine Learning Success Criteria

### 7.1 Evaluation Metrics

| Metric | Purpose |
|---|---|
| MAE | Primary measure of average absolute prediction error |
| RMSE | Penalises large forecasting errors |
| WAPE | Measures aggregate relative absolute error |
| Median Absolute Error | Measures typical error with reduced sensitivity to extremes |
| Baseline Skill Score | Measures improvement over a reference baseline |
| Directional Accuracy | Measures correctness of predicted price movement direction |
| Forecast Coverage | Measures the proportion of eligible requests receiving forecasts |

MAE, RMSE and median absolute error shall be reported in INR per quintal.

WAPE must only be calculated when its denominator is valid and non-zero.

Directional accuracy must use a predefined rule for increasing, decreasing and approximately stable prices.

Directional accuracy is a secondary metric and shall not override poor regression performance.

### 7.2 Primary Evaluation Metric

Mean Absolute Error (MAE) shall be the primary model-selection metric.

MAE measures the average absolute difference between actual and predicted prices.

MAE is selected because:

- It is straightforward to interpret.
- It uses the same unit as the predicted price.
- It is understandable to agricultural stakeholders.
- It is less sensitive to extreme errors than RMSE.
- It supports meaningful comparisons with simple baselines.

### 7.3 Baseline Skill Score

Baseline Skill Score shall be calculated as:

Skill Score = 1 − (Model MAE / Baseline MAE)

Interpretation:

| Skill Score | Meaning |
|---|---|
| Greater than 0 | Model outperforms baseline |
| Equal to 0 | Model matches baseline |
| Less than 0 | Model underperforms baseline |

If baseline MAE is zero, the skill score is undefined and must not be calculated.

Absolute error comparisons must be reported instead.

### 7.4 Provisional Model Acceptance Thresholds

| ID | Metric | Provisional Target |
|---|---|---|
| ML-01 | MAE improvement over reference baseline | At least 5% |
| ML-02 | Baseline skill score | At least 0.05 |
| ML-03 | Final test period | At least 26 distinct calendar weeks |
| ML-04 | Chronological validation | At least 3 rolling-origin folds |
| ML-05 | Material deterioration for adequately evaluated series | No more than 10% higher MAE than reference baseline |
| ML-06 | Confirmed temporal leakage violations | 0 |
| ML-07 | Confirmed cross-series feature leakage violations | 0 |
| ML-08 | Non-finite or non-positive released price predictions | 0 |

The reference baseline shall be selected using validation performance before final test evaluation.

All applicable baseline results must also be reported.

An advanced model shall not be promoted if the final evidence indicates that an appropriate simple baseline is preferable.

Series-level acceptance decisions require a provisional minimum of 20 paired test observations per series.

Series with insufficient evaluation evidence must not be described as independently validated.

No fixed absolute MAE threshold is established at this stage because commodities and markets may operate at substantially different price levels.

### 7.5 Model Selection Principles

Candidate algorithms may include:

- Ridge Regression.
- Elastic Net Regression.
- Random Forest Regression.
- Histogram-based Gradient Boosting Regression.
- XGBoost Regression.

The final model shall be selected using:

- Forecasting performance.
- Generalisation to unseen periods.
- Stability across commodities and markets.
- Computational cost.
- Interpretability.
- Operational reliability.
- Data availability requirements.

Model complexity alone shall not justify model selection.

If no advanced model meets the acceptance criteria, an eligible baseline may remain the production forecasting method.

If no forecasting method is sufficiently reliable, the system must abstain.

## 8. Validation and Generalisation Criteria

Machine learning experiments must preserve chronological ordering.

Random train-test splitting shall not be used for the primary time-series forecasting evaluation.

The evaluation process shall include:

- Chronological training, validation and test partitions.
- Rolling-origin validation.
- Separate calibration data where required.
- An untouched final test dataset.
- Feature availability checks.
- Leakage prevention tests.
- Commodity-level performance analysis.
- Market-level performance analysis.
- Comparison across seasonal periods.
- Analysis of large forecasting errors.
- Reporting of excluded or unavailable predictions.

The final test dataset must not be repeatedly used for model tuning.

Any changes made after examining final test results require transparent documentation and new independent evaluation evidence before making final performance claims.

## 9. Prediction Interval Success Criteria

Point predictions alone are insufficient for responsible agricultural price forecasting.

The system should provide an estimated prediction interval when sufficient calibration evidence exists.

The interval represents uncertainty in future observed prices rather than a guaranteed minimum or maximum price.

### 9.1 Provisional Interval Targets

| ID | Metric | Provisional Target |
|---|---|---|
| UNC-01 | Nominal prediction interval coverage | 80% |
| UNC-02 | Empirical test coverage | 75%–85% |
| UNC-03 | Minimum pooled interval evaluation sample | 100 predictions across at least 26 target weeks |
| UNC-04 | Invalid interval ordering | 0 |
| UNC-05 | Median interval width | No more than 1.25 times a comparable baseline interval width |
| UNC-06 | Unsupported certainty claims | 0 |

Empirical interval coverage shall be calculated as:

Interval Coverage (%) = (Actual prices inside prediction intervals / Total evaluated intervals) × 100

Prediction interval width shall be calculated as:

Interval Width = Upper Bound − Lower Bound

Both coverage and interval width must be evaluated.

Excessively wide intervals must not be considered useful merely because they achieve high empirical coverage.

Baseline interval comparisons must use the same evaluation rows and nominal coverage.

If sufficient calibration data or comparable baseline intervals are unavailable, the corresponding acceptance criterion must be marked as not evaluated.

Coverage must also be examined by commodity and market where sample sizes permit.

Historical empirical coverage does not guarantee future coverage, particularly under changing market conditions.

## 10. Forecast Reliability and Safe Failure

The system must recognise situations where forecasting is unreliable.

### 10.1 Forecast Output States

| State | Description |
|---|---|
| MODEL | An eligible, validated machine learning model generated the forecast |
| BASELINE | An eligible baseline generated the forecast |
| ABSTAIN | Insufficient evidence exists to release a forecast |

The output state must be visible to the API consumer and dashboard user.

Baseline predictions must not be misrepresented as advanced machine learning predictions.

### 10.2 Provisional Reliability Criteria

| ID | Metric | Provisional Target |
|---|---|---|
| REL-01 | Model forecast coverage across predefined in-scope requests | At least 70% |
| REL-02 | Usable forecast coverage, including eligible baselines | At least 85% |
| REL-03 | Maximum age of latest valid price observation | 14 calendar days |
| REL-04 | Forecast output state availability | 100% |
| REL-05 | Data freshness information availability | 100% |
| REL-06 | Silent failures in tested critical scenarios | 0 |
| REL-07 | Unsafe forecasts released in tested critical scenarios | 0 |

Model Forecast Coverage (%) = (MODEL responses / Total in-scope forecast requests) × 100

Usable Forecast Coverage (%) = ((MODEL responses + BASELINE responses) / Total in-scope forecast requests) × 100

The in-scope request population must be defined before evaluation.

Requests affected by missing data, stale observations or unsupported conditions must not be silently removed from the denominator.

Coverage targets must never override safety requirements.

### 10.3 Abstention Conditions

The system must consider fallback or abstention when:

- Historical price data is insufficient.
- Required features are missing.
- Price observations are excessively stale.
- Input data violates the expected schema.
- The requested commodity or market is unsupported.
- Input conditions are substantially outside the validated training distribution.
- A required model artifact is unavailable or incompatible.
- Forecast output is invalid.
- No eligible forecasting method exists.

An abstention response must include an understandable reason.

### 10.4 Reliability Indicators

The dashboard may display:

- High reliability.
- Moderate reliability.
- Low reliability.
- Insufficient information.

Reliability levels must be based on documented and validated rules.

They may consider data freshness, historical coverage, model validation evidence and out-of-distribution conditions.

Reliability levels must not be presented as calibrated probabilities unless supported by separate evidence.

## 11. Explainability Success Criteria

The system must provide understandable information about factors associated with forecast behaviour.

Potential explanatory factors include:

- Recent price trends.
- Historical seasonal patterns.
- Market arrivals.
- Weather observations.
- Historical volatility.
- Related market behaviour.

### Acceptance Requirements

- Global feature importance must be available for the selected model where supported.
- Forecast-level explanations should be provided when technically feasible.
- Explanations must use understandable feature names.
- Explanation limitations must be documented.
- Correlation must not be presented as causation.
- Feature importance must not be presented as proof of economic influence.
- Unsupported explanations must not be generated.

Permutation importance may be used as a model-agnostic explanation technique.

SHAP may be evaluated as an optional enhancement if it satisfies CPU and memory constraints.

## 12. API Success Criteria

The prediction API must provide a consistent and validated interface for consuming forecasting results.

### 12.1 Provisional API Targets

| ID | Metric | Provisional Target |
|---|---|---|
| API-01 | Warm local prediction response latency, p95 | At most 1 second |
| API-02 | Minimum benchmark requests | 100 |
| API-03 | Valid response schema compliance | 100% in acceptance tests |
| API-04 | Invalid input handling | 100% of defined test cases |
| API-05 | Unhandled exceptions in acceptance tests | 0 |
| API-06 | Forecast artifact version availability | 100% |
| API-07 | Forecast timestamp availability | 100% |
| API-08 | Critical endpoint integration tests | All passing |

Latency measurements must use a documented CPU environment, preloaded artifacts and a defined request workload.

Cold-start latency shall be measured separately.

The prediction request must not depend on live external data downloads.

### 12.2 Required API Information

Forecast responses must communicate, where applicable:

- Market and commodity identifiers.
- Forecast issuance timestamp.
- Forecast target period.
- Predicted price.
- Price unit.
- Prediction interval.
- Forecast output state.
- Reliability indicator.
- Data freshness.
- Model or baseline version.
- Relevant warnings.

Abstention responses must not contain fabricated prediction values.

## 13. Dashboard Success Criteria

The dashboard is the primary farmer-facing interface.

It must prioritise clarity over technical complexity.

### 13.1 Required Dashboard Capabilities

| ID | Requirement | Acceptance Target |
|---|---|---|
| UI-01 | Commodity and market selection | Functional |
| UI-02 | Historical price visualisation | Functional |
| UI-03 | Latest observed price | Clearly displayed |
| UI-04 | Forecast period and price | Clearly displayed when available |
| UI-05 | Prediction interval | Displayed when validated |
| UI-06 | Data freshness | Visible |
| UI-07 | Forecast reliability | Visible |
| UI-08 | Baseline and abstention states | Clearly distinguishable |
| UI-09 | Explanation of relevant factors | Understandable |
| UI-10 | Responsible usage disclaimer | Visible |
| UI-11 | Missing-data handling | No misleading visualisations |
| UI-12 | Critical user workflows | All passing |

### 13.2 Provisional Usability Targets

- At least five representative participants should evaluate the dashboard where feasible.
- At least four out of five participants should complete the core tasks without assistance.
- Warm dashboard interactions should complete within three seconds under documented local test conditions.
- Core information should remain readable on mobile-sized screens.
- English should remain simple and understandable.
- Kannada support may be introduced where translations can be reviewed for correctness.

Core usability tasks include selecting a market, identifying the latest observed price, identifying the forecast period and interpreting uncertainty or abstention.

If representative participants are unavailable, usability validation must be marked as not evaluated.

Developer testing alone must not be presented as evidence of farmer usability.

## 14. CPU and Resource Efficiency

KCCPI must operate without requiring a dedicated GPU.

### Provisional Resource Targets

| ID | Metric | Provisional Target |
|---|---|---|
| RES-01 | GPU dependency | None |
| RES-02 | Default model-processing threads | 2 |
| RES-03 | Maximum configurable processing threads | 4 |
| RES-04 | Peak training memory on the pilot dataset | At most 4 GB |
| RES-05 | Single final-model training run on pilot data | At most 30 minutes |
| RES-06 | Hyperparameter search | Explicitly bounded |
| RES-07 | Required paid cloud services | None |

Resource measurements must include the hardware configuration, dataset size, software versions and workload.

The training-time target applies to a single final-model training run rather than the entire experimental programme.

The detailed computational budget shall be defined separately in the resource budget document.

## 15. Software Engineering Success Criteria

The project must demonstrate maintainable and testable engineering practices.

| ID | Requirement | Provisional Acceptance Target |
|---|---|---|
| ENG-01 | Critical unit tests | All passing |
| ENG-02 | Integration tests | All passing |
| ENG-03 | End-to-end smoke tests | All passing |
| ENG-04 | Overall source-code test coverage | At least 80% |
| ENG-05 | Critical leakage and safety scenarios | All explicitly tested |
| ENG-06 | Configured linting checks | All passing |
| ENG-07 | Hardcoded secrets | 0 |
| ENG-08 | Unauthorised raw dataset commits | 0 |
| ENG-09 | Dependency management | Version-controlled and reproducible |
| ENG-10 | Continuous integration checks | All passing before release |
| ENG-11 | Configuration management | Centralised and documented |

Test coverage alone does not demonstrate software correctness.

Critical data validation, temporal integrity and safe failure behaviour must be explicitly tested.

## 16. Reproducibility Success Criteria

A machine learning experiment must be reproducible from its documented inputs and configuration.

Each training experiment must record:

- Dataset version or fingerprint.
- Data extraction timestamp.
- Feature configuration.
- Target definition.
- Training period.
- Validation period.
- Calibration period, where applicable.
- Test period.
- Model algorithm.
- Hyperparameters.
- Random seed.
- Software dependency versions.
- Git commit identifier.
- Evaluation metrics.
- Training duration.
- Model artifact identifier.

### Provisional Reproducibility Targets

| ID | Requirement | Acceptance Target |
|---|---|---|
| REP-01 | Training manifest availability | 100% of release candidates |
| REP-02 | Dataset fingerprint availability | 100% |
| REP-03 | Model version traceability | 100% |
| REP-04 | Clean environment installation | Successful |
| REP-05 | Repeated training verification | At least 2 controlled runs |
| REP-06 | Metric reproducibility | Within predefined numerical tolerance |
| REP-07 | Inference reproducibility | Within predefined numerical tolerance |
| REP-08 | Missing mandatory release metadata | 0 |

Reproducibility tolerances must be defined before verification.

Bit-for-bit identical model artifacts are not mandatory when underlying libraries or hardware introduce documented numerical differences.

## 17. Operational Success Criteria

The system should demonstrate production-oriented operational behaviour appropriate for a college project.

Required capabilities include:

- Structured application logging.
- Data ingestion status reporting.
- Data quality reporting.
- Model version tracking.
- Prediction traceability.
- Data freshness monitoring.
- Feature distribution monitoring.
- Historical forecast performance monitoring when actual prices become available.
- Documented fallback behaviour.
- Manual model promotion.
- Documented model rollback procedures.

Automatic retraining must not automatically promote a replacement model.

Every replacement model must pass the applicable validation and release gates.

## 18. Project Release Gates

### Gate 1 — Data Readiness

The project may proceed to model development when:

- Pilot commodities and markets are selected using documented coverage criteria.
- Required source data is accessible.
- Critical schema and unit validations pass.
- Data limitations are documented.
- Temporal availability assumptions are recorded.

### Gate 2 — Feature Readiness

The project may proceed to formal model evaluation when:

- Forecast targets are correctly constructed.
- Features are generated reproducibly.
- Temporal leakage tests pass.
- Cross-series isolation tests pass.
- Training and inference feature definitions are consistent.

### Gate 3 — Model Readiness

An advanced model may be promoted when:

- Chronological evaluation is complete.
- Mandatory baselines are evaluated.
- Applicable model acceptance criteria are satisfied.
- Uncertainty and reliability behaviour are validated.
- Model limitations are documented.
- Model artifacts are versioned.

If an advanced model fails this gate, an eligible baseline may be retained.

### Gate 4 — Application Readiness

The application may proceed to release evaluation when:

- API integration tests pass.
- Dashboard core workflows pass.
- Missing and stale data are handled safely.
- Forecast states are correctly displayed.
- Responsible usage information is visible.

### Gate 5 — Final Release Readiness

The project may be described as a validated forecasting prototype when:

- All mandatory release requirements are satisfied.
- Applicable numerical acceptance criteria have been evaluated.
- Reproducibility evidence is available.
- Critical defects are resolved.
- Documentation is complete.
- Known limitations are disclosed.
- The release decision is recorded.

A limited academic demonstration may be presented when some criteria remain unmet, provided that unvalidated capabilities are clearly identified.

Such a demonstration must not be described as a fully validated production system.

## 19. Acceptance Status Tracking

Every success criterion shall have one of the following statuses:

| Status | Meaning |
|---|---|
| NOT_EVALUATED | No supporting evaluation evidence exists |
| PASS | The documented acceptance criterion is satisfied |
| FAIL | The documented acceptance criterion is not satisfied |
| BLOCKED | Evaluation cannot proceed because a dependency is unavailable |
| NOT_APPLICABLE | The criterion does not apply, with documented justification |

Initial project status:

| Category | Current Status |
|---|---|
| Business value | NOT_EVALUATED |
| Data coverage | NOT_EVALUATED |
| Data quality | NOT_EVALUATED |
| Baseline performance | NOT_EVALUATED |
| Machine learning performance | NOT_EVALUATED |
| Prediction intervals | NOT_EVALUATED |
| Forecast reliability | NOT_EVALUATED |
| Explainability | NOT_EVALUATED |
| API performance | NOT_EVALUATED |
| Dashboard usability | NOT_EVALUATED |
| Resource efficiency | NOT_EVALUATED |
| Software quality | NOT_EVALUATED |
| Reproducibility | NOT_EVALUATED |
| Operational readiness | NOT_EVALUATED |

No acceptance criterion is currently claimed to have passed.

## 20. Evidence Requirements

Every evaluated acceptance criterion should record:

- Criterion identifier.
- Expected threshold.
- Observed result.
- Evaluation date.
- Dataset version.
- Git commit identifier.
- Evaluation method.
- Evidence location.
- Acceptance status.
- Known limitations.
- Reviewer notes.

A criterion must not be marked as PASS without supporting evidence.

## 21. Threshold Revision Policy

All numerical targets in this document are provisional.

Thresholds may be revised based on:

- Initial data coverage audits.
- Verified source availability.
- Domain-specific characteristics.
- Hardware benchmarking.
- Validation experiments.
- Academic project constraints.
- Representative user feedback.

Every revision must document:

- Original threshold.
- Revised threshold.
- Reason for the change.
- Supporting evidence.
- Date of revision.

Model acceptance thresholds must be finalised before inspecting the untouched final test results.

Thresholds must not be relaxed solely to make an unsuccessful experiment appear successful.

Historical evaluation results must be preserved.

## 22. Definition of Project Success

KCCPI shall be considered successful when it demonstrates a transparent, reproducible, CPU-efficient and responsibly evaluated approach to Karnataka cash crop price intelligence.

A successful project does not necessarily require a complex machine learning model.

A reliable baseline that outperforms advanced models is an acceptable scientific outcome.

A well-documented finding that available data is insufficient for reliable forecasting is also a valid academic research outcome, although it does not satisfy forecasting deployment readiness.

The project must prioritise trustworthy information over unsupported accuracy claims.

## 23. Responsible Usage Disclaimer

KCCPI provides agricultural price analysis and statistical forecasts for informational and educational purposes.

Forecasts are uncertain and may differ significantly from actual market outcomes.

The system does not provide personalised financial, trading, procurement, storage or selling recommendations.

Users should independently verify current market conditions before making agricultural or commercial decisions.

**KCCPI provides analysis, not investment advice.**