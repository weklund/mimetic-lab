"""Generate or compare all registered C3m records for one rule."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from eval.c3i.__main__ import compare
from eval.c3i.routes import verify
from .model import ARMS, FIELDS, HERE, N, ROUTES, RULES, TICKS, events, inputs, simulate
from .score import differences, feasibility, score


def produce(rule, folder):
    feasibility()
    signals, uniform, dates = inputs(rule)
    raw = bytearray(dates.tobytes())
    overlap = (dates[:, :2] == dates[:, 2:]).sum(axis=1)
    cells, effects = {}, []
    rows = ["route,arm,tick,original,alternative,new_alternative_votes"]
    for route in ROUTES:
        verify(route)
        cells[route], records = {}, {}
        for arm in ARMS:
            tape = simulate(rule, route, arm, signals, uniform, dates)
            record, curves = events(tape)
            raw.extend(record.tobytes())
            records[arm] = record
            totals = dict(zip(FIELDS, map(int, record.sum(axis=0)), strict=True))
            totals["sha256"] = hashlib.sha256(tape[:, 10:].tobytes()).hexdigest()
            cells[route][arm] = totals
            for t, (a, b, c) in enumerate(curves, 1):
                rows.append(f"{route},{arm},{t},{a},{b},{c}")
        effects.extend(differences(route, records))
    doc = dict(rule=rule, worlds=N, ticks=TICKS, cells=cells, effects=effects,
               coincidences=np.bincount(overlap, minlength=3).tolist(), claims=score(rule, effects))
    (folder/f"{rule}.json").write_text(json.dumps(doc, indent=2, sort_keys=True)+"\n")
    (folder/f"{rule}.csv").write_text("\n".join(rows)+"\n")
    (folder/f"{rule}.bin.gz").write_bytes(gzip.compress(raw, compresslevel=4, mtime=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.write:
        produce(args.rule, HERE)
    else:
        with TemporaryDirectory() as folder:
            produce(args.rule, Path(folder))
            compare(args.rule, Path(folder), HERE)
    n = len(ARMS)*len(ROUTES)*N*2*TICKS
    print(args.rule, "wrote" if args.write else "replayed", f"{n:,} ballots")


if __name__ == "__main__":
    main()
