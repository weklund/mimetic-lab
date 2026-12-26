"""Write the registered ballots and reports, or replay without writing."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .model import ARMS, GROUPS, SETTINGS, STEPS, inputs, simulate
from .score import LIMITS, bounds, events, score, verdict

HERE = Path(__file__).parent
ARCHIVE = "positions.bin.gz"
CURVES = "trajectories.csv"
REPORT = "results.json"


def produce(folder):
    if any(bounds(claim)["excluded"] for claim in LIMITS):
        raise ValueError("Impossible contrast")
    digest = hashlib.sha256()
    cells, totals = {}, {}
    with (folder / ARCHIVE).open("wb") as raw, gzip.GzipFile(
        filename="", fileobj=raw, mode="wb", compresslevel=3, mtime=0
    ) as out, (folder / CURVES).open("w") as csv:
        csv.write("setting,memory,rule,update,alex_positions,casey_positions,unanimous,ever\n")
        for setting in SETTINGS:
            start, signals = inputs(setting)
            for memory, rule in ARMS:
                key = setting, memory, rule
                path = simulate(setting, (memory, rule), start, signals)
                data = path.tobytes()
                digest.update(data)
                out.write(data)
                values, curves = events(path, setting == "split")
                cells[key] = values
                totals["/".join(key)] = {k: int(v.sum()) for k, v in values.items()}
                for t, row in enumerate(curves.T, 1):
                    csv.write(",".join(map(str, (*key, t, *row))) + "\n")
            print("Generated", setting, flush=True)
    scores = score(cells)
    results = {k: verdict(k, scores[k]) for k in LIMITS}
    report = dict(sha256=digest.hexdigest(), groups_per_cell=GROUPS,
                  updates=STEPS, totals=totals, claims=results)
    (folder / REPORT).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


def compare(folder, reference):
    for name in (CURVES, REPORT):
        if (folder / name).read_bytes() != (reference / name).read_bytes():
            raise ValueError(f"Replay differs in {name}")
    # The gzip container can vary by platform. Compare the actual bytes.
    with gzip.open(folder / ARCHIVE) as new, gzip.open(reference / ARCHIVE) as old:
        while True:
            data = new.read(1 << 20)
            if old.read(1 << 20) != data:
                raise ValueError("Replay differs in ballot archive")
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
        with TemporaryDirectory() as name:
            produce(Path(name))
            compare(Path(name), HERE)
        print(f"Replayed {len(SETTINGS) * len(ARMS) * GROUPS * STEPS:,} updates")


if __name__ == "__main__":
    main()
