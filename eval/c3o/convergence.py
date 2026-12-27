"""Exploratory first exact roster matches under the archived C3o coupling."""

import argparse
import csv
import gzip
import hashlib
import json
from io import StringIO

import numpy as np

from .model import (ARMS, BLOCKS, CUT, END, HERE, N, ROUTES, RULES, SIZE,
                    extend, inputs, lookup, transplant)
from .score import pairs

TICKS = range(CUT, END+1)
CONTRASTS = tuple(pairs())


def meetings(a, b):
    """Count first full matches at 47..120 and still distinct at 120.

    Pair index zero is tick 42. If index i is the last mismatch, it leaves
    at tick 48+i. Equality of the newest five precludes another mismatch.
    """
    if a.shape != b.shape or a.shape[0] != 2*(6+END-CUT):
        raise ValueError("Expected paired histories from 42 through 120")
    last = np.full(a.shape[1], -1, dtype="i2")
    for i in range(a.shape[0]//2):
        differs = (a[2*i] != b[2*i]) | (a[2*i+1] != b[2*i+1])
        if i >= 6 and np.any(differs & (last < i-5)):
            raise ValueError("Diverged after matching the five retained pairs")
        last = np.where(differs, i, last)
    return np.bincount(np.minimum(last+1, len(TICKS)), minlength=len(TICKS)+1)


def replay(rule):
    doc = json.loads((HERE/f"{rule}.json").read_text())
    with gzip.open(HERE/f"{rule}.bin.gz") as stream:
        stream.seek(4*N)
        cuts = np.frombuffer(stream.read(144*N), "i1").reshape(6, 2, N, 12)
    keys = [r+"/"+v for r in ROUTES for v in "AB"]
    hashes = {(key, a): hashlib.sha256() for key in keys for a in ARMS}
    counts = np.zeros((len(keys), len(CONTRASTS), len(TICKS)+1), dtype="i8")
    cdf = lookup(rule)
    for block in range(BLOCKS):
        private, uniform, _ = inputs(rule, block)
        sl = slice(block*SIZE, (block+1)*SIZE)
        for i, key in enumerate(keys):
            p, l = cuts[i, :, sl]
            tapes = {}
            for arm in ARMS:
                start = transplant(p.T, l.T, arm)
                tape = extend(start, key[:4], private, uniform, cdf)
                hashes[key, arm].update(tape.T.tobytes())
                tapes[arm] = tape
            for j, (_, a, b) in enumerate(CONTRASTS):
                counts[i, j] += meetings(tapes[a], tapes[b])
    for (key, arm), h in hashes.items():
        if h.hexdigest() != doc["cells"][key][arm]["sha256"]:
            raise ValueError(f"Path hash mismatch for {rule} {key} {arm}")
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["route", "voter", "depth", "treatment", "control",
                     *(f"first_{t}" for t in TICKS), "distinct_at_120"])
    for i, key in enumerate(keys):
        for j, (k, a, b) in enumerate(CONTRASTS):
            hist = counts[i, j]
            if hist.sum() != N or (k == "5" and hist[2:].any()):
                raise ValueError("Invalid convergence counts")
            writer.writerow([*key.split("/"), k, a, b, *hist])
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE/f"{args.rule}-meetings.csv"
    text = replay(args.rule)
    if args.check:
        if text != path.read_text():
            raise ValueError(f"Stale {path.name}")
    else:
        path.write_text(text)
    print(args.rule, "verified 84 branch hashes and 72 convergence distributions")


if __name__ == "__main__":
    main()
