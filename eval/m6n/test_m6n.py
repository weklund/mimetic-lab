"""Boundary cases and independent checks for M6n."""

import csv
from fractions import Fraction as F
from itertools import product
import re
import unittest

from .certificates import Certificate, certify, law, segment_meets
from .exact import ROOT, indicators, oriented, require
from .screen import Record, minimum, plans
from .__main__ import AUDIT, CLAIMS, DESIGN, check_map, check_report


def laws(n, *masks):
    return tuple(law(n, m) for m in masks)


class ChoiceTests(unittest.TestCase):
    def test_uniform_fallback(self):
        for n in range(1, 8):
            self.assertEqual(law(n, 0), law(n, 2**n - 1))
            self.assertEqual(law(n, 0), (F(1, n),) * n)

    def test_group_only(self):
        a, b = laws(4, 1, 2), laws(4, 4, 8)
        single, groups = indicators(4)
        self.assertFalse(oriented(a, b, single))
        self.assertTrue(oriented(a, b, groups))
        self.assertTrue(Certificate(score=(1, 1, 0, 0)).valid(a, b))

    def test_score_only(self):
        a, b = laws(4, 4, 10), laws(4, 2, 5)
        self.assertFalse(oriented(a, b, indicators(4)[1]))
        self.assertTrue(Certificate(score=(0, 1, 2, 3)).valid(a, b))
        self.assertTrue(certify(a, b).score)
        self.assertFalse(segment_meets(a, b))

    def test_equal_mixtures_without_equal_points(self):
        a, b = laws(4, 3, 12), laws(4, 5, 10)
        self.assertFalse(set(a) & set(b))
        self.assertTrue(segment_meets(a, b))
        result = certify(a, b)
        self.assertEqual(result.left, (F(1, 2),) * 2)
        self.assertEqual(result.right, result.left)
        self.assertTrue(result.valid(a, b))

    def test_nonuniform_mixing_weights(self):
        a, b = laws(3, 1, 6), laws(3, 7)
        result = certify(a, b)
        self.assertEqual(result.left, (F(1, 3), F(2, 3)))
        self.assertTrue(segment_meets(a, b))
        self.assertTrue(segment_meets(b, a))

    def test_all_small_intervals(self):
        # Proper, reversed, parallel, endpoint, singleton and collapsed segments.
        xs = [(F(i, 4), F(4 - i, 4)) for i in range(5)]
        for p, q, r, s in product(xs, repeat=4):
            a, b = (p, q), (r, s)
            meets = max(min(p, q), min(r, s)) <= min(max(p, q), max(r, s))
            self.assertEqual(segment_meets(a, b), meets)
            cert = certify(a, b)
            self.assertTrue(cert.valid(a, b))
            self.assertEqual(bool(cert.score), not meets)

    def test_three_term_mixture(self):
        a, b = laws(3, 1, 2, 4), laws(3, 0)
        self.assertEqual(certify(a, b).left, (F(1, 3),) * 3)
        self.assertEqual(certify(b, a).right, (F(1, 3),) * 3)

    def test_reject_bad_certificates(self):
        a, b = laws(2, 1, 2), laws(2, 3)
        for bad in (Certificate(score=(1, 1)), Certificate(left=(1, 1), right=(1,)),
                    Certificate(left=(-1, 2), right=(1,)), Certificate(score=(0.1, 1)),
                    Certificate(left=(0, 1), right=(1,)), Certificate()):
            self.assertFalse(bad.valid(a, b))

    def test_truthful_bit_changes_orientation(self):
        records = [Record(law(3, 1 << i), law(3, 0), (int(i == 0),)) for i in range(3)]
        plan, cells = minimum(records)
        self.assertEqual(plan, (0,))
        self.assertEqual({c.answer for c in cells}, {(0,), (1,)})
        self.assertFalse(next(plans(records))[1][0].certificate.score)

    def test_two_checks_required(self):
        records = [Record(law(2, 1 << (i ^ j)), law(2, 0), (i, j))
                   for i, j in product((0, 1), repeat=2)]
        self.assertEqual(minimum(records)[0], (0, 1))

    def test_no_checks_and_unresolved_records(self):
        a, b = laws(2, 1, 2)
        self.assertEqual(minimum([Record(a, b, ())])[0], ())
        self.assertIsNone(minimum([Record(a, b, (1,)), Record(b, a, (1,))]))
        self.assertIsNone(minimum([Record(a, a, (1,))]))

    def test_input_checks(self):
        a, b = laws(2, 1, 2)
        for records in ([], [Record(a, b, (2,))], [Record(a, (1,), ())],
                        [Record(a, b, (1,)), Record(a, b, ())],
                        [Record((0.5, 0.5), b, ())], [Record((2, -1), b, ())]):
            with self.assertRaises(ValueError):
                minimum(records)
        with self.assertRaises(ValueError):
            certify((), (b,))

    def test_each_missing_axiom_guard_is_rejected(self):
        with (ROOT / "verdicts.csv").open(encoding="utf-8", newline="") as src:
            rows = list(csv.DictReader(src))
        design = DESIGN.read_text(encoding="utf-8")
        claims = CLAIMS.read_text(encoding="utf-8")
        audit = AUDIT.read_text(encoding="utf-8")
        check_map(rows, design, claims, audit)

        # Discover guards from Lean so a missing entry in PROOFS also fails this test.
        pattern = r"^#guard_msgs in\n#print axioms MimeticLab\.ChoiceTest\.(\w+)$"
        guards = list(re.finditer(pattern, audit, re.M))
        self.assertTrue(guards)
        for guard in guards:
            name = guard.group(1)
            with self.subTest(theorem=name):
                incomplete = audit[:guard.start()] + audit[guard.end():]
                with self.assertRaisesRegex(ValueError, f"^missing axiom guard {name}$"):
                    check_map(rows, design, claims, incomplete)

    def test_decision_integrity(self):
        failures = {}
        require(failures, "L973", False, "first")
        require(failures, "L973", False, "second")
        self.assertEqual(failures["L973"], "first")
        with self.assertRaisesRegex(ValueError, "coverage"):
            check_map([], "", "", "")
        with self.assertRaisesRegex(ValueError, "families.csv"):
            check_report({"families.csv": [dict(n=1), dict(n=2)]}, "\n| 1 |\n")
