"""Generate the registered C3f archive or replay it without writing to the repo."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.c3e.__main__ import pack
from eval.c3e.model import outcomes

from .model import CELLS, N, OPENINGS, PEOPLE, STEPS, draws, inputs, simulate, survival_control
from .schedule import FOLLOW, check_schedules, diagnostics, lags
from .score import factorial, feasibility, score

HERE = Path(__file__).parent
REPORT = "results.json"
CURVES = "trajectories.csv"


def produce(folder):
    check_schedules()
    feasibility()
    survival = {}
    for rule, aligned, hold in survival_control():
        key = f"{rule}/{aligned}"
        if survival.setdefault(key, hold) != hold:
            raise ValueError("Conditional survival changed under sign reversal")
    hashes, schedules, cells, totals = {}, {}, {}, {}
    with (folder/CURVES).open("w") as f:
        f.write("opening,panel,rule,update,unanimous,ever\n")
        for opening in OPENINGS:
            start, h, signals, samples, phase = inputs(opening)
            digest = hashlib.sha256()
            with (folder/f"{opening}.bin.gz").open("wb") as raw, gzip.GzipFile(
                filename="", mode="wb", fileobj=raw, compresslevel=3, mtime=0
            ) as out:
                for block in (start, phase.astype("u1"), samples.astype("<u2")):
                    data = block.tobytes()
                    out.write(data)
                    digest.update(data)
                active, ages = "O", None
                for panel, rule in CELLS:
                    if panel != active:
                        ages = lags(panel, phase, samples)
                        stats = diagnostics(ages)
                        if panel != "S" and stats["appearances"][4] != N*FOLLOW:
                            raise ValueError("Incorrect number of appearances")
                        schedules[f"{opening}/{panel}"] = stats
                        active = panel
                    path = simulate(rule, start, signals, draws(opening, rule), ages)
                    data = pack(path[:, PEOPLE:])
                    out.write(data)
                    digest.update(data)
                    values, curves = outcomes(path, h)
                    cells[opening, panel, rule] = values
                    totals[f"{opening}/{panel}/{rule}"] = {k: int(v.sum()) for k, v in values.items()}
                    for t, (now, ever) in enumerate(curves, 1):
                        f.write(f"{opening},{panel},{rule},{t},{now},{ever}\n")
            hashes[opening] = digest.hexdigest()
            print("Generated", opening, flush=True)
    result = dict(groups_per_cell=N, updates=STEPS, sha256=hashes, schedules=schedules,
                  cells=totals, factorial=factorial(totals), claims=score(cells),
                  conditional_survival={k: round(v, 12) for k, v in survival.items()})
    (folder/REPORT).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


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
