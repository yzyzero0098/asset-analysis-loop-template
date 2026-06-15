from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import run_loop


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a synthetic asset-analysis loop")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run-loop")
    run_parser.add_argument("--input", required=True, type=Path)
    run_parser.add_argument("--out", required=True, type=Path)

    args = parser.parse_args()

    if args.command == "run-loop":
        outputs = run_loop(args.input, args.out)
        for label, path in outputs.items():
            print(f"{label}: {path}")


if __name__ == "__main__":
    main()
