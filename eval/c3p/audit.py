"""Independent voter graph, conditional values, paired intervals and decisions."""

import argparse
import csv
import gzip
import hashlib
import itertools
import json
from math import isclose, log, sqrt
from pathlib import Path

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits
from eval.c3o.audit import draw, prefix

ROOT = Path(__file__).parent
RULES = "UWRVT"
ROUTES = ["0000", "1100", "0011"]
ARMS = ["PF", "PS", "LF", "LS"]


def check(ok, label):
    if not ok:
        raise ValueError(f"C3p audit failed at {label}")


def noise(rule, block, n):
    def sample(stream, width):
        return np.random.default_rng([91340, block, stream]).uniform(size=(n, width))
    pos = sample(0, 240) < 2/3
    pos[:, 1::2] = ~pos[:, 1::2]
    dates = np.where(sample(6, 4) < .5, [6, 18, 6, 18], [12, 24, 12, 24]).astype("u1")
    return (4+9*pos.T).astype("i1", order="C"), sample(1+RULES.index(rule), 240).T.copy(), dates


def conditional(route, cut):
    # Enumerate ten named votes from oldest to newest. Use cutoffs for
    # original, blank and alternative with the original per-group sign mix.
    voters = 1-np.indices((3,)*10, dtype="i1").reshape(10, -1)
    distribution = []
    for g in range(2):
        sources = [10-2*age+(g ^ int(bit))
                   for age, bit in zip([1, 2, 4, 5], route, strict=True)]
        lead = voters[sources].sum(axis=0)+4
        p = (1+g)/3
        a, b = p*cut[:, lead]+(1-p)*cut[:, 9+lead]
        distribution.append(np.stack([a, 1-b, b-a], axis=1))
    kernel = (distribution[0][:, :, None]*distribution[1][:, None, :]).reshape(9, -1, 9)
    value = np.zeros(59049)
    for t in reversed(range(48, 121)):
        value = (kernel*value.reshape(1, -1, 9)).sum(axis=2).ravel()
        if t >= 109:
            value[0] -= kernel[0, 0, 0]/24
            value[-1] += kernel[-1, -1, -1]/24
    return value


def exposure(net):
    # The edited voters at 44 and 45 are 2,3 and 4,5 respectively.
    for t, expected in [(48, [2, 3]), (49, [2, 3, 4, 5]), (50, [4, 5]), (51, [])]:
        slot = 2*((t-1) % 6)
        sources = [[s for s in net.predecessors(slot+g)
                    if t-net[s][slot+g]["delay"] in (44, 45)] for g in (0, 1)]
        check(sorted(sources[0]+sources[1]) == expected, "exposure schedule")
        if t == 49:
            check(all(len({x % 2 for x in group}) == 1 for group in sources), "older routing")


def suffix(net, roster, idx, u, cut, constrained):
    n = roster.shape[1]
    path = np.empty((20 if constrained else 158, n), dtype="i1")
    path[:12] = np.roll(roster, 2, axis=0)
    rows = np.zeros((7, n), dtype="u1")
    curve = []
    for t in range(48, 52 if constrained else 121):
        slot, pair = draw(net, roster, t, idx, u, cut)
        if constrained and t in (48, 50):
            pair[:] = 0
        roster[slot:slot+2] = pair
        path[2*(t-42):2*(t-41)] = pair
        if constrained:
            continue
        a, o = (roster == -1).all(axis=0), (roster == 1).all(axis=0)
        b = (pair == -1).sum(axis=0, dtype="u1")
        if t < 51:
            rows[t-48] = b
        if 53 <= t <= 64:
            rows[3] += a
            rows[4] += o
        if t >= 109:
            rows[5] += a
            rows[6] += o
        curve.append([int(a.sum()), int(o.sum()), int(b.sum())])
    return path.T.copy(), rows.T.copy(), np.array(curve)


def hybrids(tapes, value):
    # Form new digits from the two actual paths, without using the packed cuts.
    digits = []
    for path in tapes:
        pairs = (1-path[:, -12:]).astype("i4").reshape(len(path), 6, 2)
        digits.append(3*pairs[:, :, 0]+pairs[:, :, 1])
    codes = [(d @ (9**np.arange(5, -1, -1))) for d in digits]
    x = np.empty((len(tapes[0]), 32), dtype="i8")
    for mask in range(32):
        key = 0
        for age in range(5, 0, -1):
            which = 0 if mask & 2**(age-1) else 1
            key = key*9+digits[which][:, 6-age]
        x[:, mask] = value[key]
    return codes, x.sum(axis=0), np.einsum("ij,ik->jk", x, x)


def verify_interval(row, mu, variance, n, order=False):
    span = 4 if order else 2
    z = log(324000)
    d = span*(sqrt(2*z*(variance/span**2)/n)+7*z/(3*(n-1)))
    if order:
        d += 0.0000020001
    for k, expected in [("estimate", mu), ("variance", variance), ("lower", mu-d), ("upper", mu+d)]:
        check(isclose(row[k], expected, abs_tol=1e-11, rel_tol=0), k)
    return mu-d, mu+d


def orders(cell, n):
    """Recover all path contributions by differencing visited vertices."""
    sums, products = cell["sums"], cell["gram"]
    rows = cell["orders"]
    mean = [0]*32
    bounds = {}

    def verify(key, coeff, denom):
        nonzero = [(i, c) for i, c in enumerate(coeff) if c]
        x = sum(sums[i]*c for i, c in nonzero)
        y = sum(products[i][j]*c*d for i, c in nonzero for j, d in nonzero)
        var = (y-x*x/n)/(denom**2*(n-1))
        bounds[key] = verify_interval(rows[key], x/denom/n, var, n, True)

    for permutation in itertools.permutations(range(1, 6)):
        path = [0]
        for age in permutation:
            path.append(path[-1]+2**(age-1))
        coeff = [0]*32
        for age, sign in ((4, 1), (3, -1)):
            k = permutation.index(age)
            coeff[path[k]] -= sign
            coeff[path[k+1]] += sign
        mean = [u+v for u, v in zip(mean, coeff, strict=True)]
        verify("".join(map(str, permutation)), coeff, 10**6)
    verify("mean", mean, 120*10**6)
    check(rows.keys() == bounds.keys(), "order set")
    return bounds


def recount(rule, cells, raw, n):
    all_rows = [[] for _ in range(15)]
    for i, (key, cell) in enumerate(cells.items()):
        local = key.startswith("0000")
        g = orders(cell, n)
        if not local:
            for j, names in enumerate([["12345", "54321"], ["12435", "53421"],
                                        ["mean"], [k for k in g if k != "mean"]]):
                all_rows[3+j].extend(g[name] for name in names)
        for bg in "PL":
            j = 0 if bg == "P" else 2
            d = raw[i, j].astype("i2")-raw[i, j+1]
            a, b, c, ea, eo, la, lo = d.astype("i8").T
            direct = cell["direct"][bg]
            check(set(direct) == set("B48 B49 B50 E DE L DL".split()), "direct fields")
            for f, sample, den, targets in [
                    ("B48", a, 2, [0]), ("B49", b, 2, [1]), ("B50", c, 2, [2]),
                    ("E", ea-eo, 24, [7, 8, 9]), ("DE", -ea-eo, 12, [10]),
                    ("L", la-lo, 24, [11, 12, 13]), ("DL", -la-lo, 12, [14])]:
                row = direct[f]
                check(int(sample.sum()) == row["total"] and
                      int((sample**2).sum()) == row["squares"], "direct moments")
                y = sample/den
                limits_pair = verify_interval(row, float(y.mean()), float(y.var(ddof=1)), len(y))
                if not local:
                    for k in targets:
                        all_rows[k].append(limits_pair)
    out = {}
    for j, rows in enumerate(all_rows):
        check(len(rows) == {5: 4, 6: 480}.get(j, 8), "claim coverage")
        if j in (0, 1, 8, 12):
            hit, miss = min(a for a, b in rows) >= .01, min(b for a, b in rows) < .01
        elif j == 2:
            hit, miss = max(b for a, b in rows) <= -.01, max(a for a, b in rows) > -.01
        elif j in (9, 10, 13, 14):
            hit = max(max(-a, b) for a, b in rows) <= .01
            miss = max(max(a, -b) for a, b in rows) > .01
        else:
            hit, miss = min(a for a, b in rows) > 0, min(b for a, b in rows) <= 0
        out["L"+str(559+5*j+RULES.index(rule))] = (
            "reproduced" if hit else "refuted" if miss else "stated")
    return out

def audit(rule, root=ROOT, blocks=64, trials=32, size=16384, offset=0):
    def unpack(name, kind):
        with gzip.open(root/f"{rule}-{name}.bin.gz") as f:
            return np.frombuffer(f.read(), kind)

    n, m = size*blocks, size*trials
    doc = json.loads((root/f"{rule}.json").read_text())
    for k, v in dict(rule=rule, seed=91340, offset=offset, size=size, order_worlds=n,
                     direct_worlds=m, overrides=[48, 50], cut=47, end=120).items():
        check(doc[k] == v, k)
    keys = [r+"/"+g for r in ROUTES for g in "AB"]
    check(set(doc["cells"]) == set(keys), "cells")
    cells = {k: doc["cells"][k] for k in keys}
    raw = unpack("outcomes", "u1").reshape(6, 4, m, 7)
    cuts = unpack("cuts", "<u4").reshape(6, 2, n)
    law = unpack("law", "<f8").reshape(3, 59049)
    cutoffs = limits(rule)
    networks, integers = {}, {}
    for j, route in enumerate(ROUTES):
        networks[route] = graph(int(route, 2))
        exposure(networks[route])
        ref = conditional(route, cutoffs)
        check(np.max(np.abs(ref-law[j])) <= 1e-11, "conditional law")
        integers[route] = np.rint(ref*1e6).astype("i8")
        check(np.array_equal(integers[route], np.rint(law[j]*1e6)), "rounding")

    calendar = hashlib.sha256()
    hashes = [{name: hashlib.sha256() for name in "P L PF PS LF LS CPF CPS CLF CLS".split()}
              for _ in keys]
    sums = np.zeros((6, 32), dtype="i8")
    gram = np.zeros((6, 32, 32), dtype="i8")
    curves = np.zeros((6, 4, 73, 3), dtype="i8")
    for block in range(blocks):
        sl = slice(block*size, (block+1)*size)
        idx, u, dates = noise(rule, block+offset, size)
        calendar.update(dates.tobytes())
        for i, key in enumerate(keys):
            route, voter = key.split("/")
            net = networks[route]
            tapes = []
            for bg in "PL":
                roster, path = prefix(net, voter, bg, idx, u, dates, cutoffs)
                hashes[i][bg].update(path.tobytes())
                tapes.append(path)
                if block >= trials:
                    continue
                baseline, fixed = [], []
                for label, sign in [("F", -1), ("S", 1)]:
                    arm = bg+label
                    j = ARMS.index(arm)
                    start = roster.copy()
                    start[2:4], start[4:6] = sign, -sign
                    baseline.append(start.reshape(6, 2, size).sum(axis=0))
                    full, rec, daily = suffix(net, start.copy(), idx, u, cutoffs, False)
                    forced, _, _ = suffix(net, start, idx, u, cutoffs, True)
                    fixed.append(forced)
                    check(np.array_equal(rec, raw[i, j, sl]), "direct counts")
                    curves[i, j] += daily
                    hashes[i][arm].update(full.tobytes())
                    hashes[i]["C"+arm].update(forced.tobytes())
                check(np.array_equal(*baseline), "group totals")
                check(np.array_equal(fixed[0][:, 8:], fixed[1][:, 8:]), "control at 49 and 51")
            codes, x, y = hybrids(tapes, integers[route])
            check(np.array_equal(codes, cuts[i, :, sl]), "cut codes")
            sums[i] += x
            gram[i] += y
    check(calendar.hexdigest() == doc["dates"], "dates")
    with (root/f"{rule}.csv").open() as file:
        rows = csv.reader(file)
        check(next(rows) == "route voter arm tick alternative original new_alternative".split(), "header")
        for i, (key, cell) in enumerate(cells.items()):
            check(cell["paths"] == {a: h.hexdigest() for a, h in hashes[i].items()}, "ballot hashes")
            check(cell["sums"] == sums[i].tolist() and cell["gram"] == gram[i].tolist(), "joint moments")
            for j, arm in enumerate(ARMS):
                totals = dict(zip("B48 B49 B50 EA EO LA LO".split(), raw[i, j].sum(axis=0), strict=True))
                check(cell["counts"][arm] == totals, "cell totals")
                for t, values in enumerate(curves[i, j], 48):
                    check(next(rows) == [*key.split("/"), arm, str(t), *map(str, values)], "daily counts")
        check(next(rows, None) is None, "extra row")
    check(recount(rule, cells, raw, n) == doc["claims"], "decisions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    args = parser.parse_args()
    audit(args.rule)
    print(args.rule, "verified ballots, controls, 32 hybrid values per world, 810 bounds and 15 decisions")
