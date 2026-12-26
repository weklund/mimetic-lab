"""Verify summary and ledger by default. Optional regeneration or sharded replay."""

import argparse
from pathlib import Path
import tempfile

from .archive import ARCHIVE, ROOT, generate, replay
from .score import render, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="regenerate, replay and replace evidence")
    mode.add_argument("--replay", action="store_true", help="repeat trials and verify every fingerprint")
    mode.add_argument("--compare", action="store_true", help="compare with earlier modules on 64 seeds")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--shard", type=int, nargs=2, metavar=("INDEX", "PARTS"))
    args = parser.parse_args()
    if args.shard is not None and not args.replay:
        parser.error("--shard requires --replay")
    if args.compare or args.write:
        from .reference import verify as compare
        print("Matched original branches", dict(compare()))
    if args.compare:
        return
    if args.write:
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            stage = Path(temp)
            generate(stage, args.workers)
            replay(stage, args.workers)
            outputs = render(stage)
            for name, value in outputs.items():
                (stage/name).write_text(value)
            verify(stage)
            for name in (ARCHIVE, *outputs):
                (stage/name).replace(ROOT/name)
    verify()
    print("Ledger and results verified")
    if args.replay:
        print("Replayed seeds", replay(ROOT, args.workers, *(args.shard or (0, 1))))


if __name__ == "__main__":
    main()
