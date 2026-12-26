"""Validate C1 evidence, replay it or regenerate in a staging directory."""

import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .model import SEEDS, trial
from .score import render

ROOT = Path(__file__).parent
ARCHIVE = "trials.jsonl.gz"


def records(root, replay):
    with gzip.open(root / ARCHIVE, "rt") as f:
        for seed, line in zip(SEEDS, f, strict=True):
            data = json.loads(line)
            if data["seed"] != seed:
                raise ValueError(f"out of order at {seed}")
            if replay and data != trial(seed):
                raise ValueError(f"replay mismatch at {seed}")
            yield data


def verify(root=ROOT, replay=False):
    outputs = render(records(root, replay))
    for name, value in outputs.items():
        if (root / name).read_text() != value:
            raise ValueError(f"mismatch in {name}")
    print("Validated blocks", len(SEEDS), "replayed" if replay else "from archive")


def write():
    with TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp)
        with gzip.GzipFile(filename=str(stage / ARCHIVE), mode="wb", mtime=0) as f:
            for seed in SEEDS:
                row = json.dumps(trial(seed), separators=(",", ":"), allow_nan=False)
                f.write((row + "\n").encode())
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
    modes.add_argument("--replay", action="store_true", help="repeat every seed, checking all traces")
    args = parser.parse_args()
    if args.write:
        write()
    else:
        verify(replay=args.replay)
