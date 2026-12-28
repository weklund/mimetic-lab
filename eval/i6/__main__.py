"""Recompute I6. Only --write replaces the current platform's evidence."""

import argparse
import platform
import sys
from pathlib import Path

from .portability import compare
from .study import evidence

ROOT = Path(__file__).parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    files = evidence()
    if sys.platform == "linux" and platform.machine() == "x86_64":
        original = {name: (ROOT/name).read_text() for name in files}
        files = {"linux-x86_64.json": compare(original, files)}
    for name, text in files.items():
        path = ROOT/name
        if args.write:
            path.write_text(text)
        elif path.read_bytes() != text.encode():
            raise ValueError(f"I6 replay differs at {name}")
        print(name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
