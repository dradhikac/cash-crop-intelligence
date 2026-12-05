<#
.SYNOPSIS
    Cross-platform Windows PowerShell developer command wrapper for KCCPI.

.DESCRIPTION
    Provides standardized developer workflows equivalent to the repository Makefile:
    install, lint, test, smoke (default), and clean.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet("install", "lint", "test", "smoke", "clean")]
    [string]$Command = "smoke",

    [Parameter()]
    [string]$Python = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepositoryRoot = (Resolve-Path -LiteralPath (Join-Path $ScriptDir "..")).Path

# Resolve explicit relative -Python overrides before changing directory to RepositoryRoot.
if ([string]::IsNullOrWhiteSpace($Python)) {
    $ResolvedPython = Join-Path $RepositoryRoot ".venv\Scripts\python.exe"
} elseif ([System.IO.Path]::IsPathRooted($Python)) {
    $ResolvedPython = $Python
} elseif ($Python.Contains("\") -or $Python.Contains("/") -or $Python.StartsWith(".")) {
    $ResolvedPython = [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $Python))
} else {
    $ResolvedPython = $Python
}

function Resolve-VerifiedPython {
    param([Parameter(Mandatory = $true)][string]$Candidate)

    if (Test-Path -LiteralPath $Candidate -PathType Leaf) {
        return (Resolve-Path -LiteralPath $Candidate).Path
    }

    $CommandInfo = Get-Command -Name $Candidate -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -ne $CommandInfo -and $CommandInfo.Source) {
        return $CommandInfo.Source
    }

    throw "Python interpreter not found: $Candidate"
}

function Invoke-ProjectPython {
    param([Parameter(Mandatory = $true)][string[]]$Arguments)

    & $script:PythonExecutable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Python command failed with exit code ${LASTEXITCODE}: $($Arguments -join ' ')"
    }
}

function Assert-Python311 {
    Invoke-ProjectPython -Arguments @(
        "-c",
        "import sys; assert sys.version_info[:2] == (3, 11), f'Python 3.11 is required, found {sys.version.split()[0]}'"
    )
}

function Invoke-SafeClean {
    $CleanCode = @'
import os
import shutil
import stat
import subprocess
from pathlib import Path

root = Path.cwd().resolve()
git_root = subprocess.run(
    ["git", "rev-parse", "--show-toplevel"],
    check=True,
    capture_output=True,
    text=True,
).stdout.strip()
if Path(git_root).resolve() != root:
    raise RuntimeError(f"Refusing cleanup outside repository root: {root}")

reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


def check_safe_path(target: Path, allow_missing: bool = False) -> bool:
    try:
        st = target.lstat()
    except FileNotFoundError:
        if allow_missing:
            return False
        raise
    if stat.S_ISLNK(st.st_mode):
        raise RuntimeError(f"Refusing symlink path: {target}")
    if getattr(st, "st_file_attributes", 0) & reparse_flag:
        raise RuntimeError(f"Refusing reparse point / junction: {target}")
    if os.path.ismount(target):
        raise RuntimeError(f"Refusing mount point: {target}")
    if not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)):
        raise RuntimeError(f"Refusing special filesystem entry: {target}")
    return True


allowed_caches = (".pytest_cache", ".ruff_cache", ".mypy_cache")
for name in allowed_caches:
    path = root / name
    if not check_safe_path(path, allow_missing=True):
        continue
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise RuntimeError(f"Refusing non-directory cache path: {name}")
    if path.resolve().parent != root:
        raise RuntimeError(f"Refusing path escaping repository root: {name}")
    tracked = subprocess.run(
        ["git", "ls-files", "-z", "--", name],
        check=True,
        capture_output=True,
    ).stdout
    if tracked:
        raise RuntimeError(f"Refusing cleanup of tracked files under {name}")
    ignored = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", "--", name],
        capture_output=True,
    )
    if ignored.returncode != 0:
        raise RuntimeError(f"Refusing cleanup of non-ignored path: {name}")
    for dirpath, dirnames, filenames in os.walk(path, followlinks=False):
        current = Path(dirpath)
        for entry in (*dirnames, *filenames):
            check_safe_path(current / entry)
    shutil.rmtree(path)
    print(f"Removed {name}")
'@

    $CleanCode | & $script:PythonExecutable -
    if ($LASTEXITCODE -ne 0) {
        throw "Safe cleanup failed with exit code ${LASTEXITCODE}"
    }
}

$script:PythonExecutable = Resolve-VerifiedPython -Candidate $ResolvedPython

Push-Location -LiteralPath $RepositoryRoot
try {
    Assert-Python311

    switch ($Command) {
        "install" {
            Invoke-ProjectPython -Arguments @(
                "-c",
                "import sys; from pathlib import Path; assert Path(sys.prefix).resolve() == Path('.venv').resolve(), f'Install requires the project-local .venv, active prefix: {sys.prefix}'"
            )
            Invoke-ProjectPython -Arguments @("-m", "pip", "install", "-r", "requirements.lock")
            Invoke-ProjectPython -Arguments @("-m", "pip", "install", "--no-deps", "-e", ".[dev]")
            Invoke-ProjectPython -Arguments @("-m", "pip", "check")
        }
        "lint" {
            Invoke-ProjectPython -Arguments @("-m", "ruff", "check", ".")
            Invoke-ProjectPython -Arguments @("-m", "ruff", "format", "--check", ".")
        }
        "test" {
            Invoke-ProjectPython -Arguments @("-m", "pytest")
        }
        "smoke" {
            Invoke-ProjectPython -Arguments @("-m", "ruff", "check", ".")
            Invoke-ProjectPython -Arguments @("-m", "ruff", "format", "--check", ".")
            Invoke-ProjectPython -Arguments @("-m", "pytest")
            Invoke-ProjectPython -Arguments @("-m", "kccpi", "--help")
        }
        "clean" {
            Invoke-SafeClean
        }
    }
} finally {
    Pop-Location
}
