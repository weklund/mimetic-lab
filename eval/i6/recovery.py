"""A blinded Bayesian comparison. The fitting functions receive no true rates."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import log

import numpy as np

from .laws import E, H, PAIRS, cells, check, marginal

TRIALS = 65536
BLOCK = 4096
ROOT = 106041
TOL = 1e-9
GRID = tuple(product(H, E))
RATES = np.array([float(marginal(h, e)) for h, e in GRID])
ANALYSTS = ("independent", "shared")


@cache
def log_models(pair, k, audited):
    a, b, arm = PAIRS[pair]
    table = [cells(rule, arm, k, audited, h, e)
             for rule in (a, b) for h, e in GRID]
    x = np.asarray(table, dtype=np.float64)
    check(np.all(x > 0), "positive fitting support")
    return np.log(x)


def infer(pair, k, strata):
    """Sum log likelihoods across strata *before* integrating global rates."""
    scores = sum(np.einsum("ij,bj->bi", log_models(pair, k, audited), counts,
                           optimize=False) for audited, counts in strata)
    scores = scores.reshape(-1, 2, len(GRID))
    for name, size in zip(ANALYSTS, (len(E), len(GRID)), strict=True):
        # First block of the grid fixes h = 0. Both rules have the same prior.
        terms = scores[:, :, :size]
        peak = terms.max(axis=2)
        weights = np.exp(terms-peak[:, :, None])
        total = weights.sum(axis=2)
        evidence = peak+np.log(total)
        odds = evidence[:, 0]-evidence[:, 1]
        mean_by_rule = (weights*RATES[:size]).sum(axis=2)/total
        rule_weights = np.exp(evidence-evidence.max(axis=1)[:, None])
        estimate = (mean_by_rule*rule_weights).sum(axis=1)/rule_weights.sum(axis=1)
        yield name, odds, estimate


def decisions(odds):
    # Forced choice in half units. Selective labels use inclusive cutoffs.
    return ((odds >= -TOL).astype(np.int64) + (odds > TOL),
            odds >= log(19)-TOL, odds <= -log(19)+TOL)


def sample(pair, index, design, side):
    rng = np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([ROOT, pair, index, side])))
    a, b, arm = PAIRS[pair]
    result = []
    for audit, n in design.strata():
        probabilities = cells((a, b)[side], arm, design.k, audit, design.h, design.e)
        result.append((audit, rng.multinomial(n, np.array(probabilities, float), size=TRIALS)))
    return result


def recover(pair, index, design, side):
    draws = sample(pair, index, design, side)
    totals = {name: np.zeros(4, dtype=np.int64) for name in ANALYSTS}
    u = marginal(design.h, design.e)
    for start in range(0, TRIALS, BLOCK):
        subset = [(audit, counts[start:start+BLOCK]) for audit, counts in draws]
        for name, odds, estimate in infer(pair, design.k, subset):
            forced, primary, copier = decisions(odds)
            ok = np.abs(estimate-float(u)) <= .03+TOL
            totals[name] += [forced.sum(), primary.sum(), copier.sum(), ok.sum()]
    for name, values in totals.items():
        forced, primary, copier, calibrated = map(int, values)
        issued = primary+copier
        check(0 <= issued <= TRIALS and 0 <= forced <= 2*TRIALS, "decisions")
        yield name, dict(force_primary=Q(forced, 2*TRIALS), force_copier=1-Q(forced, 2*TRIALS),
                         call_primary=Q(primary, TRIALS), call_copier=Q(copier, TRIALS),
                         abstain=1-Q(issued, TRIALS), within=Q(calibrated, TRIALS),
                         wrong_among_calls=Q((copier, primary)[side], issued) if issued else None)
