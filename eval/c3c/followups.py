"""Three post-review C3c diagnostics. Only the original primary setting is used."""

import argparse
from decimal import Decimal as D, localcontext
from functools import lru_cache
from itertools import product
import json
from pathlib import Path

import numpy as np

from eval.feasibility import contrast_bounds
from .audit import INDEX, step
from .design import LABELS, PATHS
from .direct import STALL, transition

ROOT = Path(__file__).parent
RULES = ("O", *LABELS)
SIDES = (1, -1)


@lru_cache(None)
def emission(rule, lead, h, side):
    k = abs(lead)
    values = dict(O=0, U=2, W=D("1.6").sqrt()*D(k).sqrt(),
                  R=4*k/D(30).sqrt(), V=4*k*k/D(354).sqrt(),
                  T=D(8).sqrt() if k >= 3 else 0)
    bias = values[rule]*((lead > 0)-(lead < 0))

    def vote(signal):
        z = D(2)**((D(signal)+bias)/2)
        return (z if side == 1 else 1/z)/(z+1/z+2)
    return (2*vote(h)+vote(-h))/3


def sweep(rule, panel, h, side, n):
    probability = D(1)
    for _ in range(n):
        probability *= emission(rule, sum(panel), h, side)
        panel = panel[1:]+(side,)
    return probability


def summarize():
    direct = json.loads((ROOT / "direct.json").read_text())
    opening = (0, 0, 0, 1)
    start = INDEX[opening]
    eligible = [tuple(map(int, p)) for p in PATHS[STALL.any(axis=0)]]
    if set(eligible) != {x for x in INDEX if max(x.count(s) for s in SIDES) <= 2}:
        raise ValueError("feasible panels changed")
    states = list(product(SIDES, eligible))
    probabilities, weights, sweeps = {}, {}, {}
    for rule in RULES:
        block = transition(rule, "rms", 1.)
        check = np.stack([np.linalg.matrix_power(step(rule, "rms", 1., h), 4)
                          for h in SIDES])
        np.testing.assert_allclose(block, check, rtol=0, atol=1e-14)
        # Preserve the shared H across the first, second and last blocks.
        mass = [.5*((m[start, :, None]*m)*STALL).sum(axis=0) for m in block]
        distribution = np.array([mass[SIDES.index(h)][INDEX[p]] for h, p in states])
        row = direct[f"rms.1.0.{rule}"][1]
        np.testing.assert_allclose(distribution.sum(), row["false_start"], atol=1e-13, rtol=0)
        weights[rule] = distribution/distribution.sum()
        chances = []
        for h, p in states:
            ends = [sweep(rule, p, h, s, 4) for s in SIDES]
            original = [block[SIDES.index(h), INDEX[p], INDEX[(s,)*4]] for s in SIDES]
            np.testing.assert_allclose(list(map(float, ends)), original, atol=1e-14, rtol=0)
            chances.append(100*sum(ends))
        probabilities[rule] = chances
        sweeps[rule] = {}
        for n in (4, 8, 12):
            both = []
            for s in SIDES:
                value = 50*sum(sweep(rule, opening, h, s, n) for h in SIDES)
                dest = INDEX[(s,)*4]
                orig = 50*sum(m[start, dest]*m[dest, dest]**(n//4-1) for m in block)
                np.testing.assert_allclose(float(value), orig, atol=1e-12, rtol=0)
                both.append(value)
            sweeps[rule][str(n)] = dict(A=both[0], C=both[1], either=sum(both))

    bounds, matched = {}, {}
    for rule, values in probabilities.items():
        bounds[rule] = dict(minimum=min(values), maximum=max(values))
        diff = [x-y for x, y in zip(values, probabilities["R"])]
        fixed = {r: round(float(w @ np.array(values, dtype=float)), 10)
                 for r, w in weights.items()}
        np.testing.assert_allclose(fixed[rule], 100*direct[f"rms.1.0.{rule}"][1]["conditional"],
                                   atol=1e-9, rtol=0)
        matched[rule] = dict(weighted_by=fixed, beats_R=sum(d > 0 for d in diff),
                             min_difference=min(diff), max_difference=max(diff))
    tests = {r: contrast_bounds(probabilities[r], probabilities["R"], D(5))
             for r in ("V", "T")}
    detail = [dict(H=h, panel=panel, finish={r: probabilities[r][i] for r in RULES},
                   R_weight=round(float(weights["R"][i]), 12))
              for i, (h, panel) in enumerate(states)]
    return dict(units="percent or percentage points, weights in fractions",
                bounds=bounds, L120=tests, sweeps=sweeps, matched=matched, states=detail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with localcontext() as ctx:
        ctx.prec = 55
        emission.cache_clear()
        result = json.dumps(summarize(), default=lambda d: round(float(d), 12),
                            indent=2, allow_nan=False)
    if args.check:
        if json.loads(result) != json.loads((ROOT / "followups.json").read_text()):
            raise ValueError("C3c diagnostics changed")
        print("Verified ceilings, sweeps and all 126 matched post-stall states")
    else:
        print(result)


if __name__ == "__main__":
    main()
