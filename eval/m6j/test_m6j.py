"""Independent fixtures and integrity checks for The Uncertain Identity."""

from itertools import product
from unittest import TestCase

from .__main__ import CLAIMS, DESIGN, REPORT, check_map, check_report
from .exact import earlier_example, evaluate
from .model import (Case, World, direction, evidence, matchings, reconstruct,
                    shared_flags, width, worlds)


class TestIdentity(TestCase):
    def test_partial_bijections(self):
        for shape, expected in zip(product((1, 2), repeat=2), (2, 3, 3, 7), strict=True):
            links = list(matchings(shape))
            self.assertEqual(len(set(links)), expected)
            for graph in links:
                self.assertEqual(len({i for edge in graph for i in edge}), 2*len(graph))
                self.assertEqual(len(shared_flags(shape, graph)), 2**(sum(shape)-len(graph)))

    def test_world_validity(self):
        records = list(worlds())
        self.assertEqual(len(records), len(set(records)))
        for w in records:
            diff = {e for e in w.truth if w.actual[e[0]] != w.actual[e[1]]}
            self.assertEqual(diff, {w.edge} if w.question == "Q3" else set())
            self.assertEqual(set(w.report) - set(w.truth), {w.edge} if w.question == "Q1" else set())
            self.assertEqual(set(w.truth) - set(w.report), {w.edge} if w.question == "Q2" else set())

    def test_empty_and_zero_differ(self):
        self.assertIsNone(direction(set()))
        with self.assertRaises(ValueError):
            width(set())
        for values in ({0}, {0, 1}, {-1, 0}, {-1, 1}):
            self.assertEqual(direction(values), 0)
        self.assertEqual(direction({1, 2}), 1)
        self.assertEqual(direction({-2, -1}), -1)
        self.assertFalse(evidence((1, 1), (1, None), 0))
        self.assertEqual(evidence((1, 1), (None, None), 0), {(0, 0)})

    def test_report_does_not_see_disputed_edge(self):
        links = ((0, 2), (1, 3))
        f = reconstruct((2, 2), links, (None,)*4, None)
        self.assertEqual((len(f.stable), len(f.drop), len(f.change)), (4, 12, 12))
        self.assertIn((1, 0, 0, 0), f.drop)
        self.assertIn((0, 1, 0, 0), f.drop)
        self.assertNotIn((1, 1, 0, 0), f.drop)
        self.assertEqual(f.change, f.drop)
        self.assertFalse(f.add_one)
        self.assertEqual(f.stable, f.add_optional)

    def test_assignment_loss_without_score_loss(self):
        w = World("Q1", (2, 2), (), ((0, 2),), (0, 2), (1, 0, 0, 0))
        r = Case(w, (None,)*4, (1, 0), (3, 3)).assess("total")
        self.assertNotIn(w.actual, r.families.stable)
        self.assertEqual(r.reported, {r.actual})
        self.assertIn(w.actual, r.families.drop)

    def test_l906_gap(self):
        self.assertTrue(earlier_example())
        w = World("Q1", (1, 1), (), ((0, 1),), (0, 1), (0, 1))
        r = Case(w, (None, None), (1, 0), (3, 3)).assess("flags")
        self.assertEqual(r.target, {-9, 0, 9})
        self.assertEqual(r.reported, {-9, 9})
        self.assertTrue(r.gap)
        self.assertFalse(r.reversal)

    def test_total_can_expose_a_bad_match(self):
        w = World("Q1", (2, 1), (), ((0, 2),), (0, 2), (0, 1, 1))
        case = Case(w, (0, 1, None), (1, 0), (3, 3))
        before = case.assess("flags")
        self.assertEqual((before.actual, before.reported), (-3, {6}))
        self.assertTrue(before.reversal)
        after = case.assess("total")
        self.assertFalse(after.reported)
        self.assertFalse(after.reversal)

    def test_total_can_induce_a_reversal(self):
        w = World("Q3", (2, 1), ((0, 2),), ((0, 2),), (0, 2), (0, 0, 1))
        case = Case(w, (None,)*3, (1, 0), (2, 4))
        self.assertFalse(case.assess("flags").reversal)
        after = case.assess("total")
        self.assertEqual((after.actual, after.reported), (-4, {4}))
        self.assertTrue(after.reversal)
        self.assertEqual(after.target, {-4, 4})

    def test_optional_and_confirmed_link(self):
        f = reconstruct((1, 1), (), (1, None), None)
        self.assertEqual(f.add_optional, {(1, 0), (1, 1)})
        self.assertEqual(f.add_one, {(1, 1)})


class TestEvidence(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.examples = evaluate()

    def test_counts_and_partitions(self):
        self.assertEqual(len(self.rows["outcomes.csv"]), 6)
        for row in self.rows["outcomes.csv"]:
            self.assertEqual(row["cases"], 21696 if row["question"] == "Q1" else 10848)
            self.assertLessEqual(row["reversed"], row["outside"])
            self.assertLessEqual(row["empty"] + row["outside"] + row["gap"], row["flag_loss"])
        for row in self.rows["totals.csv"]:
            # Adding a total cannot undo a strict reversal except by contradiction.
            self.assertEqual(row["reversed_before"] + row["induced"],
                             row["reversed_after"] + row["diagnosed"])

    def test_witness_consistency(self):
        for entry in self.examples["witnesses"].values():
            w = World(entry["question"], entry["sizes"], entry["truth"], entry["report"],
                      entry["edge"], entry["actual_flags"])
            self.assertIn(w, worlds())
            self.assertIn(entry["actual_score"], entry["reference_scores"])
            self.assertIn(entry["actual_score"], entry["corrected_scores"])
            if "with_total" in entry:
                self.assertEqual(entry["with_total"]["total"], sum(w.actual))

    def test_guard_against_drift(self):
        design = DESIGN.read_text(encoding="utf-8")
        claims = CLAIMS.read_text(encoding="utf-8")
        verdicts = self.rows["verdicts.csv"]
        check_map(verdicts, design, claims)
        with self.assertRaises(ValueError):
            check_map(verdicts, design.replace("L930. ", "L930. altered "), claims)
        with self.assertRaises(ValueError):
            check_map(verdicts, design, claims.replace("  - id: L939", "  - id: L938"))
        with self.assertRaises(ValueError):
            check_map([dict(r, status="stated") for r in verdicts], design, claims)
        report = REPORT.read_text(encoding="utf-8")
        check_report(self.rows, report)
        with self.assertRaises(ValueError):
            check_report(self.rows, report.replace("| L940 |", "| L910 |"))
