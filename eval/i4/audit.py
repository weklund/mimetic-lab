"""Simulate cue, partner and ballot directly. Never draw archived cell counts."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from math import lcm

import numpy as np

from .exact import paired_weights
from .laws import ARMS, DESIGNS, PAIRS, PRIMARY, RULES, joint, require

BUNDLES = 16384
RECORDS = 65536
BLOCK = 256


def stream(stage, *ids):
    seed = np.random.SeedSequence([98417, stage, *ids])
    return np.random.Generator(np.random.PCG64(seed))


def generate(rng, rule, arm, shape, visible=True, half=False):
    """Independent Bernoulli construction. L and S use conditional odds."""
    def coin(p):
        return rng.random(shape) < p

    t = coin(.5)
    x = t ^ coin(1/3)
    d = t ^ coin(.25 if arm in "AB" else .5)
    fallback = x ^ coin(1/3)
    if not visible:
        y = fallback
    elif rule in ("I", "GL", "GS"):
        rate = {"I": [8/17]*4, "GL": [8/17, 8/17, 0, 0],
                "GS": [8/17, 0, 16/35, 0]}[rule][ARMS.index(arm)]
        y = np.where(coin(rate), d, fallback)
    elif (rule == "L" and arm in "AB") or (rule == "S" and arm in "AC"):
        # Odds for D are 6:1 if the two signs agree, 3:2 if they conflict.
        y = d ^ ~coin(np.where(x == d, 6/7, 3/5))
    else:
        y = fallback
    if half:
        y = np.where(coin(.5), y, fallback)
    return t, x, d, y


@cache
def scores(arm, n):
    """Independent public likelihoods from conditional probabilities, no multiplicities."""
    xd = Q(7, 12) if arm in "AB" else Q(1, 2)
    base = (1+xd)/3
    tilt = xd*Q(6, 7)+(1-xd)*Q(3, 5)
    q = [(8+9*base)/17, tilt if arm in "AB" else base, tilt if arm in "AC" else base]
    scale = lcm(*(v.denominator for v in q))
    a = [int(scale*v) for v in q]
    return [tuple(v**k*(scale-v)**(n-k) for v in a) for k in range(n+1)]


def classify_counts(design, n, counts):
    """Inputs are assigned arms and match counts only. Return sixths then calls."""
    likelihood = [1, 1, 1]
    for arm, k in zip(design, counts, strict=True):
        for i, term in enumerate(scores(arm, n//len(design))[k]):
            likelihood[i] *= term
    top = max(likelihood)
    share = 6//likelihood.count(top)
    forced = [share if value == top else 0 for value in likelihood]
    selective = [int(20*value >= 19*sum(likelihood)) for value in likelihood]
    return forced+selective+[1-sum(selective)]


def trials(rule, design, n, half):
    rng = stream(1, PRIMARY.index(rule), DESIGNS.index(design), n, int(half))
    histogram = Counter()
    # Sort by assigned arm before drawing i.i.d. groups. A random permutation
    # of group positions cannot change any of the recorded counts.
    for _ in range(BUNDLES//BLOCK):
        counts = []
        for arm in design:
            _, _, d, y = generate(rng, rule, arm, (BLOCK, n//len(design)), half=half)
            counts.append((y == d).sum(axis=1).tolist())
        histogram.update(zip(*counts, strict=True))
    result = [0]*7
    for obs, weight in histogram.items():
        for i, value in enumerate(classify_counts(design, n, obs)):
            result[i] += weight*value
    require(sum(result[:3]) == 6*BUNDLES and sum(result[3:]) == BUNDLES, "bundle count")
    return result


def augmented(pair_index, view):
    """Direct full likelihood for each observed table. Return credits in halves."""
    a, b, arm = PAIRS[pair_index]
    _, left, right = paired_weights(a, b, arm, view)
    result = []
    for side, rule in enumerate((a, b)):
        rng = stream(2, pair_index, int(view == "cue"), side)
        credits = 0
        for _ in range(BUNDLES//BLOCK):
            t, x, d, y = generate(rng, rule, arm, (BLOCK, 256))
            code = 2*((t if view == "state" else x) == d) + (y == d)
            counts = [(code == i).sum(axis=1).tolist() for i in range(4)]
            for obs in zip(*counts, strict=True):
                lval = rval = 1
                for u, v, k in zip(left, right, obs, strict=True):
                    lval *= u**k
                    rval *= v**k
                credits += 1 if lval == rval else 2*int((lval > rval) == (side == 0))
        result.append(credits)
    return result


def audit(curves, paired):
    counts = {}
    gaps = []

    def record(key, data, rates, expected):
        require(key not in counts, key)
        counts[key] = data
        for value, target in zip(rates, expected, strict=True):
            gap = abs(value-float(target))
            require(gap <= .025, (key, value, float(target)))
            gaps.append(gap)

    for i, rule in enumerate(RULES):
        for j, arm in enumerate(ARMS):
            for shown in (0, 1):
                t, x, d, y = generate(stream(0, i, j, shown), rule, arm, RECORDS, shown)
                hist = np.bincount(8*t+4*x+2*d+y, minlength=16)
                record(f"joint/{rule}/{arm}/{shown}", hist.tolist(), hist/RECORDS,
                       joint(rule, arm, bool(shown)).values())

    for (design, n), results in curves.items():
        for label, calls in results.items():
            half = label.startswith("half-")
            if not half and n not in (128, 512):
                continue
            data = trials(label[-1], design, n, half)
            rates = [x/(6*BUNDLES) for x in data[:3]]+[x/BUNDLES for x in data[3:]]
            record(f"public/{design}/{n}/{label}", data, rates, calls.forced+calls.selective)

    for i, (a, _, _) in enumerate(PAIRS):
        for view in ("state", "cue"):
            data = augmented(i, view)
            record(f"pair/{a}/{view}", data, [sum(data)/(4*BUNDLES)], [paired[a, view, 256]])
    require(len(gaps) == 917, len(gaps))
    return dict(comparisons=len(gaps), maximum=round(max(gaps), 10), counts=counts)
