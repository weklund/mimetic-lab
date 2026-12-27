"""Small-budget audits use raw ordered paths, without multinomial reduction."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import comb, prod

import numpy as np

from eval.i1.exact import law, three

from .audit import classify
from .exact import (N, PATHS, RULES, categories, curve, cutoff, decision,
                    exact_power, probability, trial_probabilities)
from .transfer import independent_power, panels, power


class RecoveryTests(unittest.TestCase):
    def test_i1_records(self):
        data = three()["paths"]
        for x in PATHS:
            row = data["".join(map(str, x))]
            for r, key in zip("CJHS", ("copy", "shared", "fixed", "shuffled"), strict=True):
                self.assertEqual(probability(r, x), row[key])
            self.assertEqual(probability("C", x), probability("D", x))
        self.assertEqual(sum(probability("W", x) for x in PATHS), 1)
        self.assertEqual(curve(tuple(categories("C")), 1)[1].forced_c/2 +
                         (1-curve(tuple(categories("J")), 1)[1].forced_c)/2, Q(29, 54))

    def test_direct_bundles(self):
        for r in RULES:
            expected = [Q(0)]*4
            for paths in product(PATHS, repeat=3):
                p, q, w = (prod(probability(rule, x) for x in paths) for rule in ("C", "J", r))
                expected[0] += w*(1 if p > q else 0 if p < q else Q(1, 2))
                expected[1 if p >= 19*q else 2 if q >= 19*p else 3] += w
            self.assertEqual(list(curve(tuple(categories(r)), 3)[3]), expected)

    def test_locked_rule_on_every_256_group_composition(self):
        # A compression-independent check of the ballot scorer including ties.
        idx = np.arange(256)
        for m in range(257):
            a = np.zeros((m+1, 256), dtype=bool)
            b = np.broadcast_to(idx < m, a.shape)
            c = idx < np.arange(m+1)[:, None]
            # Check one composition per call. Batch totals can hide swapped decisions.
            for j in range(m+1):
                forced, selective = decision(m, j)
                for tie in (False, True):
                    actual = classify(a[j:j+1], b[j:j+1], c[j:j+1], np.array([tie]))
                    expected = [forced == 2 or (tie and forced == 1),
                                selective == 0, selective == 1, selective == 2]
                    self.assertEqual(actual.tolist(), expected, (m, j, tie))

    def test_tallies(self):
        for k in range(4):
            p, q = (sum(probability(r, x) for x in PATHS if sum(x) == k) for r in "CJ")
            self.assertEqual(p, q)

    def test_displays_from_tickets(self):
        probs = [Q(0)]*3
        for source in (0, 1):
            for x, p in law((0, 1, 1 << source)).items():
                a, b, c = (x >> i & 1 for i in range(3))
                probs[0 if a == b else 1 if c == (a, b)[source] else 2] += p/2
        self.assertEqual(tuple(probs), trial_probabilities("C"))

    def test_null_bound_and_maximal_rejection_region(self):
        for m in range(N+1):
            k = cutoff(m)
            tail = sum(comb(m, i) for i in range(k, m+1))
            self.assertLessEqual(20*tail, 2**m)
            self.assertGreater(20*(tail+comb(m, k-1)), 2**m)
        self.assertEqual((cutoff(0), cutoff(4), cutoff(5)), (1, 5, 5))

    def test_aggregation(self):
        for r in RULES:
            zero, yes, no = trial_probabilities(r)
            for n in (4, 11, 32):
                exact = exact_power((zero, yes, no), n)
                for f in (power, independent_power):
                    self.assertAlmostEqual(f(n, float(1-zero), float(yes/(1-zero))),
                                           float(exact), places=12)
        self.assertEqual(power(512, 0, .5), 0)
        self.assertEqual(power(32, 1, 1), 1)

    def test_tick_79_inputs(self):
        # Oldest first, codes for (+,-), (-,0), (0,0), (0,+), (-,+).
        code = sum(v*9**i for i, v in enumerate((6, 3, 4, 7, 2)))
        for route, expected in (("1100", -1), ("0011", 1)):
            other, opposed = panels(route)
            self.assertTrue(opposed[code])
            self.assertEqual(other[code], expected)
