"""Post-run cross-checks on three original streams, with no fitted-model imports."""

from math import exp, lgamma, log, pi, sqrt

import numpy as np


def quantile(df, level):
    """Invert the t density by Simpson integration over [0, t]."""
    factor = exp(lgamma((df+1)/2)-lgamma(df/2))/sqrt(df*pi)
    x = np.linspace(0, 1, 2049)
    lo, hi = 0., 5.
    for _ in range(48):
        t = (lo+hi)/2
        f = factor*(1+(x*t)**2/df)**(-(df+1)/2)
        area = (f[0]+f[-1]+4*f[1::2].sum()+2*f[2:-1:2].sum())*t/(3*2048)
        if 2*area < level:
            lo = t
        else:
            hi = t
    return (lo+hi)/2


def adverse_counts():
    """L798. Complete the missing ballots directly from intervals on the draw axis."""
    rng = np.random.Generator(np.random.PCG64([106620, 1, 1]))
    q = quantile(149, .95)
    calls = [0, 0]
    for _ in range(128):
        u = rng.integers(0, 80000, (128, 150, 32), dtype=np.uint32)
        ph, ps, vh, vs = [u[:, :, np.arange(32)//4 % 4 == a] for a in range(4)]
        hidden = ((ph >= 840) & (ph < 28000)).sum(axis=2) - (vh < 29560).sum(axis=2)
        # PS counts every skip as agreement. VS counts only retained matches.
        for i, (upper, lower) in enumerate(((28390, 270), (30190, 2070))):
            x = hidden + ((vs >= lower) & (vs < 36000)).sum(axis=2) - (ps < upper).sum(axis=2)
            s = x.sum(axis=1)
            v = 150*(x*x).sum(axis=1)-s*s
            calls[i] += int(((s > 0) & (v > 0) & (149*s*s > q*q*v)).sum())
    return calls


def salience():
    """L805. Estimate net support and conditional shares from separate arm totals."""
    rng = np.random.Generator(np.random.PCG64([106620, 2, 19]))
    cut_s, cut_q = quantile(399, .95), quantile(399, .975)
    signed = conditional = 0
    for _ in range(128):
        u = rng.integers(0, 1000, (128, 400, 32), dtype=np.uint16)
        net = np.zeros((128, 400))
        variation = np.zeros_like(net)
        gap = np.zeros(128)
        for arm, (t, a, sign) in enumerate(((350, 700, 1), (455, 700, -1),
                                             (350, 700, -1), (585, 900, 1))):
            draws = u[:, :, np.arange(32)//4 % 4 == arm]
            target, any_name = (draws < t).sum(axis=2), (draws < a).sum(axis=2)
            net += sign*(2*target-any_name)
            ratio = target.mean(axis=1)/any_name.mean(axis=1)
            gap += sign*ratio
            variation += sign*(target-ratio[:, None]*any_name)/any_name.mean(axis=1)[:, None]
        sd = net.std(axis=1, ddof=1)
        signed += int(((sd > 0) & (20*net.mean(axis=1) > cut_s*sd)).sum())
        sd = variation.std(axis=1, ddof=1)
        conditional += int(((sd > 0) & (20*gap > cut_q*sd)).sum())
    return [signed, conditional]


def focal_calls():
    """L813. Compare each other model's likelihood directly to M on focal ballots."""
    rng = np.random.Generator(np.random.PCG64([106620, 3, 76]))
    calls = 0
    for _ in range(128):
        u = rng.integers(0, 100, (128, 5, 960), dtype=np.uint8)
        t = (u < 45).sum(axis=2)
        o = ((u >= 45) & (u < 70)).sum(axis=2)
        h, g, _, c, j = (t*log(35/45) + o*log(35/25)).T
        reverse = (t[:, 2]-o[:, 2])*log(25/45)
        ratios = [c+j, h+c+j, g+j, h+c+j+reverse, j]
        calls += int((np.exp(ratios).sum(axis=0) <= 1/19).sum())
    return calls


def cross_check(rows):
    def events(question, index, **conditions):
        match, = [r for r in rows if (r["question"], r["index"]) == (question, index)
                  and all(r[k] == v for k, v in conditions.items())]
        return match["events"]

    s = events(2, 19)
    reference = [events(1, 1, half_points=6, pattern=k)["positive"] for k in ("inflate", "attenuate")]
    reference += [s["S_positive"], s["q_positive"], events(3, 76)["M"]]
    observed = adverse_counts() + salience() + [focal_calls()]
    if observed != reference:
        raise ValueError(f"independent cross-check {observed} disagrees with {reference}")
    return observed
