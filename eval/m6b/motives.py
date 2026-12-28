"""Q3. Response restrictions, synthetic panels and a counts-only classifier."""

from fractions import Fraction as F
from itertools import product
from math import log

import numpy as np

from .common import BATCH, TRIALS, require, stream

RULES = "MEPLCRF"
PROBES = ("original", "handoff", "guess", "reversal", "cancel", "joint")
PANELS = {"Original": (0,), "Singles": (1, 2, 3, 4), "Joint": (1, 2, 3, 4, 5)}
LISTS = {"Original": (5,), "Singles": (5, 6), "Joint": (6,)}
BUDGETS = ((400, 10), (1600, 10), (4800, 10), (1600, 5))
GRID = list(product(PANELS, BUDGETS, RULES))
# Analyst's fixed templates. Generation below implements the underlying rules separately.
TEMPLATES = {
    "M": (1, 1, 1, 1, 1, 1),
    "E": (1, 1, 1, 1, 0, 0),
    "P": (1, 0, 1, 1, 0, 0),
    "L": (1, 1, 0, 1, 1, 0),
    "C": (1, 0, 1, -1, 0, 0),
    "R": (1, 1, 1, 1, 1, 0),
}


def probabilities(rule, probe):
    """Marginalize the two-stage choice with exact fractions."""
    require(rule in tuple(RULES) and probe in PROBES, "unknown rule or probe")
    reviewed = probe not in ("cancel", "joint")
    reader = reviewed and probe != "handoff"
    informative = probe not in ("guess", "joint")
    fair = F(1, 2)
    q = fair
    if rule in ("M", "F"):
        q = F(2, 7) + F(5, 7)*fair
    elif rule == "E" or (rule == "R" and reviewed):
        if reviewed:
            q = F(9, 9+5)
    elif rule == "P" and reader:
        q = fair + (1-fair)*F(2, 7)
    elif rule in ("L", "R") and informative:
        accuracy = F(9, 14)
        q = fair*accuracy/(fair*accuracy + (1-fair)*(1-accuracy))
    elif rule == "C" and reader:
        q = F(5 if probe == "reversal" else 9, 14)
    return (F(7, 10)*q, F(7, 10)*(1-q), F(3, 10))


def generate(rng, panel, n, strength, rule, batch):
    """Return only (T,O,B) per probe. Observer, rule and strength are never features."""
    probes = PANELS[panel]
    require(n % len(probes) == 0 and strength in (5, 10), "invalid budget or effect")
    cuts = []
    for i in probes:
        true_t = 100*probabilities(rule, PROBES[i])[0]
        threshold = 35+(true_t-35)*strength/10
        require(threshold.denominator == 1, "nonintegral draw threshold")
        cuts.append(int(threshold))
    u = rng.integers(0, 100, (batch, len(probes), n//len(probes)), dtype=np.uint8)
    t = (u < np.array(cuts, dtype=np.uint8)[:, None]).sum(axis=2)
    a = (u < 70).sum(axis=2)
    return np.stack((t, a-t, n//len(probes)-a), axis=2)


def exact_call(counts, templates):
    """Integer weights in twentieths. Equal priors and common abstention factors cancel."""
    weights = []
    for pattern in templates:
        likelihood = 1
        for (t, o, _), s in zip(counts.tolist(), pattern.tolist(), strict=True):
            likelihood *= (7+2*s)**t * (7-2*s)**o
        weights.append(likelihood)
    win = max(weights)
    return weights.index(win) if 20*win >= 19*sum(weights) else len(weights)


def classify(counts, panel, size):
    """Index of a confident call, or size for abstention. No generating label argument."""
    require(size in LISTS[panel] and counts.shape[1:] == (len(PANELS[panel]), 3)
            and np.issubdtype(counts.dtype, np.integer) and (counts >= 0).all(),
            "invalid public record")
    templates = np.array([TEMPLATES[r] for r in RULES[:size]])[:, PANELS[panel]]
    t, o = counts[..., 0], counts[..., 1]
    # Work relative to the fair split. Only two integer sufficient statistics vary.
    favored = t @ (templates == 1).T + o @ (templates == -1).T
    disfavored = o @ (templates == 1).T + t @ (templates == -1).T
    scores = favored*log(9/7) + disfavored*log(5/7)
    probability = 1/np.exp(scores-scores.max(axis=1, keepdims=True)).sum(axis=1)
    calls = np.where(probability >= .95, scores.argmax(axis=1), size)
    for i in np.flatnonzero(abs(probability-.95) <= 1e-10):
        calls[i] = exact_call(counts[i], templates)
    return calls


def simulate(index):
    panel, (n, strength), rule = GRID[index]
    rng = stream(3, index)
    totals = np.zeros((len(PANELS[panel]), 3), dtype=np.int64)
    hist = {size: np.zeros(size+1, dtype=np.int64) for size in LISTS[panel]}
    for _ in range(TRIALS//BATCH):
        counts = generate(rng, panel, n, strength, rule, BATCH)
        totals += counts.sum(axis=0)
        for size, h in hist.items():
            h += np.bincount(classify(counts, panel, size), minlength=size+1)
    require(totals.sum() == TRIALS*n, "probe responses missing")
    rows = []
    for size, h in hist.items():
        require(h.sum() == TRIALS, "missing classifications")
        events = dict(zip((*RULES[:size], "abstain"), h.tolist()))
        events["correct"] = events.get(rule, 0)
        events["wrong"] = TRIALS-events["abstain"]-events["correct"]
        rows.append(dict(index=index, panel=panel, n=n, strength=strength, rule=rule, size=size,
                         outcomes=totals.tolist(), events=events))
    return rows
