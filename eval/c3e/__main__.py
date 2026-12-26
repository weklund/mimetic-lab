"""Generate an archive with --write or compare a fresh run using --replay."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from .model import (CELLS, N, OPENINGS, PEOPLE, STEPS, check_controls, draws,
                    exposure_summary, inputs, outcomes, simulate)
from .score import decomposition, feasibility, score

HERE = Path(__file__).parent
CURVES = "trajectories.csv"
REPORT = "results.json"


def pack(votes):
    """Five chronological ballots per byte, earliest as least significant trit."""
    if votes.min() < -1 or votes.max() > 1:
        raise ValueError("Invalid ballot")
    trits = np.where(votes < 0, 2, votes).astype(np.uint8).reshape(len(votes), -1, 5)
    return (trits @ np.array([1, 3, 9, 27, 81], dtype=np.uint8)).tobytes()


def check_sign(paths):
    for group in (("A4", "A7", "A11", "C"), ("S4", "S7", "S11"), ("R4", "R7", "R11")):
        if len({paths[p] for p in group}) != 1:
            raise ValueError(f"U changed with weight in {group}")


def produce(folder):
    feasibility()
    check_controls()
    cells, totals, hashes = {}, {}, {}
    with (folder / CURVES).open("w") as csv:
        csv.write("opening,panel,rule,update,unanimous,ever\n")
        for setting in OPENINGS:
            start, h, signals, samples = inputs(setting)
            digest = hashlib.sha256()
            signs = {}
            with (folder / f"{setting}.bin.gz").open("wb") as raw, gzip.GzipFile(
                filename="", fileobj=raw, mode="wb", compresslevel=3, mtime=0
            ) as archive:
                archive.write(start.tobytes())
                digest.update(start.tobytes())
                for panel, rule in CELLS:
                    key = setting, panel, rule
                    path, hist = simulate(panel, rule, start, signals, samples,
                                          draws(setting, rule))
                    data = pack(path[:, PEOPLE:])
                    if rule == "U":
                        signs[panel] = data
                    digest.update(data)
                    archive.write(data)
                    values, curves = outcomes(path, h)
                    cells[key] = values
                    totals["/".join(key)] = {k: int(v.sum()) for k, v in values.items()}
                    totals["/".join(key)].update(exposure_summary(panel, rule, hist))
                    for t, (now, ever) in enumerate(curves, 1):
                        csv.write(f"{setting},{panel},{rule},{t},{now},{ever}\n")
            check_sign(signs)
            hashes[setting] = digest.hexdigest()
            print("Generated", setting, flush=True)
    result = dict(sha256=hashes, groups_per_cell=N, updates=STEPS,
                  cells=totals, decomposition=decomposition(cells), claims=score(cells))
    (folder / REPORT).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


def compare(first, second):
    for name in (REPORT, CURVES):
        if (first/name).read_bytes() != (second/name).read_bytes():
            raise ValueError(f"Replay differs in {name}")
    for setting in OPENINGS:
        name = f"{setting}.bin.gz"
        with gzip.open(first/name) as new, gzip.open(second/name) as old:
            while True:
                data = new.read(1 << 20)
                if old.read(1 << 20) != data:
                    raise ValueError(f"Replay differs in {name}")
                if not data:
                    break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.write:
        produce(HERE)
    else:
        with TemporaryDirectory() as tmp:
            produce(Path(tmp))
            compare(Path(tmp), HERE)
        print(f"Replayed {len(OPENINGS)*len(CELLS)*N*STEPS:,} updates")


if __name__ == "__main__":
    main()
