"""Preflight checks use fixed ballots and artificial examples."""

import gzip
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from .__main__ import CENSUS, CURVES, REPORT, compare, outcomes, pack
from .model import CELLS, N, RULES, simulate
from .schedule import ARMS, GRIDS, PANELS, census, check_schedules
from .score import decide, effects, feasibility, radius, score


class Displays(TestCase):
    def test_grid(self):
        self.assertEqual(len(set(CELLS)), 61)
        self.assertEqual(len(set(PANELS.values())), 12)
        census_by_panel = check_schedules()
        for g in GRIDS:
            ee, el, le, ll = (np.array(PANELS[g+a]) for a in ARMS)
            first = [3 if g == "M" else 2, 0, 0, 0]
            repeats = [0] + [1 if g == "M" else 2]*3
            for diff in (le-ee, ll-el):
                np.testing.assert_array_equal(diff, first)
            for diff in (el-ee, ll-le):
                np.testing.assert_array_equal(diff, repeats)
            for arm in ARMS:
                rows = census_by_panel[g+arm]
                self.assertEqual(len(rows), 240)
                self.assertIsNone(rows[0][-1])
                self.assertTrue(all(r[-1] == (2 if g == "C" else 1) for r in rows[1:]))

    def test_post_30(self):
        rows = check_schedules()
        for arm, expected in zip(ARMS, ([31,35,36,39], [31,37,38,41],
                                       [33,35,36,39], [33,37,38,41]), strict=True):
            self.assertEqual([r[0] for r in rows["P"+arm] if 30 in r[1:5]], expected)

    def test_bad_lags_or_overlap(self):
        for ages in [(0,5,6,9), (1,5,6,12), (1,5,5,9), (1,5,6), (1,5,6,7)]:
            with self.assertRaises(ValueError):
                census(ages, 1)

    def test_equal_advancement(self):
        self.assertEqual(sum(PANELS["MEL"]), 26)
        self.assertEqual(sum(PANELS["MLE"]), 26)

    def test_zero_pressure_control(self):
        signals = np.ones((240, 1))
        u = np.full_like(signals, .6)
        path = simulate("O", np.ones((1, 12)), signals, u, None)
        self.assertTrue((path[:, 12:] == 0).all())

    def test_first_switch_and_post_229(self):
        # At x=+1, draw .4 votes Casey without influence and votes Alex
        # under linear response to a single visible Alex.
        start = np.zeros((1, 12), dtype=np.int8)
        start[:, -1] = 1
        signals = np.ones((240, 1))
        draws = np.full_like(signals, .99)
        draws[[0, 239]] = .4
        draws[228] = 0
        for panel, ages in PANELS.items():
            votes = simulate("R", start, signals, draws, ages)[0, 12:]
            self.assertEqual(votes[0], 1 if ages[0] == 1 else -1)
            self.assertEqual(votes[-1], 1 if ages[-1] == 11 else -1)

    def test_hit_streak_and_censoring(self):
        path = np.zeros((4, 252), dtype=np.int8)
        path[0, 12:35] = 1
        path[1, 12:36] = -1
        path[2, -12:] = 1
        events, curve = outcomes(path, np.ones(4))
        np.testing.assert_array_equal(events["time"], [12,12,240,241])
        np.testing.assert_array_equal(events["sustained"], [0,1,0,0])
        np.testing.assert_array_equal(curve[-1], [1,3])


class Decisions(TestCase):
    def test_all_binary_combinations(self):
        for ee, el, le, ll in product((False, True), repeat=4):
            v = effects(ee, el, le, ll)
            self.assertEqual(v["J"], ee-ll)
            self.assertEqual(v["D"], le-el)
            self.assertEqual(v["I"], ee+ll-el-le)
            self.assertEqual(v["A"], (ee+el-le-ll)/2)
            self.assertEqual(v["B"], (ee+le-el-ll)/2)

    def test_bounds(self):
        feasibility()
        self.assertAlmostEqual(radius("D"), .0325876124303757)
        self.assertEqual(radius("I"), 2*radius("A"))

    def test_inclusive_thresholds(self):
        self.assertEqual(decide(.05, .09, False), "reproduced")
        self.assertEqual(decide(.01, .05, False), "stated")
        self.assertEqual(decide(-.01, .049, False), "refuted")
        self.assertEqual(decide(-.05, .05, True), "reproduced")
        self.assertEqual(decide(.05, .06, True), "stated")
        self.assertEqual(decide(-.09, -.051, True), "refuted")
        self.assertEqual(decide(.051, .07, True), "refuted")

    def test_repeat_only_forecast(self):
        hits = {(o,p,r): np.full(N, p[-1] == "E") for o in ("primary", "split")
                for p in PANELS for r in RULES}
        intervals, claims = score(hits)
        self.assertEqual((len(intervals), len(claims)), (150, 25))
        self.assertEqual(claims["L166"]["status"], "refuted")
        self.assertEqual(claims["L171"]["status"], "reproduced")
        self.assertEqual(claims["L176"]["status"], "refuted")
        self.assertEqual(claims["L179"]["status"], "reproduced")
        self.assertEqual(claims["L183"]["key"], "split/P/R/D")
        self.assertEqual(claims["L190"]["key"], "primary/M/T/D")

    def test_corruption(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            for f in (REPORT, CENSUS, CURVES):
                for directory in (a, b):
                    (Path(directory)/f).write_text("fixture")
            for directory, byte in ((a, 0), (b, 1)):
                (Path(directory)/"primary.bin.gz").write_bytes(gzip.compress(bytes([byte])))
            with self.assertRaisesRegex(ValueError, "primary.bin.gz"):
                compare(Path(a), Path(b))
            with self.assertRaises(ValueError):
                pack(np.full((1, 240), 2))


class IndependentChecks(TestCase):
    def test_bad_vote(self):
        from .audit import transitions
        start = np.zeros((1, 12), dtype=np.int8)
        signals = np.ones((1, 240), dtype=np.int8)
        votes = np.ones_like(signals)
        u = np.zeros_like(signals, dtype=float)
        transitions("R", (1,5,6,9), start, votes, signals, u)
        votes[0, 239] = -1
        with self.assertRaisesRegex(ValueError, "transition"):
            transitions("R", (1,5,6,9), start, votes, signals, u)

    def test_perturbed_interval_and_verdict(self):
        import json
        from .audit import HERE, audit_score
        result = json.loads((HERE/REPORT).read_text())
        audit_score(result)
        row = result["intervals"]["primary/P/V/D"]
        before = row["lower"]
        row["lower"] += .01
        with self.assertRaisesRegex(ValueError, "intervals"):
            audit_score(result)
        row["lower"] = before
        del result["claims"]["L189"]
        with self.assertRaisesRegex(ValueError, "decisions"):
            audit_score(result)

    def test_bad_panel(self):
        from .audit import HERE, schedules
        with TemporaryDirectory() as work:
            rows = (HERE/CENSUS).read_text().splitlines()
            rows[1] = "PEE,1,0,-4,-5,-7,20,"
            (Path(work)/CENSUS).write_text("\n".join(rows))
            with self.assertRaisesRegex(ValueError, "lags"):
                schedules(Path(work))


class ExploratoryChecks(TestCase):
    def test_equal_mean_and_overlap(self):
        from .followups import matched
        self.assertEqual(matched(), [("PLE", "MEE"), ("PLL", "MLL"), ("MEL", "MLE")])

    def test_cancelled_changes(self):
        from .followups import paired
        row = paired(np.array([True, False, False, False]),
                     np.array([False, True, False, False]))
        self.assertEqual((row["gained"], row["lost"]), (1, 1))
        self.assertEqual((row["net_pp"], row["changed_pct"]), (0, 50))

    def test_relative_gain(self):
        from .followups import scales
        low = np.arange(100) < 1
        high = np.arange(100) < 2
        row = scales(low, high)
        self.assertEqual((row["gain_pp"], row["relative_gain_pct"]), (1, 100))
        self.assertIsNone(scales(low & False, high)["relative_gain_pct"])
