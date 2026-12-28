"""Forward audit using raw signals and a separate, direct likelihood scorer."""

from collections import Counter
from fractions import Fraction as Q
from math import prod

import numpy as np

from .laws import OVERLAP, PAIRS, require

TRIALS = 16384
BLOCK = 256
CONDITIONS = ((384, Q(1, 20)), (512, Q(1, 10)), (512, Q(1, 5)), (512, Q(1, 2)))


def draw(pair, side, m, rng):
    """Measure the first m after exchangeable assignment. No truth in the output."""
    shape = BLOCK, 512

    def coin(p):
        return rng.random(shape) < p

    reliable = pair == 0
    t = coin(.5)
    x = t ^ coin(1/3)
    d = t ^ coin(.25 if reliable else .5)
    if side == 0:
        y = d ^ ~coin(np.where(x == d, 6/7, 3/5))
    else:
        y = np.where(coin(8/17 if reliable else 16/35), d, x ^ coin(1/3))
    return x[:, :m], d[:, :m], y[:, :m]


def counts(pair, condition, side, m, error):
    seed = np.random.SeedSequence([98517, pair, condition, side])
    rng = np.random.Generator(np.random.PCG64(seed))
    histogram = Counter()
    for _ in range(TRIALS//BLOCK):
        x, d, y = draw(pair, side, m, rng)
        z = x ^ (rng.random(x.shape) < float(error))
        cells = 2*(z == d)+(y == d)
        histogram.update(zip(*[(cells == i).sum(axis=1).tolist() for i in range(4)],
                             strict=True))
    return histogram


def likelihoods(pair, assumed):
    """Build the four ratios from agreement probabilities alone."""
    same = Q(7, 12) if pair == 0 else Q(1, 2)
    copy = Q(8, 17) if pair == 0 else Q(16, 35)
    cells = []
    for z in (0, 1):
        for y in (0, 1):
            primary = copier = Q(0)
            for x, prior in enumerate((1-same, same)):
                weight = prior*(1-assumed if z == x else assumed)
                p = Q(6, 7) if x else Q(3, 5)
                q = copy + (1-copy)*Q(1+x, 3)
                primary += weight*(p if y else 1-p)
                copier += weight*(q if y else 1-q)
            cells.append(primary/copier)
    return cells


def score(histogram, ratios, n):
    """Full products, forced credits in halves and selective counts in units."""
    powers = [[[x**i for i in range(n+1)] for x in terms]
              for terms in ([r.numerator for r in ratios], [r.denominator for r in ratios])]
    result = [0]*5
    for pattern, count in histogram.items():
        a, b = (prod(p[k] for p, k in zip(row, pattern, strict=True)) for row in powers)
        result[0] += count*((a > b)+(a >= b))
        result[1] += count*((a < b)+(a <= b))
        result[2 if a >= 19*b else 3 if b >= 19*a else 4] += count
    require(sum(result[:2]) == 2*TRIALS and sum(result[2:]) == TRIALS, "audit totals")
    return result


def audit(curves):
    rows, gaps = [], []
    for i, (a, b, arm) in enumerate(PAIRS):
        settings = CONDITIONS if i == 0 else (*CONDITIONS, (512, OVERLAP))
        for j, (m, e) in enumerate(settings):
            for side, truth in enumerate((a, b)):
                histogram = counts(i, j, side, m, e)
                for assumed in ((e, Q(0)) if m == 512 else (e,)):
                    values = score(histogram, likelihoods(i, assumed), m)
                    expected = curves[arm, m, e, assumed][side]
                    rates = [Q(x, TRIALS*(2 if k < 2 else 1)) for k, x in enumerate(values)]
                    gaps.extend(abs(x-y) for x, y in zip(rates, expected, strict=True))
                    rows.append(dict(stream=[98517, i, j, side], arm=arm, truth=truth,
                                     measured=m, error=e, assumed=assumed, counts=values))
    require(len(gaps) == 160 and max(gaps) <= Q(1, 40), ("audit", len(gaps), float(max(gaps))))
    return dict(trials=TRIALS, rows=rows, comparisons=len(gaps), maximum=float(max(gaps)))
