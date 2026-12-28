"""Integer categorical draws, then blinded inference under two error models."""

from fractions import Fraction as Q
from functools import cache
from itertools import accumulate, product
from math import lcm, log

import numpy as np

from .laws import H, PAIRS, R, cells, check

TRIALS = 32768
BLOCK = 1024
TOL = 1e-9
ANALYSTS = ("independent", "flexible")
GRID = tuple(product(R, H, H))


def categorical(rng, probabilities, groups, trials):
    """Exact common-denominator buckets. Zero masses have empty intervals."""
    denom = lcm(*(p.denominator for p in probabilities))
    edges = np.array([int(p*denom) for p in accumulate(probabilities)], dtype=np.int64)
    check(edges[-1] == denom and min(probabilities) >= 0, "categorical support")
    draws = rng.integers(denom, size=(trials, groups), dtype=np.int64)
    indices = np.searchsorted(edges, draws, side="right")
    k = len(edges)
    indices += (np.arange(trials)*k)[:, None]
    return np.bincount(indices.ravel(), minlength=trials*k).reshape(trials, k)


@cache
def models(pair, view):
    a, b, arm = PAIRS[pair]
    p = np.array([cells(rule, arm, view, u, v, r)
                  for rule in (a, b) for r, u, v in GRID], dtype=np.float64)
    # At r=1 some combinations are impossible. Handle observed zeros separately.
    zero = p == 0
    return np.log(np.where(zero, 1., p)), zero.astype(float)


def infer(pair, strata):
    """Accept only the arm, observation layouts and observed counts."""
    scores = 0
    for view, counts in strata:
        logs, zero = models(pair, view)
        terms = np.einsum("ij,bj->bi", logs, counts, optimize=False)
        if zero.any():
            terms[np.einsum("ij,bj->bi", zero, counts, optimize=False) > 0] = -np.inf
        scores = scores + terms
    scores = scores.reshape(-1, 2, len(GRID))
    for analyst, n in zip(ANALYSTS, (len(H)**2, len(GRID)), strict=True):
        # r = 0 is the first block. Common uniform weights cancel in each ratio.
        subset = scores[:, :, :n]
        peak = subset.max(axis=2)
        total = np.exp(subset-peak[:, :, None]).sum(axis=2)
        evidence = peak + np.log(total)
        check(np.isfinite(evidence).all(), "likelihood support")
        yield analyst, evidence[:, 0]-evidence[:, 1]


def decisions(odds):
    """Half-units of primary credit and two disjoint confident-call counts."""
    return (int((odds >= -TOL).sum() + (odds > TOL).sum()),
            int((odds >= log(19)-TOL).sum()), int((odds <= -log(19)+TOL).sum()))


def simulate(task):
    pair, index, design, side = task
    seed = [107041, pair, index, side]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
    rule, arm = PAIRS[pair][side], PAIRS[pair][2]
    strata = [(view, cells(rule, arm, view, *design[3:]), n) for view, n in design.strata()]
    totals = {name: np.zeros(3, dtype=np.int64) for name in ANALYSTS}
    # Finish all strata in order for each block of consecutive trials.
    for start in range(0, TRIALS, BLOCK):
        size = min(BLOCK, TRIALS-start)
        batch = [(view, categorical(rng, probs, n, size)) for view, probs, n in strata]
        for name, odds in infer(pair, batch):
            totals[name] += decisions(odds)
    out = []
    for name, row in totals.items():
        forced, primary, copier = map(int, row)
        check(0 <= forced <= 2*TRIALS and 0 <= primary+copier <= TRIALS, "decisions")
        out.append(dict(seed=seed, analyst=name, force_primary=forced, call_primary=primary,
                        call_copier=copier))
    return out


def rates(row):
    side = row["seed"][-1]
    forced = Q(row["force_primary"], 2*TRIALS)
    primary = Q(row["call_primary"], TRIALS)
    copier = Q(row["call_copier"], TRIALS)
    issued = primary+copier
    wrong = primary if side else copier
    return dict(force_primary=forced, correct=1-forced if side else forced, call_primary=primary,
                call_copier=copier, coverage=issued, abstain=1-issued, wrong=wrong,
                among_calls=wrong/issued if issued else None, margin=issued/10-wrong)
