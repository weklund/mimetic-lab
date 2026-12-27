"""Fixed-input tests of routing, timing, events, uncertainty and failure modes."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from .__main__ import compare
from .control import symmetry
from .model import N, OPENINGS, RULES, cells, events, simulate
from .routes import LOCAL, MATCHED, REACH, ROUTES, TWIST, components, panel, verify
from .score import COUNTS, RADIUS, claims, decision, estimate, feasibility, minimum


class Routing(TestCase):
    def test_reachability(self):
        self.assertEqual([k for k in ROUTES if len(components(k)) > 1], [LOCAL, TWIST])
        self.assertEqual([len(COUNTS[i]) for i in range(1, 5)], [4,5,4,1])
        self.assertEqual(sum(len(list(cells(r))) for r in RULES)*3, 243)

    def test_graph_census(self):
        for route in ROUTES:
            count, overlap = verify(route)
            if route in MATCHED or route == LOCAL:
                self.assertEqual(overlap, 2)
            if route in REACH or route == TWIST:
                self.assertEqual(overlap, 0)
            self.assertEqual(count, 2 if route in (LOCAL, TWIST) else 1)

    def test_actual_sources(self):
        self.assertEqual(panel("1100", 0, 1), {(1,0),(1,-1),(0,-3),(0,-4)})
        self.assertEqual(panel("1100", 1, 120), {(0,119),(0,118),(1,116),(1,115)})

    def test_odd_date_symmetry(self):
        symmetry()

    def test_choices_read_old_state(self):
        start = np.zeros((1, 12), dtype=np.int8)
        start[:, -1] = 1
        x = np.ones((240, 1))
        u = np.full((240, 1), .4)
        own = simulate("R", start, x, u, "0000")
        cross = simulate("R", start, x, u, "1000")
        np.testing.assert_array_equal(own[0, 12:14], [-1, 1])
        np.testing.assert_array_equal(cross[0, 12:14], [1, -1])

    def test_zero_pressure(self):
        x = np.ones((240, 1))
        u = np.full((240, 1), .4)
        for value in (-1, 0, 1):
            path = simulate("O", np.full((1,12), value), x, u, "O")
            self.assertTrue((path[:, 12:] == -1).all())


class Endpoints(TestCase):
    def test_distinct_partitions(self):
        path = np.tile(np.array([1,-1]*126, dtype=np.int8), (2, 1))
        path[1, 2::4] = -1
        path[1, 3::4] = 1
        record, totals, _ = events(path, np.ones(2), TWIST)
        np.testing.assert_array_equal(record[:, 1], [1,121])
        np.testing.assert_array_equal(record[:, 4], [121,1])
        self.assertEqual(totals["opposed_only"], 1)
        self.assertEqual(totals["component_opposed"], 1)

    def test_no_opening_or_partial_credit(self):
        path = np.zeros((2, 252), dtype=np.int8)
        path[0, :12] = [1,-1]*6
        path[1, 1:13] = 1  # would agree only between the two ballots
        record, _, _ = events(path, np.ones(2), LOCAL)
        self.assertEqual(record[0, 1], 121)
        self.assertEqual(record[1, 0], 121)

    def test_both_orders(self):
        path = np.zeros((3, 252), dtype=np.int8)
        path[0, 12:24] = [1,-1]*6
        path[0, 24:36] = 1
        path[1, 12:24] = 1
        path[1, 24:36] = [1,-1]*6
        path[2, -12:] = -1
        record, totals, curves = events(path, np.ones(3), "1111")
        np.testing.assert_array_equal(record[:, 0], [12,6,120])
        np.testing.assert_array_equal(record[:, 1], [6,12,121])
        self.assertTrue((record[:, 4] == 255).all())
        self.assertEqual(record[2, 5], 18)
        self.assertEqual((totals["hit_first"], totals["opposed_first"]), (1,1))
        np.testing.assert_array_equal(curves[-1], [1,3,0,2])

    def test_six_further_ticks(self):
        path = np.zeros((2, 252), dtype=np.int8)
        path[0, 12:34] = 1
        path[1, 12:36] = 1
        row, _, _ = events(path, np.ones(2), LOCAL)
        np.testing.assert_array_equal(row[:, 5], [5,13])


class Decisions(TestCase):
    def test_precision(self):
        feasibility()
        self.assertAlmostEqual(RADIUS, .02406449376451714)

    def test_orientation_and_weights(self):
        totals = {k: dict(hit=0, opposed=0) for k in ROUTES}
        totals["1100"]["hit"] = N
        totals[LOCAL]["opposed"] = N
        totals[TWIST]["hit"] = N
        e = estimate(totals)
        self.assertEqual(len(e), 22)
        for k, value in dict(Two=.2, Matched=.5, Reach=-1, Opposition=1).items():
            self.assertEqual(e[k]["estimate"], value)

    def test_limits_and_precedence(self):
        inside = dict(lower=-.05, upper=.05)
        crossing = dict(lower=.05, upper=.06)
        outside = dict(lower=-.11, upper=-.06)
        self.assertEqual(decision([inside], True), "reproduced")
        self.assertEqual(decision([crossing], True), "stated")
        self.assertEqual(decision([crossing, outside], True), "refuted")
        self.assertEqual(decision([crossing], False), "reproduced")
        self.assertEqual(decision([inside], False), "stated")
        with self.assertRaises(ValueError):
            decision([], False)

    def test_means_and_all_placements(self):
        totals = {k: dict(hit=0, opposed=0) for k in ROUTES}
        totals["1000"]["hit"] = N
        e = {o: estimate(totals) for o in OPENINGS}
        self.assertEqual(minimum(e, False), 1)
        self.assertIsNone(minimum(e, True))
        e["split"]["One"]["lower"] = .01
        self.assertIsNone(minimum(e, False))
        self.assertEqual(claims("V", e)["L219"]["status"], "stated")
        self.assertEqual(claims("V", e)["L229"]["metric"], "Reach")
        self.assertEqual(claims("V", e)["L239"]["openings"], ["opposed"])

    def test_damage(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            for folder, data in ((a, b"A"), (b, b"B")):
                for ext in ("json", "csv"):
                    (Path(folder)/f"U.{ext}").write_bytes(b"test")
                (Path(folder)/"U.bin.gz").write_bytes(gzip.compress(data))
            with self.assertRaisesRegex(ValueError, "U.bin.gz"):
                compare("U", Path(a), Path(b))


class IndependentChecks(TestCase):
    def test_damaged_census(self):
        from .audit import graphs
        from .routes import HERE
        with TemporaryDirectory() as d:
            text = (HERE/"routes.csv").read_text()
            (Path(d)/"routes.csv").write_text(text.replace("1001,2,2,", "1001,2,1,"))
            with self.assertRaisesRegex(ValueError, "census"):
                graphs(Path(d))

    def test_rebuilt_records(self):
        from .audit import graph, rebuild
        for mask in (0, 3, 9, 15):
            u = np.tile([.2, .4, .6], (240, 1))
            h = np.array([1, -1, 1])
            start = np.zeros((3, 12), dtype=np.int8)
            idx = np.full(u.shape, 4, dtype=np.int8)
            limits = np.array([[.3]*18, [.5]*18])
            record, totals, _, _ = rebuild(graph(mask), start, h, idx, limits, u)
            tape = np.hstack((start, np.tile([[1], [-1], [0]], (1, 240))))
            encoded, counts, _ = events(tape, h, f"{mask:04b}")
            self.assertEqual(record, encoded.tobytes())
            del totals["sha256"]
            self.assertEqual(totals, counts)

    def test_claim_and_interval_damage(self):
        import json
        from .audit import verify_scores
        from .routes import HERE
        report = json.loads((HERE/"V.json").read_text())
        means = {o: {k: v["estimate"] for k, v in table.items()}
                 for o, table in report["effects"].items()}
        verify_scores("V", report, means)
        means["primary"]["Reach"] += .01
        with self.assertRaisesRegex(ValueError, "Reach"):
            verify_scores("V", report, means)
        means["primary"]["Reach"] = report["effects"]["primary"]["Reach"]["estimate"]
        del report["claims"]["L229"]
        with self.assertRaisesRegex(ValueError, "claim decisions"):
            verify_scores("V", report, means)
