"""C3n fixtures use artificial tapes or blocks outside the registered sample."""

import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits
from eval.c3m.model import simulate as prior
from . import __main__ as driver
from . import audit, benchmark, model, score


class Outcomes(unittest.TestCase):
    @staticmethod
    def at(t, value, path, col):
        path[2*t:2*t+12, col] = value

    def test_all_boundaries(self):
        ticks = [35, 36, 47, 48, 108, 109, 120, 121, 228, 229, 240]
        path = np.zeros((492, len(ticks)), dtype="i1")
        for i, tick in enumerate(ticks):
            self.at(tick, -1, path, i)
        rows, curves = model.events(path)
        self.assertEqual(curves[:, 0].sum(), len(ticks))
        for j, pair in enumerate([(36, 47), (109, 120), (229, 240)]):
            expected = [int(t in pair) for t in ticks]
            self.assertEqual(rows[:, 3*j].tolist(), expected)
            self.assertEqual(rows[:, 3*j+2].tolist(), [12-k for k in expected])

    def test_first_label_and_switch(self):
        path = np.zeros((492, 4), dtype="i1")
        self.at(36, -1, path, 0)
        self.at(47, 1, path, 0)
        self.at(120, -1, path, 0)
        self.at(37, 1, path, 1)
        self.at(109, -1, path, 1)
        self.at(44, 1, path, 2)
        self.at(115, 1, path, 2)
        rows, _ = model.events(path)
        self.assertEqual(rows[0, :3].tolist(), [1, 1, 10])
        self.assertEqual(rows[:, 9:].tolist(), [[0, 0], [1, 0], [1, 1], [2, 2]])
        self.assertEqual(model.summarize(rows)["joint"], [[1, 0, 0], [1, 1, 0], [0, 0, 1]])
        self.assertEqual(model.outcomes(rows)[:, 9:].tolist(), [[1, 0], [0, 0], [0, 1], [0, 0]])

    def test_continuing_run_and_no_hits(self):
        path = np.ones((492, 2), dtype="i1")
        path[:, 1] = 0
        rows, _ = model.events(path)
        self.assertEqual(rows[:, 9:].tolist(), [[1, 1], [2, 2]])
        rows[0, 0] = 13
        with self.assertRaises(ValueError):
            model.summarize(rows)

    def test_last_override_expires(self):
        dates = np.array([[6, 18, 12, 24], [12, 24, 6, 18]], dtype="u1")
        private = np.ones((480, 2), dtype="i1")
        for arm in model.ARMS:
            path = model.simulate("V", "1100", arm, private, np.zeros_like(private), dates)
            g = int(arm[1] == "B")
            for i in range(2):
                times = np.flatnonzero(path[10+g::2, i] == -1).tolist()
                expected = [30] if arm[0] == "L" else [0, *dates[i, 2*g:2*g+2], 30]
                self.assertEqual(times, expected)
            rows, counts = model.events(path)
            self.assertEqual(counts[34].tolist(), [0, 0, 2])
            self.assertEqual(counts[35].tolist(), [0, 2, 0])
            self.assertTrue((rows[:, 1] == 12).all())


class Decisions(unittest.TestCase):
    def test_precision(self):
        score.feasibility()
        self.assertEqual(score.COUNT, 330)
        self.assertLess(score.radius(model.N/(model.N-1), model.N), .009)
        self.assertGreater(score.radius(0., model.N), 0)

    def test_closed_and_strict(self):
        for mode, a, b, expected in [
            ("positive", 0., .1, "stated"), ("positive", -.1, 0., "refuted"),
            ("positive", .0001, .1, "reproduced"), ("min", .01, .02, "reproduced"),
            ("min", -.1, .01, "stated"), ("min", -.1, .009, "refuted"),
            ("eq", -.01, .01, "reproduced"), ("eq", .01, .02, "stated"),
            ("eq", -.03, -.011, "refuted")]:
            self.assertEqual(score.decision(mode, a, b), expected)

    def test_sign_and_variance(self):
        a = np.array([[12, 0, 0]*3+[0, 0], [0, 0, 12]*3+[2, 2]], dtype="u1")
        b = np.array([[0, 12, 0]*3+[1, 1], [0, 0, 12]*3+[2, 2]], dtype="u1")
        rows = list(score.differences("0011", "B", {"PBR": a, "LBR": b}))
        for e in rows:
            divided = e["field"].endswith("D")
            self.assertEqual(e["estimate"], 0 if divided else .5)
            self.assertEqual(e["variance"], 0 if divided else .5)

    def test_local_exclusion_and_reused_intervals(self):
        rows = [dict(field=f, route=r, voter=g, lower=-.99 if r == "0000" else .01,
                     upper=-.98 if r == "0000" else .02)
                for r in model.ROUTES for g in "AB" for f in model.FIELDS]
        labels = score.score("V", rows)
        self.assertEqual(labels["L450"], "reproduced")
        self.assertEqual(labels["L465"], "stated")
        next(x for x in rows if x["route"] == "1100" and x["field"] == "XA").update(
            lower=-.05, upper=-.03)
        self.assertEqual(score.score("V", rows)["L450"], "refuted")
        with self.assertRaises(ValueError):
            score.score("V", rows[1:]+rows[1:2])


class Reconstruction(unittest.TestCase):
    def test_all_rules_and_original_prefix(self):
        for rule in model.RULES:
            args = model.inputs(rule, 99, 17)
            decoded = audit.noise(rule, 99, 17)
            for arm in model.ARMS:
                path = model.simulate(rule, "0011", arm, *args)
                np.testing.assert_array_equal(path[:252].T, prior(rule, "0011", arm, *args))
                votes, obs, counts = audit.rebuild(graph(3), arm, *decoded, limits(rule))
                np.testing.assert_array_equal(path[10:].T, votes)
                expected, curve = model.events(path)
                np.testing.assert_array_equal(expected, obs)
                np.testing.assert_array_equal(curve, counts)

    def test_sample_separation(self):
        x, y, z = (model.inputs(r, i, 10) for r, i in [("R", 96), ("T", 96), ("R", 97)])
        for i in range(3):
            self.assertEqual(np.array_equal(x[i], y[i]), i != 1)
            self.assertFalse(np.array_equal(x[i], z[i]))

    def test_untouched_and_corrupt_archive(self):
        original = audit.noise
        with TemporaryDirectory() as tmp, patch.object(driver, "inputs", side_effect=lambda r, b, n:
                model.inputs(r, b+100, n)), patch.object(audit, "noise", side_effect=lambda r, b, n:
                original(r, b+100, n)):
            folder = Path(tmp)
            driver.produce("R", folder, 2, 32)
            audit.audit("R", folder, 2, 32)
            p = folder/"R.bin.gz"
            raw = bytearray(gzip.decompress(p.read_bytes()))
            raw[-1] ^= 1
            p.write_bytes(gzip.compress(raw))
            with self.assertRaisesRegex(ValueError, "first hits"):
                audit.audit("R", folder, 2, 32)
            doc = json.loads((folder/"R.json").read_text())
            rows = np.frombuffer(raw, "u1", offset=4*64).reshape(3, 4, 64, 11)
            raw[-1] ^= 1
            doc["effects"][0]["upper"] += .001
            with self.assertRaisesRegex(ValueError, "upper"):
                audit.recount(doc, "R", rows)

    def test_absorbing_first_label(self):
        kernel = np.zeros((9**5, 9))
        kernel[:, 0] = 1
        kernel[-1, 0], kernel[-1, -1] = .5, .5
        initial = np.zeros(9**5)
        initial[-1] = 1
        # Half hit the alternative immediately. The rest first hit original at step six.
        for ticks, expected in [(1, [.5, 0., .5]), (6, [.5, .5, 0.]), (12, [.5, .5, 0.])]:
            tags = benchmark.tagged(initial, kernel, ticks)
            np.testing.assert_allclose(tags.sum(axis=1), expected, rtol=0, atol=1e-13)


if __name__ == "__main__":
    unittest.main()
