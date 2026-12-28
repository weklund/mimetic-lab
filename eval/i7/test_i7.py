"""Tests independent of the registered streams, including rational posteriors."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import exp, log, prod

import numpy as np

from .laws import (BUDGETS, H, HIGH, LOW, R, SHARE, T, Design, cells, designs,
                   exact, full, single)
from .recovery import ANALYSTS, TRIALS, categorical, decisions, infer, rates
from .study import RADIUS, accuracy, joint, matched, score, verdicts


def reference(pair, side, z, a, y, u, v, r):
    """Condition on agreement with D. Build the common-draw branch by intervals."""
    prior, copy = ((Q(7, 12), Q(8, 17)), (Q(1, 2), Q(16, 35)))[pair]
    total = 0
    for x in (0, 1):
        p = copy+(1-copy)*Q(1+x, 3) if side else (Q(3, 5), Q(6, 7))[x]
        lo, hi, independent = 0, 1, 1
        for b, rate in ((z, u), (a, v)):
            if b is None:
                continue
            if b == x:
                lo = max(lo, rate)
                independent *= 1-rate
            else:
                hi = min(hi, rate)
                independent *= rate
        prob = r*max(0, hi-lo)+(1-r)*independent
        total += (prior if x else 1-prior)*(p if y else 1-p)*prob
    return total


def rational(pair, obs, sharing):
    weights = [Q(0), Q(0)]
    for side, u, v, r in product((0, 1), H, H, sharing):
        weights[side] += prod(reference(pair, side, z, a, y, u, v, r)**n for z, a, y, n in obs)
    return log(float(weights[0]/weights[1]))


class TestVerification(unittest.TestCase):
    def test_registration(self):
        plans = designs()
        self.assertEqual(len(plans), 60)
        self.assertEqual(len(set(plans)), 60)
        self.assertEqual(plans[0], Design(256, 64, 0, HIGH, LOW))
        self.assertEqual(plans[-1], Design(2048, 2048, 2048, LOW, LOW, 1))
        for d in plans:
            self.assertIn(d.u, H)
            self.assertIn(d.v, H)
            self.assertIn(d.r, R)
            self.assertEqual(sum(n for _, n in d.strata()), d.z+d.a-d.p)
        for z, a in BUDGETS:
            self.assertEqual({d.p for d in plans if (d.z, d.a) == (z, a)}, {0, a//4, a//2, a})
        self.assertLess(2*10000*exp(-2*TRIALS*float(RADIUS)**2), .01)

    def test_channels(self):
        self.assertEqual(len(exact()["grid"]), 500)
        s = full("S", "C", T, T, 0)
        gs = full("GS", "C", LOW, LOW, 0)
        self.assertEqual(single(s, 0), single(gs, 0))
        self.assertNotEqual(s, gs)
        self.assertEqual(full("S", "C", T, T, SHARE), gs)
        self.assertNotEqual(single(full("L", "B", T, T, 0), 0),
                            single(full("GL", "B", LOW, LOW, 0), 0))
        for r in R:
            for side, rule in enumerate(("S", "GS")):
                expected = tuple(reference(1, side, z, a, y, HIGH, LOW, r)
                                 for z, a, y in product((0, 1), repeat=3))
                self.assertEqual(cells(rule, "C", "ZA", HIGH, LOW, r), expected)

    def test_posterior(self):
        # Zero support at r=1, mixed strata, repeated cells and disjoint samples.
        for pair, obs in product((0, 1), (
                [(1, 0, 1, 2), (0, 1, 0, 3), (None, 1, 0, 1), (0, None, 1, 1)],
                [(1, None, 0, 4), (None, 1, 1, 2)],
                [(0, 0, 0, 1), (1, 1, 1, 6)],
                [(1, 0, 0, 10), (0, 1, 1, 48)])):
            strata = []
            for view in ("Z", "A", "ZA"):
                vec = np.zeros((1, 2**(len(view)+1)), dtype=np.int64)
                for z, a, y, n in obs:
                    if ("Z" in view) == (z is not None) and ("A" in view) == (a is not None):
                        bits = [b for b in (z, a, y) if b is not None]
                        vec[0, int("".join(map(str, bits)), 2)] += n
                if vec.sum():
                    strata.append((view, vec))
            for name, odds in infer(pair, strata):
                expected = rational(pair, obs, R if name == "flexible" else (0,))
                self.assertAlmostEqual(odds[0], expected, places=11)

    def test_integer_draws(self):
        class AllBuckets:
            def integers(self, high, size, dtype):
                return np.arange(high, dtype=dtype).reshape(size)

        masses = (Q(0), Q(1, 6), Q(1, 3), Q(0), Q(1, 2), Q(0))
        out = categorical(AllBuckets(), masses, 3, 2)
        self.assertEqual(out.tolist(), [[0, 1, 2, 0, 0, 0], [0, 0, 0, 0, 3, 0]])

    def test_scoring(self):
        self.assertEqual(decisions(np.array([-log(19), -1., 0., 1., log(19)])), (5, 1, 1))
        def row(side, calls, wrong):
            return rates(dict(seed=[0, 0, 0, side], force_primary=2*TRIALS*(1-side),
                              call_primary=wrong if side else calls-wrong,
                              call_copier=calls-wrong if side else wrong))
        silent = row(0, 0, 0)
        self.assertIsNone(silent["among_calls"])
        good = row(1, TRIALS, 0)
        self.assertEqual(score(joint([silent, good]), 0), "refuted")
        self.assertEqual(score(joint([row(0, TRIALS, TRIALS//4), good]), 0), "refuted")
        self.assertEqual(score(joint([row(0, TRIALS, 0), good]), 0), "reproduced")
        self.assertEqual(score(RADIUS, 0), "reproduced")
        self.assertEqual(score(-RADIUS, 0), "stated")

    def test_truth_pairing_and_claims(self):
        mock = {}
        for arm, d, name in product("BC", designs(), ANALYSTS):
            mock[arm, d, name] = [dict(correct=d.u, coverage=Q(1), margin=LOW,
                                       call_copier=d.r if name == "independent" else LOW,
                                       abstain=1-d.r) for _ in range(2)]
        pair = matched(mock, "C", 2048, 2048, 2048, "independent", SHARE)
        self.assertEqual(accuracy(pair), (T+LOW)/2)
        self.assertEqual([r["call_copier"] for r in pair], [SHARE, 0])
        rows = verdicts(mock)
        self.assertEqual([r["claim"] for r in rows], [f"L{i}" for i in range(755, 774)])
        self.assertEqual([r["value"] for r in rows[-6:]], [SHARE, SHARE, SHARE-LOW, SHARE-LOW, 1-SHARE, T])


if __name__ == "__main__":
    unittest.main()
