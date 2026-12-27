"""Exploratory decomposition of the convex exception after registered scoring."""

import argparse
import hashlib
import json
from math import gcd

import numpy as np

from eval.c3g.model import simulate
from .model import OPENINGS, draws, inputs
from .schedule import ALL, HERE, USED

OUT = HERE / "parity.json"


def classify(tape):
    """Count mutually exclusive histories of agreement in odd and even slots."""
    roster = tape[:, :12].T.copy()
    any_even = np.zeros(len(tape), dtype=bool)
    any_odd = any_even.copy()
    together = any_even.copy()
    hit = any_even.copy()
    for turn, vote in enumerate(tape[:, 12:].T):
        roster[turn % 12] = vote
        even = roster[::2].sum(axis=0)
        odd = roster[1::2].sum(axis=0)
        any_even |= abs(even) == 6
        any_odd |= abs(odd) == 6
        together |= (abs(even) == 6) & (abs(odd) == 6)
        hit |= abs(even+odd) == 12
    both = any_even & any_odd
    return dict(hit=int(hit.sum()), opposed_only=int((together & ~hit).sum()),
                separate_only=int((both & ~together).sum()), incomplete=int((~both).sum()))


def compute():
    if [k for k in USED if gcd(12, *ALL[k]) > 1] != ["248A"]:
        raise ValueError("Unexpected disconnected schedule")
    cells = json.loads((HERE/"V.json").read_text())["cells"]
    result = {}
    for o in OPENINGS:
        start, _, signals = inputs(o)
        u = draws(o, "V")
        result[o] = {}
        for panel in ("248A", "257A"):
            tape = simulate("V", start, signals, u, ALL[panel])
            cell = cells[o][panel]
            if hashlib.sha256(tape[:, 12:].tobytes()).hexdigest() != cell["sha256"]:
                raise ValueError("Changed trajectories")
            counts = classify(tape)
            if sum(counts.values()) != len(start) or counts["hit"] != cell["hit"]:
                raise ValueError("Bad partition")
            result[o][panel] = counts
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    counts = compute()
    if args.check:
        if json.loads(OUT.read_text()) != counts:
            raise ValueError("Parity diagnostics changed")
        print("Recounted four convex histories of 16,384 groups each")
    else:
        OUT.write_text(json.dumps(counts, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    main()
