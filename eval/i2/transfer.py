"""Integrate C3p through 78 and test one age-one display to the next B voter."""

from functools import cache
from math import comb, log

import numpy as np

from eval.c3k.benchmark import PAIRS, transition, vote
from eval.c3m.benchmark import advance, after_thirty

from .exact import N, cutoff, require

RESPONSES = "UWRVT"
ROUTES = ("1100", "0011")
ARMS = ("PAR", "PBR", "LAR", "LBR")
DESIGNS = ("natural", "assigned")


@cache
def coefficients(n):
    """Log multinomial weights for the rejection region, columns Z, K, M-K."""
    rows, log_coef = [], []
    for m in range(n+1):
        outer = comb(n, m)
        for k in range(cutoff(m), m+1):
            rows.append((n-m, k, m-k))
            log_coef.append(log(outer*comb(m, k)))
    return np.asarray(rows, dtype=float).reshape(-1, 3), np.asarray(log_coef)


def power(n, info, agreement):
    if info == 0 or agreement == 0:
        return 0.
    rows, coeff = coefficients(n)
    probs = np.array([1-info, info*agreement, info*(1-agreement)])
    require(probs.min() >= 0, (info, agreement))
    # Handle degenerate categories without taking log(0).
    ok = (rows[:, probs == 0] == 0).all(axis=1)
    logp = np.log(np.where(probs > 0, probs, 1))
    return float(np.exp(coeff[ok]+np.einsum("ij,j->i", rows[ok], logp)).sum())


def independent_power(n, info, agreement):
    """Bernoulli convolution, mixing the conditional tails over the possible M."""
    def step(pmf, p):
        return np.convolve(pmf, [1-p, p])
    counts, matches = np.ones(1), np.ones(1)
    tails = [0.]
    for m in range(1, n+1):
        counts = step(counts, info)
        matches = step(matches, agreement)
        tails.append(matches[cutoff(m):].sum())
    return float(counts @ tails)


def panels(route):
    """Keep the older three inputs and mark natural opposite-sign pairs."""
    codes = np.arange(len(PAIRS)**5)
    latest = PAIRS[codes % 9]
    opposed = latest[:, 0]*latest[:, 1] == -1
    other = sum(PAIRS[(codes//9**(age-1)) % 9, 1-int(cross)]
                for age, cross in zip((2, 4, 5), route[1:], strict=True))
    return other, opposed


def rates(rule, mass, panel, natural):
    other, opposed = panel
    eligible = opposed if natural else np.ones_like(opposed)
    by_lead = np.bincount(other[eligible]+3, weights=mass[eligible], minlength=7)
    yes, no = 0., 0.
    for lead, weight in enumerate(by_lead, -3):
        for sign in (-1, 1):
            response = vote(rule, lead+sign, -1)
            yes += weight*response[1-sign]/2
            no += weight*response[1+sign]/2
    eligible_rate = float(by_lead.sum())
    info = float(yes+no)
    require(0 < info <= eligible_rate <= 1+1e-10, (rule, info, eligible_rate))
    return eligible_rate, info, float(yes/info)


def transfer():
    results = {}
    for rule in RESPONSES:
        for route in ROUTES:
            kernel = transition(rule, route)
            panel = panels(route)
            for arm in ARMS:
                mass, _ = after_thirty(kernel, arm)
                for _ in range(30, 78):
                    mass = advance(mass, kernel)
                require(abs(mass.sum()-1) < 1e-11 and mass.min() >= 0, "state mass")
                for design in DESIGNS:
                    key = (rule, route, arm, design)
                    elig, info, q = rates(rule, mass, panel, design == "natural")
                    row = dict(eligible=elig, informative=info, agreement=q)
                    for label, match in (("power", q), ("sham", .5)):
                        value = power(N, info, match)
                        error = abs(value-independent_power(N, info, match))
                        require(error < 1e-9, (key, label, error))
                        require(-1e-10 <= value <= 1+1e-10, (key, label, value))
                        if label == "sham":
                            require(value <= .05+1e-8, (key, value))
                        row[label] = value
                        row[label+"_error"] = error
                    results[key] = row
    return results
