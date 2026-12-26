"""Deterministic, ordered seed records and full or sharded replay."""

from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path

from .engine import GRID
from .experiment import keys, trial

ROOT = Path(__file__).parent
ARCHIVE = "trials.jsonl.gz"


def tasks():
    # Interleave conditions so each shard exercises every rule.
    return sorted((key for setting in GRID for key in keys(setting)), key=lambda k: k[1])


def records(root=ROOT):
    with gzip.open(root / ARCHIVE, "rt") as raw:
        for expected, line in zip(tasks(), raw, strict=True):
            r = json.loads(line)
            if (r["setting"], r["seed"]) != expected:
                raise ValueError(f"wrong or missing trial {expected}")
            yield r


def generate(root, workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        with gzip.GzipFile(filename=str(root / ARCHIVE), mode="wb", mtime=0) as dest:
            for record in pool.map(trial, tasks(), chunksize=8):
                line = json.dumps(record, separators=(",", ":"), allow_nan=False)
                dest.write((line+"\n").encode())


def replay(root=ROOT, workers=2, shard=0, parts=1):
    if not 0 <= shard < parts <= len(tasks()):
        raise ValueError("invalid shard")
    wanted = tasks()[shard::parts]
    saved = (r for j, r in enumerate(records(root)) if j % parts == shard)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for key, current, old in zip(wanted, pool.map(trial, wanted, chunksize=8), saved, strict=True):
            if current != old:
                raise ValueError(f"trajectory or endpoint mismatch {key}")
    return len(wanted)
