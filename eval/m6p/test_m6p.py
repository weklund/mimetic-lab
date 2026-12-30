"""Boundary cases, forecast failures and publication integrity for M6p."""

from fractions import Fraction as F
from itertools import combinations
import re
import unittest

from .__main__ import AUDIT, DESIGN, LEAN, MAP, REPORT, check_map, check_report
from .ballot import (EXITS, GRID, NO_VOTE, RULES, SETS, accuracy, distribution, inclusion,
                     names, outcome, rates, roster_weights, tv)
from .counts import histograms, margins, retained
from .experiment import evaluate, ratio
from .independent import invert


class Counts(unittest.TestCase):
    def test_empty_and_joint_inclusions_cancel(self):
        self.assertEqual(margins((4, 3, 1, 7, 3, 0, 0, 2)), (2, 2))
        self.assertEqual(margins((2, 3, 1, 0, 0, 0, 4, 0)), (2, -2))

    def test_minimal_strict_reversal(self):
        self.assertFalse(any(a*b < 0 for n in range(3) for row in histograms(n)
                             for a, b in [margins(row)]))
        self.assertEqual(margins((0, 0, 1, 0, 0, 2, 0, 0)), (-1, 1))

    def test_all_intermediate_margins_and_endpoints(self):
        for m in range(6):
            seen = set()
            for ab, ac, bc in histograms(m, 3):
                row = (0, 2, 4, ab, 1, ac, bc, 3)
                self.assertEqual(retained(row), (0, 2, 4, 1, 3, m))
                seen.add(margins(row)[1])
            self.assertEqual(seen, set(range(-2-m, -2+m+1)))
            self.assertEqual(0 in seen, m >= 2)


class Ballots(unittest.TestCase):
    def test_no_self_vote_or_vote_on_nonmember(self):
        for stay, ballots in ((7, (1, 0, 0)), (3, (4, 0)), (1, (0,)), (7, (0, 1))):
            with self.assertRaises(ValueError):
                outcome(stay, ballots)

    def test_strict_majority(self):
        self.assertEqual(outcome(7, (2, 4, 1)), 0)  # three separate ties
        self.assertEqual(outcome(7, (6, 5, 3)), 7)
        self.assertEqual(outcome(7, (2, 1, 3)), 3)
        self.assertEqual(outcome(6, (4, 0)), 4)  # one eligible voter

    def test_against_inclusion_exclusion(self):
        for b, s, h in GRID:
            for stay in SETS:
                for r in RULES:
                    law = distribution(stay, r, b, s, h)
                    self.assertEqual(law, invert(stay, r, b, s, h))
                    self.assertEqual(sum(law), 1)
                    if stay.bit_count() < 2:
                        self.assertEqual(law, NO_VOTE)

    def test_dependence_can_increase_concentration(self):
        independent, shared = [distribution(7, "V", F(1, 2), F(1, 2), h) for h in (0, 1)]
        self.assertEqual(inclusion(independent), inclusion(shared))
        self.assertEqual((independent[1], shared[1]), (F(9, 16), F(5, 8)))

    def test_residual_keeps_empty_and_multiple_outcomes(self):
        self.assertEqual(names((F(1, 8),)*8), (F(5, 8), F(1, 8), F(1, 8), F(1, 8)))
        self.assertEqual(ratio(0, 0), "-")
        self.assertEqual(tv(NO_VOTE, NO_VOTE[::-1]), 1)

    def test_full_law_need_not_improve_the_best_guess(self):
        laws = {r: distribution(7, r, F(1, 8), F(1, 2), F(0)) for r in RULES}
        self.assertTrue(all(laws["A"][m] == max(p[m] for p in laws.values())
                            for m in (0, 3, 5, 6, 7)))
        self.assertEqual(accuracy(laws), accuracy({k: names(p) for k, p in laws.items()}))

    def test_exit_weights_and_fallback(self):
        for e in EXITS:
            self.assertEqual(sum(roster_weights(e)), 1)
        self.assertEqual(roster_weights((1, 0, 0))[6], 1)
        self.assertEqual(rates(6, "V", F(1, 8), F(1, 8)), {1: F(3, 16), 2: F(3, 16)})
        self.assertEqual(rates(6, "V", F(1, 8), F(1, 8)), rates(6, "A", F(1, 8), F(1, 8)))


class RegisteredSweep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = evaluate()

    def test_grid_coverage(self):
        d = self.data
        self.assertEqual(len(d["exits"]), 4500)
        self.assertEqual(len(d["laws"]), 1152)
        self.assertEqual(len(d["distances"]), 216)
        self.assertEqual(sum(r["complete"] for r in d["histograms"]), 125970)
        self.assertEqual(sum(r["retained"] for r in d["histograms"]), 18564)
        self.assertEqual(sum(r["reversals"] for r in d["histograms"]), 13080)
        for row in d["exits"]:
            self.assertEqual(sum(row[k] for k in ("no_ballot", "voted_none", "one", "many")), 1)

    def test_pairwise_distances_by_probability_overlap(self):
        # Compute 1 - overlap directly from the eight masses for each rule.
        groups = {
            "sets": [(i,) for i in range(8)],
            "count": [(0,), (1, 2, 4), (3, 5, 6), (7,)],
            "names": [(1,), (2,), (4,), (0, 3, 5, 6, 7)],
        }

        def setting(row):
            return row["b"], row["s"], row["h"]

        laws = {(setting(r), r["rule"]): tuple(r[f"set{i}"] for i in range(8))
                for r in self.data["laws"] if r["stay"] == 7}
        expected = {(key, a+b) for key in GRID for a, b in combinations("VDWA", 2)}
        gains = {}
        for row in self.data["distances"]:
            key, pair = setting(row), row["pair"]
            expected.remove((key, pair))
            for column, partition in groups.items():
                overlap = sum(min(sum(laws[key, r][i] for i in part) for r in pair)
                              for part in partition)
                self.assertEqual(row[column], 1-overlap, (key, pair, column))
            if row["s"]:
                gains[key, pair] = row["sets"] - row["names"]
        self.assertFalse(expected)
        improved = sum(v > 0 for v in gains.values())
        self.assertEqual((improved, len(gains), max(gains.values())), (159, 162, F(1, 4)))
        tie = (F(1, 8), F(1, 2), 0)
        self.assertEqual({k for k, v in gains.items() if v == 0},
                         {(tie, pair) for pair in ("VA", "DA", "WA")})
        self.assertEqual([setting(r) for r in self.data["accuracy"]
                          if r["s"] and r["sets"] == r["names"]], [tie])
        self.assertIn(f"**{improved} of {len(gains)}**", REPORT.read_text(encoding="utf-8"))

    def test_no_opportunity_and_no_exclusion_are_distinct(self):
        rows = self.data["exits"]
        self.assertEqual(rows[0]["no_ballot"], 0)
        self.assertGreater(rows[0]["voted_none"], 0)
        self.assertEqual(rows[-1]["no_ballot"], 1)
        self.assertEqual(rows[-1]["voted_none"], 0)
        self.assertEqual(rows[-1]["adjusted"], "-")
        self.assertEqual(rows[-1]["gone0"], 1)
        self.assertEqual(rows[-1]["inc0"], 0)

    def test_opportunity_adjustment_can_fail(self):
        rows = {r["case"]: r for r in self.data["witnesses"]}
        r = rows["adjusted failure"]
        self.assertEqual(EXITS[r["profile"]], (F(1, 2), 0, 0))
        self.assertEqual((r["adj0"], r["adj1"]), (F(1, 16), F(13, 128)))
        self.assertEqual((rows["exit miscoded"]["raw"], rows["exit miscoded"]["mistaken"]),
                         (1, -1))

    def test_exit_summary_and_concentration(self):
        fixed = [r for r in self.data["fixed"] if r["s"] and r["h"] == 1]
        self.assertEqual(sum(r["shared_minus_independent"] > 0 for r in fixed), 4)
        self.assertEqual(sum(r["shared_minus_independent"] < 0 for r in fixed), 32)
        cases = [r for r in self.data["exits"] if r["s"] and max(EXITS[r["profile"]]) < 1]
        self.assertEqual(len(cases), 1728)
        self.assertEqual(sum(r["raw"] < 0 for r in cases), 357)
        self.assertEqual(sum(r["raw"] < 0 and r["adjusted"] < 0 for r in cases), 51)
        self.assertEqual(sum(r["raw"] > 0 > r["mistaken"] for r in cases), 522)

    def test_common_and_unknown_profiles(self):
        rows = [r for r in self.data["exits"] if r["s"]]
        self.assertTrue(all((r["gap"] > 0) == (r["opp0"] > 0) for r in rows))
        gaps = [r["gap"] for r in self.data["uncertain"] if r["s"]]
        self.assertEqual((len(gaps), max(gaps)), (27, F(-5, 144)))

    def test_frozen_decisions(self):
        verdicts = self.data["verdicts"]
        self.assertEqual([r["claim"] for r in verdicts if r["status"] == "refuted"],
                         ["L988", "L989", "L991", "L993"])
        report = REPORT.read_text(encoding="utf-8")
        check_report(self.data, report)
        with self.assertRaises(ValueError):
            check_report(self.data, report.replace("5772", "wrong"))

    def test_guards_claims_and_import(self):
        args = (self.data["verdicts"], DESIGN.read_text(encoding="utf-8"),
                MAP.read_text(encoding="utf-8"))
        audit = AUDIT.read_text(encoding="utf-8")
        imports = (LEAN / "SackTheorem.lean").read_text(encoding="utf-8")
        check_map(*args, audit, imports)
        guards = re.findall(r"^#guard_msgs in\n#print axioms MimeticLab\.ExclusionSets\.\w+$",
                            audit, re.M)
        self.assertEqual(len(guards), 7)
        for guard in guards:
            with self.subTest(guard=guard), self.assertRaisesRegex(ValueError, "guard "):
                check_map(*args, audit.replace(guard, ""), imports)
        with self.assertRaisesRegex(ValueError, "audit import"):
            check_map(*args, audit, "")
        with self.assertRaisesRegex(ValueError, "L984"):
            check_map(args[0], args[1], args[2].replace("id: L984\n", "id: X\n"), audit, imports)
