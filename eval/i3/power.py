"""Calculate many rejection probabilities without sampling or interpolating."""

from functools import cache
from math import comb, log

import numpy as np

from eval.i2.exact import cutoff, require
from eval.i2.transfer import independent_power


@cache
def boundaries(n):
    m = np.arange(1, n+1)
    k = np.array([cutoff(i) for i in range(n+1)])
    move = np.diff(k)
    require(np.isin(move, [0, 1]).all(), "unexpected critical value increment")
    # Boundary mass at k_m-1 in m-1 trials. Zero if all matches still fail.
    edge = np.array([log(comb(i-1, k[i]-1)) if k[i] <= i else -np.inf
                     for i in range(1, n+1)])
    outer = np.array([log(comb(n, i)) for i in range(1, n+1)])
    return m, k[1:], move, edge, outer


def rejection(n, info, agreement):
    """Mix tails over M. The columns run from M=1 through N, omitting zero.

    Adding the m-th match trial either adds the old boundary mass times q
    (unchanged cutoff) or removes it times 1-q (cutoff advanced by one).
    Only interior probabilities occur in the registered settings.
    """
    p = np.atleast_1d(info)[:, None]
    q = np.atleast_1d(agreement)[:, None]
    require(np.all((p > 0) & (p < 1) & (q > 0) & (q < 1)), "interior rates")
    m, k, move, edge, outer = boundaries(n)
    weights = np.exp(outer + m*np.log(p) + (n-m)*np.log1p(-p))
    pmf = np.exp(edge + (k-1)*np.log(q) + (m-k)*np.log1p(-q))
    tails = np.cumsum((q-move)*pmf, axis=1)
    require(tails.min() >= -1e-10 and tails.max() <= 1+1e-10, "conditional tail")
    return (weights*tails).sum(axis=1)


def checked(n, info, agreement, checkpoints):
    power = rejection(n, info, agreement)
    sham = rejection(n, info, .5)
    require(sham.max() <= .05+1e-8, "sham bound")
    for i in checkpoints:
        for q, value in ((agreement[i], power[i]), (.5, sham[i])):
            other = independent_power(n, info[i], q)
            require(abs(value-other) < 1e-9, (n, i, value, other))
    return power, sham
