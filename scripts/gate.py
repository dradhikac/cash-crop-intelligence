"""Run the local KCCPI engineering quality gate."""

from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def build_checks() -> tuple[tuple[str, ...], ...]:
    """Return the ordered quality-gate commands."""
    return (
        (
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--no-cache",
            ".",
        ),
        (
            sys.executable,
            "-m",
            "pytest",
            "tests",
            "-q",
            "-p",
            "no:cacheprovider",
        ),
        (
            "git",
            "diff",
            "--check",
        ),
        (
            "git",
            "diff",
            "--cached",
            "--check",
        ),
    )


def format_command(command: tuple[str, ...]) -> str:
    """Format a command for readable terminal output."""
    if os.name == "nt":
        return subprocess.list2cmdline(command)

    return shlex.join(command)


def main() -> int:
    """Execute all checks sequentially and stop on failure."""
    if sys.version_info[:2] != (3, 11):
        print(
            "[ERROR] KCCPI requires Python 3.11.",
            file=sys.stderr,
            flush=True,
        )
        return 1

    required_paths = (
        REPOSITORY_ROOT / "pyproject.toml",
        REPOSITORY_ROOT / "src" / "kccpi",
        REPOSITORY_ROOT / "tests",
    )

    if not all(path.exists() for path in required_paths):
        print(
            "[ERROR] KCCPI repository structure not found.",
            file=sys.stderr,
            flush=True,
        )
        return 1

    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONUNBUFFERED"] = "1"

    checks = build_checks()

    print("=" * 60, flush=True)
    print("KCCPI LOCAL QUALITY GATE", flush=True)
    print("=" * 60, flush=True)
    print(f"Repository: {REPOSITORY_ROOT}", flush=True)
    print(f"Python: {sys.executable}", flush=True)

    for index, command in enumerate(checks, start=1):
        command_display = format_command(command)

        print(
            f"\n[{index}/{len(checks)}] {command_display}",
            flush=True,
        )

        try:
            result = subprocess.run(
                command,
                cwd=REPOSITORY_ROOT,
                env=environment,
                check=False,
                shell=False,
            )

        except OSError as error:
            print(
                f"[FAIL] Unable to execute: {command_display}",
                file=sys.stderr,
                flush=True,
            )
            print(
                f"[ERROR] {error}",
                file=sys.stderr,
                flush=True,
            )
            return 1

        if result.returncode != 0:
            print(
                f"[FAIL] Command exited with code {result.returncode}: {command_display}",
                file=sys.stderr,
                flush=True,
            )
            print(
                "[GATE FAILED] Remaining checks were not executed.",
                file=sys.stderr,
                flush=True,
            )

            # Preserve ordinary exit codes and normalise unusual
            # process termination codes to a portable failure.
            if 1 <= result.returncode <= 125:
                return result.returncode

            return 1

        print(
            f"[PASS] Check {index}/{len(checks)}",
            flush=True,
        )

    print("\n" + "=" * 60, flush=True)
    print("[GATE PASSED] All mandatory checks passed.", flush=True)
    print("=" * 60, flush=True)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print(
            "\n[GATE CANCELLED] Interrupted by user.",
            file=sys.stderr,
            flush=True,
        )
        raise SystemExit(130) from None
