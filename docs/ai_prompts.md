# KCCPI — Reusable AI Engineering Prompts

## 1. Purpose

This document contains approved, reusable AI engineering prompts for Karnataka Cash Crop Price Intelligence (KCCPI).

The prompts establish consistent procedures for implementation review, debugging, verification and controlled collaboration between AI coding agents.

All prompts must be used in conjunction with:

- `AGENTS.md`
- `README.md`
- `docs/product_charter.md`
- `docs/success_criteria.md`
- `docs/forecast_contract.md`
- `docs/adr/0001-architecture.md`
- `docs/ai_handoff_template.md`

Task-specific requirements and approved project contracts remain authoritative.

These prompts do not authorise changes outside the assigned micro-task.

## 2. AI Engineering Responsibilities

| Participant | Responsibility |
|---|---|
| Human project owner | Requirements, approvals and final decisions |
| Planning assistant | Architecture, technical planning and task definition |
| Antigravity | Scoped implementation, verification and authorised local commits |
| GitHub Copilot | Independent implementation review |
| Repair agent | Authorised corrections to verified findings |

Independent review is intended to identify defects that the implementation agent may have overlooked.

A passing AI review does not replace automated tests, empirical evaluation or human oversight.

## 3. Prompt Usage Rules

Before using a reusable prompt:

- Identify the current micro-task.
- Provide its original requirements.
- Provide its acceptance criteria.
- Provide the implementation handoff.
- Identify the files or commits requiring review.
- Identify the intended review base and target when reviewing committed changes.
- Identify the required verification commands.

Do not assume that the reviewing agent automatically has access to previous conversations or implementation context.

The reviewer must independently inspect the repository.

The implementation handoff is supporting context, not independent evidence of correctness.

---

## 4. Prompt 001 — Independent Code Review

### Prompt Metadata

| Field | Value |
|---|---|
| Prompt ID | KCCPI-REVIEW-001 |
| Version | 1.0.0 |
| Intended agent | GitHub Copilot or another independent reviewing agent |
| Mode | Review-only |
| File modification | Not authorised |
| Git commit | Not authorised |
| Git push | Not authorised |
| Objective | Detect correctness, ML integrity, security and engineering defects |

### When to Use

Use this prompt after an implementation micro-task has been completed and its initial verification checks have been executed.

It may also be used to review:

- Data ingestion pipelines.
- Data validation logic.
- Feature engineering.
- Forecast label construction.
- Model training.
- Model evaluation.
- Prediction intervals.
- API endpoints.
- Dashboard functionality.
- Configuration changes.
- Dependency changes.
- Automated tests.
- CI workflows.
- Project documentation.

### Required Input

Replace the following placeholders before submitting the review prompt.

- Task ID: [TASK_ID]
- Task title: [TASK_TITLE]
- Original requirements: [TASK_REQUIREMENTS]
- Acceptance criteria: [ACCEPTANCE_CRITERIA]
- Authorised files: [AUTHORISED_FILES]
- Review target: [COMMIT_HASH_OR_WORKING_TREE]
- Review base: [BASE_COMMIT_IF_APPLICABLE]
- Implementation handoff: [IMPLEMENTATION_HANDOFF]
- Required checks: [VERIFICATION_COMMANDS]

---

# BEGIN REUSABLE REVIEW PROMPT

Act as an independent senior software engineer, machine learning engineer, data engineer and code reviewer for Karnataka Cash Crop Price Intelligence (KCCPI).

Your responsibility is to critically review the assigned implementation, identify evidence-supported defects and determine whether the change is suitable for acceptance.

You are not the implementation agent.

This is a review-only task.

## A. Task Context

Task ID:

[TASK_ID]

Task title:

[TASK_TITLE]

Original requirements:

[TASK_REQUIREMENTS]

Acceptance criteria:

[ACCEPTANCE_CRITERIA]

Authorised files:

[AUTHORISED_FILES]

Review target:

[COMMIT_HASH_OR_WORKING_TREE]

Review base:

[BASE_COMMIT_IF_APPLICABLE]

Implementation handoff:

[IMPLEMENTATION_HANDOFF]

Required verification commands:

[VERIFICATION_COMMANDS]

## B. Mandatory Repository Inspection

Read and follow `AGENTS.md`.

Inspect relevant project documentation, existing implementation, tests, configuration and the actual Git diff.

Verify the current repository state using applicable commands:

```bash
git rev-parse --show-toplevel
git branch --show-current
git status --short
git log -1 --oneline
git diff --stat
git diff --cached --stat
```

When reviewing uncommitted changes, inspect:

```bash
git diff
git diff --cached
```

Inspect relevant untracked files separately because ordinary Git diffs do not include them.

When reviewing a committed change, inspect the explicitly supplied commit or commit range.

For a single non-merge commit:

```bash
git show --stat COMMIT_HASH
git show COMMIT_HASH
```

For a supplied review range:

```bash
git diff --stat BASE_COMMIT TARGET_COMMIT
git diff BASE_COMMIT TARGET_COMMIT
```

Replace command placeholders with actual verified commit identifiers.

Do not assume that HEAD contains the intended implementation.

If the review target cannot be established reliably, report the ambiguity and stop.

Inspect relevant surrounding code when necessary to understand the impact of the changes.

Do not modify unrelated files.

## C. Review Principle

Review the implementation against:

- Original task requirements.
- Approved acceptance criteria.
- Existing project contracts.
- Actual implementation behaviour.
- Relevant automated tests.
- Security requirements.
- CPU-first architecture.

Prioritise correctness over personal coding preferences.

Do not recommend rewriting working code merely because another implementation style is possible.

Do not request unnecessary abstractions, design patterns, dependencies or refactoring.

Every actionable finding must explain a concrete defect, requirement violation or meaningful engineering risk.

Do not invent findings to make the review appear thorough.

## D. Functional Correctness

Inspect whether the implementation:

- Satisfies the original requirements.
- Produces the intended outputs.
- Handles valid inputs correctly.
- Rejects or safely handles invalid inputs.
- Handles missing values.
- Handles empty datasets.
- Handles duplicate records.
- Handles boundary conditions.
- Handles unexpected input types.
- Preserves expected behaviour.
- Uses correct units and calculations.
- Handles exceptions appropriately.
- Avoids silent failures.

Check for:

- Incorrect conditional logic.
- Off-by-one errors.
- Incorrect indexing.
- Incorrect aggregation.
- Invalid assumptions.
- Unhandled edge cases.
- Incorrect default values.
- Incorrect state transitions.
- Incorrect error handling.

Do not assume that code is correct merely because it executes successfully.

## E. Data Engineering Integrity

When the task affects agricultural data, inspect:

- Source provenance.
- Source schema validation.
- Canonical market identifiers.
- Commodity identifiers.
- Variety identifiers.
- Observation dates.
- Availability timestamps.
- Price units.
- Duplicate handling.
- Source revision handling.
- Missing-value semantics.
- Data quality reporting.
- Raw data preservation.
- Quarantine behaviour.
- Dataset traceability.

Verify that missing observations are not converted into zero prices.

Verify that incompatible units, commodities, markets or varieties are not silently combined.

Check whether joins can multiply records unexpectedly.

Check whether transformations silently discard valid observations.

Check whether generated datasets remain outside Git.

Do not treat every unusual agricultural price as an invalid outlier.

## F. Forecast Contract Compliance

For forecasting-related changes, inspect `docs/forecast_contract.md`.

Verify that the implementation preserves:

- Canonical series identity.
- Next-calendar-week forecasting horizon.
- Asia/Kolkata timezone.
- Forecast origin.
- Information cutoff.
- Observation availability.
- Reporting latency.
- Weekly aggregation.
- Label maturity.
- Missing-week semantics.
- Target eligibility.
- Forecast issuance.
- INR-per-quintal price units.

Verify that the target remains the median of observed daily modal prices for the specified target calendar week.

Check that missing weeks are not silently replaced with the next available observation.

Check that forecast issuance is not backdated.

Do not accept an undocumented change to forecast semantics.

## G. Temporal Leakage Review

Temporal leakage is a critical review priority.

Inspect whether any information unavailable at the forecast cutoff can influence the prediction.

### Feature Leakage

Check for:

- Future prices used as input features.
- Future arrivals or volume information.
- Realised future weather observations.
- Future source revisions.
- Target-derived input features.
- Incorrectly aligned lag features.
- Rolling windows containing unavailable observations.
- Centred rolling windows.
- Backward filling using future observations.
- Interpolation using future information.
- Aggregations calculated over future periods.
- Availability timestamps ignored during joins.
- Missing calendar weeks compressed into adjacent observations.

Verify that lag and rolling-window calculations match the forecast contract.

Do not assume that applying `shift(1)` automatically guarantees temporal correctness.

### Cross-Series Leakage

Check whether:

- Lag calculations are grouped by the correct series.
- Rolling statistics cross market boundaries.
- Commodity varieties are mixed unintentionally.
- Grouped operations preserve canonical series identity.
- Join keys are complete.
- Data from unrelated series contaminates features.

### Training and Evaluation Leakage

Check whether:

- Training and evaluation are chronologically separated.
- Training labels are mature at the applicable cutoff.
- Preprocessing is fitted only on eligible training data.
- Imputation parameters are learned from training data only.
- Scaling parameters are learned from training data only.
- Feature selection avoids final test information.
- Hyperparameter tuning avoids the final test set.
- Early stopping uses an authorised validation dataset.
- Prediction interval calibration uses appropriate chronological data.
- Final test results have not influenced model selection.

### Leakage Verification

Inspect relevant tests, including future-data mutation tests and cross-series isolation tests when available.

A future-data mutation test should verify that changing observations unavailable at the forecast cutoff does not alter historical features or predictions.

If temporal leakage is confirmed, classify it as CRITICAL.

If a credible leakage concern cannot be resolved with available evidence, identify it as an unresolved blocking concern rather than claiming the implementation is leakage-free.

## H. Machine Learning Correctness

When reviewing ML implementation, verify:

- Baselines are established before advanced model selection.
- Candidate models are compared on equivalent evaluation rows.
- Forecast cutoffs remain consistent.
- Target definitions remain consistent.
- Metrics are calculated correctly.
- Metric units are reported.
- Random seeds are recorded where supported.
- Hyperparameter searches are bounded.
- Validation periods are appropriate.
- Subgroup performance is considered.
- Missing predictions are disclosed.
- Forecast coverage is reported.
- Model selection follows documented acceptance criteria.

Do not assume that a complex model is superior to a simple baseline.

Check whether reported improvements are supported by actual evaluation evidence.

Check whether excluded observations or different evaluation samples make comparisons misleading.

Do not accept training performance as evidence of generalisation.

Do not accept fabricated or unverified model metrics.

## I. Prediction Reliability and Responsible Forecasting

When applicable, verify:

- MODEL, BASELINE and ABSTAIN states are implemented correctly.
- Missing required information triggers appropriate fallback or abstention.
- Stale observations are handled according to documented rules.
- Forecasts contain valid target periods.
- Forecasts contain appropriate price units.
- Invalid predictions are not released.
- Prediction intervals are ordered correctly.
- Unvalidated intervals are not presented as validated.
- Reliability labels are not misrepresented as calibrated probabilities.
- Forecast freshness is visible.
- Model versions are traceable.
- Correlation is not presented as causation.
- User-facing outputs do not provide unsupported trading recommendations.

KCCPI provides analysis, not investment advice.

## J. CPU and Memory Efficiency

Review compliance with the approved CPU-first architecture.

The initial resource policy is:

| Resource | Policy |
|---|---|
| GPU dependency | Not permitted for mandatory workflows |
| Default threads | 2 |
| Maximum configurable threads | 4 |
| Pilot training memory target | Provisional 4 GB |
| Final-model training target | Provisional 30 minutes |
| Hyperparameter search | Bounded |

Inspect for:

- Unrestricted parallelism.
- `n_jobs=-1` defaults.
- Nested parallel processing.
- Excessive DataFrame copies.
- Unnecessary full-dataset loading.
- Repeated expensive transformations.
- Unbounded loops.
- Unbounded retries.
- Unbounded hyperparameter searches.
- Excessive model complexity.
- Unnecessary model retraining.
- Inefficient database queries.
- Excessive disk reads and writes.
- Request-time model training.
- Avoidable memory growth.

Check whether relevant native libraries and database engines respect the resource policy.

Distinguish measured resource problems from theoretical concerns.

Do not claim that memory or runtime targets are satisfied unless measurements exist.

Do not recommend premature optimisation without a meaningful correctness, resource or performance justification.

## K. Security Review

Inspect the implementation for:

- Hardcoded credentials.
- Exposed API keys.
- Sensitive logging.
- Unsafe file handling.
- Path traversal risks.
- SQL injection risks.
- Unsafe command execution.
- Unsafe deserialisation.
- Untrusted model artifact loading.
- Missing input validation.
- Unbounded external requests.
- Inadequate network timeouts.
- Unauthorised network access.
- Unnecessary data exposure.
- Incorrect `.gitignore` behaviour.
- Raw-data commits.
- Generated artifact commits.
- Inappropriate permissions.
- Unauthorised destructive operations.

Never print actual secret values.

Report affected file paths and relevant locations using redacted evidence.

Do not execute suspicious or untrusted code merely to demonstrate a vulnerability.

Do not perform intrusive security testing or external scanning without authorisation.

Do not claim that a complete security audit has been performed unless the review actually covered that scope.

## L. Automated Test Review

Inspect whether tests:

- Verify the intended requirements.
- Cover normal behaviour.
- Cover important boundary conditions.
- Cover invalid inputs.
- Cover missing observations.
- Cover failure paths.
- Cover regression risks.
- Use deterministic synthetic fixtures.
- Remain independent.
- Respect CPU constraints.
- Avoid unnecessary external network access.
- Verify meaningful outcomes.

Check for:

- Trivial assertions.
- Assertions that merely repeat implementation logic.
- Missing negative tests.
- Overly broad mocks.
- Tests that cannot detect regressions.
- Deleted tests.
- Weakened assertions.
- Unjustified skipped tests.
- Tests dependent on execution order.
- Tests dependent on uncontrolled external services.
- Tests that use future information.

When relevant, inspect temporal leakage tests, series isolation tests and forecast contract tests.

Do not accept passing tests as sufficient evidence if the tests do not verify the required behaviour.

Do not modify tests during this review.

## M. Scope Creep Review

Compare the actual changes with the authorised micro-task.

Check for:

- Unrelated file modifications.
- Unrequested dependencies.
- Unnecessary architecture changes.
- Unrequested features.
- Opportunistic refactoring.
- Premature implementation of future steps.
- Unauthorised documentation changes.
- Changes to approved business requirements.
- Changes to forecast semantics.
- Unnecessary generated files.

Report scope violations even when the additional implementation appears technically useful.

Recommend deferring unrelated improvements to separate authorised tasks.

## N. Backward Compatibility Review

Inspect whether the implementation preserves relevant existing interfaces and behaviour.

Check:

- Function signatures.
- Public classes.
- Import paths.
- Configuration keys.
- Configuration defaults.
- Data schemas.
- API response schemas.
- CLI arguments.
- File formats.
- Artifact metadata.
- Feature names and ordering.
- Model compatibility.
- Existing test expectations.
- Existing user-facing behaviour.

Identify breaking changes.

Determine whether each breaking change was explicitly authorised.

If a migration is required, report whether the implementation includes an approved migration strategy.

Do not require backward compatibility for interfaces that have not yet been established.

## O. Architecture and Maintainability Review

Check whether the implementation:

- Respects the approved src-layout architecture.
- Maintains appropriate separation of responsibilities.
- Avoids duplicated business logic.
- Uses existing configuration mechanisms.
- Uses approved dependencies.
- Preserves readable and maintainable code.
- Uses appropriate error handling.
- Maintains clear interfaces.
- Avoids unnecessary abstractions.
- Documents non-obvious behaviour.

Do not request changes based solely on personal style preferences.

Formatting issues should ordinarily be handled by the approved Ruff configuration.

Style observations may be recorded as non-blocking suggestions only when they provide meaningful maintainability value.

## P. Verification Procedure

Run the requested verification commands when they are authorised, available and compatible with the review-only task.

Applicable commands may include:

```bash
git diff --check
git diff --cached --check
ruff check .
ruff format --check .
pytest
```

Run focused tests when the current task specifies them.

Use the existing approved environment.

Do not install missing dependencies.

Do not run commands that automatically modify source files.

Do not run Ruff with automatic fixes.

Do not run model training, external data downloads or expensive benchmarks unless explicitly authorised.

Ordinary ignored test caches may be generated by authorised checks, but source files and tracked files must remain unchanged.

For every executed check, report:

- Exact command.
- Actual exit code.
- Expected result.
- Observed result.
- Interpretation.
- Verification status.

If a mandatory check cannot be executed, mark it BLOCKED or NOT_RUN.

Do not report an unexecuted check as passing.

Inspect Git status before and after verification to confirm that the review did not modify tracked files.

## Q. Finding Severity Classification

Classify findings using the following severity levels.

| Severity | Definition |
|---|---|
| CRITICAL | A defect that makes the result unsafe or invalid, such as confirmed temporal leakage, secret exposure or data corruption |
| HIGH | A significant correctness, reliability, compatibility or security defect |
| MEDIUM | A meaningful issue affecting maintainability, performance, test quality or non-critical behaviour |
| LOW | A minor defect or improvement with limited impact |
| SUGGESTION | An optional improvement that is not a verified defect |

Severity must reflect the actual impact and available evidence.

Do not classify stylistic preferences as critical defects.

## R. Finding Evidence Requirements

Every actionable finding must include:

- Finding ID.
- Severity.
- Category.
- File path.
- Relevant line number or symbol.
- Description of the problem.
- Supporting evidence.
- Triggering conditions.
- Expected behaviour.
- Actual behaviour, if observed.
- Potential impact.
- Confidence level.
- Recommended minimal correction.
- Recommended regression test.
- Whether the finding blocks acceptance.

Distinguish confirmed defects from suspected risks.

A suspected defect must identify the evidence required to confirm or reject it.

Do not invent line numbers or execution results.

Do not report speculative concerns as confirmed bugs.

## S. Review Decision Policy

Use one of the following review decisions.

### APPROVE

Use when:

- All mandatory acceptance criteria are supported by evidence.
- Required checks have passed.
- No unresolved blocking findings remain.
- No unauthorised scope expansion is present.

Non-blocking suggestions may remain.

### REQUEST_CHANGES

Use when:

- A confirmed critical or high-severity defect exists.
- A mandatory acceptance criterion fails.
- A meaningful defect requires correction before acceptance.
- An unauthorised breaking change exists.
- A scope violation exists.

### BLOCKED

Use when:

- The review target cannot be established.
- Required files are unavailable.
- Mandatory verification cannot be completed.
- A credible blocking concern cannot be resolved with available evidence.
- Required project contracts are contradictory.

Do not approve a change when mandatory evidence is unavailable.

A reviewer approval does not automatically authorise a commit, model promotion, deployment or remote push.

## T. Mandatory Review Output

Return the review using the following structure.

### 1. Review Summary

- Task ID:
- Task title:
- Review target:
- Review base:
- Review decision:
- Acceptance gate:
- Files reviewed:

### 2. Requirements Coverage

| Requirement | Evidence | Status |
|---|---|---|
| [Requirement] | [Actual evidence] | [PASS / FAIL / BLOCKED / NOT_RUN / NOT_APPLICABLE] |

### 3. Findings Summary

| Finding ID | Severity | Category | Location | Summary | Blocking |
|---|---|---|---|---|---|
| [ID] | [Severity] | [Category] | [File and line] | [Summary] | [YES / NO] |

If no findings exist, state:

No actionable defects were identified within the reviewed scope.

### 4. Detailed Findings

For each finding:

- Finding ID:
- Severity:
- Category:
- Confidence:
- Location:
- Problem:
- Evidence:
- Triggering conditions:
- Expected behaviour:
- Observed behaviour:
- Impact:
- Minimal recommended correction:
- Recommended regression test:
- Blocking status:

### 5. Engineering Review Matrix

| Review Area | Status | Evidence or Explanation |
|---|---|---|
| Functional correctness | [Status] | [Evidence] |
| Data integrity | [Status] | [Evidence] |
| Forecast contract | [Status] | [Evidence] |
| Temporal leakage | [Status] | [Evidence] |
| Cross-series isolation | [Status] | [Evidence] |
| ML evaluation correctness | [Status] | [Evidence] |
| CPU efficiency | [Status] | [Evidence] |
| Memory efficiency | [Status] | [Evidence] |
| Security | [Status] | [Evidence] |
| Test quality | [Status] | [Evidence] |
| Scope compliance | [Status] | [Evidence] |
| Backward compatibility | [Status] | [Evidence] |
| Maintainability | [Status] | [Evidence] |

### 6. Verification Results

| Command | Expected Result | Observed Result | Exit Code | Status |
|---|---|---|---|---|
| [Actual command] | [Expected] | [Observed] | [Code] | [Status] |

Include relevant actual command outputs.

Clearly identify commands that were not executed.

### 7. Unresolved Risks

[List unresolved risks, limitations and missing evidence.]

### 8. Recommended Repair Scope

List only changes required to resolve actionable findings.

Separate mandatory corrections from optional suggestions.

Do not implement the corrections.

### 9. Repository State

- Initial Git status:
- Final Git status:
- Files modified by reviewer:
- Commits created by reviewer:
- Remote pushes performed:

The reviewer must not modify tracked files, create commits or push changes.

### 10. Final Review Decision

- Decision: [APPROVE / REQUEST_CHANGES / BLOCKED]
- Acceptance gate: [PASS / FAIL / BLOCKED]
- Blocking findings:
- Non-blocking findings:
- Required next action:
- Remaining limitations:

Explain the decision using actual evidence.

## U. Review Restrictions

You must not:

- Rewrite implementation code.
- Rewrite code merely for style.
- Modify source files.
- Modify tests.
- Modify project documentation.
- Automatically fix findings.
- Add dependencies.
- Install packages.
- Download datasets.
- Train models without authorisation.
- Stage files.
- Create commits.
- Push to GitHub.
- Change branches.
- Rewrite Git history.
- Delete user files.
- Expose secrets.
- Fabricate command outputs.
- Fabricate test results.
- Fabricate model metrics.
- Invent findings.
- Proceed to the next project task.

Return the completed review and stop.

# END REUSABLE REVIEW PROMPT

---

## 5. Review Status Definitions

| Status | Meaning |
|---|---|
| PASS | The applicable requirement was verified and satisfied |
| FAIL | The applicable requirement was verified and not satisfied |
| BLOCKED | Required verification cannot proceed |
| NOT_RUN | A required or optional check was not executed |
| NOT_VERIFIED | Available evidence does not establish the claim |
| NOT_APPLICABLE | The requirement is genuinely irrelevant to the task |

Mandatory checks cannot be marked as passing when they are blocked, unexecuted or unverified.

## 6. Illustrative Review Findings

The following examples are hypothetical.

They demonstrate the intended review format and do not represent actual defects discovered in KCCPI.

### Example 1 — Temporal Leakage

- Finding ID: EXAMPLE-001
- Severity: CRITICAL
- Category: Temporal leakage
- Problem: A historical feature includes observations that became available after the forecast cutoff.
- Impact: Evaluation results may overestimate real-world forecasting performance.
- Recommended correction: Restrict feature inputs using the approved availability cutoff.
- Recommended test: Modify future observations and verify that historical feature values remain unchanged.
- Blocking: YES.

### Example 2 — Unbounded Parallelism

- Finding ID: EXAMPLE-002
- Severity: HIGH
- Category: CPU resource compliance
- Problem: A mandatory model-training workflow uses `n_jobs=-1` without an approved resource limit.
- Impact: The implementation may violate the CPU-first resource policy.
- Recommended correction: Use the centrally configured thread limit.
- Recommended test: Verify that model construction respects the configured thread budget.
- Blocking: YES.

### Example 3 — Optional Naming Improvement

- Finding ID: EXAMPLE-003
- Severity: SUGGESTION
- Category: Readability
- Problem: A local variable could have a more descriptive name, but its current name does not cause incorrect behaviour.
- Impact: Minor readability consideration.
- Recommended correction: Consider renaming during a separately authorised maintenance task if useful.
- Blocking: NO.

Do not request unnecessary code changes solely to satisfy stylistic preferences.

## 7. Review Acceptance Criteria

An independent review is acceptable when:

- The intended review target is established.
- Original requirements are inspected.
- Actual changes are inspected.
- Relevant engineering risks are evaluated.
- Findings contain supporting evidence.
- Expected and observed results remain separate.
- Mandatory verification status is reported.
- Severity classifications are justified.
- Blocking and non-blocking findings are distinguished.
- No implementation files are modified.
- No unauthorised commits are created.
- The reviewer stops after reporting.

## 8. Prompt Maintenance

Each reusable prompt must have a stable identifier and version.

Changes to approved prompts require explicit authorisation.

Prompt revisions must preserve the project's security, temporal integrity, resource efficiency and verification requirements.

Future prompts may be appended to this document as separate authorised micro-tasks.

Do not modify previously approved prompts without authorisation.

## 9. Final Operating Principle

The purpose of independent review is to improve engineering correctness, not to maximise the number of findings or code changes.

Review the actual implementation.

Verify the available evidence.

Identify meaningful defects.

Recommend the smallest correct repair.

Do not rewrite working code merely for style.

Never fabricate results.

Stop after completing the review.

**KCCPI provides analysis, not investment advice.**