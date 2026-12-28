"""Assignment contrasts. Leading dimensions can index independent repetitions."""

from functools import cache
from math import cos, pi, sin, sqrt, tan
from statistics import NormalDist

import numpy as np

from .design import ARMS, OUTCOMES, require

WEIGHTS = {"private": (-1, 1, 0, 0), "visible": (0, 0, -1, 1), "gap": (1, -1, -1, 1)}
Z95 = NormalDist().inv_cdf(.975)


@cache
def critical(df, level):
    """Central Student interval via t = sqrt(df) tan(angle), density ∝ cos^(df-1)."""
    require(df >= 1 and 0 < level < 1, "invalid reference distribution")

    def integral(angle):
        m = df - 1
        s, c = sin(angle), cos(angle)
        v = s if m % 2 else angle
        for i in range(2 + m % 2, m + 1, 2):
            v = ((i - 1)*v + s*c**(i - 1))/i
        return v

    left, right = 0., pi/2
    goal = level*integral(right)
    for _ in range(60):
        mid = (left + right)/2
        if integral(mid) < goal:
            left = mid
        else:
            right = mid
    return sqrt(df)*tan((left + right)/2)


def contrast(target, missing, per_cell, name, level=.95):
    """Block extrema, randomized denominator and studentized envelope."""
    w = np.asarray(WEIGHTS[name])
    limit = int(w.clip(min=0).sum())
    blocks = target.shape[-2]
    observed = (target*w).sum(axis=-1)
    q = critical(blocks - 1, level)

    def endpoint(sign):
        # Signed counts remain integral until the last division.
        x = observed + sign*missing[..., w == sign].sum(axis=-1)
        mean = x.mean(axis=-1)/per_cell
        se = x.std(axis=-1, ddof=1)/(per_cell*sqrt(blocks))
        end = np.where(se == 0, sign*limit, mean + sign*q*se)
        return mean, np.clip(end, -limit, limit)

    minimum, lower = endpoint(-1)
    maximum, upper = endpoint(1)
    return minimum, maximum, lower, upper


def naive(target, missing, per_cell):
    """Intentionally ignore blocking and discard missing ballots for comparison."""
    n = per_cell*target.shape[-2] - missing.sum(axis=-2)
    p = target.sum(axis=-2)/np.maximum(n, 1)
    avg = (p*WEIGHTS["gap"]).sum(axis=-1)
    half = Z95*np.sqrt((p*(1-p)/np.maximum(n, 1)).sum(axis=-1))
    valid = (n > 0).all(axis=-1)
    return valid, avg, avg-half, avg+half


def interval_summary(result):
    a, b, lo, hi = map(float, result)
    return dict(point=a if a == b else None, minimum=a, maximum=b, lower95=lo, upper95=hi,
                direction="positive" if lo > 0 else "negative" if hi < 0 else "unresolved")


def analyze(cells, failures):
    """Aggregate an audited single run, with randomized outcome shares per arm."""
    require(cells.ndim == 4 and cells.shape[1:] == (2, 4, 5) and len(cells) >= 2,
            "expected block × source × arm × outcome counts")
    require(np.issubdtype(cells.dtype, np.integer) and (cells >= 0).all(), "invalid counts")
    size = cells.sum(axis=-1)
    m = int(size[0, 0, 0])
    require(m in (2, 4, 8) and (size == m).all(), "invalid cell quotas")
    total = len(cells)*2*m
    require(failures.shape == (4,) and np.issubdtype(failures.dtype, np.integer)
            and (failures >= 0).all() and (failures <= total).all()
            and not failures[::2].any(), "invalid display failures")
    pooled = cells.sum(axis=1, dtype=np.int64)
    target = pooled[..., 0]
    missing = pooled[..., 3:].sum(axis=-1)
    effects = {name: interval_summary(contrast(target, missing, 2*m, name)) for name in WEIGHTS}
    _, _, lo, hi = contrast(target, missing, 2*m, "private", .90)
    valid, avg, lower, upper = naive(target, missing, 2*m)
    arms = {}
    for j, counts in enumerate(pooled.sum(axis=0)):
        arms[ARMS[j]] = dict(assigned=total, failures=int(failures[j]),
                             missing=int(counts[3:].sum()),
                             counts=dict(zip(OUTCOMES, counts.tolist())),
                             shares=dict(zip(OUTCOMES, (counts/total).tolist())))
    return dict(blocks=len(cells), arms=arms, effects=effects,
                private90=[float(lo), float(hi)], equivalent=bool(lo > -.05 and hi < .05),
                naive=interval_summary((avg, avg, lower, upper)) if valid else None)
