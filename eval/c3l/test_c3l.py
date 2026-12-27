"""C3l tests use artificial ballots and small deterministic fixtures."""

import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits
from eval.c3k.benchmark import transition
from . import audit, benchmark, model, score
from . import __main__ as driver


def forced(arm, sign):
    tape = np.ones((1, 132), dtype="i1")
    tape[0, 10:12] = [model.VOTES[c] for c in arm]
    tape[0, 12:] = sign
    return tape


class TestEvents(unittest.TestCase):
    def test_original_clock(self):
        for arm in model.ARMS:
            record, _ = model.events(forced(arm, 1))
            self.assertEqual(record.tolist(), [[1 if arm == "KK" else 6, 61, 1]])

    def test_alternative_clock(self):
        for arm in model.ARMS:
            record, _ = model.events(forced(arm, -1))
            self.assertEqual(record.tolist(), [[61, 5 if arm == "RR" else 6, -1]])

    def test_neither(self):
        record, curve = model.events(forced("RK", 0))
        self.assertEqual(record.tolist(), [[61, 61, 0]])
        self.assertTrue(model.outcomes(record)["neither"][0])
        self.assertFalse(curve.any())

    def test_original_then_switch(self):
        path = forced("KR", 1)
        path[:, 24:] = -1
        record, curve = model.events(path)
        self.assertEqual(record.tolist(), [[6, 12, -1]])
        self.assertEqual(curve[-1].tolist(), [1, 0, 1, 1, 0, 1])
        flags = model.outcomes(record)
        self.assertTrue(flags["ever"][0] and flags["early"][0])
        self.assertFalse(flags["alternative"][0])

    def test_switch_then_original(self):
        path = forced("RR", -1)
        path[:, 22:] = 1
        record, curve = model.events(path)
        self.assertEqual(record.tolist(), [[11, 5, 1]])
        self.assertEqual(curve[-1].tolist(), [0, 1, 1, 1, 1, 0])
        self.assertFalse(model.outcomes(record)["early"][0])

    def test_deadline(self):
        path = forced("RK", 0)
        path[:, -12:] = -1
        self.assertEqual(model.events(path)[0].tolist(), [[61, 60, -1]])
        path[:, -12] = 0
        self.assertEqual(model.events(path)[0].tolist(), [[61, 61, 0]])

    def test_early_boundary(self):
        flags = model.outcomes(np.array([[12, 61, 0], [13, 61, 0]]))
        self.assertEqual(flags["early"].tolist(), [True, False])

    def test_impossible_clocks_rejected(self):
        for row in ([5, 61, 0], [61, 5, -1], [6, 11, 0], [61, 61, 2]):
            with self.assertRaises(ValueError):
                audit.clocks("KR", np.array([row]))


class TestLaws(unittest.TestCase):
    def test_rebuild(self):
        # Compare the full path, not just endpoint counts.
        for rule in model.RULES:
            signals, draws = model.inputs(rule, n=16)
            idx, u = audit.noise(rule, n=16)
            np.testing.assert_array_equal(draws, u)
            np.testing.assert_array_equal(signals, np.where(idx == 13, 1, -1))
            for route in model.ROUTES:
                path = model.simulate(rule, route, "ZR", signals, draws)
                tape, record, curve = audit.rebuild(graph(int(route, 2)), 0, -1, idx, u,
                                                     limits(rule))
                np.testing.assert_array_equal(path[:, 12:], tape)
                mine, series = model.events(path)
                np.testing.assert_array_equal(mine, record)
                np.testing.assert_array_equal(series, np.array(curve)[:, 1:])

    def test_common_evidence(self):
        a, x = model.inputs("U", n=16)
        b, y = model.inputs("W", n=16)
        np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(x, y))

    def test_first_step(self):
        kernel = transition("U", "1100")
        v = benchmark.advance(kernel, np.zeros((9**5, 3)))
        np.testing.assert_allclose(v[0], [kernel[0, 0], 0, 0])
        np.testing.assert_allclose(v[-1], [0, kernel[-1, -1], kernel[-1, -1]])
        self.assertFalse(v[1:-1].any())

    def test_continues_after_original(self):
        kernel = np.zeros((9**5, 9))
        kernel[:, 0] = 1
        v = benchmark.advance(kernel, np.full((9**5, 3), .25))
        np.testing.assert_array_equal(v[0], [1, 0, .25])

    def test_benchmark_corruption(self):
        with self.assertRaises(AssertionError):
            benchmark.compare({"p": .5}, {"p": .51})

    def test_support_and_precision(self):
        score.feasibility()
        self.assertEqual(score.COUNT, 225)
        self.assertAlmostEqual(score.RADIUS, .016669191164893)

    def test_thresholds(self):
        def flag(a, b, eq=False):
            return score.decision([dict(lower=a, upper=b)], eq)
        self.assertEqual(flag(.05, .08), "reproduced")
        self.assertEqual(flag(.01, .05), "stated")
        self.assertEqual(flag(.01, .049), "refuted")
        self.assertEqual(flag(-.05, .05, True), "reproduced")
        self.assertEqual(flag(-.07, -.05, True), "stated")
        self.assertEqual(flag(-.08, -.06, True), "refuted")

    def test_both_routes_and_both_voters(self):
        rows = [dict(route=r, metric=k, side=s, lower=.07, upper=.11)
                for r in model.ROUTES for k, s, *_ in score.comparisons()]
        rows[0].update(lower=0, upper=.03)
        self.assertEqual(score.score("V", rows)["L325"], "reproduced")
        next(v for v in rows if v["metric"] == "Early" and v["side"] == "B"
             and v["route"] == "0011").update(lower=0, upper=.03)
        self.assertEqual(score.score("V", rows)["L325"], "refuted")
        with self.assertRaises(ValueError):
            score.score("V", rows[:-1])

    def test_audit_detects_corruption(self):
        # Small fixture with a matching wider interval for both implementations.
        with TemporaryDirectory() as d, patch.object(driver, "N", 32), \
                patch.object(driver, "inputs", lambda r: model.inputs(r, 32)), \
                patch.object(audit, "N", 32), \
                patch.object(audit, "noise", lambda r, f=audit.noise: f(r, 32)), \
                patch.object(score, "RADIUS", np.sqrt(2*np.log(9000)/32)), \
                patch.object(driver, "feasibility", lambda: None):
            root = Path(d)
            driver.produce("W", root)
            audit.audit("W", root)
            doc, raw = root/"W.json", root/"W.bin.gz"
            original = json.loads(doc.read_text())
            for field in ("claims", "cells", "effects"):
                bad = json.loads(doc.read_text())
                if field == "claims":
                    bad[field]["L323"] = "changed"
                elif field == "cells":
                    bad[field]["1100"]["KR"]["sha256"] = ""
                else:
                    bad[field][0]["lower"] += 1
                doc.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    audit.audit("W", root)
                doc.write_text(json.dumps(original))
            data = bytearray(gzip.decompress(raw.read_bytes()))
            data[2] ^= 1
            raw.write_bytes(gzip.compress(data))
            with self.assertRaises(ValueError):
                audit.audit("W", root)


if __name__ == "__main__":
    unittest.main()
