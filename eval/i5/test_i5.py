"""Small ordered-record checks independent of the cumulative count algorithm."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import prod

from eval.i4.laws import law

from .audit import likelihoods
from .exact import Calls, balanced, boundaries, recover
from .laws import (ERRORS, OVERLAP, PAIRS, algebra, disagreement, measured, table)
from .study import designs


def exhaustive(pair, m, error, assumed, missing=0):
    """Sum over ordered records, retaining both display signs and public-only rows."""
    a, b, arm = pair
    obs = list(product((0, 1), repeat=3))
    public = list(product((0, 1), repeat=2))
    truth = [measured(r, arm, error) for r in (a, b)]
    score = [measured(r, arm, assumed) for r in (a, b)]
    public_laws = [law(r, arm) for r in (a, b)]
    totals = [[Q(0)]*5 for _ in (a, b)]
    for bundle in product(*([obs]*m+[public]*missing)):
        def weight(laws, i):
            return (prod(laws[i][k] for k in bundle[:m]) *
                    prod(public_laws[i][k] for k in bundle[m:]))
        x, y = weight(score, 0), weight(score, 1)
        forced = Q(1, 2) if x == y else int(x > y)
        call = 2 if x >= 19*y else 3 if y >= 19*x else 4
        for side, row in enumerate(totals):
            mass = weight(truth, side)
            row[0] += mass*forced
            row[1] += mass*(1-forced)
            row[call] += mass
    return tuple(Calls(*row) for row in totals)


class TestEvidence(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(set(designs())), 86)
        self.assertEqual(len({k[:4] for k in designs()}), 84)

    def test_channel(self):
        for a, b, arm in PAIRS:
            for r in (a, b):
                self.assertEqual(measured(r, arm, 0), law(r, arm, "cue"))
                for (z, d, y), p in measured(r, arm, Q(1, 2)).items():
                    self.assertEqual(p, law(r, arm)[d, y]/2)
                with self.assertRaises(ValueError):
                    measured(r, arm, Q(-1, 10))

    def test_unknown_error(self):
        self.assertTrue(all(algebra()))
        self.assertEqual(measured("S", "C", OVERLAP), measured("GS", "C", 0))
        self.assertNotEqual(measured("L", "B", OVERLAP), measured("GL", "B", 0))
        self.assertEqual(disagreement("S", "C", OVERLAP), Q(184, 729))
        self.assertEqual(disagreement("GS", "C", 0), 0)

    def test_direct_bundles(self):
        for pair in PAIRS:
            for e in (Q(0), Q(1, 10), OVERLAP, Q(1, 2)):
                for assumed in (e, Q(0)):
                    self.assertEqual(recover(pair, 3, e, assumed),
                                     exhaustive(pair, 3, e, assumed))
                    self.assertEqual(recover(pair, 2, e, assumed),
                                     exhaustive(pair, 2, e, assumed, missing=1))

    def test_decision_boundaries(self):
        # Explicitly test the inclusive thresholds with one record, and a tie
        # when a second record contributes the opposite likelihood ratio.
        ratios = [Q(19), Q(1, 19), Q(1, 19), Q(19)]
        self.assertEqual(list(boundaries(1, 0, ratios)), [(1, 1, False, 1)])
        self.assertEqual(list(boundaries(2, 0, ratios)), [(1, 1, True, 2)])
        self.assertEqual(list(boundaries(1, 1, ratios)), [(0, 0, False, 0), (1, 1, False, 1)])

    def test_missing_and_uninformative(self):
        for pair in PAIRS:
            for m, e in ((0, Q(0)), (7, Q(1, 2))):
                rows = recover(pair, m, e, e)
                self.assertEqual(balanced(rows), Q(1, 2))
                for i, r in enumerate(rows):
                    self.assertEqual(r.unresolved, 1)
                    self.assertIsNone(r.among_calls(i))
            with self.assertRaises(ValueError):
                recover(pair, 513, Q(0), Q(0))

    def test_conditional_denominator(self):
        row = Calls(Q(1, 2), Q(1, 2), Q(1, 10), Q(3, 10), Q(6, 10))
        self.assertEqual(row.among_calls(0), Q(3, 4))
        self.assertEqual(row.among_calls(1), Q(1, 4))

    def test_audit_ratios(self):
        for i, (a, b, arm) in enumerate(PAIRS):
            for e in (*ERRORS, OVERLAP):
                x, y = table(a, arm, e), table(b, arm, e)
                self.assertEqual(likelihoods(i, e), [p/q for p, q in zip(x, y, strict=True)])
