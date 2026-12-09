"""Process-level smoke tests for the KCCPI CLI."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

REQUIRED_COMMANDS = (
    "source-audit",
    "ingest",
    "validate",
    "build-features",
    "backtest",
    "train",
    "predict",
    "monitor",
    "serve-info",
)


def run_cli(
    *arguments: str,
    environment_overrides: dict[str, str] | None = None,
    cwd: Path = REPOSITORY_ROOT,
) -> subprocess.CompletedProcess[str]:
    """Execute KCCPI using the active Python interpreter."""
    environment = {name: value for name, value in os.environ.items() if not name.startswith("KCCPI_")}

    if environment_overrides is not None:
        environment.update(environment_overrides)

    return subprocess.run(
        [sys.executable, "-m", "kccpi", *arguments],
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=15,
    )


def test_cli_help_exposes_all_required_subcommands() -> None:
    result = run_cli("--help")

    assert result.returncode == 0, result.stderr
    assert not result.stderr.strip()

    for command in REQUIRED_COMMANDS:
        pattern = rf"(?m)^\s+{re.escape(command)}(?:\s|$)"

        assert re.search(pattern, result.stdout), f"Required command missing from help: {command}"


def test_cli_help_contains_project_description() -> None:
    result = run_cli("--help")

    assert result.returncode == 0, result.stderr

    normalised_output = " ".join(result.stdout.split())

    assert "Karnataka Cash Crop Price Intelligence" in normalised_output


def test_cli_help_contains_project_disclaimer() -> None:
    result = run_cli("--help")

    assert result.returncode == 0, result.stderr

    normalised_output = " ".join(result.stdout.split())

    assert "KCCPI provides analysis, not investment advice." in normalised_output


def test_cli_without_arguments_displays_help() -> None:
    result = run_cli()

    assert result.returncode == 0, result.stderr
    assert "Available commands" in result.stdout


def test_cli_short_help_option_succeeds() -> None:
    result = run_cli("-h")

    assert result.returncode == 0, result.stderr
    assert "Available commands" in result.stdout


PLACEHOLDER_COMMANDS = tuple(cmd for cmd in REQUIRED_COMMANDS if cmd != "source-audit")


@pytest.mark.parametrize("command", REQUIRED_COMMANDS)
def test_cli_subcommand_help_succeeds(
    command: str,
) -> None:
    result = run_cli(command, "--help")

    assert result.returncode == 0, result.stderr
    assert command in result.stdout
    assert not result.stderr.strip()


@pytest.mark.parametrize("command", PLACEHOLDER_COMMANDS)
def test_cli_placeholder_commands_fail_clearly(
    command: str,
) -> None:
    result = run_cli(command)

    assert result.returncode == 1

    assert f"Error: command '{command}' is not implemented yet." in result.stderr

    assert not result.stdout.strip()


def test_cli_source_audit_requires_input_and_output() -> None:
    result = run_cli("source-audit")

    assert result.returncode == 2
    assert "--input" in result.stderr or "required" in result.stderr.lower()


def test_cli_source_audit_executes_successfully(tmp_path: Path) -> None:
    input_csv = tmp_path / "sample.csv"
    input_csv.write_text(
        "\n".join(
            [
                ",,,,,,Daily Price Report-06-01-2025 to 19-01-2025 for Karnataka,,,,,",
                (
                    "State/UT,District,Market,Commodity Group,Commodity,Variety,Grade,"
                    "Min Price,Max Price,Modal Price,Price Unit,Price Date"
                ),
                'Karnataka,Dist A,Mkt A,Fibre Crops,Cotton,Var A,FAQ,"7,000.00","7,200.00","7,100.00",Rs./Quintal,06-01-2025',
                'Karnataka,Dist A,Mkt A,Fibre Crops,Cotton,Var A,FAQ,"7,100.00","7,300.00","7,200.00",Rs./Quintal,13-01-2025',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    output_csv = tmp_path / "coverage_audit.csv"

    result = run_cli(
        "source-audit",
        "--input",
        str(input_csv),
        "--output",
        str(output_csv),
        "--window-start",
        "2025-01-06",
        "--window-end",
        "2025-01-19",
    )

    assert result.returncode == 0, result.stderr
    assert "Audit mode: FIXED_WINDOW" in result.stdout
    assert output_csv.exists()


def test_cli_source_audit_failure_returns_nonzero_exit(tmp_path: Path) -> None:
    missing_input = tmp_path / "missing.csv"
    output_csv = tmp_path / "coverage_audit.csv"

    result = run_cli(
        "source-audit",
        "--input",
        str(missing_input),
        "--output",
        str(output_csv),
    )

    assert result.returncode == 1
    assert "Error:" in result.stderr
    assert not output_csv.exists()


def test_cli_unknown_command_returns_usage_error() -> None:
    result = run_cli("unknown-command")

    assert result.returncode == 2
    assert "invalid choice" in result.stderr.lower()


def test_cli_unsupported_argument_returns_usage_error() -> None:
    result = run_cli("train", "--unsupported-option")

    assert result.returncode == 2

    assert "unrecognized arguments" in result.stderr.lower()


def test_cli_help_is_independent_of_invalid_settings() -> None:
    result = run_cli(
        "--help",
        environment_overrides={
            "KCCPI_N_JOBS": "999",
            "KCCPI_TIMEZONE": "UTC",
            "KCCPI_LOG_LEVEL": "INVALID",
        },
    )

    assert result.returncode == 0, result.stderr
    assert "Available commands" in result.stdout


def test_cli_help_works_without_source_credentials() -> None:
    result = run_cli(
        "--help",
        environment_overrides={
            "KCCPI_DATA_GOV_IN_API_KEY": "",
            "KCCPI_WEATHER_API_KEY": "",
        },
    )

    assert result.returncode == 0, result.stderr


def test_cli_help_works_outside_repository(
    tmp_path: Path,
) -> None:
    result = run_cli("--help", cwd=tmp_path)

    assert result.returncode == 0, result.stderr
    assert "Available commands" in result.stdout


def test_cli_import_does_not_execute_application() -> None:
    environment = {name: value for name, value in os.environ.items() if not name.startswith("KCCPI_")}

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import kccpi.__main__",
        ],
        cwd=REPOSITORY_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=15,
    )

    assert result.returncode == 0, result.stderr
    assert not result.stdout.strip()
    assert not result.stderr.strip()
