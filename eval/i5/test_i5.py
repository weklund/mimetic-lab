"""Independent ordered-record and count checks for the recovery algorithm."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import comb, lcm, prod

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


def reference_cells(arm, error, primary):
    """Derive (report agrees, vote agrees) from the I4 conditional rates."""
    if arm == "B":
        confirm, copy = Q(7, 12), Q(8, 17)
    else:
        assert arm == "C"
        confirm, copy = Q(1, 2), Q(16, 35)
    cells = [Q(0)]*4
    for x, prior in enumerate((1-confirm, confirm)):
        # x indicates that the cue agrees with the display.
        match = (Q(3, 5), Q(6, 7))[x] if primary else copy+(1-copy)*Q(1+x, 3)
        report = 1-error if x else error
        for z, p in enumerate((1-report, report)):
            cells[2*z] += prior*p*(1-match)
            cells[2*z+1] += prior*p*match
    return cells


def by_counts(arm, n, error, assumed):
    """Sum all four-cell count patterns directly, without cumulative cutoffs."""
    laws = [reference_cells(arm, e, primary)
            for e in (assumed, error) for primary in (True, False)]
    # A common denominator keeps both likelihood comparisons and masses exact.
    den = lcm(*(p.denominator for cells in laws for p in cells))
    powers = [[[int(den*p)**k for k in range(n+1)] for p in cells] for cells in laws]
    totals = [[0]*5 for _ in range(2)]
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                d = n-a-b-c
                left, right, true_left, true_right = (
                    u[a]*v[b]*w[c]*z[d] for u, v, w, z in powers)
                ways = comb(n, a)*comb(n-a, b)*comb(n-a-b, c)
                # Forced credits in halves, including ties. A report may
                # produce no selective call even when forced choice is unique.
                credit = 1 if left == right else 2*int(left > right)
                call = 2 if left >= 19*right else 3 if right >= 19*left else 4
                for row, weight in zip(totals, (true_left, true_right), strict=True):
                    mass = ways*weight
                    row[0] += credit*mass
                    row[1] += (2-credit)*mass
                    row[call] += 2*mass
    scale = 2*den**n
    return tuple(Calls(*(Q(x, scale) for x in row)) for row in totals)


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

    def test_exact_count_patterns(self):
        for n in (6, 10, 48):
            for pair in PAIRS:
                for error in (Q(0), Q(1, 10), OVERLAP, Q(1, 5), Q(1, 2)):
                    for assumed in sorted({Q(0), error, Q(1, 10)}):
                        with self.subTest(n=n, arm=pair[2], error=error, assumed=assumed):
                            expected = by_counts(pair[2], n, error, assumed)
                            self.assertEqual(recover(pair, n, error, assumed), expected)
                            for row in expected:
                                if n == 48 and assumed < Q(1, 2):
                                    self.assertGreater(row.call_primary, 0)
                                    self.assertGreater(row.call_copier, 0)
                                    self.assertGreater(row.unresolved, 0)
                                else:
                                    self.assertEqual(row.unresolved, 1)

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
