"""Independent forward audit. Draw behavior and two fallible observations."""

from fractions import Fraction as Q

import numpy as np

from .laws import HIGH, LOW, PAIRS, SHARE, T, cells, check

CASES = ((HIGH, LOW, 0), (T, T, SHARE), (HIGH, LOW, 1), (LOW, LOW, 0))
N = 65536


def forward(pair, case, side):
    seed = [107042, pair, case, side]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    u, v, r = map(float, CASES[case])

    def coin(p):
        return rng.random(N) < p

    state = coin(.5)
    x = state ^ coin(1/3)
    d = state ^ coin(.25 if pair == 0 else .5)
    if side:
        y = np.where(coin(8/17 if pair == 0 else 16/35), d, x ^ coin(1/3))
    else:
        y = d ^ ~coin(np.where(x == d, 6/7, 3/5))
    draw = rng.random(N)
    z = x ^ (draw < u)
    a = x ^ (np.where(coin(r), draw, rng.random(N)) < v)
    counts = np.bincount(4*(z == d)+2*(a == d)+(y == d), minlength=8)
    rule, arm = PAIRS[pair][side], PAIRS[pair][2]
    expected = cells(rule, arm, "ZA", *CASES[case])
    gap = max(abs(Q(int(c), N)-p) for c, p in zip(counts, expected, strict=True))
    check(gap <= Q(15, 1000), ("forward", seed, gap))
    return dict(seed=seed, truth=rule, arm=arm, counts=counts.tolist(),
                exact=list(map(str, expected)), maximum=str(gap))


def audit():
    return [forward(i, j, s) for i in range(2) for j in range(len(CASES)) for s in range(2)]
