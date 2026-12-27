"""C3j protocol, path invariants, decision boundaries and corruption tests."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from eval.c3i.audit import graph
from eval.c3i.model import simulate
from . import audit
from .__main__ import compare
from .model import (ARMS, ENVIRONMENTS, N, OPENINGS, RULES, check_mixture,
                    draws, evidence, inputs, measure, paths)
from .score import COUNT, RADIUS, claims, estimate, feasibility


class Design(TestCase):
    def test_size(self):
        feasibility()
        self.assertEqual(COUNT, 405)
        self.assertEqual(len(OPENINGS)*len(RULES)*len(ARMS)*len(ENVIRONMENTS)*N*240, 6016204800)

    def test_openings(self):
        for opening, slots in zip(OPENINGS, ([0]*11+[1], [1]*5+[-1]*5+[0]*2, [1, -1]*6)):
            start = inputs(opening, 19)[0]
            if opening == "split":
                start, slots = np.sort(start), sorted(slots)
            self.assertTrue((start == slots).all())

    def test_streams_match_reconstruction(self):
        for i, o in enumerate(OPENINGS):
            start, a, b, correct = inputs(o, 17)
            roster, x, y, idx = audit.private(i, 17)
            for left, right in ((start, roster), (a, x), (b, y)):
                np.testing.assert_array_equal(left, right)
            for name, (right, signs) in evidence(a, b, correct):
                np.testing.assert_array_equal(idx[name][0], right)
                np.testing.assert_array_equal(idx[name][1], np.where(signs == 1, 13, 4))

    def test_environment_changes_only_right_direction(self):
        a = np.array([1, -1, -1, 1])
        b = np.array([1, 1, -1, -1])
        correct = np.array([[1, 1, -1, -1]]*4)
        for (name, (direction, signs)), d in zip(evidence(a, b, correct), [a, b, -a]):
            np.testing.assert_array_equal(direction, d)
            np.testing.assert_array_equal(signs, [a, d, -a, -d])

    def test_pressure_zero_ignores_sources(self):
        start, a, b, correct = inputs("split", 9)
        signals = dict(evidence(a, b, correct))
        u = draws("split", "R", 9)
        for name, tape in paths("R", "O", start, signals, u, a == b).items():
            for route in ("0000", "1001", "1111"):
                ref = simulate("O", start, signals[name][1], u, route)
                np.testing.assert_array_equal(tape, ref)

    def test_interior_ballot_corruption(self):
        tapes = {k: np.zeros((2, 252), dtype="i1") for k in ENVIRONMENTS}
        same = np.array([True, False])
        tapes["opposing"][0, 90] = 1
        tapes["shared"][1, 91] = 1
        check_mixture(tapes, same)
        tapes["independent"][1, 100] = 1
        with self.assertRaisesRegex(ValueError, "trajectory"):
            check_mixture(tapes, same)

    def test_distinguish_both_directions_and_misses(self):
        tape = np.repeat(np.array([[1], [-1], [0]], dtype="i1"), 252, axis=1)
        record, cell, _ = measure(tape, np.ones(3), -np.ones(3), "0000")
        self.assertEqual((cell["aligned_a"], cell["aligned_b"], cell["hit"]), (1, 1, 2))
        self.assertEqual(record[:, 5].tolist(), [1+4+8+16, 2+64+8+16, 0])

    def test_all_cutoffs_and_routes(self):
        start, a, b, correct = inputs("split", 7)
        signals = dict(evidence(a, b, correct))
        idx = audit.private(1, 7)[3]
        for rule in RULES:
            u = draws("split", rule, 7)
            for route in ARMS:
                net = None if route == "O" else graph(int(route, 2))
                limits = audit.limits("O" if net is None else rule)
                for name, tape in paths(rule, route, start, signals, u, a == b).items():
                    record, counts, curve = measure(tape, a, signals[name][0], route)
                    rec, totals, series = audit.decode(net, start, a, *idx[name], limits, u)
                    self.assertEqual(counts, totals)
                    np.testing.assert_array_equal(record, rec)
                    np.testing.assert_array_equal(curve, np.array(series)[:, 1:])


def blank():
    return {e: {r: dict(hit=0, sustained=0, terminal=0, opposed=0) for r in ARMS}
            for e in ENVIRONMENTS}


class Decisions(TestCase):
    def test_interaction_bounds(self):
        cells = blank()
        cells["shared"]["0000"]["hit"] = N
        for r in ("1100", "0011"):
            cells["opposing"][r]["hit"] = N
        effects = estimate(cells)
        self.assertEqual(effects["Interaction"]["estimate"], 2)
        self.assertAlmostEqual(effects["Interaction"]["lower"], 2-2*RADIUS)
        self.assertAlmostEqual(effects["MatchedLoss"]["upper"], -1+RADIUS)
        self.assertAlmostEqual(RADIUS, .024322818897435813)

    def test_contrasts_are_separate(self):
        cells = blank()
        row = cells["opposing"]
        row["0000"]["opposed"] = 9
        row["1100"].update(hit=6, terminal=2, sustained=4, opposed=2)
        row["O"]["hit"] = 1
        row["1001"]["hit"] = 5
        row["0101"]["hit"] = 3
        out = estimate(cells, 10)
        for label, value in dict(Matched=.3, Pressure=.2, Opposition=.8, Mixing=.5,
                                 One=0, Sustained=.2, Terminal=.1, Reach=-.4).items():
            self.assertAlmostEqual(out["opposing."+label]["estimate"], value)

    def test_required_openings_and_closed_band(self):
        e = {o: estimate(blank()) for o in OPENINGS}
        for o in OPENINGS[:2]:
            e[o]["opposing.Matched"].update(lower=.05, upper=.08)
            e[o]["MatchedLoss"].update(lower=-.05, upper=.05)
        e["opposed"]["MatchedLoss"].update(lower=.2, upper=.3)
        self.assertEqual(claims("V", e)["L259"]["status"], "reproduced")
        self.assertEqual(claims("V", e)["L289"]["status"], "reproduced")
        e["split"]["opposing.Matched"].update(lower=0, upper=.05)
        self.assertEqual(claims("V", e)["L259"]["status"], "stated")
        e["split"]["opposing.Matched"]["upper"] = .049
        self.assertEqual(claims("V", e)["L259"]["status"], "refuted")
        e["primary"]["MatchedLoss"].update(lower=-.1, upper=-.051)
        self.assertEqual(claims("V", e)["L289"]["status"], "refuted")

    def test_all_ids_and_independent_decisions(self):
        seen = []
        e = {o: estimate(blank()) for o in OPENINGS}
        values = {o: {k: v["estimate"] for k, v in row.items()} for o, row in e.items()}
        for r in RULES:
            report = dict(effects=e, claims=claims(r, e))
            audit.verify_scores(r, report, values)
            seen.extend(report["claims"])
        self.assertCountEqual(seen, [f"L{i}" for i in range(246, 296)])
        report["claims"]["L295"]["status"] = "reproduced"
        with self.assertRaisesRegex(ValueError, "decisions"):
            audit.verify_scores("T", report, values)
        e["opposed"]["Interaction"]["lower"] = -RADIUS
        with self.assertRaisesRegex(ValueError, "Interaction"):
            audit.verify_scores("T", report, values)

    def test_replay_detects_damage(self):
        with TemporaryDirectory() as tmp:
            left = Path(tmp)
            right = left/"other"
            right.mkdir()
            for folder in (left, right):
                for name in ("T.csv", "T.json"):
                    (folder/name).write_text("same")
                (folder/"T.bin.gz").write_bytes(gzip.compress(b"abc"))
            compare("T", left, right)
            (left/"T.bin.gz").write_bytes(gzip.compress(b"abd"))
            with self.assertRaisesRegex(ValueError, "T.bin.gz"):
                compare("T", left, right)
