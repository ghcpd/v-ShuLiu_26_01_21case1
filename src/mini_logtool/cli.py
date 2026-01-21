"""Command-line interface for mini_logtool.

Existing behavior:

- ``filter`` subcommand: filters log lines by minimum severity.

New behavior (to be implemented by participants):

- ``stats`` subcommand: computes per-level statistics over a log stream.
"""

from __future__ import annotations

import argparse
import sys
from typing import TextIO

from .filter import filter_stream, summarize_levels


def _open_input(path: str | None) -> TextIO:
    if path is None or path == "-":
        return sys.stdin
    return open(path, "r", encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mini-logtool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_filter = subparsers.add_parser("filter", help="filter log lines by level")
    p_filter.add_argument(
        "--min-level",
        default="INFO",
        help="minimum level to keep (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    p_filter.add_argument(
        "path",
        nargs="?",
        default="-",
        help="log file path or '-' for stdin (default)",
    )

    p_stats = subparsers.add_parser(
        "stats",
        help="show per-level statistics for a log stream",
    )
    p_stats.add_argument(
        "path",
        nargs="?",
        default="-",
        help="log file path or '-' for stdin (default)",
    )
    p_stats.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="output format for statistics (default: text)",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "filter":
        infile = _open_input(args.path)
        try:
            filter_stream(infile, sys.stdout, min_level=args.min_level)
        finally:
            if infile is not sys.stdin:
                infile.close()
        return 0

    if args.command == "stats":
        # This is intentionally left unimplemented as a stub.
        # Your task is to replace this placeholder with a real
        # implementation that calls summarize_levels and prints
        # statistics in the requested format.
        sys.stderr.write("TODO: 'stats' subcommand is not implemented yet.\n")
        return 1

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
