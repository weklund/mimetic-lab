"""C3c unit controls, including the public result grid after reveal."""

import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import numpy as np

from eval.c2.model import response
from .__main__ import matches
from .audit import check_grid
from .design import BITS, CAL, DOSES, LABELS, PATHS, REJECTED, SIDES, UNKNOWN
from .direct import STALL, accelerating, summarize, transition
from .generate import ROOT, SETTINGS, TRUE, encoded, shifts, simulate, write
from .predict import calibration, choose, curve, joint, orient, ranks, totals
from .score import open_key, rate, recovery, screen


def scalar(draw, rule, gain, error, history, rolling):
    h = int(draw[0] >= .5)
    ballot = bits = 0
    panel = list(history)
    for u, v, w, choice in draw[1:].reshape(4, 4):
        signal = (1, -1)[h if u < 2/3 else 1-h]
        before, after, a, c, _ = response(signal, shifts(rule)[sum(panel)+4], 0, gain)
        for z, value in ((v, before), (w, after)):
            bits = 2*bits + int(z < error + (1-2*error)*value)
        vote = 0 if choice < a else 1 if choice < a+c else 2
        ballot = 3*ballot + vote
        if rolling:
            panel = panel[1:] + [(1, -1, 0)[vote]]
    return ballot, bits


def signal_sum(label, rolling, dose, path, bits):
    """Explicit unconditional signal histories, using the generator's response."""
    terms = []
    for signals in product((1, -1), repeat=4):
        p = (2**signals.count(1)+2**signals.count(-1))/162
        panel = [0]*(4-dose)+[1]*dose
        for t, s in enumerate(signals):
            q = response(s, shifts(label)[4+sum(panel)], 0, 1)
            p *= q[2+(1, -1, 0).index(path[t])]
            if bits is not None:
                for i in range(2):
                    z = .1 + .8*q[i]
                    p *= z if bits[2*t+i] else 1-z
            if rolling:
                panel = panel[1:]+[path[t]]
        terms.append(p)
    return sum(terms)


class ShapeTests(unittest.TestCase):
    def test_scale_sign_and_menu(self):
        self.assertEqual(set(TRUE)-set(LABELS), {"D", "B"})
        for r in TRUE:
            x = shifts(r)
            self.assertAlmostEqual(float((x[5:]**2).mean()), 4.)
            self.assertAlmostEqual(float(shifts(r, "mean")[5:].mean()), 2.)
            np.testing.assert_array_equal(x, -x[::-1])
            self.assertEqual(x[4], 0)
            if r in LABELS:
                np.testing.assert_allclose(curve(r, np.arange(-4, 5)), x, atol=1e-14)

    def test_simulation_against_scalar(self):
        fixture = np.random.default_rng(99).random((1, 2, 96, 17))
        for r in TRUE:
            for gain, error in SETTINGS.values():
                data = simulate(fixture, r, gain, error)
                for i, a in product(range(0, 96, 3), range(2)):
                    history = [0]*(4-DOSES[i])+[SIDES[i]]*DOSES[i]
                    expected = scalar(fixture[0, a, i], r, gain, error, history, a)
                    self.assertEqual(tuple(data[0, a, i]), expected)

    def test_joint_laws(self):
        for r, a, d in product(LABELS, (0, 1), range(1, 5)):
            law = joint(r, a, d)
            self.assertAlmostEqual(law.sum(), 1., places=12)
            for p, b in [(0, 0), (10, 255), (51, 101), (80, 60)]:
                self.assertAlmostEqual(law[p].sum(),
                                       signal_sum(r, a, d, PATHS[p], None), places=13)
                self.assertAlmostEqual(law[p, b],
                                       signal_sum(r, a, d, PATHS[p], BITS[b]), places=13)

    def test_orient_and_projection(self):
        data = np.zeros((1, 96, 2), dtype=np.uint8)
        codes = orient(data)
        self.assertEqual(codes[0, 0], 0)
        self.assertEqual(codes[0, 3], 40*256+255)
        np.testing.assert_array_equal(totals(codes), np.zeros((1, 3, 4, 2)))
        data[0, 0, 1] = 255
        edited = orient(data)
        np.testing.assert_array_equal(codes//256, edited//256)
        data[0, 0, 0] = 81
        with self.assertRaises(ValueError):
            orient(data)

    def test_budgets(self):
        data = np.zeros((1, 96), dtype=int)
        data[:, 24:48] = 40*256
        data[:, 48:] = 80*256
        values = totals(data)
        np.testing.assert_array_equal(values[0, :, 0, 0], [24, 0, 0])
        np.testing.assert_array_equal(values[0, :, 1, 1], [-24, -48, -96])

    def test_mirror_and_mass(self):
        flip = [PATHS.tolist().index(list(-p)) for p in PATHS]
        for rule in (*LABELS, "O"):
            law = transition(rule, "rms", 1.)
            np.testing.assert_allclose(law, law[::-1, flip][:, :, flip], atol=1e-14)
            pos, neg = summarize(law, 2), summarize(law, -2)
            self.assertAlmostEqual(pos["accel_A"], neg["accel_C"])
            self.assertAlmostEqual(pos["conditional"], neg["conditional"])
            self.assertAlmostEqual(pos["joint"], pos["conditional"]*pos["false_start"])

    def test_path_definitions(self):
        counts = np.arange(5)
        flag = accelerating(counts)
        self.assertTrue(flag[1, 2, 4])
        self.assertFalse(flag[1, 2, 3])
        self.assertFalse(flag[1, 1, 4])
        def stalled(first, second):
            return STALL[PATHS.tolist().index(first), PATHS.tolist().index(second)]
        self.assertTrue(stalled([1, 1, -1, 0], [-1, -1, 1, 1]))
        self.assertFalse(stalled([1, 1, 0, 0], [0, 0, 0, 0]))
        self.assertFalse(stalled([1, 1, 1, 1], [-1, -1, 0, 0]))

    def test_screen_and_weight(self):
        x = np.array([[0., 0., -50., -50., -50.], [0., -10., -20., -30., -40.]])
        np.testing.assert_array_equal(choose(x-1000), [UNKNOWN, 0])
        bank = np.zeros((8, 3, 2))
        np.testing.assert_array_equal(ranks(bank[:1], bank), 9)
        np.testing.assert_array_equal(ranks(bank[:1]+1, bank), 1)
        data = np.full((2, 6), 204)
        data[:, 0] = [0, UNKNOWN]
        data[1, 1] = 205
        np.testing.assert_array_equal(screen(data), [REJECTED, UNKNOWN])
        for invalid in (0, CAL+2):
            data[0, 1] = invalid
            with self.assertRaises(ValueError):
                screen(data)

    def test_calibration_streams(self):
        laws = np.full((4, 81, 256), 1/(81*256))
        with patch("eval.c3c.predict.CAL", 3):
            x = calibration(0, 0, laws)
            np.testing.assert_array_equal(x, calibration(0, 0, laws))
            for a, i in ((0, 1), (1, 0)):
                self.assertFalse(np.array_equal(x, calibration(a, i, laws)))

    def test_audit_grid(self):
        with (ROOT / "confusion.csv").open() as f:
            rows = list(csv.DictReader(f))
        check_grid(rows[::-1])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check_grid([rows[1], *rows[1:]])
        with self.assertRaisesRegex(ValueError, "missing"):
            check_grid(rows[1:])
        with self.assertRaisesRegex(ValueError, "unexpected"):
            check_grid([dict(rows[0], screen="other"), *rows[1:]])

    def test_denominators(self):
        data = np.full((4, 7, 512, 2, 3, 2), UNKNOWN)
        data[0, 0, :256, 0, 2, 1] = 0
        data[0, 0, 256:, 0, 2, 1] = REJECTED
        table = recovery(data)
        self.assertEqual(sum(map(len, table.values())), 18)
        self.assertEqual(table["L122"]["U"]["estimate"], 50.)
        self.assertEqual(table["L126"]["U"]["estimate"], 50.)
        self.assertAlmostEqual(table["L123"]["budget"]["estimate"], 10.)
        self.assertEqual(table["L124"]["reports"]["status"], "stated")
        self.assertGreater(rate(np.zeros(512), 60)["interval"][1], 0.)

    def test_destination_and_key(self):
        with TemporaryDirectory() as tmp, patch("eval.c3c.generate.randbits") as draw:
            d = Path(tmp)
            with self.assertRaises(ValueError):
                write(d, ROOT / "answer")
            (d / "calls.bin.gz").touch()
            with self.assertRaises(FileExistsError):
                write(d, d.parent / "outside")
            draw.assert_not_called()
            key = d / "fixture"
            key.write_bytes(encoded(42))
            (d / "commitment.txt").write_text(sha256(key.read_bytes()).hexdigest())
            self.assertEqual(open_key(d, key), 42)
            key.write_bytes(encoded(43))
            with self.assertRaises(ValueError):
                open_key(d, key)
        self.assertFalse(matches({"status": "stated"}, {"status": "refuted"}))
