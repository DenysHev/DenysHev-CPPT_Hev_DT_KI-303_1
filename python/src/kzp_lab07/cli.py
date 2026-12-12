"""Command-line interface for the lab 7 inventory report."""

import argparse
import io
import sys
from collections.abc import Sequence

from kzp_lab07.loader import load_parts
from kzp_lab07.reporting import format_report, write_report


def _configure_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return 0 for success or 2 for data errors."""
    _configure_utf8_output()
    parser = argparse.ArgumentParser(
        description="Аналіз CSV-складу автозапчастин (варіант 4, лабораторна №7)."
    )
    parser.add_argument("--input", required=True, help="шлях до вхідного CSV")
    parser.add_argument("--threshold", type=int, default=10)
    parser.add_argument("--output", help="шлях для збереження текстового звіту")
    args = parser.parse_args(argv)

    try:
        report = format_report(load_parts(args.input), threshold=args.threshold)
        if args.output:
            write_report(report, args.output)
        else:
            print(report, end="")
    except (ValueError, OSError) as exc:
        print(f"Помилка: {exc}", file=sys.stderr)
        return 2
    return 0
