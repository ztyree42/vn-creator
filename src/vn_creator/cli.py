"""Command-line entrypoint for vn-creator."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from vn_creator.config import load_settings
from vn_creator.logging import setup_logging
from vn_creator.service import health_payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vn-creator")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("health", help="Print a JSON health payload.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = load_settings()
    setup_logging(settings)

    if args.command == "health":
        print(json.dumps(health_payload(settings), sort_keys=True))
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
