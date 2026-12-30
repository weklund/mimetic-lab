"""Boundary cases, exact counterexamples and publication checks for M6q."""

import re
import unittest

from .__main__ import AUDIT, DESIGN, LEAN, MAP, REPORT, check_map, check_report
from .ballots import Cells, Record, transition
from .experiment import evaluate
from .records import observation


class Ballots(unittest.TestCase):
    def test_invalid_records(self):
        for key in (Record(0, 1, 0, 0, 0), Record(2, 1, 2, 0, 1),
                    Record(2, 3, 1, 3, 2), Record(2, 3, 0, 1, -1)):
            with self.assertRaises(ValueError):
                key.bounds()

    def test_known_history_pair(self):
        # A,B remain. C,D leave. Last voters both support exclusion.
        for before, changes in ((0b0011, 0), (0b0101, 1), (0b1100, 2)):
            self.assertEqual(before.bit_count(), 2)
            self.assertEqual(transition(before, 3, 2), Cells(2-changes, changes, 0, 0))

    def test_tie_retains(self):
        self.assertTrue(Record(4, 3, 3, 2, 2).flip)
        self.assertFalse(Record(3, 4, 3, 1, 2).flip)

    def test_new_identity_even_in_same_position(self):
        self.assertEqual(transition(0b10, 0b01, 0), Cells(0, 0, 0, 0))
        self.assertEqual(transition(0b10, 0b01, 1), Cells(0, 1, 0, 0))
        self.assertEqual(transition(0b10, 0b01, 2), Cells(0, 1, 1, 0))

    def test_no_gain_can_still_force_a_change(self):
        v = Record(3, 2, 2, 3, 1).bounds()
        self.assertEqual((v["jmax"], v["rmin"], v["tmin"]), (0, 1, 1))

    def test_overlapping_margins_fail_on_flip(self):
        self.assertTrue(Record(2, 3, 2, 1, 2).flip)
        keep = transition(1, 5, 2)
        swap = transition(1, 6, 2)
        self.assertEqual(observation(keep, "XY"), observation(swap, "XY"))
        self.assertEqual((keep.j, keep.r, swap.j, swap.r), (0, 0, 1, 1))

    def test_arbitrary_size_and_unanimous_last_vote(self):
        c = 10**30
        v = Record(c+2, c+5, c, c-1, c+5).bounds()
        self.assertEqual((v["jmin"], v["jmax"], v["rmax"]), (1, 3, 0))


class Sweep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = evaluate()
        cls.rows = {tuple(r[k] for k in "nmcab"): r for r in cls.data["records"]}

    def test_whole_grid_and_controls(self):
        self.assertEqual(len(self.rows), 5845)
        self.assertEqual(sum(r["vectors"] for r in self.rows.values()), 415064)
        for (n, m, c, a, b), row in self.rows.items():
            if c == 0:
                self.assertEqual(row["T"], "0")
            if n == m == c and 2*a <= n and 2*b > m:
                self.assertGreater(row["jmin"], 0)
            if b == m:
                self.assertEqual(row["rmax"], 0)

    def test_reversing_time(self):
        for (n, m, c, a, b), row in self.rows.items():
            reverse = self.rows[m, n, c, b, a]
            self.assertEqual((row["J"], row["T"]), (reverse["R"], reverse["T"]))

    def test_parity_hole_and_announced(self):
        self.assertEqual(self.rows[2, 2, 2, 1, 1]["T"], "0 2")
        self.assertEqual(self.rows[4, 2, 2, 2, 2]["J"], "0 1 2")
        self.assertEqual(sum(r["gap"] for r in self.rows.values()), 91)

    def test_no_change_departure_limits(self):
        for r in self.data["thresholds"]:
            n, a = r["n"], r["a"]
            expected = (n-2*a+1, n-a) if a else ("-", "-")
            self.assertEqual((r["majority"], r["unanimity"]), expected)

    def test_denominators_and_integer_encoding(self):
        for row in self.data["departures"]:
            self.assertTrue(all(type(v) is int for k, v in row.items() if k != "n"))
            self.assertEqual(row["unchanged"]+row["forced"], row["flips"])
        all_rows = self.data["departures"][-1]
        self.assertEqual((all_rows["eligible_forced"], all_rows["eligible"]), (133, 151))
        self.assertEqual((all_rows["unanimous_unchanged"], all_rows["unanimous"]), (20, 90))

    def test_complete_minimal_sets(self):
        masks = {r["extra"] for r in self.data["minimal"] if r["domain"] == "all"}
        self.assertEqual(masks, {"XYK", "XYT", "XKT", "YKT"})
        missing = {(r["domain"], r["extra"]) for r in self.data["supplements"]
                   if r["both"] < r["records"]}
        self.assertEqual(missing, {(r["domain"], r["extra"]) for r in self.data["witnesses"]})

    def test_record_width_and_verdicts(self):
        self.assertEqual(sum(r["narrowed"] for r in self.rows.values()), 2099)
        self.assertEqual(sum(r["jmin"] > 0 for r in self.rows.values()), 714)
        self.assertEqual([r["claim"] for r in self.data["verdicts"] if r["status"] == "refuted"],
                         ["L1001", "L1003"])

    def test_report_tables(self):
        report = REPORT.read_text(encoding="utf-8")
        check_report(self.data, report)
        with self.assertRaisesRegex(ValueError, "report table"):
            check_report(self.data, report.replace("415064", "missing"))

    def test_each_guard_and_reported_status(self):
        args = self.data["verdicts"], DESIGN.read_text(encoding="utf-8")
        claims = MAP.read_text(encoding="utf-8")
        audit = AUDIT.read_text(encoding="utf-8")
        imports = (LEAN / "SackTheorem.lean").read_text(encoding="utf-8")
        check_map(*args, claims, audit, imports)
        guards = re.findall(r"^#guard_msgs in\n#print axioms MimeticLab\.VoteSwitches\.\w+$",
                            audit, re.M)
        self.assertEqual(len(guards), 13)
        for guard in guards:
            with self.subTest(guard=guard), self.assertRaisesRegex(ValueError, "guard "):
                check_map(*args, claims, audit.replace(guard, ""), imports)
        with self.assertRaisesRegex(ValueError, "audit import"):
            check_map(*args, claims, audit, "")
        changed = claims.replace("id: L1003", "id: removed")
        with self.assertRaisesRegex(ValueError, "L1003"):
            check_map(*args, changed, audit, imports)
        start = claims.index("  - id: L1001\n")
        changed = claims[:start] + claims[start:].replace("status: refuted", "status: reproduced", 1)
        with self.assertRaisesRegex(ValueError, "claim decision L1001"):
            check_map(*args, changed, audit, imports)
