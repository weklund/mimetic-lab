"""C3p fixtures use artificial histories and blocks outside the registered sample."""

import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from . import __main__ as driver
from . import audit, benchmark, model, score


class Clock(unittest.TestCase):
    def test_pair_positions_and_totals(self):
        base = np.zeros((12, 2), dtype="i1")
        base[[3, 8]] = 1
        a, b = [model.edit(base, s) for s in "FS"]
        np.testing.assert_array_equal(a[4:8, 0], [-1, -1, 1, 1])
        np.testing.assert_array_equal(a[4:8], b[4:8][::-1])
        np.testing.assert_array_equal(a.reshape(6, 2, 2).sum(0), b.reshape(6, 2, 2).sum(0))
        self.assertFalse(base[4:8].any())
        for route in model.ROUTES:
            audit.exposure(audit.graph(int(route, 2)))

    def test_symmetry_arbitrary_pairs_and_overrides(self):
        signals = model.inputs("V", 97, 128)
        a = np.random.default_rng(30).integers(-1, 2, (12, 128), dtype="i1")
        b = a.copy()
        b[4:6], b[6:8] = a[6:8], a[4:6]
        for route in model.ROUTES:
            plan = {(t, g): (z, True) for t, z in ((48, 1), (50, -1)) for g in range(2)}
            x, y = [model.evolve(p, 48, 120, route, signals, model.lookup("V"), plan) for p in (a, b)]
            np.testing.assert_array_equal(x[8:], y[8:])
            self.assertTrue((x[12:14] == 1).all() and (x[16:18] == -1).all())
            self.assertFalse(np.array_equal(x[6:8], y[6:8]))

    def test_bad_control(self):
        noise = model.inputs("R", 78, 33)
        f, s = [model.controlled(model.edit(np.zeros((12, 33)), o), "1100", noise,
                                 model.lookup("R")) for o in "FS"]
        model.control(f, s)
        for row in (5, 12, 15, 16, 18):
            damaged = s.copy()
            damaged[row, 0] += 1
            with self.assertRaises(ValueError):
                model.control(f, damaged)

    def test_time_windows(self):
        ticks = [52, 53, 64, 65, 108, 109, 120]
        x = np.zeros((158, 7), dtype="i1")
        for i, t in enumerate(ticks):
            x[2*(t-47):2*(t-47)+12, i] = -1 if t < 100 else 1
        counts, curve = model.outcomes(x)
        self.assertEqual(counts[:, 3].tolist(), [0, 1, 1, 0, 0, 0, 0])
        self.assertEqual(counts[:, 6].tolist(), [0, 0, 0, 0, 0, 1, 1])
        self.assertEqual(curve[:, :2].sum(), 7)
        x[:] = 0
        x[12:14] = x[16] = -1
        self.assertEqual(model.outcomes(x)[0][0, :3].tolist(), [2, 0, 1])

    def test_random_streams(self):
        a, b, c = [model.inputs(r, i, 16) for r, i in (("R", 91), ("U", 91), ("U", 92))]
        for i in range(3):
            self.assertEqual(np.array_equal(a[i], b[i]), i != 1)
            self.assertFalse(np.array_equal(b[i], c[i]))


class Attribution(unittest.TestCase):
    def test_all_hybrids(self):
        x = np.ones((12, 1), dtype="i1")
        p, l = model.encode(-x), model.encode(x)
        self.assertEqual(p[0], 9**6-1)
        ids = model.hybrids(p, l, np.arange(9**5))
        for mask in range(32):
            self.assertEqual(ids[mask, 0], sum(8*9**i for i in range(5) if mask & 2**i))
        np.testing.assert_array_equal(ids, model.hybrids(p % 9**5, l, np.arange(9**5)))

    def test_interaction_changes_rank(self):
        # Pure interaction gives credit only to the second of ages 3 and 4.
        effect = np.array([float(mask & 12 == 12) for mask in range(32)])
        self.assertEqual(effect @ score.COEFS["12345"], 1)
        self.assertEqual(effect @ score.COEFS["12435"], -1)
        self.assertEqual(effect @ score.COEFS["mean"], 0)

    def test_joint_moments(self):
        x = np.random.default_rng(5).integers(-500000, 500001, (32, 90))
        sums, gram = model.moments(x)
        got = score.order_results(sums.tolist(), gram.tolist(), 90)
        d = np.array([np.array(score.weights(k)) @ x for k in score.ORDERS])/1e6
        self.assertAlmostEqual(got["mean"]["estimate"], d.mean())
        self.assertAlmostEqual(got["mean"]["variance"], d.mean(axis=0).var(ddof=1))
        self.assertNotAlmostEqual(got["mean"]["variance"], d.var(axis=1).mean())
        self.assertEqual(len(got), 121)

    def test_edited_law_positions(self):
        mass = np.zeros(9**5)
        mass[9**5-1] = 1
        for arm, digits in (("F", "88088"), ("S", "80888")):
            self.assertEqual(benchmark.edited(mass, arm)[int(digits, 9)], 1)

    def test_deterministic_future(self):
        mass = np.zeros(9**5)
        mass[0] = 1
        kernel = np.zeros((9**5, 9))
        kernel[:, 8] = 1
        rates = benchmark.forward(mass, kernel)
        for name in ("E", "L"):
            self.assertAlmostEqual(rates[name], .5)
            self.assertAlmostEqual(rates["D"+name], 0)
        self.assertEqual(rates["B48"], 1)


class Checks(unittest.TestCase):
    def test_thresholds(self):
        score.feasibility()
        for mode, lo, hi, expected in [
                ("min", .01, .02, "reproduced"), ("reverse", -.02, -.01, "reproduced"),
                ("eq", -.01, .01, "reproduced"), ("eq", -.03, -.01, "stated"),
                ("positive", 0, .01, "stated"), ("positive", -.01, 0, "refuted")]:
            self.assertEqual(score.decision(mode, [dict(lower=lo, upper=hi)]), expected)
        with self.assertRaises(ValueError):
            score.decision("positive", [])

    def test_paired_sign_and_division(self):
        x = np.zeros((2, 30, 7), dtype="u1")
        x[0, :, 0] = 2
        x[0, :, 3] = 12
        x[1, :, 6] = 12
        diffs = score.direct(x)
        for key, val in dict(B48=1, E=.5, L=.5, DE=-1, DL=1).items():
            self.assertEqual(diffs[key]["estimate"], val)

    def test_miniature_and_corruption(self):
        with TemporaryDirectory() as name:
            root = Path(name)
            driver.produce("W", root, 2, 1, 32, 101)
            audit.audit("W", root, 2, 1, 32, 101)
            file = root/"W-cuts.bin.gz"
            orig = file.read_bytes()
            damaged = bytearray(gzip.decompress(orig))
            damaged[0] ^= 1
            file.write_bytes(gzip.compress(damaged))
            with self.assertRaisesRegex(ValueError, "cut codes"):
                audit.audit("W", root, 2, 1, 32, 101)
            file.write_bytes(orig)
            doc = json.loads((root/"W.json").read_text())
            doc["cells"]["1100/A"]["orders"]["mean"]["upper"] += .1
            (root/"W.json").write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, "upper"):
                audit.audit("W", root, 2, 1, 32, 101)


if __name__ == "__main__":
    unittest.main()
