"""C3m clock, assignment, numerical and corruption fixtures."""

import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits
from . import __main__ as driver
from . import audit, benchmark as dp, model, score


class Timing(unittest.TestCase):
    def setUp(self):
        self.dates = np.array([[6, 24, 12, 18], [12, 24, 12, 24],
                               [6, 18, 6, 24]], dtype="u1")

    def test_dose_and_owners(self):
        for arm in model.ARMS:
            assigned = model.assignments(arm, self.dates)
            times = np.full((6, 2, 3), 2, dtype="i1")
            for (t, g), (v, mask) in assigned.items():
                self.assertEqual(t % 6, 0)
                times[t//6, g] = np.where(mask, v, 2)
            np.testing.assert_array_equal(times, audit.calendar(arm, self.dates))
            for g, name in enumerate("AB"):
                dose = 0
                if arm[0] in "IS":
                    dose = 4
                elif name in arm:
                    dose = 4 if arm[0] == "P" else 1
                np.testing.assert_array_equal((times[:, g] <= 0).sum(axis=0), dose)

    def test_coincidence_counts(self):
        s, i = [audit.calendar(arm, self.dates) for arm in ("SZ", "IZ")]
        np.testing.assert_array_equal((s[1:5, 1] == i[1:5, 1]).sum(axis=0), [0, 4, 2])
        np.testing.assert_array_equal(s[:, 0], i[:, 0])

    def test_forced_turns(self):
        # Draw zero always selects +1. The peer stays free on a solo assignment.
        a = np.ones((240, 3), dtype="i1")
        path = model.simulate("V", "0011", "PBR", a, a*0., self.dates)
        np.testing.assert_array_equal(path[:, ::2], 1)
        for j, dates in enumerate(self.dates):
            np.testing.assert_array_equal(np.where(path[j, 11::2] < 0)[0],
                                          [0, *dates[2:], 30])

    def test_free_roster_at_36(self):
        path = np.ones((1, 252), dtype="i1")
        path[:, 10+2*30] = 0
        records, curves = model.events(path)
        np.testing.assert_array_equal(curves[29:36, 0], [0, 0, 0, 0, 0, 0, 1])
        self.assertEqual(records[0].tolist(), [0, 0, 0, 1, 0, 0, 0])

    def test_tick_36_hit_only(self):
        path = np.zeros((1, 252), dtype="i1")
        path[:, 12+2*30:12+2*36] = -1
        records, _ = model.events(path)
        self.assertEqual(records[0].tolist(), [12, 11, 12, 0, 1, 2, 24])

    def test_both_targets_and_last_day(self):
        path = np.ones((1, 252), dtype="i1")
        path[:, 12+2*89:12+2*95] = -1
        self.assertEqual(model.events(path)[0][0].tolist(), [0, 0, 0, 1, 1, 12, 0])
        path[:, 12+2*89] = 1
        self.assertEqual(model.events(path)[0][0, 4], 0)

    def test_late_boundaries(self):
        path = np.ones((1, 252), dtype="i1")
        path[:, 10+2*108] = 0
        path[:, 10+2*120] = 0
        self.assertEqual(model.events(path)[0][0, 2], 6)

    def test_invalid_arm(self):
        with self.assertRaises(ValueError):
            model.assignments("X", self.dates)


class Reconstruction(unittest.TestCase):
    def test_common_draws(self):
        s, u, dates = model.inputs("U", 16)
        t, v, same = model.inputs("V", 16)
        np.testing.assert_array_equal(s, t)
        np.testing.assert_array_equal(dates, same)
        self.assertFalse(np.array_equal(u, v))

    def test_every_rule(self):
        for rule in model.RULES:
            s, u, dates = model.inputs(rule, 16)
            idx, draws, when = audit.noise(rule, 16)
            np.testing.assert_array_equal(s, np.where(idx == 13, 1, -1))
            np.testing.assert_array_equal(u, draws)
            np.testing.assert_array_equal(dates, when)
            for route in model.ROUTES:
                path = model.simulate(rule, route, "IR", s, u, dates)
                other, record, curve = audit.rebuild(graph(int(route, 2)), "IR", idx,
                                                       draws, when, limits(rule))
                np.testing.assert_array_equal(path[:, 10:], other)
                mine, series = model.events(path)
                np.testing.assert_array_equal(mine, record)
                np.testing.assert_array_equal(series, np.array(curve)[:, 1:])

    def test_bad_prefix(self):
        dates = np.array([[6, 18, 6, 24]])
        with self.assertRaises(ValueError):
            audit.compare_paths("PAZ", np.zeros((1, 242)), {"AZ": np.ones((1, 242))}, dates)

    def test_corruption(self):
        n = 16
        with TemporaryDirectory() as d, patch.object(driver, "N", n), \
                patch.object(driver, "inputs", lambda rule: model.inputs(rule, n)), \
                patch.object(score, "RADIUS", np.sqrt(2*np.log(15600)/n)), \
                patch.object(driver, "feasibility", lambda: None):
            root = Path(d)
            driver.produce("W", root)
            audit.audit("W", root, n)
            doc, raw = root/"W.json", root/"W.bin.gz"
            original = doc.read_text()
            for field in ("claims", "effects", "cells"):
                data = json.loads(original)
                if field == "claims":
                    data[field]["L363"] = "bad"
                elif field == "effects":
                    data[field][0]["upper"] += .1
                else:
                    data[field]["0011"]["SZ"]["sha256"] = ""
                doc.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    audit.audit("W", root, n)
            doc.write_text(original)
            payload = gzip.decompress(raw.read_bytes())
            for j in (0, 4*n):
                segment = bytearray(payload)
                segment[j] ^= 1
                raw.write_bytes(gzip.compress(segment))
                with self.assertRaises(ValueError):
                    audit.audit("W", root, n)


class Decisions(unittest.TestCase):
    def test_support(self):
        score.feasibility()
        self.assertEqual(score.COUNT, 390)
        self.assertAlmostEqual(score.RADIUS, .017165314333010353)

    def test_closed_limits(self):
        def decide(k, lo, hi):
            return score.verdict(k, [dict(lower=lo, upper=hi)])
        self.assertEqual(decide("Impact", .05, .08), "reproduced")
        self.assertEqual(decide("RepeatZ", .02, .05), "stated")
        self.assertEqual(decide("Withdraw", -.02, .049), "refuted")
        self.assertEqual(decide("Tail", -.05, .05), "reproduced")
        self.assertEqual(decide("Fade", -.1, -.05), "stated")
        self.assertEqual(decide("Fade", -.1, -.051), "refuted")
        self.assertEqual(decide("Support", -.3, -.1), "reproduced")
        self.assertEqual(decide("Switch", .051, .08), "refuted")
        self.assertEqual(decide("Support", .02, .05), "reproduced")

    def test_required_cells(self):
        rows = [dict(route=r, metric=k, field=f, treatment=a, control=b, lower=.06, upper=.09)
                for r in model.ROUTES for k, f, a, b in score.comparisons()]
        rows[0].update(lower=.01, upper=.03)
        self.assertEqual(score.score("V", rows)["L365"], "reproduced")
        next(r for r in rows if r["route"] == "0011" and r["treatment"] == "PBR"
             and r["control"] == "LBR").update(lower=.01, upper=.03)
        self.assertEqual(score.score("V", rows)["L380"], "refuted")
        with self.assertRaises(ValueError):
            score.score("V", rows[:-1])


class Probabilities(unittest.TestCase):
    def test_override_marginalizes_other_voter(self):
        mass = np.arange(1, 10, dtype=float)
        np.testing.assert_array_equal(dp.impose(mass, "A", 1), [0, 0, 0, 12, 15, 18, 0, 0, 0])
        np.testing.assert_array_equal(dp.impose(mass, "B", 2), [0, 0, 6, 0, 0, 15, 0, 0, 24])
        self.assertEqual(dp.impose(mass, "AB", 2)[8], 45)

    def test_integrated_timing(self):
        kernel = np.zeros((dp.STATES, 9))
        kernel[:, 0] = 1.
        initial = np.zeros(dp.STATES)
        initial[0] = 1.
        # The first date is out of the five-pair state by the second date.
        shared = dp.window(initial, kernel, "SR", 2)
        independent = dp.window(initial, kernel, "IR", 2)
        np.testing.assert_array_equal(shared[:9], [.5, 0, 0, 0, 0, 0, 0, 0, .5])
        np.testing.assert_array_equal(independent[:9], [.25, 0, .25, 0, 0, 0, .25, 0, .25])

    def test_free_trajectory(self):
        kernel = np.zeros((dp.STATES, 9))
        kernel[:, 8] = 1.
        mass, early = dp.after_thirty(kernel, "AZ")
        self.assertEqual(mass[-1], 1.)
        self.assertEqual(early, 0.)
        np.testing.assert_allclose(dp.backward(kernel)[-1], [0, 0, 0, 1, 1], atol=1e-12)


if __name__ == "__main__":
    unittest.main()
