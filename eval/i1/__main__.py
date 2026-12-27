"""Recompute the I1 evidence. Write only on an explicit --write."""

import argparse
import json
from pathlib import Path

from .exact import report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).with_name("results.json")
    data = report()
    text = json.dumps(data, sort_keys=True, indent=2, default=str) + "\n"
    if args.write:
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError(f"I1 evidence differs from {path}")
    print("I1 verified", {key: sum(row[key] for row in data["schedules"])
                          for key in ("schedules", "path_checks", "pair_checks", "mixed")})


if __name__ == "__main__":
    main()
