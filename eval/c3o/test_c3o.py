"""C3o fixtures use artificial histories or stream blocks outside the study."""

import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from . import __main__ as driver
from . import audit, benchmark, model, score


class History(unittest.TestCase):
    def test_all_positions(self):
        a = np.arange(12)[:, None]
        b = a+20
        for k in range(1, 6):
            for s, x, y in (("P", a, b), ("L", b, a)):
                edited = model.transplant(a, b, s+str(k))
                np.testing.assert_array_equal(edited[:-2*k], x[:-2*k])
                np.testing.assert_array_equal(edited[-2*k:], y[-2*k:])
        with self.assertRaises(ValueError):
            model.transplant(a, b, "P6")

    def test_numerical_encoding(self):
        rng = np.random.default_rng(76)
        p, l = rng.integers(-1, 2, (2, 12, 60), dtype="i1")
        a, b = map(benchmark.encode, (p.T, l.T))
        for arm in model.ARMS:
            actual = model.transplant(p, l, arm).T
            np.testing.assert_array_equal(benchmark.encode(actual), benchmark.codes(a, b, arm))
        np.testing.assert_array_equal(benchmark.encode(np.ones((1, 12))), [0])
        np.testing.assert_array_equal(benchmark.encode(-np.ones((1, 12))), [9**5-1])

    def test_same_totals_next_vote_then_separation(self):
        zeros = np.zeros((12, 4), dtype="i1")
        private = np.ones((240, 4), dtype="i1")
        uniform = np.full((240, 4), .4)
        uniform[96:98] = .25  # Between the two keep cutoffs when age three becomes visible.
        for route in model.ROUTES:
            paths = [model.extend(model.transplant(zeros, zeros, a), route,
                                  private, uniform, model.lookup("V")) for a in ("HA", "HO")]
            a, o = paths
            np.testing.assert_array_equal(np.sort(a[:12], axis=0), np.sort(o[:12], axis=0))
            np.testing.assert_array_equal(a[12:14], o[12:14])
            self.assertTrue((a[14:16] != o[14:16]).all())
            model.controls("HO", o, {"HA": a})
            o[13, 1] *= -1
            with self.assertRaisesRegex(ValueError, "Hidden"):
                model.controls("HO", o, {"HA": a})

    def test_dropped_sixth_pair(self):
        x, u, _ = model.inputs("R", 87, 3)
        start = np.zeros((12, 3), dtype="i1")
        start[:2] = -1
        other = start.copy()
        other[:2] = 1
        a, b = [model.extend(s, "0011", x, u, model.lookup("R")) for s in (start, other)]
        model.controls("L5", a, {"P": b})
        a[-1] = 3
        with self.assertRaisesRegex(ValueError, "Five-pair"):
            model.controls("L5", a, {"P": b})

    def test_inclusive_clocks(self):
        ticks = [52, 53, 64, 65, 108, 109, 120]
        tape = np.zeros((158, len(ticks)), dtype="i1")
        for i, t in enumerate(ticks):
            tape[2*(t-47):2*(t-47)+12, i] = -1 if t < 100 else 1
        rows, curves = model.events(tape)
        self.assertEqual(rows[:, 0].tolist(), [0, 1, 1, 0, 0, 0, 0])
        self.assertEqual(rows[:, 3].tolist(), [0, 0, 0, 0, 0, 1, 1])
        self.assertEqual(curves[:, :2].sum(), 7)
        tape[:] = 0
        tape[14] = -1
        self.assertTrue((model.events(tape)[0][:, 4] == 1).all())

    def test_fresh_streams(self):
        a, b, c = [model.inputs(r, i, 11) for r, i in (("V", 81), ("T", 81), ("V", 82))]
        for j in range(3):
            self.assertEqual(np.array_equal(a[j], b[j]), j != 1)
            self.assertFalse(np.array_equal(a[j], c[j]))


class Decisions(unittest.TestCase):
    def test_support(self):
        score.feasibility()
        self.assertEqual(score.COUNT, 1110)
        self.assertLess(score.radius(model.N/(model.N-1), model.N), .0096)
        self.assertGreater(score.radius(0, model.N), 0)

    def test_balance_orientation(self):
        inputs = np.array([[12, 0, 0, 12, 2], [0, 12, 6, 0, 0]], dtype="u1")
        results = score.outcomes(inputs)
        self.assertEqual(results["E"].tolist(), [12, -12])
        self.assertEqual(results["L"].tolist(), [-12, 6])
        self.assertEqual(results["D"].tolist(), [0, 6])
        self.assertEqual(results["B"].tolist(), [2, 0])
        self.assertEqual(score.DEN, {"E": 24, "L": 24, "D": 12, "B": 2})

    def test_closed_bounds(self):
        for mode, lo, hi, expected in [("eq", -.01, .01, "reproduced"),
                                       ("eq", .01, .02, "stated"),
                                       ("eq", -.04, -.011, "refuted"),
                                       ("min", .01, .02, "reproduced"),
                                       ("min", .0, .01, "stated"),
                                       ("min", .0, .0099, "refuted")]:
            self.assertEqual(score.verdict(mode, [dict(lower=lo, upper=hi)]), expected)

    def test_reverse_direction_required_and_local_excluded(self):
        rows = [dict(route=r, voter=v, depth=k, treatment=a, control=b, field=f,
                     lower=.02 if r != "0000" else -.09, upper=.03 if r != "0000" else -.08)
                for r in model.ROUTES for v in "AB" for k, a, b, f in score.grid()]
        self.assertEqual(score.score("V", rows)["L501"], "reproduced")
        e = next(x for x in rows if x["control"] == "L1" and x["route"] == "0011"
                 and x["voter"] == "B" and x["field"] == "L")
        e.update(lower=-.001, upper=.001)
        self.assertEqual(score.score("V", rows)["L501"], "refuted")
        self.assertEqual(score.score("V", rows)["L521"], "refuted")
        with self.assertRaises(ValueError):
            score.score("V", rows[:-1]+rows[:1])


class Reconstruction(unittest.TestCase):
    def test_all_rules(self):
        for r in model.RULES:
            args = model.inputs(r, 80, 17)
            private, u, dates = audit.noise(r, 80, 17)
            graph = audit.graph(12)
            cut = audit.limits(r)
            starts = {}
            for a in "PL":
                full = model.natural(r, "1100", a+"BR", *args)
                starts[a], initial = audit.prefix(graph, "B", a, private, u, dates, cut)
                np.testing.assert_array_equal(initial, full[:, 10:106])
            for a in model.ARMS:
                first = audit.edit(starts, a)
                path, records, curve = audit.suffix(graph, first, private, u, cut)
                actual = model.extend(path[:, :12].T, "1100", *args[:2], model.lookup(r))
                np.testing.assert_array_equal(actual.T, path)
                observed, series = model.events(actual)
                np.testing.assert_array_equal(observed, records)
                np.testing.assert_array_equal(series, curve)

    def test_round_trip_and_corruption(self):
        source = audit.noise
        with TemporaryDirectory() as tmp, patch.object(driver, "inputs", side_effect=lambda r, b, n:
                model.inputs(r, 90+b, n)), patch.object(audit, "noise", side_effect=lambda r, b, n:
                source(r, 90+b, n)):
            folder = Path(tmp)
            driver.produce("W", folder, 2, 16)
            audit.audit("W", folder, 2, 16)
            doc = json.loads((folder/"W.json").read_text())
            path = folder/"W.bin.gz"
            raw = bytearray(gzip.decompress(path.read_bytes()))
            raw[128] ^= 1
            path.write_bytes(gzip.compress(raw))
            with self.assertRaisesRegex(ValueError, "cut state"):
                audit.audit("W", folder, 2, 16)
            rows = np.frombuffer(raw, "u1", offset=148*32).reshape(6, 14, 32, 5)
            doc["effects"][0]["lower"] -= .01
            with self.assertRaisesRegex(ValueError, "lower"):
                audit.recount(doc, "W", rows)

    def test_forced_numerical_law(self):
        kernel = np.zeros((9**5, 9))
        kernel[:, -1] = 1.
        values = benchmark.backward(kernel)
        np.testing.assert_allclose(values[[0, -1]], [[1, 0, 1, 0, 1]]*2, rtol=0, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
