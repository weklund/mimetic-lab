"""Write or replay C3p histories, controlled and free votes, paired evidence."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from eval.c3k.benchmark import transition
from eval.c3o.benchmark import backward
from .model import (ARMS, BLOCKS, COLUMNS, DIRECT, HERE, KEYS, ROUTES, RULES, SCALE,
                    SEED, SIZE, control, controlled, edit, encode, evolve, hybrids, inputs,
                    lookup, moments, outcomes, prefix)
from .score import direct, feasibility, order_results, score


def conditional(rule, route):
    values = backward(transition(rule, route))
    return (values[:, 2]-values[:, 3])/2


def produce(rule, folder, blocks=BLOCKS, trials=DIRECT, size=SIZE, offset=0):
    feasibility()
    n, m = blocks*size, trials*size
    cdf = lookup(rule)
    law = np.array([conditional(rule, r) for r in ROUTES], dtype="<f8")
    future = dict(zip(ROUTES, np.rint(SCALE*law).astype("i4"), strict=True))
    with gzip.GzipFile(folder/f"{rule}-law.bin.gz", "wb", mtime=0) as stream:
        stream.write(law.tobytes())
    cuts = np.empty((6, 2, n), dtype="<u4")
    results = np.empty((6, 4, m, 7), dtype="u1")
    daily = np.zeros((6, 4, 73, 3), dtype="i8")
    totals = np.zeros((6, 32), dtype="i8")
    products = np.zeros((6, 32, 32), dtype="i8")
    hashes = [{s: hashlib.sha256() for s in ("P", "L", *ARMS, *("C"+a for a in ARMS))}
              for _ in KEYS]
    calendars = hashlib.sha256()
    for block in range(blocks):
        sl = slice(block*size, (block+1)*size)
        noise = inputs(rule, block+offset, size)
        calendars.update(noise[2].tobytes())
        for i, (route, voter) in enumerate(KEYS):
            for j, bg in enumerate("PL"):
                history = prefix(bg, voter, route, noise, cdf)
                hashes[i][bg].update(history.T.tobytes())
                cut = history[-12:]
                cuts[i, j, sl] = encode(cut)
                if block >= trials:
                    continue
                constrained = []
                for u, label in enumerate("FS"):
                    start = edit(cut, label)
                    tape = evolve(start, 48, 120, route, noise, cdf, {})
                    k = 2*j+u
                    results[i, k, sl], counts = outcomes(tape)
                    daily[i, k] += counts
                    constrained.append(controlled(start, route, noise, cdf))
                    hashes[i][bg+label].update(tape.T.tobytes())
                    hashes[i]["C"+bg+label].update(constrained[-1].T.tobytes())
                control(*constrained)
            p, l = cuts[i, :, sl].astype("i4")
            s, g = moments(hybrids(p, l, future[route]))
            totals[i] += s
            products[i] += g

    cells = {}
    curves = ["route,voter,arm,tick,alternative,original,new_alternative"]
    for i, (route, voter) in enumerate(KEYS):
        sums, gram = totals[i].tolist(), products[i].tolist()
        counts = {}
        for k, arm in enumerate(ARMS):
            counts[arm] = dict(zip(COLUMNS, map(int, results[i, k].sum(axis=0)), strict=True))
            for t, (a, o, b) in enumerate(daily[i, k], 48):
                curves.append(f"{route},{voter},{arm},{t},{a},{o},{b}")
        cells[route+"/"+voter] = dict(
            paths={k: h.hexdigest() for k, h in hashes[i].items()}, counts=counts,
            direct={bg: direct(results[i, j*2:j*2+2]) for j, bg in enumerate("PL")},
            sums=sums, gram=gram, orders=order_results(sums, gram, n))
    doc = dict(rule=rule, seed=SEED, offset=offset, size=size, order_worlds=n, direct_worlds=m,
               overrides=[48, 50], cut=47, end=120, dates=calendars.hexdigest(),
               cells=cells, claims=score(rule, cells))
    (folder/f"{rule}.json").write_text(json.dumps(doc, indent=2, sort_keys=True)+"\n")
    (folder/f"{rule}.csv").write_text("\n".join(curves)+"\n")
    for name, a in (("cuts", cuts), ("outcomes", results)):
        with gzip.GzipFile(folder/f"{rule}-{name}.bin.gz", "wb", compresslevel=4, mtime=0) as stream:
            stream.write(a)


def compare(a, b):
    if isinstance(a, dict) and a.keys() == b.keys():
        for k in a:
            compare(a[k], b[k])
    elif isinstance(a, float) and abs(a-b) <= 1e-11:
        return
    elif a != b:
        raise ValueError("Replayed record differs")


def check(rule, fresh, reference):
    compare(*(json.loads((base/f"{rule}.json").read_text()) for base in (fresh, reference)))
    if (fresh/f"{rule}.csv").read_bytes() != (reference/f"{rule}.csv").read_bytes():
        raise ValueError("Daily counts")
    def law(folder):
        with gzip.open(folder/f"{rule}-law.bin.gz") as stream:
            return np.frombuffer(stream.read(), "<f8")
    np.testing.assert_allclose(law(fresh), law(reference), rtol=0, atol=1e-11)
    for name in ("cuts", "outcomes"):
        file = f"{rule}-{name}.bin.gz"
        with gzip.open(fresh/file) as a, gzip.open(reference/file) as b:
            while True:
                chunk = a.read(1 << 20)
                if chunk != b.read(1 << 20):
                    raise ValueError(file)
                if not chunk:
                    break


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
            check(args.rule, Path(folder), HERE)
    print(args.rule, "wrote" if args.write else "replayed", "all six conditions")


if __name__ == "__main__":
    main()
