"""Direct ordered-record checks independent of sufficient-count reductions."""

import unittest
from fractions import Fraction as Q
from itertools import product
from math import prod

from .audit import classify_counts
from .exact import binomial, classify, pair_accuracy, select
from .laws import (ARMS, DESIGNS, PAIRS, PRIMARY, RULES, agreement, choice, gap,
                   joint, law)


class DisplayTests(unittest.TestCase):
    def test_sign_and_visibility_controls(self):
        for arm, rule in product(ARMS, RULES):
            for shown in (False, True):
                cells = joint(rule, arm, shown)
                self.assertEqual(sum(cells.values()), 1)
                for y in (0, 1):
                    self.assertEqual(sum(v for k, v in cells.items() if k[-1] == y), Q(1, 2))
            self.assertEqual(joint(rule, arm, False), joint("I", arm, False))
            self.assertEqual(agreement(rule, arm, False), Q(19, 36) if arm in "AB" else Q(1, 2))

    def test_conditional_behavior(self):
        for x, d in product((0, 1), repeat=2):
            for arm in ARMS:
                base = Q(2, 3) if x == d else Q(1, 3)
                tilt = Q(6, 7) if x == d else Q(3, 5)
                self.assertEqual(choice("S", arm, True, x, d, d), tilt if arm in "AC" else base)
                self.assertEqual(choice("L", arm, True, x, d, d), tilt if arm in "AB" else base)
                self.assertEqual(choice("I", arm, True, x, d, d), (8+9*base)/17)
        # The partner's accuracy matters to the learner. The learner ignores pay.
        self.assertEqual(joint("L", "A"), joint("L", "B"))
        self.assertEqual(joint("L", "C"), joint("L", "D"))
        self.assertEqual(joint("S", "A"), joint("L", "A"))
        self.assertEqual(joint("S", "B"), joint("S", "B", False))
        self.assertNotEqual(joint("S", "C"), joint("S", "D"))

    def test_constructed_aliases(self):
        for a, b, arm in PAIRS:
            for condition in ARMS:
                for shown in (True, False):
                    self.assertEqual(law(a, condition, visible=shown),
                                     law(b, condition, visible=shown))
            for view in ("state", "cue"):
                self.assertGreater(gap(a, b, arm, view), 0)

    def test_exact_ties_and_inclusive_threshold(self):
        self.assertEqual(select(1, 1, 1), (2, 2, 2, 3))
        self.assertEqual(select(2, 1, 2), (3, 0, 3, 3))
        self.assertEqual(select(19, 1, 1), (6, 0, 0, 3))
        self.assertEqual(select(1, 38, 1), (0, 6, 0, 1))
        self.assertEqual(select(1, 1, 37), (0, 0, 6, 3))
        self.assertEqual(select(1, 1, 39), (0, 0, 6, 2))

    def test_binomial(self):
        self.assertEqual(list(binomial(3, 2, 3)), [27, 54, 36, 8])

    def test_direct_ordered_public_bundles(self):
        for design in DESIGNS:
            m = 4//len(design)
            arms = [a for a in design for _ in range(m)]
            expected = [[Q(0)]*7 for _ in range(6)]
            for records in product(law("I", "A"), repeat=4):
                scores = [prod(law(r, a)[obs] for a, obs in zip(arms, records, strict=True))
                          for r in PRIMARY]
                maximum = max(scores)
                forced = [Q(v == maximum, scores.count(maximum)) for v in scores]
                selective = [int(Q(v, sum(scores)) >= Q(19, 20)) for v in scores]
                credit = forced+selective+[1-sum(selective)]
                match = tuple(sum(d == y for d, y in records[j:j+m]) for j in range(0, 4, m))
                audited = classify_counts(design, 4, match)
                self.assertEqual(audited, [v*6 for v in forced]+credit[3:])
                weak = [prod((law(r, a)[obs]+law(r, a, visible=False)[obs])/2
                             for a, obs in zip(arms, records, strict=True)) for r in PRIMARY]
                for row, p in zip(expected, scores+weak, strict=True):
                    for i, value in enumerate(credit):
                        row[i] += p*value
            result = classify(design, 4, weak=True)
            for row, calls in zip(expected, result.values(), strict=True):
                self.assertEqual(row, list(calls.forced+calls.selective))

    def test_direct_augmented_bundles(self):
        for a, b, arm in PAIRS:
            for view in ("public", "state", "cue"):
                left, right = law(a, arm, view), law(b, arm, view)
                total = sum(max(prod(left[x] for x in seq), prod(right[x] for x in seq))
                            for seq in product(left, repeat=3))
                self.assertEqual(pair_accuracy(a, b, arm, view, 3), total/2)

    def test_public_decisions_pointwise(self):
        for design in DESIGNS:
            m = 6
            for counts in product(range(m+1), repeat=len(design)):
                scores = []
                for rule in PRIMARY:
                    p = [agreement(rule, arm) for arm in design]
                    scores.append(prod(q**k*(1-q)**(m-k) for q, k in zip(p, counts, strict=True)))
                x, y, z, j = select(*scores)
                self.assertEqual(classify_counts(design, m*len(design), counts),
                                 [x, y, z]+[int(i == j) for i in range(4)])
