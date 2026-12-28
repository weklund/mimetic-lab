"""Independent post-run reconstruction. No imports from the M6d implementation."""

from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction as F
from itertools import product
import json
from math import lcm
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
ORDER = tuple("".join(t) for t in product("TOB", repeat=3))


def reconstruct(rule, private, visibility, reminder, record, menu, arm):
    """Construct joint probabilities from flows into each (X,Y) rather than paths."""
    public = visibility == "public"
    hold = reminder == "hold"
    challenged = record == "strong"
    u = F(10 if public else private, 100) if arm == "shown" and rule != "N" else F()
    # Probability of a persistent response. Both exact alternatives are
    # reduced here to their marginal probabilities without override draws.
    retention = {"N": 0, "F": 0, "L": 0, "M": 1, "I": 1, "D": int(public and hold),
                 "S": int(public and hold), "P": F(1, (1 if public else 2)*(1 if hold else 2))}[rule]
    h = F(2 if rule in "FMI" else 1 if rule == "P" else 0, 5)
    ordinary = F(3, 20)
    baseline = F(1, 20) if menu == "open" else F()
    answer = {}
    for x, p in zip("TOB", (F(35, 100)+u, F(35, 100)-u, F(3, 10)), strict=True):
        # 40% redraw, so 14%, 14% and 12% of each X group fill the columns.
        sticky = (p-u if x == "T" else p)*F(3, 5)
        induced = u*F(3, 5) if x == "T" else F()
        unaided_t = p*F(14, 100)+(sticky if x == "T" else 0)
        unaided_o = p*F(14, 100)+(sticky if x == "O" else 0)
        low, high = (F(1, 5), F(4, 5)) if challenged else (1, 1)
        surviving = induced*retention*high
        other_surviving = induced*(1-retention)*low
        t = unaided_t*low+surviving+other_surviving
        paid = unaided_t*low*ordinary+surviving/2
        paid += other_surviving*(F(1, 2) if rule == "L" else ordinary)
        retracted = induced-surviving-other_surviving
        o = unaided_o+(unaided_t*(1-low)+retracted)/4
        b = p-t-o
        extra = retracted*h if menu == "open" else F()
        for y, mass, target, alternative in (
                ("T", t, paid, t*baseline), ("O", o, o*baseline+extra/4, o*ordinary),
                ("B", b, b*baseline+3*extra/4, b*baseline)):
            answer[x+y+"T"] = target
            answer[x+y+"O"] = alternative
            answer[x+y+"B"] = mass-target-alternative
    return [answer[key] for key in ORDER]


def verify_laws():
    seen = set()
    with (ROOT/"histories.csv").open() as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in ("rule", "private_pct", "visibility", "reminder",
                                         "record", "menu", "arm"))
            expected = reconstruct(key[0], int(key[1]), *key[2:])
            if key in seen or expected != [F(row[h]) for h in ORDER]:
                raise ValueError(f"history mismatch {key}")
            seen.add(key)
    if len(seen) != 768:
        raise ValueError("incomplete archive")
    return len(seen)


def independently_score(hist, private, n):
    """Use direct history proportions and plug-in variances of influence scores."""
    p = hist/n
    x, y, z = (np.array([int(h[i] == "T") for h in ORDER]) for i in range(3))
    w = np.array([int(h == "TBT")-int(h == "TBO") for h in ORDER])

    def stats(values, a):
        prob = p[:, a:a+2]
        means = (prob*values).sum(axis=2)
        centered = values-means[:, :, None]
        return means[:, 1]-means[:, 0], (prob*centered**2).sum(axis=(1, 2))/n

    def call(pair):
        d, var = pair
        return (var > 0) & (d > 1.96*np.sqrt(var))

    def diff(left, right, factor=1):
        return call((factor*left[0]-right[0], factor**2*left[1]+right[1]))

    ax, bx = stats(x, 0)[0], stats(x, 4)[0]
    a, b = stats(y, 0), stats(y, 4)
    action, opened = stats(z, 0), stats(z, 6)
    va = stats(bx[:, None, None]*y-b[0][:, None, None]*x, 0)[1]
    vb = stats(a[0][:, None, None]*x-ax[:, None, None]*y, 4)[1]
    ry, rz = diff(a, stats(y, 2)), diff(action, stats(z, 2))
    # A tied initial count is nonpositive. Compare whole counts before division
    # so that summing rounded history proportions cannot change that decision.
    initial = (hist*x).sum(axis=2)
    weak = (initial[:, 1] <= initial[:, 0]) | (initial[:, 5] <= initial[:, 4])
    tests = dict(release_y=ry, release_z=rz, release_both=ry & rz, raw_y=diff(a, b),
                 raw_z=diff(action, stats(z, 4)), known=diff(a, b, private/10),
                 adjusted=call((a[0]*bx-b[0]*ax, va+vb)), weak=weak,
                 limited_z=call(action), open_z=call(opened), both_z=call(action) & call(opened),
                 open_w=call(stats(w, 6)))
    return {k: int(v.sum()) for k, v in tests.items()}


def replay(item):
    pos, row = item
    i, j = divmod(pos, 4)
    rule = "NFLDMP"[i]
    private = 5 if j == 3 else 10
    n = (400, 1600, 6400, 6400)[j]
    cases = [("public", "hold", "limited"), ("public", "release", "limited"),
             ("private", "hold", "limited"), ("public", "hold", "open")]
    probabilities = [reconstruct(rule, private, v, r, "strong", menu, arm)
                     for v, r, menu in cases for arm in ("hidden", "shown")]
    scale = lcm(*(p.denominator for probs in probabilities for p in probs))
    cuts = [np.cumsum([int(p*scale) for p in probs]) for probs in probabilities]
    thresholds = np.arange(scale)
    labels = [np.searchsorted(c, thresholds, side="right").astype(np.uint8) for c in cuts]
    rng = np.random.default_rng([106640, i, j])
    hist = np.empty((8192, 8, 27), dtype=np.int64)
    for start in range(0, 8192, 32):
        u = rng.integers(scale, size=(32, 8, n), dtype=np.uint32)
        for k in range(8):
            outcomes = labels[k][u[:, k]]
            hist[start:start+32, k] = [np.bincount(obs, minlength=27) for obs in outcomes]
    label = f"{rule} {8*n} private {private}"
    if row["scale"] != scale or row["histories"] != hist.sum(axis=0).tolist():
        raise ValueError(f"history reconstruction differs at {label}")
    calls = independently_score(hist, private, n)
    if row["events"] != calls:
        changed = [k for k in calls if calls[k] != row["events"].get(k)]
        raise ValueError(f"events differ at {label} {changed}")
    return len(row["events"])


def main():
    print("Exact history laws verified", verify_laws())
    records = [json.loads(s) for s in (ROOT/"counts.jsonl").read_text().splitlines()]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(replay, enumerate(records)))
    if len(results) != 24 or sum(results) != 288:
        raise ValueError("wrong number of streams")
    print("Verified 24 series, all aggregate history counts and 288 event counts")


if __name__ == "__main__":
    main()
