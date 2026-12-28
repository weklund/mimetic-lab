"""Fixtures use artificial flags and documentary ratings only."""

from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .exact import choice, completions, frame_counts, independent, mixed
from .screen import ROOT, audience_gate, classify, recommend, screen


class ChoiceSets(unittest.TestCase):
    def test_ties_and_fallback(self):
        self.assertEqual(choice((1, 0, 1)), (Q(1, 2), 0, Q(1, 2)))
        self.assertEqual(choice((1, 1, 1)), choice((0, 0, 0)))
        self.assertEqual(choice((1, 0, 0)), (1, 0, 0))

    def test_all_distributions(self):
        for n in (2, 3, 4):
            for flags in product((0, 1), repeat=n):
                law = choice(flags)
                self.assertEqual(sum(law), 1)
                self.assertEqual(sum(mixed(law)), 1)
                self.assertEqual(choice(flags[::-1]), law[::-1])
                self.assertTrue(all(p > 0 for p in mixed(law)))

    def test_analytic_count(self):
        for n in (2, 3, 4):
            row, witness = frame_counts(n)
            self.assertEqual(row, independent(n))
            v, d, w, a = witness
            self.assertEqual(v, a)
            self.assertEqual(len({choice(v), choice(d), choice(w)}), 3)

    def test_nonuniform_alias(self):
        for n in (2, 3, 4):
            v = a = (1,)+(0,)*(n-1)
            d = (0, 1)+(0,)*(n-2)
            w = (0, 0, 1, 0)[:n]
            self.assertEqual(choice(v), choice(a))
            self.assertEqual(choice(v)[0], 1)
            self.assertEqual(len({choice(v), choice(d), choice(w)}), 3)

    def test_separating_triples_alliance_choices(self):
        # Six assignments of the three different sole choices, eight A columns each.
        flags = [a for _ in permutations(range(3)) for a in product((0, 1), repeat=3)]
        self.assertEqual(len(flags), 48)
        self.assertEqual(sum(not any(a) for a in flags), 6)
        self.assertEqual(sum(1 not in choice(a) for a in flags), 30)

    def test_deletion_changes_fallback(self):
        self.assertEqual(choice((0, 0)), (Q(1, 2), Q(1, 2)))
        self.assertEqual(mixed(choice((0, 1, 0))), (Q(1, 6), Q(2, 3), Q(1, 6)))

    def test_same_observed_flags(self):
        self.assertEqual([r["excess"] for r in completions()], [Q(1, 4), 0, 0, Q(-1, 4)])


class Readiness(unittest.TestCase):
    def test_gates(self):
        for flags in product("YN?", repeat=4):
            expected = "excluded" if "N" in flags else "eligible" if all(x == "Y" for x in flags) else "unresolved"
            self.assertEqual(classify(flags), expected)
            self.assertEqual(classify(flags, True), "quarantined")

    def test_invalid_ratings(self):
        for flags in ([], ["Y", ""], ["X"], [None]):
            with self.assertRaises(ValueError):
                classify(flags, True)

    def test_advance(self):
        for p1, audience, target in (("Y", "Y", "both"), ("Y", "?", "P1"),
                                     ("N", "Y", "audience"), ("?", "N", "neither")):
            self.assertEqual(recommend(["excluded", "eligible"], [p1], [audience]), target)
        for route in ("excluded", "quarantined", "unresolved"):
            self.assertEqual(recommend([route], ["Y"], ["Y"]), "audience")

    def test_frozen_shortlist(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            ratings = (ROOT/"ratings.csv").read_text(encoding="utf-8").splitlines()
            for rows in (ratings[:-1], ratings+[ratings[1]], [r.replace("?,", "X,") for r in ratings]):
                (path/"ratings.csv").write_text("\n".join(rows)+"\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    screen(path)

    def test_wrong_aggregate_is_rejected(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            previous = ROOT.parent/"m6f"
            (path/"counts.jsonl").write_bytes((previous/"counts.jsonl").read_bytes())
            text = (previous/"verdicts.csv").read_text(encoding="utf-8")
            (path/"verdicts.csv").write_text(text.replace("3083,4096", "3100,4096"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "M6f component joint"):
                audience_gate(path)

    def test_cannot_override_feasibility(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/"ratings.csv").write_bytes((ROOT/"ratings.csv").read_bytes())
            text = (ROOT/"requirements.csv").read_text(encoding="utf-8")
            (path/"requirements.csv").write_text(text.replace("feasibility,N", "feasibility,Y"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "M6f screen"):
                screen(path)
