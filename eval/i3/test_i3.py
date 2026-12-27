"""Small deterministic examples and independent probability calculations."""

import unittest
from itertools import product
from math import comb, prod

import numpy as np

from eval.c3k.benchmark import vote
from eval.i2.exact import cutoff
from eval.i2.transfer import independent_power

from .__main__ import compare
from .decisions import EPS, crossings, status
from .model import GRID, POLICIES, allocation, outcomes, strata
from .power import rejection


class PartialTests(unittest.TestCase):
    def test_opposite_priorities_and_empty_stratum(self):
        mass = np.array([.1, 0., .3, .4])
        close, strong = (allocation(policy, mass) for policy in ("close", "strong"))
        np.testing.assert_allclose(close[25], [1, 0, 1/3, 0])
        np.testing.assert_allclose(strong[25], [0, 0, 0, 1/2])
        for policy in POLICIES:
            w = allocation(policy, mass)
            np.testing.assert_allclose(w @ mass, GRID*.008)
            self.assertTrue(np.all((w >= 0) & (w <= 1)))
            self.assertTrue(np.all(np.diff(w, axis=0) >= 0))

    def test_delivery_and_sharp_null(self):
        # Half the mass is naturally opposed. Of the rest, half are offered.
        groups = np.zeros((5, 4))
        groups[4] = [.5, .20, .10, .30]
        groups[1] = [.5, .22, .08, .40]
        weights = np.array([[0, .5, 0, 0]])
        for delivery in (0, 50, 100):
            offered, yes, no = outcomes(groups, weights, delivery)
            d = delivery/100
            self.assertAlmostEqual(offered[0], .25)
            self.assertAlmostEqual(yes[0], .20+d*.11+(1-d)*.10)
            self.assertAlmostEqual(no[0], .10+d*.04+(1-d)*.10)
        # An unresponsive voter may be biased and may abstain.
        groups[:, 1:3] = groups[:, 3, None]/2
        for delivery in (0, 50, 100):
            _, yes, no = outcomes(groups, weights, delivery)
            np.testing.assert_allclose(yes, no)

    def test_routing_preserves_sign_and_blank_fallback(self):
        # At ages 5,4,3,2,1 the pairs are (+,-),(-,0),(0,0),(0,+),(+,0).
        # For 1100, B reads B5, B4, A2 and A1. For 0011, A5, A4, B2 and B1.
        code = int('27431', 9)  # newest pair is the least significant digit
        mass = np.zeros(9**5)
        mass[code] = 1
        for route, h, default in (("1100", -1, 1), ("0011", 1, 0)):
            group = strata("R", route, mass)
            self.assertEqual(group[abs(h), 0], 1)
            self.assertEqual(group[4, 0], 0)
            plus, minus = (vote("R", x, -1) for x in (h+1, h-1))
            expected = [1, (plus[0]+minus[2])/2, (plus[2]+minus[0])/2,
                        1-vote("R", h+default, -1)[1]]
            np.testing.assert_allclose(group[abs(h)], expected)

    def test_every_conditional_boundary(self):
        # Update the integer null tail using only Pascal's identity.
        tail = 0
        self.assertEqual(cutoff(0), 1)
        for m in range(1, 1025):
            k = cutoff(m)
            edge = comb(m-1, k-1)
            if k == cutoff(m-1):
                tail = 2*tail+edge
            else:
                self.assertEqual(k, cutoff(m-1)+1)
                tail = 2*tail-edge
            self.assertTrue(0 <= 20*tail <= 2**m)
            self.assertGreater(20*(tail+comb(m, k-1)), 2**m)

    def test_enumerate_small_trials(self):
        for n in (4, 5, 8):
            prob = [.25, .45, .30]  # zero, match, miss
            expected = 0.
            for trial in product(range(3), repeat=n):
                m, k = n-trial.count(0), trial.count(1)
                if 20*sum(comb(m, j) for j in range(k, m+1)) <= 2**m:
                    expected += prod(prob[i] for i in trial)
            self.assertAlmostEqual(rejection(n, .75, .6)[0], expected, places=12)

    def test_power_on_synthetic_rates(self):
        info = np.array([.001, .07, .40, .92])
        q = np.array([.5, .61, .48, .85])
        for n in (12, 71, 512, 1024):
            expected = [independent_power(n, p, r) for p, r in zip(info, q, strict=True)]
            np.testing.assert_allclose(rejection(n, info, q), expected, atol=1e-10, rtol=0)

    def test_crossings_are_not_assumed_monotone(self):
        self.assertEqual(crossings([.6, .9, .75, .92, .98]), (1, 3))
        self.assertEqual(crossings([.9, .7]), (0, None))
        self.assertEqual(crossings([.8, .8+EPS/2]), (None, None))
        self.assertEqual(status(-.01, -.01, 2*EPS), "stated")
        self.assertEqual(status(-.03, -.01, 2*EPS), "refuted")
        self.assertEqual(status(.81, .8, EPS), "reproduced")

    def test_archive_keeps_decisions_exact(self):
        saved = "worst,status\n0.8123450000,reproduced\n"
        compare("test.csv", saved, saved.replace("50000", "50001"))
        for other in (saved.replace("50000", "50002"), saved.replace("reproduced", "stated")):
            with self.assertRaises(ValueError):
                compare("test.csv", saved, other)
