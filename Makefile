.DEFAULT_GOAL := smoke

PYTHON ?= .venv/bin/python

.PHONY: install lint test smoke clean check-python

define KCCPI_CLEAN_CODE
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
endef
export KCCPI_CLEAN_CODE

check-python:
	@"$(PYTHON)" -c "import sys; assert sys.version_info[:2] == (3, 11), f'Python 3.11 is required, found {sys.version.split()[0]}'"

install: check-python
	"$(PYTHON)" -c "import sys; from pathlib import Path; assert Path(sys.prefix).resolve() == Path('.venv').resolve(), f'Install requires the project-local .venv, active prefix: {sys.prefix}'"
	"$(PYTHON)" -m pip install -r requirements.lock
	"$(PYTHON)" -m pip install --no-deps -e ".[dev]"
	"$(PYTHON)" -m pip check

lint: check-python
	"$(PYTHON)" -m ruff check .
	"$(PYTHON)" -m ruff format --check .

test: check-python
	"$(PYTHON)" -m pytest

smoke: check-python lint test
	"$(PYTHON)" -m kccpi --help

clean: check-python
	@printf '%s\n' "$$KCCPI_CLEAN_CODE" | "$(PYTHON)" -
