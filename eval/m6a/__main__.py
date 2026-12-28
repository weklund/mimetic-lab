"""Recompute M6a. Only an explicit --write replaces any evidence."""

import argparse
from pathlib import Path

from .study import evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, text in evidence().items():
        path = Path(__file__).with_name(name)
        if args.write:
            path.write_text(text)
        elif path.read_bytes() != text.encode():
            raise ValueError(f"M6a replay differs at {name}")
        print(name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
