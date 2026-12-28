"""Generate or byte-check the entire M6f synthetic archive."""

import argparse
import sys

from .laws import require
from .portability import LINUX, LINUX_HOSTS, ORIGINAL_HOST, host, reference
from .study import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    system = host()
    linux = system in LINUX_HOSTS
    if not linux and system != ORIGINAL_HOST:
        if args.write:
            parser.error(f"No tested archive for {system}. Use --check for a read-only comparison.")
        print(f"Untested host {system}. Comparing with the macOS ARM64 reference.", file=sys.stderr)

    for name, data in run().items():
        path = reference(name, linux)
        # Linux checks the five shared tables even during regeneration.
        if args.write and (not linux or path.parent == LINUX):
            path.write_bytes(data)
            print(name, "written")
        else:
            require(data == path.read_bytes(), f"replay mismatch on {system} against {path}")
            print(name, "verified")


if __name__ == "__main__":
    main()
