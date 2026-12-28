"""Independent rational likelihoods and checks of the registered comparisons."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import comb, exp, log, prod

import numpy as np

from .laws import (BUDGET, E, FIFTH, H, MATCHED, OVERLAP, PAIRS, TENTH,
                   Design, cells, collapse, designs, marginal, ordered)
from .recovery import ANALYSTS, TRIALS, decisions, infer
from .study import RADIUS, metrics, score


def reference(pair, side, k, audit, j, y, h, e):
    """Derive one cell from conditional voter rates, with both hidden flips."""
    prior, copy = ((Q(7, 12), Q(8, 17)), (Q(1, 2), Q(16, 35)))[pair]
    result = Q(0)
    for x, r in product((0, 1), repeat=2):
        if audit is not None and x != audit:
            continue
        match = (Q(3, 5), Q(6, 7))[x] if not side else copy+(1-copy)*Q(1+x, 3)
        confirm = 1-e if r else e
        result += ((prior if x else 1-prior)*(match if y else 1-match)
                   * (1-h if x == r else h)*comb(k, j)*confirm**j*(1-confirm)**(k-j))
    return result


def direct(pair, k, reports, hs):
    """Average products, preserving the shared nuisance draw across all groups."""
    weights = [Q(0), Q(0)]
    mean = Q(0)
    for side, h, e in product((0, 1), hs, E):
        w = prod(reference(pair, side, k, a, j, y, h, e)**n for a, j, y, n in reports)
        weights[side] += w
        mean += (h+e-2*h*e)*w
    return weights[0]/weights[1], mean/sum(weights)


class TestRepetition(unittest.TestCase):
    def test_registration(self):
        g = designs()
        self.assertEqual(len(g), 75)
        self.assertEqual(g[:2], (Design(0, E[0]), Design(0, E[0], k=2)))
        self.assertEqual(len(set(g)), len(g))
        self.assertEqual(len(BUDGET), 6)
        for h, plan in product(H, BUDGET):
            d = Design(h, TENTH, *plan)
            self.assertIn(d, g)
            self.assertEqual(d.m*d.k+4*d.audits, 512)
            self.assertEqual(sum(n for _, n in d.strata()), d.m)
        self.assertTrue(all(d.e in E and 0 <= d.audits <= d.m <= 512 for d in g))
        self.assertLess(2*6000*exp(-2*TRIALS*float(RADIUS)**2), .01)

    def test_ordered_and_matched(self):
        for a, b, arm in PAIRS:
            for rule, (h, e) in product((a, b), MATCHED):
                self.assertEqual(marginal(h, e), FIFTH)
                self.assertEqual(cells(rule, arm, 1, False, h, e),
                                 cells(rule, arm, 1, False, 0, FIFTH))
                for k, audit in product(range(4), (False, True)):
                    masses = ordered(rule, arm, k, h, e, audit)
                    self.assertEqual(cells(rule, arm, k, audit, h, e), collapse(masses, k, audit))

    def test_witness_and_direct_reading(self):
        for k, e in product((0, 1, 2, 5, 9), E):
            s = cells("S", "C", k, False, OVERLAP, e)
            self.assertEqual(s, cells("GS", "C", k, False, 0, e))
            self.assertNotEqual(cells("S", "C", k, True, OVERLAP, e),
                                cells("GS", "C", k, True, 0, e))
        self.assertNotEqual(cells("S", "C", 2, False, 0, OVERLAP),
                            cells("GS", "C", 2, False, 0, 0))

    def test_marginal_likelihood(self):
        # Cover mixed audited/unaudited samples, many reports per cue and
        # nontrivial posterior odds where integrating before multiplying fails.
        cases = [(0, [(0, 0, 1, 2), (1, 0, 0, 1)]),
                 (1, [(0, 1, 0, 2), (1, 0, 1, 3), (None, 0, 0, 4)]),
                 (2, [(None, 1, 0, 3), (None, 2, 1, 7), (None, 0, 1, 48)]),
                 (9, [(None, 3, 0, 8), (None, 8, 1, 10)])]
        for pair, (k, reports) in product((0, 1), cases):
            strata = []
            for audit in (True, False):
                v = np.zeros((1, (4 if audit else 2)*(k+1)), dtype=int)
                for a, j, y, count in reports:
                    if (a is not None) == audit:
                        v[0, 2*((a or 0)*(k+1)+j)+y] += count
                if v.sum():
                    strata.append((audit, v))
            for name, odds, estimate in infer(pair, k, strata):
                ratio, mean = direct(pair, k, reports, H if name == "shared" else (Q(0),))
                self.assertAlmostEqual(float(odds[0]), log(float(ratio)), places=11)
                self.assertAlmostEqual(float(estimate[0]), float(mean), places=11)

    def test_thresholds(self):
        f, p, c = decisions(np.array([-log(19), -1.0, 0, 1.0, log(19)]))
        self.assertEqual(f.tolist(), [0, 0, 1, 2, 2])
        self.assertEqual(p.tolist(), [False]*4+[True])
        self.assertEqual(c.tolist(), [True]+[False]*4)
        self.assertEqual(score(1+RADIUS, 1, RADIUS), "reproduced")
        self.assertEqual(score(1-RADIUS, 1, RADIUS), "stated")
        self.assertEqual(score(1-2*RADIUS, 1, RADIUS), "refuted")

    def test_claim_direction_and_denominators(self):
        mock = {}
        for d, analyst in product(designs(), ANALYSTS):
            acc = Q(d.m+2*d.audits, 1024)
            primary = dict(force_primary=acc, within=Q(9, 10),
                           call_copier=d.h+Q(d.k, 100)+Q(analyst == "independent", 10))
            copier = dict(force_copier=acc, within=Q(4, 5), call_copier=Q(1))
            mock["C", d, analyst] = (primary, copier)
        self.assertEqual(tuple(metrics(mock, "C")),
                         (Q(4, 5), Q(1, 2), Q(1, 2), Q(1, 2), Q(8, 100),
                          OVERLAP, TENTH, Q(1, 4), -Q(1, 8)))


if __name__ == "__main__":
    unittest.main()
