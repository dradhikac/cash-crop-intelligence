# KCCPI — Git Workflow and Engineering Review Policy

## 1. Purpose

This document defines the Git workflow, diff inspection, commit verification, independent review, pull request, branch protection, and rollback policies for Karnataka Cash Crop Price Intelligence (KCCPI).

Version control in KCCPI supports:

- Incremental development through scoped micro-tasks.
- Engineering traceability from business requirements to code changes.
- Reproducibility across code, configurations, and locked dependencies.
- Independent review of implementation, data integrity, and security.
- Regression prevention through verified tests and diff checks.
- Safe collaboration between human engineers and AI coding assistants.
- Controlled rollback when regressions or defects are introduced.
- Machine learning experiment traceability via explicit commit identifiers in manifests and evaluation evidence.

Git history must represent intentional, reviewed engineering changes rather than uncontrolled or speculative AI-generated modifications.

This policy operates alongside `AGENTS.md`, `docs/ai_handoff_template.md`, and `docs/ai_prompts.md` (`KCCPI-REVIEW-001` and `KCCPI-REPAIR-001`).

## 2. Core Git Principles

Every contributor and AI agent must follow these principles:

- Execute one authorised micro-task at a time.
- Keep one logical change per commit.
- Inspect repository state and existing code before editing.
- Preserve existing user-authored and unrelated changes.
- Verify behaviour and diffs before committing.
- Stage only explicitly authorised files.
- Use descriptive Conventional Commits messages (or the exact task-authorised message).
- Independently review important changes.
- Never commit secrets, credentials, raw datasets, local databases, or generated ML artifacts.
- Never push automatically to remote repositories.
- Never rewrite shared Git history without explicit approval.
- Stop when mandatory checks fail or blockers remain unresolved.

## 3. Branching Strategy

KCCPI uses a lightweight feature-branch workflow suited to a single-developer academic ML project:

- `main` is the stable integration branch.
- Feature and fix work should use short-lived branches created from an up-to-date `main` branch.
- Related micro-task commits for a cohesive unit of work should be grouped on a short-lived feature branch rather than creating a separate branch for every minor documentation edit.
- Unnecessary permanent branches such as `develop`, `staging`, or `release` are not used.

Recommended branch naming prefixes:

| Prefix | Category Purpose | Example Branch |
|---|---|---|
| `feat/` | New feature or pipeline capability | `feat/price-ingestion`, `feat/weather-integration`, `feat/weekly-price-features`, `feat/xgboost-training`, `feat/forecast-api` |
| `fix/` | Defect or contract violation repair | `fix/weekly-label-alignment`, `fix/temporal-leakage` |
| `test/` | Automated test suite additions | `test/feature-isolation` |
| `docs/` | Project and technical documentation | `docs/data-source-register` |
| `chore/` | Tooling, dependencies, and maintenance | `chore/dependency-setup` |

### Foundation History and Branch Authorisation

The initial repository foundation may contain direct commits on `main`. Do not rewrite those existing commits.

Future feature-branch creation and branch switching must be explicitly authorised and consistent with `AGENTS.md`. Before creating a new feature branch:

- Confirm a clean working tree (`git status --short` has no conflicting uncommitted changes).
- Confirm `main` is up to date (remote synchronisation requires separate explicit authorisation).

The following commands illustrate future feature-branch creation (these are documented examples only and must not be executed unless explicitly authorised):

```bash
git switch main
git switch -c feat/price-ingestion
```

## 4. Standard Micro-Task Workflow

Every authorised micro-task follows this sequence:

1. Receive an authorised micro-task with explicit objective, scope, and acceptance criteria.
2. Read `AGENTS.md` and relevant project contracts.
3. Inspect the current repository state.
4. Confirm the authorised branch and file scope.
5. Implement the smallest correct change.
6. Add or update relevant automated tests when applicable.
7. Run focused verification commands.
8. Run all mandatory task checks.
9. Inspect the actual working-tree and staged diffs.
10. Evaluate the success gate.
11. Stage only authorised files by explicit path.
12. Inspect the staged diff and validate formatting/whitespace.
13. Create the authorised local commit.
14. Verify the created commit and final working-tree status.
15. Produce the structured implementation handoff using `docs/ai_handoff_template.md`.
16. Obtain independent review when required (`KCCPI-REVIEW-001`).
17. Perform separately authorised repairs if necessary (`KCCPI-REPAIR-001`).
18. Stop and wait for the next authorised action.

A local commit does not imply final review approval or permission to merge into `main`.

## 5. Repository Inspection Before Editing

Before modifying any file, inspect the repository using applicable commands:

```bash
git rev-parse --show-toplevel
git branch --show-current
git status --short
git diff
git diff --cached
git diff --cached --name-only
git log -5 --oneline
```

| Command | Purpose |
|---|---|
| `git rev-parse --show-toplevel` | Confirm the active repository root path |
| `git branch --show-current` | Confirm the active branch |
| `git status --short` | Inspect modified, staged, and untracked working-tree paths |
| `git diff` | Inspect unstaged working-tree changes in tracked files |
| `git diff --cached` | Inspect staged changes ready for commit |
| `git diff --cached --name-only` | List staged file paths |
| `git log -5 --oneline` | Inspect the five most recent commits on the current branch |

### Git State Distinctions

- **Working-tree changes**: Modifications to tracked files on disk that have not been staged (`git diff`).
- **Staged changes**: Modifications added to the Git index for the next commit (`git diff --cached`).
- **Untracked files**: New files in the workspace not yet tracked by Git (`??` in `git status --short`).
- **Ignored files**: Files matching `.gitignore` rules that Git excludes from tracking unless already tracked.
- **Committed changes**: Snapshots recorded in Git history (`git log`, `git show`).

Ordinary `git diff` does not include untracked files. Agents must inspect relevant untracked files separately.

If unrelated staged or uncommitted changes exist, preserve them and stop when they prevent safe scoped execution.

## 6. Diff Inspection Policy

Actual diff inspection is mandatory before every commit:

```bash
git diff --check
git diff --stat
git diff
git diff --cached --check
git diff --cached --stat
git diff --cached
git diff --cached --name-only
```

`git diff --check` detects certain whitespace errors and introduced conflict markers. It does not establish functional correctness, security, or machine learning validity.

Manual, line-by-line inspection of relevant changes is required:

- The implementation agent must inspect the diff before committing.
- The human project owner or independent reviewer should inspect important changes before accepting or merging them.

Inspect diffs specifically for:

- Incorrect business logic.
- Unintended file modifications.
- Unnecessary dependencies.
- Hardcoded credentials or secrets.
- Raw-data commits.
- Generated model artifacts.
- Temporal leakage.
- Unauthorised forecasting target or contract changes.
- Unbounded CPU usage or parallelism (`n_jobs=-1`).
- Test weakening or deleted assertions.
- Breaking interface changes.
- Scope creep.

Never expose sensitive values while reporting diff findings.

## 7. Success Gate Before Commit

Every micro-task requires an explicit success gate evaluation before committing. A local commit is permitted only when:

- The authorised objective is satisfied.
- Mandatory acceptance criteria pass.
- Required verification commands have been executed.
- Required automated tests pass.
- Relevant linting and formatting checks pass.
- Git diff checks pass (`git diff --cached --check`).
- Changes remain strictly within authorised scope.
- No critical unresolved issues remain.
- Only authorised files are staged.
- No prohibited files or secrets are included.
- The current task explicitly authorises a local commit.

Use the status definitions from `AGENTS.md`: `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`, and `NOT_APPLICABLE`.

A failed, blocked, or unexecuted mandatory check prevents the success gate from passing. Do not bypass a failed gate, and do not weaken tests merely to obtain a successful commit.

For documentation-only tasks, genuinely irrelevant Python and ML checks may be marked `NOT_APPLICABLE` with a clear explanation.

## 8. Explicit Staging Policy

Files must be staged individually by their exact authorised paths. For example:

```bash
git add -- docs/git_workflow.md
```

Broad or forced staging commands are prohibited during scoped AI-assisted tasks:

```text
git add .
git add -A
git add --all
git add -f
```

Inspect staged paths (`git diff --cached --name-only`) and staged diffs (`git diff --cached`) before committing.

Note that `.gitignore` only prevents untracked files from being staged; it does not protect files that are already tracked in Git. If suspicious tracked files (such as credentials or raw datasets) are discovered, do not automatically untrack or delete them—report the affected paths without exposing sensitive contents.

## 9. Commit Message Convention

KCCPI follows a lightweight Conventional Commits convention:

```text
type: concise description
```

Optional scope:

```text
type(scope): concise description
```

| Type | Purpose |
|---|---|
| `feat` | New functionality |
| `fix` | Defect correction |
| `docs` | Documentation changes |
| `test` | Automated test changes |
| `refactor` | Behaviour-preserving restructuring |
| `perf` | Performance improvements |
| `build` | Build and dependency configuration |
| `ci` | Continuous integration configuration |
| `chore` | Repository maintenance |
| `revert` | Reversal of a previous change |

Examples:

```text
feat: add weekly price aggregation
fix: prevent future weather leakage
test: verify market series isolation
docs: define forecast contract
build: define Python package dependencies
perf: reduce feature generation memory usage
ci: add CPU-only verification workflow
chore: harden data and secret ignore rules
```

When the current micro-task supplies an exact commit message, use that exact message. Do not create empty commits merely to report task completion.

## 10. Commit Verification

After every authorised local commit, run and record the following verification commands:

```bash
git log -1 --oneline
git show --stat --oneline HEAD
git diff-tree --no-commit-id --name-only -r HEAD
git status --short
```

Verify:

- Actual commit hash.
- Actual commit message.
- Exact included file paths.
- Final working-tree status.

Do not claim that a commit succeeded unless Git output confirms completion.

## 11. Independent AI Review Workflow

KCCPI separates implementation, independent review, and defect repair:

- **Antigravity** implements the authorised micro-task, runs required verification, creates authorised local commits, and prepares a structured handoff using `docs/ai_handoff_template.md`.
- **GitHub Copilot** (or another independent reviewer) reviews the implementation using `KCCPI-REVIEW-001` in `docs/ai_prompts.md`.
- **Confirmed defects** are repaired using `KCCPI-REPAIR-001` in a separately authorised micro-task, followed by rerunning affected and broader mandatory verification checks.
- **The human project owner** reviews evidence and decides whether to accept or merge the change.

Review rules:

- `docs/ai_handoff_template.md` transfers evidence and context, not independent proof of correctness.
- The reviewer must independently inspect actual repository files, diffs, and verification outputs.
- The reviewer must not rewrite working code merely for stylistic preferences.
- Review outcomes use one of three decisions: `APPROVE`, `REQUEST_CHANGES`, or `BLOCKED`.
- AI review supplements, and never replaces, automated tests and human oversight.

## 12. Pull Request Workflow

When integrating feature-branch work into `main` on GitHub, follow this pull request sequence:

1. Complete the relevant feature-branch implementation.
2. Pass all mandatory local verification checks.
3. Inspect all relevant commits and cumulative diffs.
4. Obtain explicit authorisation from the user to push the feature branch.
5. Open a pull request targeting `main`.
6. Provide the implementation summary and observed verification evidence.
7. Obtain independent review (`KCCPI-REVIEW-001`).
8. Resolve any blocking findings via separately authorised repairs (`KCCPI-REPAIR-001`).
9. Pass all applicable CI checks.
10. Obtain explicit human project-owner approval.
11. Merge into `main` using an approved merge strategy.

An ordinary merge strategy that preserves meaningful, logical micro-task commits is recommended over automatically squashing away engineering history.

### Reusable Pull Request Template

Do not create a separate pull request template file unless explicitly authorised; use the following structure when opening pull requests:

```markdown
## Pull Request Summary
- **PR Title**: [Concise Conventional-style title]
- **Business or Engineering Objective**: [Why this change is needed]
- **Related Micro-Task Identifiers**: [e.g., Step XX / Task IDs]

## Changes
- **Summary of Changes**: [Concise technical summary]
- **Files or Components Affected**: [List of affected files/modules]
- **Acceptance Criteria**: [Checklist of satisfied acceptance criteria]

## Verification Evidence
- **Verification Commands Actually Executed**: [Exact commands]
- **Observed Results**: [Actual test counts, lint/format status, exit codes]

## Engineering & Risk Checks
- **Security Considerations**: [Secret checks, input validation, artifact safety]
- **Temporal Leakage Considerations**: [Point-in-time / lag / cutoff verification or NOT_APPLICABLE]
- **CPU and Memory Considerations**: [Thread budget, bounded execution, measured or NOT_APPLICABLE]
- **Backward Compatibility**: [Preserved interfaces or authorised breaking changes]
- **Known Limitations**: [Unresolved limitations or NOT_APPLICABLE]
- **Rollback Plan**: [Target commits/artifacts and `git revert` plan]

## Review and Approval
- **Reviewer Findings**: [Independent review summary and blocking status]
- **Approval Status**: [PENDING / APPROVED / CHANGES_REQUESTED]
```

## 13. Protected Main Branch Policy

`main` is the project's stable integration branch. When the remote repository is configured on GitHub, GitHub branch protection or repository rulesets are intended to enforce a protected main policy:

- Require pull requests before merging into `main`.
- Require applicable CI checks to pass before merging.
- Require resolution of blocking review conversations.
- Require appropriate independent approval where collaborators are available.
- Restrict unauthorised direct pushes to `main`.
- Prevent force pushes to `main`.
- Prevent deletion of `main`.
- Avoid bypassing mandatory branch protections.

### Single-Developer Governance Clarification

In a single-developer repository, mandatory independent human approval on GitHub may require adding an external collaborator. GitHub Copilot or AI review feedback does not automatically satisfy a GitHub repository rule requiring human collaborator approval.

As an interim single-developer practice, KCCPI relies on independent AI review (`KCCPI-REVIEW-001`), mandatory CI checks, and explicit human project-owner diff inspection before merging.

**Important Distinction**: This section defines the **intended** protected main policy; it does not claim that GitHub branch protection or rulesets are currently configured or active unless independently verified on the remote repository.

## 14. No Automatic Push Policy

Automatic remote operations are strictly prohibited. Agents must never execute:

```text
git push
git push --force
git push --force-with-lease
```

without separate explicit authorisation from the user.

- Permission to create a local commit does not imply permission to push.
- Permission to push a feature branch does not authorise opening or merging a pull request.
- Remote branch creation, pull request creation, merging, and repository setting changes require explicit user authorisation.

Example of a separately authorised feature-branch push (documented example only—do not execute without explicit authorisation):

```bash
git push -u origin feat/price-ingestion
```

## 15. Safe Rollback Using Git Revert

`git revert` is the preferred rollback mechanism for ordinary committed changes—especially changes already shared with collaborators—because it creates a new inverse commit while preserving auditable Git history.

### Pre-Rollback Requirements

Before executing any rollback:

- Obtain explicit user authorisation for the rollback.
- Verify the active branch (`git branch --show-current`).
- Require a clean working tree suitable for revert operations (`git status --short`).
- Identify the exact target commit hash (`COMMIT_HASH`) and inspect it (`git show COMMIT_HASH`).
- Inspect dependent subsequent commits that may conflict or rely on the target commit.
- Assess compatibility and data/schema implications.
- Confirm that the rollback falls within authorised task scope.

### Illustrative Rollback Procedure

The following commands are documented examples only (replace `COMMIT_HASH` with the verified commit hash; do not execute during documentation tasks):

```bash
git status --short
git log --oneline
git show COMMIT_HASH
git revert --no-commit COMMIT_HASH
git diff --cached
git diff --cached --check
```

After inspecting the staged inverse diff:

- Run relevant focused tests.
- Run mandatory broader verification checks.
- Evaluate the rollback success gate.
- Commit only after all mandatory checks pass, for example:

```bash
git commit -m "revert: undo weekly feature implementation"
```

### Conflicts and Merge Commits

- `git revert` may produce merge conflicts if later commits modified the same lines. If conflicts occur, stop, inspect them carefully, and never automatically overwrite conflicting user changes.
- `git revert --abort` may be used to abandon an in-progress revert when authorised and verified against the current repository state.
- Reverting a merge commit requires explicitly specifying the correct mainline parent (`-m <parent-number>`) and must not be attempted automatically without verification and approval.

## 16. Machine Learning Rollback Considerations

Reverting source code in Git does not automatically restore non-Git state or generated data/ML outputs, including:

- Raw agricultural datasets (`data/raw/`).
- Processed and interim datasets (`data/interim/`, `data/processed/`).
- Feature tables.
- Local analytical databases (DuckDB / SQLite).
- Trained model binaries (`artifacts/`).
- Model registry state.
- Precomputed forecast artifacts.
- Active promoted model versions.
- External application deployments.

When rolling back ML code:

- Verify compatibility between reverted code, dataset schemas, feature definitions, and existing model artifacts.
- Preserve immutable raw datasets (`data/raw/`).
- Do not delete model artifacts or datasets automatically.
- Follow a separately authorised artifact-promotion and rollback procedure for active model rollbacks.

Git rollback (reverting version-controlled code/config) and operational model rollback (restoring a previously validated model artifact) are distinct operations and must both be verified when relevant.

## 17. Prohibited Git Operations

The following destructive or history-rewriting Git operations are prohibited during ordinary micro-tasks and must never be executed without explicit separate user approval:

```text
git reset --hard
git clean -fd
git clean -fdx
git push --force
git commit --amend
git rebase
git branch -D
```

These commands can permanently discard uncommitted work, remove important local data, or rewrite shared history. In addition, agents must never:

- Bypass Git hooks (for example `--no-verify`).
- Delete branches or overwrite existing user-authored work without explicit approval.

## 18. Security and Data Protection

Git commits must never contain:

- API keys, tokens, or credentials.
- Private keys or certificates.
- Sensitive `.env` or secret configuration files.
- Raw agricultural datasets.
- Generated intermediate datasets.
- Generated processed datasets.
- Local databases or database journal/WAL files.
- Trained model artifacts.
- Generated evaluation or operational reports.
- Python virtual environments or local caches.

Authorised version-controlled contents include source code, documentation, automated tests, sanitised configuration templates (such as `.env.example`), dependency manifests and lock files, small approved synthetic test fixtures, and directory placeholders.

### Limitations of `.gitignore` and Secret Discovery

`.gitignore` is a preventive safeguard, not a complete security control. If credentials or sensitive data are discovered in tracked files or Git history:

- Stop and report the affected file paths or commit identifiers without exposing any secret values.
- Recommend immediate credential revocation or rotation where appropriate.
- Do not assume `git revert` removes a secret from Git history—the secret remains accessible in prior commits. History remediation requires a separately authorised security procedure.

## 19. Continuous Integration Policy

The planned GitHub Actions continuous integration pipeline is intended to enforce CPU-first quality checks automatically on pull requests and branches:

- CPU-only execution environment (no GPU or paid cloud requirements).
- Dependency installation and validation.
- Ruff linting (`ruff check .`).
- Ruff formatting verification (`ruff format --check .`).
- Unit tests (`pytest`).
- Integration tests where appropriate.
- End-to-end smoke tests where appropriate.
- Critical forecasting contract tests.
- Temporal leakage and cross-series isolation tests.
- Security and prohibited-file checks.

These CI controls are **planned requirements** unless workflow files have been created and verified. Do not claim CI checks are active or passing before the workflow exists and runs successfully.

## 20. Definition of Done

A Git-managed micro-task is complete locally when:

- The authorised implementation is complete within scope.
- Required verification checks and tests pass.
- Working-tree and staged diffs have been manually inspected.
- The success gate passes.
- The authorised local commit is created and verified (when a commit is required).
- Actual evidence, outputs, exit codes, and commit details are recorded in the handoff (`docs/ai_handoff_template.md`).
- Remaining risks and limitations are disclosed.
- No unauthorised remote operations (`git push`, branch changes, PR merges) occurred.

Local micro-task completion is distinct from feature acceptance and merge readiness: a feature branch is ready to merge into `main` only after applicable independent review (`KCCPI-REVIEW-001`), CI verification, and human project-owner approval.

## 21. Final Operating Principle

- Inspect before editing.
- Keep changes small and intentional.
- Verify before committing.
- Review before merging.
- Never push automatically.
- Preserve shared history.
- Prefer `git revert` for ordinary committed-change rollback.
- Protect `main`.
- Never fabricate engineering evidence.

**KCCPI provides analysis, not investment advice.**
