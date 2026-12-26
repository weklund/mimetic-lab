"""Regenerate or validate all C2 trees, summaries and registered decisions."""

import argparse
import gzip
import json
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

from .model import grid, tree
from .score import render

ROOT = Path(__file__).parent
ARCHIVE = "trees.jsonl.gz"


def matches(left, right):
    """Allow small libm differences across platforms only for numeric outputs."""
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(matches(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(matches(a, b) for a, b in zip(left, right))
    if isinstance(left, float):
        return isclose(left, right, rel_tol=1e-12, abs_tol=1e-15)
    return left == right


def records(root, replay):
    with gzip.open(root / ARCHIVE, "rt") as f:
        for key, line in zip(grid(), f, strict=True):
            data = json.loads(line)
            if tuple(data[k] for k in ("rule", "world", "gain", "schedule")) != key:
                raise ValueError(f"wrong row at {key}")
            if replay and not matches(tree(*key), data):
                raise ValueError(f"replay mismatch at {key}")
            yield data


def verify(root=ROOT, replay=False):
    for name, value in render(records(root, replay)).items():
        if (root / name).read_text() != value:
            raise ValueError(f"mismatch in {name}")
    print("Validated", sum(1 for _ in grid()), "trees", "by replay" if replay else "from archive")


def write():
    with TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp)
        with gzip.GzipFile(filename=str(stage / ARCHIVE), mode="wb", mtime=0) as f:
            for key in grid():
                line = json.dumps(tree(*key), separators=(",", ":"), allow_nan=False)
                f.write((line + "\n").encode())
        outputs = render(records(stage, False))
        for name, value in outputs.items():
            (stage / name).write_text(value)
        verify(stage, replay=True)
        for name in (ARCHIVE, *outputs):
            (stage / name).replace(ROOT / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="regenerate, verify, replay and replace")
    modes.add_argument("--replay", action="store_true", help="regenerate each tree in memory")
    args = parser.parse_args()
    if args.write:
        write()
    else:
        verify(replay=args.replay)
