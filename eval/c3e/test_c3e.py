"""Fixed-roster checks and scoring boundaries independent of the results."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from .__main__ import CURVES, REPORT, check_sign, compare, pack
from .model import (CELLS, PANELS, RULES, SAMPLES, check_controls, lead, outcomes,
                    pressure, survival, visible)
from .score import TESTS, decompose, feasibility, interval, verdict


class Panels(TestCase):
    def test_composition(self):
        self.assertEqual(len(set(CELLS)), 51)
        self.assertEqual(len(set(map(tuple, SAMPLES))), 330)
        np.testing.assert_array_equal(SAMPLES[0], [0, 1, 2, 3])
        np.testing.assert_array_equal(SAMPLES[-1], [7, 8, 9, 10])
        self.assertTrue((np.diff(SAMPLES, axis=1) > 0).all())
        np.testing.assert_array_equal(np.bincount(SAMPLES.flatten()), [120]*11)

    def test_all_samples_on_fixed_rosters(self):
        for row in ([0]*11, [1]+[0]*10, [1]*5+[-1]*5+[0],
                    [-1]*7+[1]*4, [1]*11, [-1]*11):
            others = np.tile(row, (330, 1)).T
            cols = np.arange(330)
            for w in (4, 7, 11):
                def dose(p):
                    return lead(p, visible(p, others, cols, cols))
                actual = dose(f"S{w}")
                self.assertAlmostEqual(actual.mean(), sum(row)*w/11)
                np.testing.assert_allclose(dose(f"A{w}"), actual.mean(), atol=1e-14)
                np.testing.assert_allclose(dose(f"R{w}"), sum(row[-4:])*w/4)
                self.assertTrue(np.all(np.abs(actual) <= w))
            np.testing.assert_array_equal(dose("C"), min(4, max(-4, sum(row))))

    def test_unit_cases_and_thresholds(self):
        sums = np.array([-11, -3, 0, 3, 11])
        np.testing.assert_allclose(lead("A4", sums), [-4, -12/11, 0, 12/11, 4])
        np.testing.assert_array_equal(lead("C", sums), [-4, -3, 0, 3, 4])
        np.testing.assert_array_equal(lead("A11", sums), sums)
        np.testing.assert_array_equal(lead("S11", np.array([1, 4])), [2.75, 11])
        p = pressure("T", lead("A11", sums), 4)
        self.assertTrue(p[3] > 0 and p[2] == 0 and p[1] == -p[3])
        self.assertEqual(pressure("T", lead("S11", np.array([1])), 4)[0], 0)

    def test_controls(self):
        check_controls()
        for r in RULES:
            for p in PANELS:
                self.assertEqual(survival(p, r, 1, 1), survival(p, r, -1, -1))
        check_sign(dict.fromkeys(PANELS, b"abc"))
        with self.assertRaises(ValueError):
            check_sign(dict(dict.fromkeys(PANELS, b"abc"), S7=b"abd"))

    def test_boundary_times(self):
        votes = np.zeros((5, 252), dtype=np.int8)
        votes[1, -12:] = 1
        votes[2, -23:] = -1
        votes[3, -24:] = -1
        votes[4, 12:24] = 1
        votes[4, -24:] = -1
        s, curve = outcomes(votes, np.array([1, 1, -1, 1, 1]))
        np.testing.assert_array_equal(s["time"], [241, 240, 229, 228, 12])
        np.testing.assert_array_equal(s["sustained"], [0, 0, 0, 1, 1])
        np.testing.assert_array_equal(s["aligned"], [0, 1, 1, 0, 1])
        np.testing.assert_array_equal(curve[-1], [4, 4])


class Decisions(TestCase):
    def test_geometry(self):
        feasibility()
        self.assertEqual(len(TESTS), 12)
        self.assertEqual(sum(len(v[-1]) for v in TESTS.values()), 19)
        for estimate, expected in [(0, "reproduced"), (.05, "stated"),
                                   (.1, "refuted"), (-.1, "refuted")]:
            self.assertEqual(interval(estimate, 2, -.05, .05)["status"], expected)
        self.assertEqual(interval(.2, 2, .2, None)["status"], "stated")
        self.assertEqual(verdict(["refuted", "stated"]), "refuted")
        self.assertEqual(verdict(["reproduced", "stated"]), "stated")

    def test_inclusive_cutoffs(self):
        half = interval(0, 2, 0, None)["upper"]
        self.assertEqual(interval(0, 2, -half, half)["status"], "reproduced")
        self.assertEqual(interval(0, 2, -half, None)["status"], "reproduced")
        self.assertEqual(interval(0, 2, half, None)["status"], "stated")

    def test_both_routes_and_negative_visibility(self):
        result = decompose(dict(A11=130, S11=190, A4=40, S4=70, R4=60, R11=90))
        self.assertLess(result["visibility"], 0)
        self.assertAlmostEqual(result["dominance"], result["weight"] + result["visibility"])
        for route in (("weight", "visibility", "sampling"),
                      ("recent_weight", "sampling_high", "visibility_high")):
            self.assertAlmostEqual(sum(result[k] for k in route), result["diagonal"])

    def test_trits(self):
        values = np.array([[1, 0, -1, 0, 0], [-1]*5], dtype=np.int8)
        self.assertEqual(pack(values), bytes([19, 242]))
        with self.assertRaises(ValueError):
            pack(np.array([[0]*4+[3]]))

    def test_truncated_and_extra_data(self):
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

class IndependentAudit(TestCase):
    def test_all_trits_and_invalid_code(self):
        from .audit import unpack
        data = np.tile(np.arange(243, dtype=np.uint8)[:, None], (1, 48)).tobytes()
        self.assertEqual(pack(unpack(data, 243)), data)
        with self.assertRaises(ValueError):
            unpack(bytes([243])*48, 1)

    def test_selector_and_recount(self):
        from .audit import recount
        from .model import exposure_summary, simulate
        n = 3
        start = np.zeros((n, 12), dtype=np.int8)
        start[:, -1] = 1
        x = np.ones((240, n), dtype=np.int8)
        x[::2] *= -1
        samples = (np.arange(720).reshape(240, n)*7) % 330
        uniform = np.tile([.1, .6, .9], (240, 1))
        h = np.array([1, -1, 1])
        for panel, rule in CELLS:
            path, hist = simulate(panel, rule, start, x, samples, uniform)
            expected, curve = recount(start, path[:, 12:], h, panel, rule, samples.T)
            summary, lines = outcomes(path, h)
            result = {k: int(v.sum()) for k, v in summary.items()}
            result.update(exposure_summary(panel, rule, hist))
            self.assertEqual(expected, result)
            np.testing.assert_array_equal(np.array(curve)[:, 1:], lines)

    def test_independent_decision_audit_rejects_corruption(self):
        import json
        from .audit import HERE, decisions
        result = json.loads((HERE/"results.json").read_text())
        claims = result["claims"]
        decisions(result["cells"], claims, result["decomposition"])
        claims["L144"]["parts"].pop("A11-S4")
        with self.assertRaises(ValueError):
            decisions(result["cells"], claims, result["decomposition"])
