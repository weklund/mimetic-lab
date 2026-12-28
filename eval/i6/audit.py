"""Forward draws of actual bits, independent of the count-law generator."""

from fractions import Fraction as Q

import numpy as np

from .laws import FIFTH, OVERLAP, PAIRS, TENTH, cells, check
from .recovery import TRIALS

CASES = ((TENTH, TENTH, 5, False), (OVERLAP, Q(7, 95), 2, False),
         (FIFTH, TENTH, 1, True))


def forward(pair, case, side):
    seed = [106042, pair, case, side]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    h, e, k, audit = CASES[case]

    def coin(p):
        return rng.random(TRIALS) < p

    state = coin(.5)
    x = state ^ coin(1/3)
    d = state ^ coin(.25 if pair == 0 else .5)
    r = x ^ coin(float(h))
    repeat = r[:, None] ^ (rng.random((TRIALS, k)) < float(e))
    if side:
        y = np.where(coin(8/17 if pair == 0 else 16/35), d, x ^ coin(1/3))
    else:
        y = d ^ ~coin(np.where(x == d, 6/7, 3/5))
    j = (repeat == d[:, None]).sum(axis=1)
    if audit:
        j += (k+1)*(x == d)
    counts = np.bincount(2*j+(y == d), minlength=(4 if audit else 2)*(k+1))
    rule, arm = PAIRS[pair][side], PAIRS[pair][2]
    exact = cells(rule, arm, k, audit, h, e)
    gap = max(abs(Q(int(c), TRIALS)-p) for c, p in zip(counts, exact, strict=True))
    check(gap <= Q(15, 1000), ("forward", seed, gap))
    return dict(seed=seed, arm=arm, truth=rule, h=str(h), e=str(e), k=k, audit=audit,
                counts=counts.tolist(), exact=list(map(str, exact)), maximum=str(gap))


def audit():
    return [forward(i, j, s) for i in range(2) for j in range(len(CASES)) for s in range(2)]
