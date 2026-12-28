"""Generate or byte-check the entire M6f synthetic archive."""

import argparse

from .laws import require
from .portability import LINUX, ROOT, reference
from .study import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, data in run().items():
        path = reference(name)
        # Linux regeneration must never overwrite the original observations
        # or replace a common exact table with platform-specific results.
        if args.write and (reference("counts.jsonl").parent == ROOT or path.parent == LINUX):
            path.write_bytes(data)
        else:
            require(data == path.read_bytes(), "replay mismatch "+name)
        print(name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
