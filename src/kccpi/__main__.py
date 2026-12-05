"""Command-line entry point for KCCPI."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

COMMANDS: dict[str, str] = {
    "source-audit": "Audit agricultural and weather data sources.",
    "ingest": "Retrieve and preserve raw source data.",
    "validate": "Validate data quality and canonical schemas.",
    "build-features": "Generate point-in-time-safe forecasting features.",
    "backtest": "Evaluate forecasting methods using chronological validation.",
    "train": "Train CPU-based forecasting models.",
    "predict": "Generate forecasts using approved models or baselines.",
    "monitor": "Monitor data quality, freshness and model behaviour.",
    "serve-info": "Display information about forecast-serving components.",
}


def build_parser() -> argparse.ArgumentParser:
    """Build the KCCPI command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="python -m kccpi",
        description=(
            "Karnataka Cash Crop Price Intelligence (KCCPI): "
            "CPU-first agricultural price intelligence and forecasting."
        ),
        epilog="KCCPI provides analysis, not investment advice.",
        allow_abbrev=False,
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="Available commands",
        metavar="COMMAND",
    )

    for command, description in COMMANDS.items():
        subparsers.add_parser(
            command,
            help=description,
            description=f"{description}\n\nThis command is not implemented yet.",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            allow_abbrev=False,
        )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the CLI and return an appropriate exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    print(
        f"Error: command '{args.command}' is not implemented yet.",
        file=sys.stderr,
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
