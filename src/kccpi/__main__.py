"""Command-line entry point for KCCPI."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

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


def _configure_source_audit_parser(parser: argparse.ArgumentParser) -> None:
    """Configure options for the source-audit subcommand."""
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the verified local official CSV price export.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Destination CSV path for the coverage audit report.",
    )
    parser.add_argument(
        "--window-start",
        default=None,
        help="Optional inclusive fixed audit-window start date (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--window-end",
        default=None,
        help="Optional inclusive fixed audit-window end date (YYYY-MM-DD).",
    )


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
        if command == "source-audit":
            subparser = subparsers.add_parser(
                command,
                help=description,
                description=description,
                formatter_class=argparse.RawDescriptionHelpFormatter,
                allow_abbrev=False,
            )
            _configure_source_audit_parser(subparser)
        else:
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

    if args.command == "source-audit":
        from kccpi.source_audit import run_source_audit

        try:
            summary = run_source_audit(
                input_path=Path(args.input),
                output_path=Path(args.output),
                window_start=args.window_start,
                window_end=args.window_end,
            )
        except (FileNotFoundError, FileExistsError, ValueError, TypeError, OSError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        print(f"Audit mode: {summary.audit_mode}")
        print(f"Input file: {summary.input_path} (SHA-256: {summary.input_sha256})")
        print(
            f"Records: raw={summary.raw_record_count}, "
            f"karnataka={summary.karnataka_record_count}, "
            f"excluded_non_karnataka={summary.excluded_non_karnataka_count}"
        )
        print(
            f"Coverage summary: series={summary.audited_series_count}, "
            f"commodities={summary.distinct_commodities}, "
            f"markets={summary.distinct_markets}, "
            f"districts={summary.distinct_districts}"
        )
        status_note = "unchanged" if summary.report_unchanged else "written"
        print(f"Output report ({status_note}): {summary.output_path} (SHA-256: {summary.output_sha256})")
        return 0

    print(
        f"Error: command '{args.command}' is not implemented yet.",
        file=sys.stderr,
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
