# AI Agent Task Handoff Template

## 1. Purpose

This document defines the standard task handoff format for Karnataka Cash Crop Price Intelligence (KCCPI).

The template shall be used when transferring engineering context between:

- Antigravity.
- GitHub Copilot.
- AI coding assistants.
- AI code reviewers.
- AI debugging agents.
- Human developers.
- Future development sessions.

The objective is to preserve implementation context, architectural decisions, verification evidence, unresolved risks and repository state.

Every handoff must accurately represent the actual state of the project.

This template supplements the operating rules defined in `AGENTS.md`.

It does not replace project requirements, architecture decisions, forecasting contracts or task-specific acceptance criteria.

## 2. Handoff Operating Rules

Every agent preparing a handoff must:

- Report only work that was actually performed.
- Distinguish observed results from expected results.
- Identify assumptions explicitly.
- Identify files created, modified or deleted.
- Record commands actually executed.
- Record relevant command outputs and exit codes.
- Report failed and unexecuted checks.
- Document unresolved issues.
- Report the actual Git commit status.
- Preserve relevant implementation context.
- Recommend the next authorised micro-task without executing it.

Agents must not:

- Fabricate command outputs.
- Fabricate test results.
- Invent model performance metrics.
- Invent dataset statistics.
- Invent Git commit hashes.
- Hide unresolved failures.
- Describe planned functionality as implemented.
- Expose credentials or sensitive information.
- Automatically proceed to the next task.

## 3. Handoff Usage Instructions

Complete the following template after every authorised micro-task.

Replace all placeholder values with actual information.

If a section does not apply, explicitly mark it as NOT_APPLICABLE and explain why.

If information is unavailable, mark it as UNKNOWN or NOT_VERIFIED.

Do not substitute expected values for missing observed results.

The completed handoff may be returned in the agent's final response.

Do not create additional handoff files or modify this reusable template unless the current task explicitly authorises those changes.

---

# BEGIN TASK HANDOFF

## A. Task Identification

| Field | Value |
|---|---|
| Project | Karnataka Cash Crop Price Intelligence |
| Task ID | [Actual task identifier] |
| Task Title | [Actual task title] |
| Project Phase | [Current development phase] |
| Executing Agent | [Agent or tool name, if known] |
| Reviewer | [Reviewer name or NOT_ASSIGNED] |
| Execution Date | [Actual date] |
| Git Branch | [Observed branch] |
| Starting Commit | [Observed starting commit hash] |
| Task Status | [COMPLETED / INCOMPLETE / BLOCKED] |
| Success Gate | [PASS / FAIL / BLOCKED / NOT_RUN] |

## B. Task Objective

### Original Task

[Insert the authorised task description.]

### Expected Outcome

[Describe what the task was intended to achieve.]

### Business or Engineering Purpose

[Explain why the task is necessary and how it contributes to the project.]

### Acceptance Criteria

- [Mandatory criterion 1]
- [Mandatory criterion 2]
- [Mandatory criterion 3]

Do not change acceptance criteria merely because the implementation failed to satisfy them.

## C. Authorised Scope

### Files and Components Authorised for Modification

| File or Component | Permitted Change |
|---|---|
| [Path] | [Authorised modification] |

### Explicitly Excluded Work

- [Excluded activity]
- [Excluded component]
- [Future task that must not be implemented]

### Scope Compliance

- Status: [PASS / FAIL / NOT_VERIFIED]
- Explanation: [Actual scope compliance findings]

## D. Repository Context and Inspection

### Files Inspected

| File | Reason for Inspection | Relevant Findings |
|---|---|---|
| AGENTS.md | Operating rules | [Actual findings] |
| [Path] | [Reason] | [Actual findings] |

### Prerequisites

| Prerequisite | Status | Evidence |
|---|---|---|
| [Required previous task or component] | [PASS / FAIL / BLOCKED / NOT_VERIFIED] | [Observed evidence] |

### Initial Repository State

- Repository root: [Observed repository root, redacted if necessary]
- Git branch: [Observed branch]
- Starting commit: [Observed commit hash]
- Working tree status: [Observed status]
- Existing staged changes: [Observed state]
- Existing unrelated changes: [Observed state]

Do not assume that previous tasks were completed merely because they appear in the project roadmap.

## E. Assumptions and Engineering Decisions

### Assumptions

| ID | Assumption | Verification Status | Potential Impact |
|---|---|---|---|
| A-01 | [Assumption] | [VERIFIED / UNVERIFIED / INVALIDATED] | [Impact] |

### Engineering Decisions

| ID | Decision | Rationale | Approval Status |
|---|---|---|---|
| D-01 | [Decision] | [Reason] | [Within scope / Explicitly approved / Approval required] |

### Alternatives Considered

[Describe meaningful alternatives and why they were not selected, if applicable.]

### Deviations from the Original Task

[Describe any authorised deviation, or state NONE.]

Do not describe assumptions as verified facts.

Do not present an unauthorised architectural change as an accepted decision.

## F. Files Changed

### Files Created

| File Path | Purpose |
|---|---|
| [Path] | [Purpose] |

### Files Modified

| File Path | Summary of Modification | Reason |
|---|---|---|
| [Path] | [Actual modification] | [Reason] |

### Files Deleted

| File Path | Reason | Authorisation |
|---|---|---|
| [Path or NONE] | [Reason] | [Approval reference] |

### Files Intentionally Preserved

[Identify important existing files that were inspected but not modified.]

### Generated Local Outputs

| Path | Purpose | Git Tracking Status |
|---|---|---|
| [Path or NONE] | [Purpose] | [IGNORED / TRACKED / NOT_VERIFIED] |

Generated datasets, model artifacts, local databases and sensitive files must not be included in Git commits.

## G. Implementation Summary

### Work Completed

[Describe the actual implementation.]

### Implementation Approach

[Explain the selected approach and important technical details.]

### Interfaces or Behaviour Changed

[Describe affected functions, classes, schemas, commands, API contracts or other interfaces.]

### Backward Compatibility

- Status: [PRESERVED / BREAKING_CHANGE / NOT_VERIFIED / NOT_APPLICABLE]
- Explanation: [Actual findings]

### Dependencies Added or Modified

| Dependency | Version | Reason | Authorisation |
|---|---|---|---|
| [Dependency or NONE] | [Version] | [Reason] | [Approval status] |

### Work Not Completed

[Describe unfinished implementation, or state NONE.]

Do not describe planned work as completed implementation.

## H. Commands Actually Executed

Record only commands that were genuinely executed.

| ID | Command | Working Directory | Exit Code | Status |
|---|---|---|---|---|
| CMD-01 | [Exact command] | [Relative directory] | [Observed exit code or UNKNOWN] | [PASS / FAIL / BLOCKED] |
| CMD-02 | [Exact command] | [Relative directory] | [Observed exit code or UNKNOWN] | [PASS / FAIL / BLOCKED] |

### Execution Environment

- Operating system: [Observed OS or UNKNOWN]
- Shell: [Observed shell or UNKNOWN]
- Python version: [Observed version or NOT_VERIFIED]
- Virtual environment: [Observed environment or NOT_VERIFIED]
- CPU configuration: [Observed configuration or NOT_VERIFIED]

Do not record a suggested command as an executed command.

Redact sensitive arguments while clearly indicating that redaction occurred.

## I. Expected Results and Observed Results

Expected results describe what a successful implementation should produce.

Observed results describe what actually happened during execution.

These categories must remain separate.

| Check | Expected Result | Observed Result | Evidence Reference | Status |
|---|---|---|---|---|
| [Check] | [Expected behaviour] | [Actual behaviour or NOT_RUN] | [Command ID or evidence] | [PASS / FAIL / BLOCKED / NOT_RUN / NOT_APPLICABLE] |

An expected result must never be copied into the observed-result field unless independently confirmed.

A successful exit code must not automatically be treated as proof of semantic correctness.

The actual output must also satisfy the task-specific acceptance criteria.

## J. Observed Command Outputs

For every mandatory verification command, preserve the relevant actual output.

### Command CMD-01

Command:

```text
[Exact command actually executed]
```

Observed standard output:

```text
[Actual stdout, EMPTY, or NOT_CAPTURED]
```

Observed standard error:

```text
[Actual stderr, EMPTY, or NOT_CAPTURED]
```

Observed exit code:

```text
[Actual exit code or UNKNOWN]
```

Interpretation:

[Explain what the observed result establishes and what it does not establish.]

### Command CMD-02

Command:

```text
[Exact command actually executed]
```

Observed output:

```text
[Actual captured output]
```

Observed exit code:

```text
[Actual exit code or UNKNOWN]
```

Interpretation:

[Actual interpretation.]

Additional command records may be added as required.

Long outputs may be summarised when necessary, provided the summary is explicitly identified as a summary and relevant failure details are preserved.

Do not invent missing output.

Do not expose secrets, access tokens, personal information or sensitive source payloads.

## K. Commands Not Executed

| Command or Check | Reason Not Executed | Mandatory? | Impact |
|---|---|---|---|
| [Command or NONE] | [Reason] | [YES / NO] | [Impact on task completion] |

A mandatory command that was not executed must not be marked as passing.

Unavailable tools or environments must be reported as blockers when they prevent mandatory verification.

## L. Testing and Quality Assurance

### Automated Tests

| Test or Test Suite | Expected Behaviour | Observed Result | Status |
|---|---|---|---|
| [Test] | [Expected behaviour] | [Actual result] | [PASS / FAIL / NOT_RUN / NOT_APPLICABLE] |

### Test Summary

| Metric | Observed Value |
|---|---|
| Tests collected | [Actual count or NOT_MEASURED] |
| Tests passed | [Actual count or NOT_MEASURED] |
| Tests failed | [Actual count or NOT_MEASURED] |
| Tests skipped | [Actual count or NOT_MEASURED] |
| Test coverage | [Actual percentage or NOT_MEASURED] |
| Test execution time | [Actual duration or NOT_MEASURED] |

### Code Quality Checks

| Check | Observed Result | Status |
|---|---|---|
| Ruff linting | [Actual result] | [Status] |
| Ruff formatting | [Actual result] | [Status] |
| Static type checking | [Actual result] | [Status] |
| Git diff validation | [Actual result] | [Status] |

Checks that are genuinely irrelevant to the task may be marked NOT_APPLICABLE with a reason.

For documentation-only tasks, Python tests may be unnecessary unless specifically required.

Do not report a test suite as passing when it has not been executed.

## M. Data Engineering and ML Integrity

Complete this section when the task affects agricultural data, feature engineering, forecasting, model training, evaluation or inference.

| Requirement | Status | Evidence or Explanation |
|---|---|---|
| Source provenance preserved | [Status] | [Evidence] |
| Canonical identifiers preserved | [Status] | [Evidence] |
| Measurement units validated | [Status] | [Evidence] |
| Missing observations handled correctly | [Status] | [Evidence] |
| Raw data preserved | [Status] | [Evidence] |
| Forecast contract respected | [Status] | [Evidence] |
| Point-in-time availability respected | [Status] | [Evidence] |
| Temporal leakage checks | [Status] | [Evidence] |
| Cross-series isolation | [Status] | [Evidence] |
| Chronological evaluation | [Status] | [Evidence] |
| Baseline comparison | [Status] | [Evidence] |
| Reproducibility controls | [Status] | [Evidence] |
| Artifact compatibility | [Status] | [Evidence] |
| Responsible forecasting | [Status] | [Evidence] |

### Data and Model Measurements

| Metric | Observed Value | Unit | Evidence |
|---|---|---|---|
| [Metric] | [Actual value or NOT_MEASURED] | [Unit] | [Evidence] |

Do not fabricate dataset sizes, model metrics, forecast coverage or prediction intervals.

If the current task does not affect data or ML behaviour, mark this section NOT_APPLICABLE and explain why.

## N. CPU and Resource Compliance

| Resource | Applicable Target | Observed Value | Status |
|---|---|---|---|
| GPU dependency | None | [Observed state] | [Status] |
| Processing threads | Default 2; configurable maximum 4 | [Observed value] | [Status] |
| Peak pilot training memory | Provisional 4 GB | [Measured value or NOT_MEASURED] | [Status] |
| Final-model training duration | Provisional 30 minutes | [Measured value or NOT_MEASURED] | [Status] |
| Hyperparameter search | Bounded | [Observed configuration] | [Status] |

### Resource Considerations

[Describe relevant CPU, memory, storage or runtime implications.]

### Resource Limitations

[Describe unresolved limitations or state NONE.]

A configured resource limit is not the same as measured resource consumption.

Do not claim resource targets have been achieved without evidence.

## O. Security and Data Protection

| Requirement | Status | Evidence or Explanation |
|---|---|---|
| No credentials committed | [Status] | [Evidence] |
| No raw datasets committed | [Status] | [Evidence] |
| No generated model artifacts committed | [Status] | [Evidence] |
| No prohibited generated files committed | [Status] | [Evidence] |
| No unauthorised network access | [Status] | [Evidence] |
| No unauthorised destructive operations | [Status] | [Evidence] |
| Existing user changes preserved | [Status] | [Evidence] |
| No automatic Git push | [Status] | [Evidence] |

### Security Findings

[Describe findings without exposing sensitive values.]

### Required Security Actions

[Describe required follow-up actions or state NONE.]

A path-based inspection alone does not establish that a repository contains no secrets.

Report the actual scope of security verification.

## P. Git Diff Summary

### Diff Statistics

| Metric | Observed Value |
|---|---|
| Files changed | [Actual count] |
| Lines added | [Actual count] |
| Lines removed | [Actual count] |

### Change Summary

| File | Change Type | Technical Summary |
|---|---|---|
| [Path] | [ADDED / MODIFIED / DELETED] | [Summary] |

### Diff Evidence

Record the relevant actual output from applicable commands:

```bash
git diff --stat
git diff --cached --stat
git diff --cached --name-only
git diff --cached --check
```

For a committed task, inspect the actual commit using:

```bash
git show --stat --oneline HEAD
```

Use the appropriate diff for the task state.

An empty working-tree diff after a commit does not mean that no changes were made.

### Scope Review

- Unrelated changes included: [YES / NO / NOT_VERIFIED]
- Unexpected modifications: [Actual findings]
- Diff validation status: [PASS / FAIL / NOT_RUN]

## Q. Unresolved Issues, Risks and Blockers

| ID | Type | Severity | Description | Evidence | Recommended Action |
|---|---|---|---|---|---|
| R-01 | [RISK / ISSUE / BLOCKER] | [CRITICAL / HIGH / MEDIUM / LOW] | [Description] | [Evidence] | [Action] |

### Severity Definitions

- CRITICAL: Security, temporal leakage, data corruption or another issue that makes the result unsafe or invalid.
- HIGH: A significant correctness, reliability or implementation issue that requires resolution.
- MEDIUM: A meaningful maintainability, performance or usability concern.
- LOW: A minor improvement or non-blocking observation.

### Known Limitations

[Describe limitations that remain after the current task.]

### Deferred Work

[Describe intentionally deferred work and its reason.]

### Approval Required

[Identify decisions or operations requiring explicit user approval.]

Do not hide unresolved risks merely because mandatory checks passed.

If no issues were found, state that no issues were identified within the inspected scope.

## R. Success Gate Evaluation

Evaluate every mandatory acceptance criterion independently.

| Criterion ID | Acceptance Criterion | Evidence | Status |
|---|---|---|---|
| AC-01 | [Criterion] | [Actual evidence] | [PASS / FAIL / BLOCKED / NOT_RUN] |
| AC-02 | [Criterion] | [Actual evidence] | [PASS / FAIL / BLOCKED / NOT_RUN] |
| AC-03 | [Criterion] | [Actual evidence] | [PASS / FAIL / BLOCKED / NOT_RUN] |

### Final Gate Status

[PASS / FAIL / BLOCKED / NOT_RUN]

### Gate Decision Rationale

[Explain why the gate received its final status.]

### Gate Rules

- PASS requires every mandatory criterion to be satisfied.
- FAIL means at least one mandatory criterion was not satisfied.
- BLOCKED means a required action or verification could not proceed.
- NOT_RUN means the required evaluation has not been executed.

A mandatory check that is BLOCKED or NOT_RUN prevents the final gate from passing.

Do not create a commit while the success gate remains failed or blocked.

## S. Git Commit and Repository State

| Field | Observed Value |
|---|---|
| Commit authorised | [YES / NO] |
| Requested commit message | [Exact message] |
| Commit attempted | [YES / NO] |
| Commit status | [CREATED / ALREADY_COMMITTED / NOT_CREATED / FAILED] |
| Commit hash | [Actual hash or NOT_AVAILABLE] |
| Actual commit message | [Actual message or NOT_AVAILABLE] |
| Files included | [Actual paths] |
| Final Git branch | [Observed branch] |
| Final working tree status | [Observed state] |
| Remote push performed | [YES / NO] |

### Commit Verification Evidence

```text
[Actual relevant output from git log, git show and git status]
```

### Commit Notes

[Describe commit failures, existing commits or remaining local changes.]

If no commit was created, explicitly state the reason.

Do not create an empty commit merely to report completion.

Permission to commit locally does not imply permission to push.

## T. Independent Review Handoff

### Reviewer Objective

[Describe what the reviewing agent should verify.]

### Priority Review Areas

- Functional correctness.
- Forecast contract compliance.
- Temporal leakage prevention.
- Data integrity.
- Security.
- CPU and memory efficiency.
- Test quality.
- Scope compliance.
- Backward compatibility.
- Reproducibility.

### Files Requiring Review

| File | Review Focus |
|---|---|
| [Path] | [Specific review concern] |

### Questions for the Reviewer

1. [Question]
2. [Question]
3. [Question]

### Reviewer Restrictions

The reviewing agent must independently inspect the actual repository.

The executing agent's handoff is supporting context, not independent proof of correctness.

Do not assume that a reported passing result establishes correctness beyond the checks actually performed.

Do not modify files during a review-only task.

## U. Recommended Next Task

| Field | Value |
|---|---|
| Next Task ID | [Planned task identifier] |
| Next Task Title | [Planned title] |
| Objective | [Planned objective] |
| Prerequisites | [Required prerequisites] |
| Target Files | [Expected files] |
| Verification | [Planned verification] |
| Acceptance Criteria | [Planned criteria] |
| Proposed Commit Message | [Planned commit message] |
| Readiness | [READY / BLOCKED / NOT_VERIFIED] |

### Context Required by the Next Agent

[Summarise the minimum relevant implementation context.]

### Recommended Next Action

[Describe the next action without executing it.]

The next task is a recommendation only.

Do not begin the next task without explicit authorisation.

If the current task remains blocked, resolving the blocker may take priority over the planned roadmap.

## V. Final Handoff Summary

### Completed

[Summarise completed work.]

### Verified

[Summarise genuinely verified results.]

### Not Verified

[Summarise unexecuted checks and unverified claims.]

### Remaining Issues

[Summarise unresolved risks or blockers.]

### Git Status

[Summarise actual commit and working tree status.]

### Final Statement

The information in this handoff reflects the actual work performed and the evidence available at the time of reporting.

Expected results, assumptions and recommendations have been distinguished from observed results.

The agent must stop after completing this handoff and wait for the next authorised task.

# END TASK HANDOFF

---

## 4. Verification Status Definitions

Use consistent status terminology throughout completed handoffs.

| Status | Meaning |
|---|---|
| PASS | The applicable requirement was verified and satisfied |
| FAIL | The applicable requirement was verified and not satisfied |
| BLOCKED | A required action could not proceed |
| NOT_RUN | A command or check was not executed |
| NOT_VERIFIED | A claim or condition has not been independently established |
| NOT_MEASURED | A numerical measurement was not collected |
| NOT_APPLICABLE | The requirement is genuinely irrelevant to the task |
| UNKNOWN | The required information is unavailable |
| NOT_CAPTURED | Execution occurred, but the specified output was not captured |

Do not use PASS as a substitute for an assumption.

Do not use NOT_APPLICABLE to avoid mandatory checks.

## 5. Evidence Classification

Every meaningful claim in a handoff should belong to one of the following categories.

### Observed Evidence

Information directly obtained through repository inspection, command execution, tests or measured results.

### Expected Behaviour

The behaviour defined by requirements or acceptance criteria.

### Assumption

A condition believed to be true but not yet established.

### Provisional Target

A planned threshold that remains subject to validation.

### Recommendation

A proposed future action or improvement.

### Hypothetical Example

An illustrative scenario that does not represent actual project results.

These categories must not be presented interchangeably.

## 6. Illustrative Verification Example

The following examples are hypothetical and are provided only to demonstrate correct handoff formatting.

They do not represent commands executed against KCCPI.

### Example A — Executed and Passed

Command:

```bash
git check-ignore --no-index -q .env
```

Expected result:

Exit code 0, indicating that the hypothetical `.env` path is ignored.

Hypothetical observed result:

```text
Exit code: 0
Standard output: EMPTY
```

Status:

PASS in this hypothetical scenario.

### Example B — Not Executed

Command:

```bash
pytest
```

Expected result:

All required automated tests pass.

Hypothetical observed result:

```text
NOT_RUN
```

Status:

NOT_RUN.

The agent must not report that tests passed.

### Example C — Executed and Failed

Command:

```bash
ruff check .
```

Expected result:

No linting violations.

Hypothetical observed result:

```text
Exit code: 1
Linting violations detected.
```

Status:

FAIL.

The agent must report the failure and follow the authorised repair procedure.

## 7. Handoff Acceptance Criteria

A completed handoff is acceptable when:

- The assigned task is clearly identified.
- Authorised scope is documented.
- Relevant assumptions are explicit.
- Files changed are accurately listed.
- Commands actually executed are recorded.
- Observed results are separated from expected results.
- Unexecuted checks are disclosed.
- Verification evidence is available.
- Diff information is accurate.
- Unresolved risks and blockers are disclosed.
- Git status is accurately reported.
- The next task is identified without being executed.
- No fabricated results are present.
- No sensitive information is exposed.

## 8. Template Maintenance

This document is a reusable engineering template.

Changes to the template must be explicitly authorised and version-controlled.

Completed task handoffs should remain concise enough to be useful while preserving all mandatory evidence.

Agents may omit genuinely irrelevant optional details by marking the relevant section NOT_APPLICABLE and providing a reason.

The template must evolve alongside the project's engineering requirements without weakening verification, security or traceability.

## 9. Related Documents

- `AGENTS.md`
- `README.md`
- `docs/product_charter.md`
- `docs/success_criteria.md`
- `docs/forecast_contract.md`
- `docs/adr/0001-architecture.md`

## 10. Final Operating Principle

A handoff is an evidence-based engineering record, not a progress announcement.

Its purpose is to allow another developer or agent to understand, verify and safely continue the project without relying on undocumented assumptions.

Report what was done.

Report what was observed.

Report what failed.

Report what remains unknown.

Preserve the distinction between expected behaviour and actual evidence.

Never fabricate results.

Never proceed beyond the authorised micro-task.

**KCCPI provides analysis, not investment advice.**