"""Generate C3n evidence in fixed blocks or replay a published family."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from eval.c3i.__main__ import compare
from .model import (ARMS, BLOCKS, HERE, ROUTES, RULES, SIZE, TICKS, events, inputs,
                    simulate, summarize)
from .score import differences, feasibility, score


def produce(rule, folder, blocks=BLOCKS, size=SIZE):
    feasibility()
    n = blocks*size
    dates = np.empty((n, 4), dtype="u1")
    rows = np.empty((len(ROUTES), len(ARMS), n, 11), dtype="u1")
    keys = [(r, a) for r in ROUTES for a in ARMS]
    hashes = {k: hashlib.sha256() for k in keys}
    curves = {k: np.zeros((TICKS, 3), dtype="i8") for k in keys}
    for block in range(blocks):
        sl = slice(block*size, (block+1)*size)
        args = inputs(rule, block, size)
        dates[sl] = args[2]
        for i, route in enumerate(ROUTES):
            for j, arm in enumerate(ARMS):
                tape = simulate(rule, route, arm, *args)
                hashes[route, arm].update(tape[10:].T.tobytes())
                record, counts = events(tape)
                rows[i, j, sl] = record
                curves[route, arm] += counts
    cells, effects = {}, []
    lines = ["route,arm,tick,alternative,original,divided"]
    for route, section in zip(ROUTES, rows, strict=True):
        cells[route] = {}
        records = dict(zip(ARMS, section, strict=True))
        for arm, sample in records.items():
            cell = summarize(sample)
            cell["sha256"] = hashes[route, arm].hexdigest()
            cells[route][arm] = cell
            for t, (a, o, d) in enumerate(curves[route, arm], 1):
                lines.append(f"{route},{arm},{t},{a},{o},{d}")
        for voter in "AB":
            effects.extend(differences(route, voter, records))
    doc = dict(rule=rule, worlds=n, ticks=TICKS, cells=cells,
               effects=effects, claims=score(rule, effects))
    (folder/f"{rule}.json").write_text(json.dumps(doc, indent=2, sort_keys=True)+"\n")
    (folder/f"{rule}.csv").write_text("\n".join(lines)+"\n")
    raw = dates.tobytes()+rows.tobytes()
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
    n = BLOCKS*SIZE*len(ARMS)*len(ROUTES)*2*TICKS
    print(args.rule, "wrote" if args.write else "replayed", f"{n:,} ballots")


if __name__ == "__main__":
    main()
