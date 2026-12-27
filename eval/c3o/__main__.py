"""Write or replay one C3o response family, including the two exact controls."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from eval.c3i.__main__ import compare
from .model import (ARMS, BLOCKS, CUT, END, FIELDS, HERE, ROUTES, RULES, SIZE, controls,
                    events, extend, inputs, lookup, natural, transplant)
from .score import differences, feasibility, score


def produce(rule, folder, blocks=BLOCKS, size=SIZE):
    feasibility()
    n = blocks*size
    keys = [(r, v) for r in ROUTES for v in "AB"]
    dates = np.empty((n, 4), dtype="u1")
    cuts = np.empty((6, 2, n, 12), dtype="i1")
    rows = np.empty((6, len(ARMS), n, 5), dtype="u1")
    curves = np.zeros((6, len(ARMS), END-CUT, 3), dtype="i8")
    hashes = {(i, a): hashlib.sha256() for i in range(6) for a in ARMS}
    prefixes = {(i, a): hashlib.sha256() for i in range(6) for a in "PL"}
    cdf = lookup(rule)
    for block in range(blocks):
        sl = slice(block*size, (block+1)*size)
        args = inputs(rule, block, size)
        dates[sl] = args[2]
        for i, (route, voter) in enumerate(keys):
            full = {a: natural(rule, route, a+voter+"R", *args) for a in "PL"}
            for j, a in enumerate("PL"):
                prefixes[i, a].update(full[a][:, 10:106].tobytes())
                cuts[i, j, sl] = full[a][:, 94:106]
            p, l = cuts[i, :, sl]
            saved = {}
            for j, a in enumerate(ARMS):
                start = transplant(p.T, l.T, a)
                tape = extend(start, route, args[0], args[1], cdf)
                if a in full and not np.array_equal(tape.T, full[a][:, 94:]):
                    raise ValueError("Natural branch differs from C3m")
                controls(a, tape, saved)
                hashes[i, a].update(tape.T.tobytes())
                record, counts = events(tape)
                rows[i, j, sl] = record
                curves[i, j] += counts

    cells, effects, prefix = {}, [], {}
    lines = ["route,voter,arm,tick,alternative,original,new_alternative"]
    for i, (route, voter) in enumerate(keys):
        key = route+"/"+voter
        prefix[key] = {a: prefixes[i, a].hexdigest() for a in "PL"}
        cells[key] = {}
        sample = dict(zip(ARMS, rows[i], strict=True))
        for j, a in enumerate(ARMS):
            totals = dict(zip(FIELDS, map(int, sample[a].sum(axis=0)), strict=True))
            cells[key][a] = dict(**totals, sha256=hashes[i, a].hexdigest())
            for t, (alt, orig, new) in enumerate(curves[i, j], CUT+1):
                lines.append(f"{route},{voter},{a},{t},{alt},{orig},{new}")
        effects.extend(differences(route, voter, sample))
    data = dict(rule=rule, worlds=n, cut=CUT, ticks=END, prefixes=prefix,
                cells=cells, effects=effects, claims=score(rule, effects))
    (folder/f"{rule}.json").write_text(json.dumps(data, indent=2, sort_keys=True)+"\n")
    (folder/f"{rule}.csv").write_text("\n".join(lines)+"\n")
    with gzip.GzipFile(folder/f"{rule}.bin.gz", "wb", compresslevel=4, mtime=0) as stream:
        for array in (dates, cuts, rows):
            stream.write(array)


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
    print(args.rule, "wrote" if args.write else "replayed", "84 branches")


if __name__ == "__main__":
    main()
