# KCCPI — Resolved Dependency Lock and Environment Reproducibility

## 1. Purpose

This document records how KCCPI captures, validates, documents, and maintains its resolved Python dependency snapshot in `requirements.lock`.

`requirements.lock` records the actual package versions installed in the verified project-local Python environment so dependency drift is minimised and environment recreation remains auditable across development, automated testing, and future CI workflows.

## 2. Dependency Management Architecture

| File | Responsibility |
|---|---|
| `.python-version` | Declares the Python 3.11 runtime series |
| `pyproject.toml` | Declares project metadata and direct dependency requirements |
| `requirements.lock` | Records resolved installed dependency versions |
| `.venv` | Contains the local installed Python environment |

`pyproject.toml` expresses the project's abstract direct runtime and development requirements (`dependencies` and `[project.optional-dependencies].dev`), whereas `requirements.lock` captures a resolved, concrete environment snapshot (`package==version`) of runtime, development, and transitive packages.

The project-local `.venv` directory is ignored by `.gitignore` and must always remain outside Git.

## 3. Lock Generation Method

`requirements.lock` is generated directly from the verified project-local `.venv` using `pip freeze` rather than manually selecting or estimating versions.

This procedure ensures that:

- Approved runtime dependencies are captured.
- Approved development dependencies are captured.
- Resolved transitive dependencies are captured.
- The local editable `kccpi` distribution is excluded (`--exclude kccpi`) so machine-specific filesystem paths are omitted; `kccpi` is installed separately from `pyproject.toml`.
- `python -m pip check` verifies installed dependency consistency.

### Linux, macOS, or Git Bash Procedure

```bash
python -m pip freeze --exclude kccpi > requirements.lock && python -m pip check
```

### Windows PowerShell Procedure

```powershell
$resolved = python -m pip freeze --exclude kccpi

if ($LASTEXITCODE -ne 0) {
    throw "Dependency freeze failed."
}

$resolved | Set-Content -Path requirements.lock -Encoding ascii

if (-not $?) {
    throw "Writing requirements.lock failed."
}

python -m pip check

if ($LASTEXITCODE -ne 0) {
    throw "Dependency compatibility check failed."
}
```

## 4. Environment Provenance

Observed provenance of the environment used to generate `requirements.lock`:

| Attribute | Observed Value |
|---|---|
| Python version | `3.11.9` |
| pip version | `24.0` |
| Operating system | `Windows 10` |
| Machine architecture | `AMD64` |
| Package manager | `pip` (project-local `.venv`) |
| Resolved dependency entries | `68` |
| Lock generation date | `2026-12-04` |
| Source Git commit before lock generation | `bd1de6b` |
| Dependency compatibility check (`pip check`) | `No broken requirements found.` (exit code `0`) |

## 5. Recreating the Development Environment

The following procedure documents how to recreate a compatible environment in future sessions (not executed during Step 16):

1. Create a virtual environment using Python 3.11:

```bash
python -m venv .venv
```

2. Activate the virtual environment using the operating-system command (e.g., `.\.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on Linux/macOS).

3. Verify the Python runtime:

```bash
python --version
```

4. Install the resolved dependencies from `requirements.lock`:

```bash
python -m pip install -r requirements.lock
```

5. Install the local `kccpi` package in editable mode without resolving runtime dependencies again:

```bash
python -m pip install --no-deps -e ".[dev]"
```

6. Verify dependency consistency and package metadata:

```bash
python -m pip check
python -m pip show kccpi
```

`--no-deps` prevents a second runtime/development dependency resolution pass because the locked versions are already installed. It does not necessarily prevent `pip` from resolving isolated build-system requirements specified under `[build-system]` unless build isolation is disabled.

This procedure assumes a compatible Python 3.11.x interpreter, compatible operating system and CPU architecture, and availability of the listed package versions on the configured package index.

## 6. Dependency Update Policy

Dependency changes must be intentional, scoped, and separately authorised:

1. Identify the engineering reason for the dependency update.
2. Inspect compatibility, licensing, CPU-only compliance, and security implications.
3. Update `pyproject.toml` if direct requirements changed.
4. Resolve and install dependencies in an isolated `.venv`.
5. Run `python -m pip check`.
6. Run relevant import smoke checks.
7. Run applicable automated tests.
8. Regenerate `requirements.lock` from the verified `.venv`.
9. Inspect the actual dependency diff.
10. Document the reason for changed versions in the task handoff.
11. Pass the task success gate.
12. Create an authorised local commit.

Do not silently update dependencies during unrelated implementation tasks, and do not manually edit `requirements.lock` version numbers merely to make the lock appear current.

## 7. CPU-Only Compatibility

The locked dependency environment must support KCCPI's CPU-only architecture without requiring CUDA, GPU drivers, or GPU-only frameworks.

During inspection of the resolved `.venv` (`pip list`):

- `xgboost==3.2.0` (`xgboost-3.2.0-py3-none-win_amd64.whl` on Windows AMD64) installed cleanly without pulling in `nvidia-*`, `cuda-*`, `torch`, or `tensorflow` runtime dependencies.
- CPU-only execution (`device="cpu"`, `tree_method="hist"`) remains mandatory; the absence of separate GPU runtime packages in `pip list` does not mean a standard distribution binary contains zero GPU-capable components, only that no external GPU runtime dependencies were required or installed.

## 8. Reproducibility Limitations

`pip freeze` produces a resolved environment snapshot rather than a fully cross-platform, cryptographically pinned lock file. Known limitations include:

- Platform-specific wheel resolutions and transitive dependencies (captured on Windows AMD64).
- Python patch-version differences across `3.11.x` releases.
- Operating-system and CPU architecture differences.
- Upstream package availability or yanked releases on PyPI.
- Native binary/ABI compatibility requirements.
- Absence of cryptographic package artifact hashes (`--hash`).
- Build-system dependencies (`[build-system]`) not captured in `requirements.lock`.
- Bootstrap packages (`pip`, `setuptools`) excluded by default by `pip freeze`.
- Potential differences in artifacts served across package index mirrors.

A passing `pip check` confirms metadata consistency across installed packages; it does not establish runtime security, functional correctness of every library, or cross-OS recreation success. Do not claim clean-environment recreation has been verified unless it was actually executed. A hash-pinned or cross-platform locking mechanism may be evaluated in a future authorised task.

## 9. Verification Status

| Check | Status | Observed Evidence |
|---|---|---|
| Python runtime verification | PASS | `Python 3.11.9` inside project-local `.venv` (`sys.prefix != sys.base_prefix`) |
| Initial `pip check` | PASS | `No broken requirements found.` (exit code `0`) |
| Lock generation (`pip freeze --exclude kccpi`) | PASS | Generated `requirements.lock` with `68` ASCII entries |
| Exact-version validation (`packaging.requirements`) | PASS | `Validated 68 resolved dependency entries` (`==` only, no URLs/markers/extras, no `kccpi`) |
| Duplicate dependency validation | PASS | Zero duplicates across `68` canonicalized package names |
| Environment-to-lock comparison | PASS | Exact match (`Compare-Object` found 0 differences across `68` entries) |
| Final `pip check` | PASS | `No broken requirements found.` (exit code `0`) |
| Clean-environment recreation | NOT_RUN | Outside Step 16 scope (documented in Section 5 for future execution) |

## 10. Related Documents

- `pyproject.toml`
- `.python-version`
- `AGENTS.md`
- `docs/resource_budget.md`
- `docs/adr/0001-architecture.md`
- `docs/git_workflow.md`

KCCPI provides analysis, not investment advice.
