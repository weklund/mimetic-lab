"""M6o failure witnesses, independent arithmetic, and publication boundaries."""

import csv
from fractions import Fraction as F
from itertools import combinations
from math import comb
import unittest

from .__main__ import DESIGN, MAP, RATINGS, REPORT, check_ledger, check_map, check_report
from .audit import check_masks, pascal
from .choice import (CELLS, COLUMNS, FULL_LOSS, PRIMARY, ROWS, STRESS, comparisons,
                     families, hidden_error, labels, optimize, remaining_loss)
from .exact import evaluate
from .power import budget, tail


def primary(mask, *params):
    bounds, _ = dict(comparisons(families(mask)))[PRIMARY]
    return optimize(bounds, *params)


class ChoiceTests(unittest.TestCase):
    def test_complete_and_undocumented(self):
        self.assertEqual(primary(0), (1, 1, F(1, 3)))
        self.assertEqual(primary(0, *STRESS), (1, F(3, 5), F(2, 5)))
        self.assertFalse(any(sign for _, (_, sign) in comparisons(families(FULL_LOSS))))
        with self.assertRaises(ValueError):
            families(4096)

    def test_roster_preserved_on_source_loss(self):
        self.assertEqual(labels(ROWS[0]), "V0 D0 W0 A0")
        for mask in CELLS + ROWS + COLUMNS:
            for laws in families(mask).values():
                self.assertTrue(all(len(row) == 3 and sum(row) == 1 for row in laws))

    def test_score_only_witness(self):
        self.assertEqual(labels(12), "V2 D0")
        self.assertFalse(primary(12).gap)
        columns = families(12)
        def score(p):
            return p[0] + p[2] / 2
        self.assertEqual(min(map(score, columns["V"])), F(3, 4))
        self.assertEqual(max(score(q) for c in "DWA" for q in columns[c]), F(1, 2))

    def test_independent_direction_search(self):
        counts = check_masks()
        self.assertEqual(counts[PRIMARY], 64)
        self.assertEqual(sum(counts.values()), 64)

    def test_known_and_unlocated_errors(self):
        self.assertTrue(all(dict(comparisons(families(m)))["V:D"][1] for m in CELLS))
        self.assertFalse(any(sign for _, (_, sign) in comparisons(hidden_error())))
        self.assertEqual(primary(1).gap, 0)
        self.assertEqual(primary(2).gap, F(1, 6))
        self.assertEqual(primary(2, *STRESS).gap, 0)

    def test_provenance_and_partial_backup(self):
        ledger = ("a", FULL_LOSS)
        self.assertEqual(remaining_loss([ledger, ledger], "a"), FULL_LOSS)
        for lost in ("a", "b"):
            self.assertEqual(remaining_loss([ledger, ("b", FULL_LOSS)], lost), 0)
        backup = 7 + 8 + 64 + 512
        self.assertEqual(labels(backup), "V0 V1 V2 D0 W0 A0")
        loss = remaining_loss([ledger, ("b", backup)], "a")
        self.assertEqual(primary(loss, *STRESS), primary(0, *STRESS))
        for bit in CELLS:
            if bit & backup:
                self.assertFalse(primary(loss | bit, *STRESS).gap)

    def test_contamination_boundary(self):
        self.assertEqual(primary(0, F(1, 2), F(1, 4)).gap, 0)
        self.assertEqual(primary(0, F(1, 4), F(1, 10)).gap, F(1, 20))


class PowerTests(unittest.TestCase):
    def test_integer_tail_matches_definition(self):
        for p in (F(0), F(7, 11), F(1)):
            for n in range(10):
                for k in range(n+2):
                    direct = sum(comb(n, j)*p**j*(1-p)**(n-j) for j in range(k, n+1))
                    self.assertEqual(tail(n, k, p), direct)

    def test_first_size_and_exact_threshold(self):
        for p0, p1 in combinations(map(lambda i: F(i, 10), range(11)), 2):
            self.assertEqual(budget(p0, p1, 100), pascal(p0, p1, 100))
        self.assertEqual(budget(F(1, 20), F(4, 5)), (1, 1))
        self.assertEqual(budget(F(0), F(1)), (1, 1))
        with self.assertRaises(ValueError):
            budget(F(1, 2), F(1, 2))

    def test_caps_and_positive_but_expensive(self):
        self.assertIsNone(budget(F(2, 5), F(3, 5), 41))
        self.assertEqual(budget(F(2, 5), F(3, 5)), (42, 23))
        self.assertEqual(budget(F(2, 5), F(9, 20)), (604, 262))
        self.assertIsNone(budget(F(13, 40), F(27, 80)))


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = evaluate()
        with RATINGS.open(encoding="utf-8", newline="") as f:
            cls.data["ratings"] = list(csv.DictReader(f))

    def test_ledger_quarantine_and_independence(self):
        ledger = self.data["ratings"]
        check_ledger(ledger)
        for index, field in ((2, "quarantine"), (1, "confirmed"), (0, "V")):
            changed = [r.copy() for r in ledger]
            changed[index][field] = "no" if field == "quarantine" else "Y"
            with self.assertRaises(ValueError):
                check_ledger(changed)

    def test_preserve_refutations(self):
        rows = self.data["verdicts"]
        self.assertEqual([v["claim"] for v in rows if v["status"] == "refuted"],
                         ["L977", "L978", "L982", "L983"])
        design, claims = (p.read_text(encoding="utf-8") for p in (DESIGN, MAP))
        check_map(rows, design, claims)
        with self.assertRaisesRegex(ValueError, "L977"):
            check_map([dict(rows[0], status="reproduced"), *rows[1:]], design, claims)
        with self.assertRaises(ValueError):
            check_map(rows, design.replace("* L980.", "* L999."), claims)

    def test_report_and_stop_decision(self):
        report = REPORT.read_text(encoding="utf-8")
        check_report(self.data, report)
        for phrase in ("P1 remains suspended.", "mask 12 V:DWA"):
            with self.assertRaises(ValueError):
                check_report(self.data, report.replace(phrase, "changed"))

    def test_reported_power_margin(self):
        report = REPORT.read_text(encoding="utf-8")
        p0, p1, target = F(2, 5), F(9, 20), F(4, 5)
        n, k = budget(p0, p1)
        size, power = tail(n, k, p0), tail(n, k, p1)
        # At each smaller size use the lowest cutoff meeting the size limit.
        # The cutoff cannot decrease, but power can fall when it rises.
        smaller = []
        cutoff = 1
        for count in range(1, n):
            while tail(count, cutoff, p0) > F(1, 20):
                cutoff += 1
            smaller.append((tail(count, cutoff, p1), count, cutoff))
        best, count, cutoff = max(smaller)
        self.assertLess(best, target)
        self.assertGreater(power, target)
        self.assertIn(f"{k} selections in {n} independent groups", report)
        self.assertIn(f"{100*size:.4f}% and power of {100*power:.4f}%", report)
        self.assertIn(f"{100*(power-target):.4f} percentage points", report)
        self.assertIn(f"{100*best:.4f}%, with a cutoff of {cutoff} in {count} groups", report)

    def test_registered_grid_counts(self):
        self.assertEqual(len(self.data["masks"]), 4096)
        self.assertEqual(self.data["checks"][0]["edges"], 172032)
        self.assertEqual(self.data["checks"][0]["stress_tests"], 344064)
        self.assertEqual(sum(r["masks"] for r in self.data["protection"]), 4096)


if __name__ == "__main__":
    unittest.main()
