"""Analytic first breaks and finite-state first returns under opposing evidence.

The unanimous side is +1. A's direction supports it and B's opposes it.
Changing the signs and/or swapping the two group labels gives the other cases.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from eval.c3e.audit import response

HERE = Path(__file__).parent
ROUTES = ("0000", "1100", "0011")
# Each base-nine digit is one paired tick, in order from oldest to newest.
PAIRS = np.array([(x, y) for x in (1, 0, -1) for y in (1, 0, -1)], dtype="i1")


def vote(rule, lead, direction):
    """Probabilities in +1, blank, -1 order, integrating over the private sign."""
    def with_sign(x):
        w = 2**((response(rule, 7*lead/4)+x)/2)
        return np.array([w, 2., 1/w])/(w+2+1/w)
    return (2*with_sign(direction)+with_sign(-direction))/3


def transition(rule, route):
    # The oldest pair can be marginalized before voting. No lag exceeds five.
    codes = np.arange(9**5)
    lead = np.zeros((2, len(codes)), dtype="i1")
    for age, cross in zip((1, 2, 4, 5), route, strict=True):
        pair = PAIRS[(codes//9**(age-1)) % 9]
        lead += pair[:, ::-1].T if cross == "1" else pair.T
    a, b = [np.stack([vote(rule, int(x), direction) for x in range(-4, 5)])[scores+4]
            for scores, direction in zip(lead, (1, -1), strict=True)]
    kernel = (a[:, :, None]*b[:, None, :]).reshape(-1, 9)
    if not np.allclose(kernel.sum(axis=1), 1., atol=1e-13, rtol=0):
        raise ValueError("Transition mass")
    return kernel


def benchmark(rule, route):
    kernel = transition(rule, route)
    a, b = vote(rule, 4, 1), vote(rule, 4, -1)
    p, q = a[0], b[0]
    survival = p*q
    departures = p*(1-q) + (1-p)*q
    reversals = p*b[2] + a[2]*q
    # A break creates five retained pairs followed by one of eight new pairs.
    mass = np.zeros((9**5, 9))
    mass[0, 1:] = kernel[0, 1:]/(1-survival)
    first, other = 0., 0.
    curve = []
    for t in range(61):
        if t:
            tail = mass.reshape(9, -1).sum(axis=0)
            mass = tail[:, None]*kernel
            first += mass[0, 0]
            other += mass[-1, -1]
            mass[0, 0] = mass[-1, -1] = 0.
        if abs(first+other+mass.sum()-1) > 1e-11:
            raise ValueError("First-return mass")
        if (t < 6 and first != 0) or (t < 5 and other != 0):
            raise ValueError("Impossible early return")
        curve.append([survival**t, first, other])
    return dict(Survival=survival**6, Departure=p*(1-q)/departures,
                Reversal=p*b[2]/reversals, Return=first+other, Same=first/(first+other),
                restricted_mean=sum(c[0] for c in curve[:-1]), curve=curve)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices="UWRVT")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE/f"{args.rule}-benchmark.json"
    data = {r: benchmark(args.rule, r) for r in ROUTES}
    if args.check:
        saved = json.loads(path.read_text())
        if saved.keys() != data.keys():
            raise ValueError("Missing route")
        for r, row in data.items():
            if saved[r].keys() != row.keys():
                raise ValueError("Missing benchmark")
            for k, v in row.items():
                np.testing.assert_allclose(saved[r][k], v, rtol=0, atol=1e-11)
    else:
        path.write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")


if __name__ == "__main__":
    main()
