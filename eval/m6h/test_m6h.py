"""Check the M6h assumptions, derived formulas and archive guards."""

from fractions import Fraction as F
from unittest import TestCase

from .__main__ import CLAIMS, DESIGN, REPORT, check_map, check_report
from .exact import (Event, GRID, MULTIPLIERS, ORIGINAL, PAIRS, ROOT, UNEQUAL, WEIGHTS,
                    complete, distances, evaluate, fixture)


class TestBounds(TestCase):
    def test_selected_person_in_roster(self):
        for y, r, k in [(1, 2, 0), (0, 2, 2), (2, 4, 2), (0, 0, 0)]:
            with self.assertRaises(ValueError):
                Event(y, r, k, 0, 0)
        with self.assertRaises(ValueError):
            Event(0, 2, 1, 2, 1)
        with self.assertRaises(ValueError):
            Event(0, 2, 1, -1, 1)

    def test_grid(self):
        self.assertEqual((len(set(GRID)), len(WEIGHTS), len(PAIRS)), (120, 6, 4))
        self.assertEqual(MULTIPLIERS, (0, 1, 2, 10, 100))
        for e in GRID:
            scores = e.values()
            self.assertEqual(e.bounds(), (min(scores), max(scores)))
            self.assertEqual(max(scores) - min(scores), F(e.cap, e.r + e.cap))

    def test_unknown_size(self):
        e = Event(1, 2, 1, 0, 2)
        self.assertEqual(e.values(), {F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4)})
        self.assertEqual(e.bounds(), Event(1, 2, 1, 2, 2).bounds())
        self.assertNotIn(F(1, 3), Event(1, 2, 1, 2, 2).values())

    def test_endpoint_at_zero(self):
        self.assertEqual(Event(1, 1, 1, 1, 1).bounds(), (0, F(1, 2)))
        self.assertEqual(Event(0, 1, 0, 1, 1).bounds(), (-F(1, 2), 0))

    def test_reveal(self):
        e = Event(1, 2, 1, 2, 2)
        self.assertEqual(e.reveal(0).bounds(), (F(1, 2), F(3, 4)))
        self.assertEqual(e.reveal(1).bounds(), (F(1, 4), F(1, 2)))
        with self.assertRaises(ValueError):
            e.reveal(2)
        with self.assertRaises(ValueError):
            Event(0, 1, 0, 1, 2).reveal(0)
        with self.assertRaises(ValueError):
            e.reveal(0).reveal(0).reveal(0)

    def test_completions(self):
        self.assertEqual(fixture(*ORIGINAL), {(0, 0): F(1, 4), (1, 1): -F(1, 4),
                                              (0, 1): 0, (1, 0): 0})
        self.assertEqual(fixture(*UNEQUAL),
                         {(i, j): F(7 - 5*i - 3*j, 30) for i in range(2) for j in range(3)})

    def test_complete_weighting(self):
        self.assertEqual(complete(), dict(equal=F(1, 20), size=F(-1, 7), mixed=F(1, 14)))

    def test_attainment(self):
        for e in GRID:
            for t in MULTIPLIERS:
                self.assertEqual(distances(e, t, F(0)), (0, 0))
                l, u = distances(e, t, F(1))
                self.assertEqual(l == 0, e.k == e.r)
                self.assertEqual(u == 0, e.k == 0)
                self.assertEqual(l + u, F(e.r, e.r + e.a + t * e.r))


class TestEvidence(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = evaluate()
        cls.design = DESIGN.read_text(encoding="utf-8")
        cls.claims = CLAIMS.read_text(encoding="utf-8")
        path = ROOT.parents[1] / "lean" / "SackTheorem" / "MissingComparisonAxiomAudit.lean"
        cls.audit = path.read_text(encoding="utf-8")

    def test_pair_coverage(self):
        for row in self.out["pairs.csv"]:
            self.assertEqual(row["pairs"], 14400)
            # 12 complete events and 108 with at least one hidden slot allowed.
            self.assertEqual(row["point"], 12 * (120 if row["w2"] == 0 else 12))
            self.assertEqual(row["positive"], row["negative"])
        self.assertEqual(sum(r["cases"] for r in self.out["reveals.csv"]), 432)

    def test_registration_and_guard_drift(self):
        verdicts = self.out["verdicts.csv"]
        check_map(verdicts, self.design, self.claims, self.audit)
        for design, claims, audit in [
            (self.design.replace("L909. ", "L909. altered "), self.claims, self.audit),
            (self.design, self.claims.replace("  - id: L915", "  - id: L910"), self.audit),
            (self.design, self.claims, self.audit.replace("#guard_msgs in", "")),
        ]:
            with self.assertRaises(ValueError):
                check_map(verdicts, design, claims, audit)
        with self.assertRaises(ValueError):
            check_map([dict(claim=r["claim"], status="stated") for r in verdicts],
                      self.design, self.claims, self.audit)

    def test_report_drift(self):
        report = REPORT.read_text(encoding="utf-8")
        check_report(self.out, report)
        with self.assertRaises(ValueError):
            check_report(self.out, report.replace("| L918 |", "| L901 |"))
