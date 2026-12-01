"""Command-line interface for inventory analysis."""

import argparse
import sys
from collections.abc import Sequence

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_parts
from kzp_lab06.reporting import format_report, write_report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Аналіз CSV-складу автозапчастин (варіант 4)."
    )
    parser.add_argument("--input", required=True, help="шлях до вхідного CSV")
    parser.add_argument(
        "--threshold",
        type=int,
        default=10,
        help="поріг дефіциту у штуках (за замовчуванням: 10)",
    )
    parser.add_argument("--output", help="шлях для збереження текстового звіту")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI; return a process-compatible exit status."""
    args = _build_parser().parse_args(argv)
    try:
        report = format_report(load_parts(args.input), threshold=args.threshold)
        if args.output:
            write_report(report, args.output)
        else:
            print(report, end="")
    except (DataError, TypeError, ValueError) as exc:
        print(f"Помилка: {exc}", file=sys.stderr)
        return 2
    return 0
