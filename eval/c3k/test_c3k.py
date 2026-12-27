"""C3k clocks, joint departures, exact intervals and independent checks."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from eval.c3i.audit import graph
from . import audit, benchmark
from .__main__ import compare
from .model import (N, OPENINGS, ROUTES, RULES, draws, events, inputs,
                    paths, summarize)
from .score import (CELLS, TAIL, TESTS, decide, feasibility, interval,
                    score, upper_tail)


def fixture():
    # Includes the six opening pairs. Index 6 is tick 1.
    return np.zeros((246, 2), dtype="i1")


def encode(tape):
    return events(tape.reshape(1, -1))[0].tolist()


class Clocks(TestCase):
    def test_no_hit_or_late_hit(self):
        x = fixture()
        self.assertEqual(encode(x), [0]*7)
        x[121:] = -1  # starts at tick 116, reaches unanimity at 121
        self.assertEqual(encode(x), [0]*7)

    def test_opening_excluded(self):
        x = fixture()
        x[:6] = 1
        self.assertEqual(encode(x), [0]*7)
        x[:] = 1
        self.assertEqual(encode(x), [1, 1, 61, 0, 0, 0, 0])

    def test_last_possible_return(self):
        x = fixture()
        x[120:185] = 1  # H = 120
        x[185] = [1, -1]  # D = 60
        x[240:] = -1
        self.assertEqual(encode(x), [120, 1, 60, 1, -1, 60, -1])

    def test_right_censoring(self):
        x = fixture()
        x[6:72] = 1  # H=6 and departure 61 ticks later
        self.assertEqual(encode(x), [6, 1, 61, 0, 0, 0, 0])
        x[71] = [0, 1]
        x[126:] = -1  # hits at 126, precisely 60 after the break
        self.assertEqual(encode(x), [6, 1, 60, 0, 1, 60, -1])
        x[126] = 0
        self.assertEqual(encode(x), [6, 1, 60, 0, 1, 61, 0])

    def test_earliest_opposite_return(self):
        x = fixture()
        x[6:12] = 1
        x[12:] = -1
        self.assertEqual(encode(x), [6, 1, 1, -1, -1, 5, -1])
        x[12, 0] = 0
        self.assertEqual(encode(x), [6, 1, 1, 0, -1, 6, -1])

    def test_first_break_and_first_repair(self):
        x = fixture()
        x[6:19] = -1
        x[12] = [0, 1]
        x[19:] = 1
        self.assertEqual(encode(x), [6, -1, 1, 0, 1, 6, -1])

    def test_six_ticks_and_restricted_mean(self):
        x = np.array([[6, 1, 6, 0, 1, 61, 0], [9, 1, 7, 1, 0, 61, 0],
                      [5, 1, 61, 0, 0, 0, 0], [0]*7], dtype="i1")
        a = np.ones(4)
        row, curve = summarize(x, a, -a)
        self.assertEqual((row["entered"], row["median"], row["restricted_total"]), (3, 7, 73))
        self.assertEqual((curve[6, 0], row["survived"], curve[60, 0]), (2, 2, 1))

    def test_first_dissenter_and_ties(self):
        record = np.array([[8, 1, 2, 1, 0, 6, 1], [7, -1, 3, 1, -1, 7, 1],
                           [7, 1, 1, 0, -1, 61, 0], [8, -1, 4, -1, 1, 6, 1]], dtype="i1")
        a = np.ones(4, dtype="i1")
        c, curve = summarize(record, a, -a)
        self.assertEqual((c["solo"], c["conflict"], c["reversal"], c["conflict_reversal"]), (3, 2, 2, 1))
        self.assertEqual(c["joint"], dict(breaks=1, returns=0, same=0))
        self.assertEqual(curve[60].tolist(), [0, 1, 2])
        self.assertEqual(c, audit.recount(record, a, -a)[0])
        self.assertEqual(summarize(record, a, a)[0]["solo"], 0)

    def test_zero_eligibility(self):
        a = np.ones(4, dtype="i1")
        c, curve = summarize(np.zeros((4, 7), dtype="i1"), a, -a)
        self.assertIsNone(c["median"])
        self.assertFalse(curve.any())


class Decisions(TestCase):
    def test_support(self):
        feasibility()
        self.assertEqual(TESTS, 100)
        self.assertEqual(3*3*3*5*N*480, 2123366400)

    def test_known_tails(self):
        self.assertAlmostEqual(upper_tail(2, 3, .5), .5)
        self.assertAlmostEqual(interval(0, 13)["upper"], 1-TAIL**(1/13))
        self.assertAlmostEqual(interval(1, 2)["lower"], 1-(1-TAIL)**.5)
        self.assertEqual(interval(0, 0), dict(n=0, k=0, estimate=None, lower=0., upper=1.))
        with self.assertRaises(ValueError):
            interval(3, 2)

    def test_large_samples_and_corruption(self):
        for n in (23, N):
            for k in (0, 1, n//2, n-1, n):
                audit.verify_interval(interval(k, n), k, n)
        row = interval(7, 12)
        row["lower"] += .001
        with self.assertRaisesRegex(ValueError, "tail"):
            audit.verify_interval(row, 7, 12)

    def test_strict_and_inclusive_boundaries(self):
        a = dict(lower=.55, upper=.80)
        b = dict(lower=.25, upper=.55)
        self.assertEqual(decide([a]*4, .55), "reproduced")
        self.assertEqual(decide([a, b], .55), "stated")
        self.assertEqual(decide([a, interval(0, 0)], .55), "stated")
        b["upper"] = .549
        self.assertEqual(decide([a, b, interval(0, 0)], .55), "refuted")

    def test_ids_and_design_cells(self):
        a = np.ones(2, dtype="i1")
        cell = summarize(np.zeros((2, 7), dtype="i1"), a, -a)[0]
        data = {o: {"opposing": {r: cell for r in ROUTES[1:]}} for o in OPENINGS[:2]}
        self.assertEqual(set(CELLS), {"primary/1100", "primary/0011", "split/1100", "split/0011"})
        ids = []
        for rule in RULES:
            result = score(rule, data)
            audit.verify_claims(dict(rule=rule, cells=data, claims=result))
            ids.extend(result)
        self.assertCountEqual(ids, [f"L{i}" for i in range(296, 321)])


class Checks(TestCase):
    def test_independent_paths_and_events(self):
        for j, o in enumerate(OPENINGS):
            start, a, b, signals = inputs(o, 11)
            roster, x, y, codes = audit.private(j, 11)
            for original, copy in ((start, roster), (a, x), (b, y)):
                np.testing.assert_array_equal(original, copy)
            for rule, route in zip(RULES, ("0000", "0011", "1100", "0011", "1100")):
                u = draws(o, rule, 11)
                for e, tape in paths(rule, start, signals, u, route, a == b).items():
                    right, idx = codes[e]
                    rebuilt, r = audit.rebuild(graph(int(route, 2)), roster, idx, audit.limits(rule), u)
                    np.testing.assert_array_equal(rebuilt, tape[:, 12:])
                    np.testing.assert_array_equal(r, events(tape))
                    counts, curve = summarize(r, a, right)
                    row, series = audit.recount(r, x, right)
                    self.assertEqual(counts, row)
                    np.testing.assert_array_equal(curve, np.array(series)[:, 1:])

    def test_benchmark_order_and_mass(self):
        p = benchmark.vote("R", 4, 1)
        q = benchmark.vote("R", 4, -1)
        for route in ROUTES:
            kernel = benchmark.transition("R", route)
            np.testing.assert_allclose(kernel[0], np.outer(p, q).ravel())
            # A single blank in B's newest vote goes to A under 1100.
            expected = benchmark.vote("R", 3 if route=="1100" else 4, 1)
            np.testing.assert_allclose(kernel[1].reshape(3, 3).sum(axis=1), expected)

    def test_benchmark_first_possible_return(self):
        v = benchmark.benchmark("V", "1100")
        self.assertEqual(v["curve"][4][1:], [0., 0.])
        self.assertEqual(v["curve"][5][1], 0.)
        self.assertGreater(v["curve"][5][2], 0.)
        self.assertGreater(v["curve"][6][1], 0)
        self.assertAlmostEqual(v["curve"][6][0], v["Survival"])
        self.assertAlmostEqual(sum(v["curve"][60][1:]), v["Return"])

    def test_corrupted_event_archive(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            copy = base/"copy"
            copy.mkdir()
            for p in (base, copy):
                for suffix in ("json", "csv"):
                    (p/f"V.{suffix}").write_text("same")
                (p/"V.bin.gz").write_bytes(gzip.compress(b"abc"))
            (copy/"V.bin.gz").write_bytes(gzip.compress(b"abd"))
            with self.assertRaisesRegex(ValueError, "V.bin.gz"):
                compare("V", base, copy)
