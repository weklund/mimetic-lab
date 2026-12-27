"""Generate the registered C3g archive or replay it without writing to the repo."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.c3e.__main__ import pack
from eval.c3e.model import outcomes
from eval.c3f.model import survival_control

from .model import CELLS, N, OPENINGS, PEOPLE, STEPS, draws, inputs, simulate
from .schedule import PANELS, check_schedules
from .score import feasibility, score

HERE = Path(__file__).parent
REPORT = "results.json"
CURVES = "trajectories.csv"
CENSUS = "panels.csv"


def produce(folder):
    feasibility()
    schedules = check_schedules()
    with (folder/CENSUS).open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow("panel update first repeat1 repeat2 repeat3 lag_sum shared".split())
        for panel, rows in schedules.items():
            writer.writerows((panel, *row) for row in rows)
    survival = {}
    for rule, aligned, hold in survival_control():
        key = f"{rule}/{aligned}"
        if survival.setdefault(key, hold) != hold:
            raise ValueError("Conditional survival changed under sign reversal")
    hashes, hits, totals = {}, {}, {}
    with (folder/CURVES).open("w") as f:
        f.write("opening,panel,rule,update,unanimous,ever\n")
        for opening in OPENINGS:
            start, h, signals = inputs(opening)
            digest = hashlib.sha256()
            with (folder/f"{opening}.bin.gz").open("wb") as raw, gzip.GzipFile(
                filename="", mode="wb", fileobj=raw, compresslevel=3, mtime=0
            ) as out:
                data = start.tobytes()
                out.write(data)
                digest.update(data)
                for panel, rule in CELLS:
                    path = simulate(rule, start, signals, draws(opening, rule), PANELS.get(panel))
                    data = pack(path[:, PEOPLE:])
                    out.write(data)
                    digest.update(data)
                    values, curves = outcomes(path, h)
                    hits[opening, panel, rule] = values["hit"]
                    totals[f"{opening}/{panel}/{rule}"] = {k: int(v.sum()) for k, v in values.items()}
                    for t, (now, ever) in enumerate(curves, 1):
                        f.write(f"{opening},{panel},{rule},{t},{now},{ever}\n")
            hashes[opening] = digest.hexdigest()
            print("Generated", opening, flush=True)
    intervals, claims = score(hits)
    result = dict(groups_per_cell=N, updates=STEPS, sha256=hashes,
                  cells=totals, intervals=intervals, claims=claims,
                  conditional_survival={k: round(v, 12) for k, v in survival.items()})
    (folder/REPORT).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


def compare(first, second):
    for name in (REPORT, CURVES, CENSUS):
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
