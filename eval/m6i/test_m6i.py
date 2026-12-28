"""M6i boundary conditions, counterexamples and replay checks."""

from fractions import Fraction as F
from unittest import TestCase

from .__main__ import CLAIMS, DESIGN, REPORT, check_map, check_report
from .supplement import zero_weights
from .exact import (OBSERVED, PAIR, ROOT, UNIT, WEIGHTS, bounds, check_quota,
                    direct, evaluate, pin, regroup, rosters, signs, survival, units, width)


class TestBounds(TestCase):
    def test_survival_ignores_zero_coefficients(self):
        # Neither all-marked nor all-clear is permitted, yet both extremes survive.
        family = (frozenset("AB"), frozenset("C"))
        cost = {"A": 1, "B": 1, "C": 0}
        self.assertEqual(survival(cost, family), (True, True))
        self.assertEqual(survival(cost, family[:1]), (True, False))
        self.assertEqual(survival(cost, family[1:]), (False, True))
        self.assertEqual(survival(dict.fromkeys(cost, 0), (frozenset("B"),)), (True, True))
        self.assertEqual(survival(dict.fromkeys(cost, 0), ()), (False, False))

    def test_post_review_families(self):
        self.assertEqual([(r["feasible"], r["lower"], r["upper"], r["both"], r["naive_errors"])
                          for r in zero_weights()],
                         [(255, 128, 128, 64, 0), (255, 192, 192, 144, 112),
                          (255, 255, 255, 255, 191)])

    def test_coverage(self):
        self.assertEqual(len(set(OBSERVED)), 6)
        self.assertEqual(len(set(WEIGHTS)), 5)
        for m in range(5):
            groups = set(rosters(m))
            self.assertEqual(len(groups), 3**m)
            self.assertTrue(all(len(a | b) == m for a, b in groups))
        with self.assertRaises(ValueError):
            units(F(1, 7))

    def test_empty_assignment_and_infeasibility(self):
        empty = frozenset()
        slots, linked = direct(PAIR, (empty, empty), WEIGHTS[0])
        self.assertEqual((slots, linked), ({0}, {empty: 0}))
        self.assertEqual(bounds(linked.values()), (0, 0))
        self.assertIsNone(bounds([]))
        self.assertTrue(check_quota(linked, 0, {}, 0))

    def test_gap_after_linkage(self):
        a = frozenset("A")
        slots, scores = direct(PAIR, (a, a), WEIGHTS[0])
        self.assertEqual(slots, {-90, 0, 90})
        self.assertEqual(scores, {frozenset(): 90, a: -90})
        self.assertEqual(regroup(PAIR, (a, a), WEIGHTS[0]), (90, {"A": 180}))

    def test_identity_order(self):
        groups = frozenset("AB"), frozenset("AC")
        base, c = regroup(PAIR, groups, WEIGHTS[0])
        self.assertEqual((base, c), (120, {"A": 120, "B": 60, "C": 60}))
        _, scores = direct(PAIR, groups, WEIGHTS[0])
        quota = {s: z for s, z in scores.items() if len(s) == 1}
        self.assertEqual(quota, {frozenset("A"): 0, frozenset("B"): 60, frozenset("C"): 60})
        self.assertTrue(check_quota(quota, base, c, 1))
        # Moving one tied maximum to an interior value keeps both endpoints.
        quota[frozenset("C")] = 30
        self.assertFalse(check_quota(quota, base, c, 1))

    def test_distinct_counts_are_not_slot_counts(self):
        groups = frozenset("AB"), frozenset("AC")
        _, scores = direct(PAIR, groups, WEIGHTS[0])
        local = {s for s in scores if all(len(s & g) == 1 for g in groups)}
        self.assertEqual(local, {frozenset("A"), frozenset("BC")})
        self.assertEqual({scores[s] for s in local}, {0})
        self.assertEqual({len(s) for s in local}, {1, 2})

    def test_mixed_rosters_and_nonunit_weights(self):
        obs = ((1, 2, 1), (0, 1, 0))
        groups = frozenset("A"), frozenset("AC")
        _, scores = direct(obs, groups, (2, 1))
        self.assertEqual(regroup(obs, groups, (2, 1)), (480, {"A": 360, "C": 120}))
        self.assertEqual(bounds(scores.values()), (0, 480))
        self.assertEqual(pin(scores, "A", 1), (0, 120))

    def test_zero_weight_and_quota(self):
        groups = frozenset("A"), frozenset("B")
        _, scores = direct(PAIR, groups, (1, 0))
        self.assertEqual(regroup(PAIR, groups, (1, 0))[1]["B"], 0)
        quota = {s: z for s, z in scores.items() if len(s) == 1}
        for bit in (0, 1):
            self.assertEqual(width(pin(scores, "B", bit)), UNIT//2)
            self.assertEqual(pin(quota, "B", bit), (bit * UNIT//2, bit * UNIT//2))

    def test_strict_sign_at_zero(self):
        for values in ((0, 1), (-1, 0), (0,), (-1, 1), (2, 3), (-3, -2)):
            self.assertTrue(signs(values, bounds(values)))
        self.assertFalse(signs((0, 1), (1, 1)))


class TestArchive(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = evaluate()
        cls.results["zero-weights.csv"] = zero_weights()

    def test_all_cases_including_degenerate(self):
        free, quotas = self.results["linkage.csv"], self.results["quotas.csv"]
        for r in free:
            self.assertEqual(r["cases"], 180 * 3**r["m"])
            self.assertEqual(r["assignments"], r["cases"] * 2**r["m"])
            self.assertEqual(r["reveals"], r["cases"] * 2 * r["m"])
        self.assertEqual([(r["m"], r["q"]) for r in quotas],
                         [(m, q) for m in range(5) for q in range(m+1)])
        for r in quotas:
            self.assertEqual(r["cases"], 180 * 3**r["m"])
            if r["q"] in (0, r["m"]):
                self.assertEqual(r["point"], r["cases"])

    def test_family_counts(self):
        rows = self.results["families.csv"]
        self.assertEqual([r["families"] for r in rows], [1, 8, 28, 56, 70, 56, 28, 8, 1])
        self.assertEqual(sum(r["deletions"] for r in rows), 1016)
        self.assertEqual(sum(r["infeasible"] for r in rows), 1)
        self.assertEqual(sum(r["lower_survives"] for r in rows), 128)
        self.assertEqual(sum(r["upper_survives"] for r in rows), 128)

    def test_registration_status_and_audit_drift(self):
        design = DESIGN.read_text(encoding="utf-8")
        claims = CLAIMS.read_text(encoding="utf-8")
        audit = (ROOT.parents[1] / "lean/SackTheorem/ConnectedComparisonAxiomAudit.lean"
                 ).read_text(encoding="utf-8")
        rows = self.results["verdicts.csv"]
        check_map(rows, design, claims, audit)
        for d, c, a in [
            (design.replace("L923. ", "L923. changed "), claims, audit),
            (design, claims.replace("  - id: L925", "  - id: L920"), audit),
            (design, claims, audit.replace("ConnectedComparison.point", "other")),
        ]:
            with self.assertRaises(ValueError):
                check_map(rows, d, c, a)
        with self.assertRaises(ValueError):
            check_map([dict(r, status="stated") for r in rows], design, claims, audit)

    def test_report_drift(self):
        report = REPORT.read_text(encoding="utf-8")
        check_report(self.results, report)
        with self.assertRaises(ValueError):
            check_report(self.results, report.replace("| L929 |", "| L920 |"))
