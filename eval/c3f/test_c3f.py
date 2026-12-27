"""Preflight schedule, outcome and scoring checks on fixed examples."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from .__main__ import CURVES, REPORT, compare, outcomes
from .model import CELLS, simulate, survival_control
from .schedule import (FOLLOW, PANELS, SAMPLES, STEPS, check_schedules,
                       diagnostics, lags)
from .score import TESTS, combine, effects, feasibility, interval


class Schedules(TestCase):
    def test_balance(self):
        check_schedules()
        self.assertEqual(len(set(CELLS)), 56)
        self.assertEqual(len(set(map(tuple, SAMPLES))), 330)
        np.testing.assert_array_equal(SAMPLES[0], [11, 10, 9, 8])
        np.testing.assert_array_equal(SAMPLES[-1], [4, 3, 2, 1])
        self.assertTrue((np.diff(SAMPLES.astype(int), axis=1) < 0).all())

    def test_explicit_lags(self):
        specs = {"F0": [1, 4, 6, 9], "F2": [1, 2, 8, 9], "D0": [3, 6, 8, 11],
                 "D2": [3, 4, 10, 11], "F3": [1, 2, 3, 4], "D3": [3, 4, 5, 6]}
        for p, row in specs.items():
            panel = lags(p, np.arange(4), None)
            np.testing.assert_array_equal(panel[0, 0], row)
            self.assertEqual(diagnostics(panel)["overlap"][int(p[1])], 4*239)

    def test_four_phases_and_expiration(self):
        for p in PANELS:
            if p == "S":
                continue
            ages = lags(p, np.arange(4), None)
            d = diagnostics(ages)
            self.assertEqual(d["first"][1 if p[0] == "F" else 3], 4*FOLLOW)
            self.assertEqual(d["appearances"][4], 4*FOLLOW)
            self.assertEqual(sum(d["lags"]), 4*4*STEPS)
            for b in range(4):
                for i in (0, 1, 7, 228):
                    visits = [j for j in range(1, 12) if j in ages[i+j, b]]
                    self.assertEqual(len(visits), 4)
                    self.assertEqual(visits[0], 1 if p[0] == "F" else 3)

    def test_never_shown(self):
        example = np.zeros((1, STEPS), dtype=np.int32)
        # Exclude vote zero at each of the following eleven visits.
        for j in range(1, 12):
            example[0, j] = next(i for i, row in enumerate(SAMPLES) if j not in row)
        s = diagnostics(lags("S", np.zeros(1), example))
        self.assertEqual(s["first"][0], 1)
        self.assertEqual(s["appearances"][0], 1)
        self.assertEqual(sum(s["overlap"]), 239)

    def test_duplicate_and_self(self):
        for value in (0, 2, 12):
            ages = lags("F3", np.arange(1), None).copy()
            ages[0, 0, 0] = value
            with self.assertRaises(ValueError):
                diagnostics(ages)

    def test_immediate_and_delayed(self):
        start = np.zeros((1, 12), dtype=np.int8)
        start[0, -1] = 1
        signal = np.full((240, 1), -1, dtype=np.int8)
        uniform = np.full((240, 1), .25)
        for panel, expected in (("F3", 1), ("D3", -1)):
            path = simulate("R", start, signal, uniform, lags(panel, np.arange(1), None))
            self.assertEqual(path[0, 12], expected)
        # Last visit uses positions after column 240 without index wraparound.
        uniform[:-1] = .999
        uniform[-5:-1] = 0
        repeated = simulate("R", start, signal, uniform, lags("F3", np.arange(1), None))
        self.assertEqual(repeated[0, -1], 1)

    def test_survival_and_duration(self):
        pairs = list(survival_control())
        self.assertEqual(len(pairs), 24)
        path = np.zeros((3, 252), dtype=np.int8)
        path[0, -24:] = 1
        path[1, -23:] = -1
        s, _ = outcomes(path, np.ones(3))
        np.testing.assert_array_equal(s["time"], [228, 229, 241])
        np.testing.assert_array_equal(s["sustained"], [1, 0, 0])


class Decisions(TestCase):
    def test_contrasts(self):
        feasibility()
        self.assertEqual(len(TESTS), 13)
        result = effects(dict(F0=.8, D0=.6, F2=.7, D2=.4), "0", "2")
        self.assertAlmostEqual(result["speed"], .25)
        self.assertAlmostEqual(result["overlap"], -.15)
        self.assertAlmostEqual(result["advantage"], .10)
        self.assertAlmostEqual(result["interaction"], .10)

    def test_equivalence_and_minima(self):
        for estimate, state in [(0, "reproduced"), (.05, "stated"), (.09, "refuted"),
                                (-.09, "refuted")]:
            self.assertEqual(interval(estimate, 2, -.05)["status"], state)
        radius = interval(0, 2, .05)["upper"]
        self.assertEqual(interval(0, 2, -radius)["status"], "reproduced")
        self.assertEqual(interval(0, 2, radius)["status"], "stated")
        self.assertEqual(combine(["stated", "refuted"]), "refuted")
        self.assertEqual(combine(["stated", "reproduced"]), "stated")

    def test_partial_archive(self):
        with TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"a", Path(tmp)/"b"
            for folder in (a, b):
                folder.mkdir()
                for name in (CURVES, REPORT):
                    (folder/name).touch()
                for name in ("primary", "split"):
                    (folder/f"{name}.bin.gz").write_bytes(gzip.compress(b"a"))
            compare(a, b)
            (b/"split.bin.gz").write_bytes(gzip.compress(b"aa"))
            for first, second in ((a, b), (b, a)):
                with self.assertRaises(ValueError):
                    compare(first, second)

class IndependentRecount(TestCase):
    def test_exposures_by_post_identity(self):
        from .audit import schedule_counts
        phase = np.array([0, 0, 0, 1, 2, 2, 3], dtype=np.int32)
        samples = (np.arange(len(phase)*240).reshape(-1, 240)*71) % 330
        for panel in PANELS:
            expected = schedule_counts(panel, phase, samples)
            self.assertEqual(diagnostics(lags(panel, phase, samples)), expected)

    def test_recovery_after_first_break(self):
        from .audit import recount
        tape = np.zeros((4, 252), dtype=np.int8)
        tape[0, 12:24] = 1
        tape[0, -30:] = -1
        tape[1, -23:] = 1
        tape[2, -24:] = -1
        h = np.array([1, -1, 1, -1])
        totals, curves = recount(tape[:, :12], tape[:, 12:], h)
        events, path = outcomes(tape, h)
        self.assertEqual(totals, {k: int(v.sum()) for k, v in events.items()})
        self.assertEqual(totals["sustained"], 2)
        self.assertEqual(totals["alex"], 2)
        np.testing.assert_array_equal(np.array(curves)[:, 1:], path)

    def test_audit_rejects_missing_or_changed_component(self):
        import json
        from .audit import HERE, audit_score
        result = json.loads((HERE/"results.json").read_text())
        audit_score(result)
        parts = result["claims"]["L156"]["parts"]
        parts[0]["estimate"] += .01
        with self.assertRaises(ValueError):
            audit_score(result)
        parts.pop(0)
        with self.assertRaises(ValueError):
            audit_score(result)


class Followups(TestCase):
    def test_transient_and_miss(self):
        from .followups import passage
        votes = np.zeros((2, 240), dtype=np.int8)
        votes[0, :12] = -1
        np.testing.assert_array_equal(passage(np.zeros((2, 12)), votes), [12, 241])

    def test_cancellation_and_family_weights(self):
        from .followups import summarize
        first = {p: np.full((5, 2), 241) for p in ("F0", "F2", "D0", "D2")}
        first["F0"][3, 0] = 60
        first["F2"][3, 1] = 120
        result = summarize(first)
        pool = result["overlap"]["pooled"]
        self.assertEqual((pool["net_pp"], pool["changed_pct"]), (0, 10))
        self.assertEqual(result["without_V_pp"], 0)
        self.assertEqual(result["RV_share_pct"], 100)
        self.assertEqual(list(result["speed_pp"].values()), [0, 5, 10, 10, 10])
