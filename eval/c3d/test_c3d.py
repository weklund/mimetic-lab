"""Deterministic examples, including the preregistered feasibility witnesses."""

import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from .__main__ import ARCHIVE, CURVES, REPORT, compare
from .model import (ARMS, DENOM, FADE, GROUPS, RULES, STEPS, ballot, exposure,
                    inputs, pressure, simulate)
from .score import LIMITS, MISS, bounds, counts, events, first, verdict


def path(votes, initial=(0,)*11 + (1,)):
    return np.array([list(initial) + votes + [0]*(STEPS-len(votes))], dtype=np.int8)


def values(votes, **kwargs):
    return {k: v.item() for k, v in events(path(votes, **kwargs))[0].items()}


class Model(TestCase):
    def test_common_pressure_scale(self):
        for cap in (4, 11):
            for rule in RULES:
                d = np.arange(cap+1, dtype=float)
                p = pressure(rule, d, cap)
                self.assertEqual(p[0], 0)
                np.testing.assert_array_equal(p, -pressure(rule, -d, cap))
                self.assertAlmostEqual(float((p[1:]**2).mean()), 4)
        self.assertGreater(pressure("V", np.array([11.]), 4).item(), 20)
        self.assertEqual(pressure("T", np.array([3 - 1/DENOM]), 4).item(), 0)
        self.assertGreater(pressure("T", np.array([3.]), 4).item(), 0)

    def test_exposure(self):
        others = np.array([[1]*7 + [-1, 1, 0, 0]], dtype=np.int8)
        self.assertEqual(exposure(others, "rolling").item(), 0)
        self.assertEqual(exposure(others, "full").item(), 7)
        self.assertEqual(FADE[-1], DENOM)
        self.assertLess(sum(map(int, FADE)), 2**31)
        self.assertAlmostEqual(exposure(others, "fading").item(),
                               sum((4/5)**j * x for j, x in enumerate(others[0, ::-1])))

    def test_ballot_boundary_and_mirror(self):
        np.testing.assert_array_equal(ballot(np.zeros(4), np.array([0, .25, .5, .99])),
                                      [1, -1, 0, 0])
        y = np.array([-27., 27.])
        np.testing.assert_array_equal(ballot(y, np.array([.5, .5])), [-1, 1])

    def test_streams_and_split(self):
        start, signals = inputs("split", 10)
        self.assertTrue(np.all((start == 1).sum(axis=1) == 5))
        self.assertTrue(np.all((start == -1).sum(axis=1) == 5))
        self.assertEqual(len(set(ARMS)), 16)
        one = simulate("split", ARMS[0], start, signals)
        two = simulate("split", ARMS[0], *inputs("split", 10))
        np.testing.assert_array_equal(one, two)
        self.assertFalse(np.array_equal(one, simulate("split", ARMS[1], start, signals)))
        self.assertNotIn("accelerated", events(one, split=True)[0])

    def test_deterministic_triggers(self):
        d = np.arange(12, dtype=float)
        self.assertEqual([int(np.argmax(pressure(r, d, 4) > 1)) for r in RULES],
                         [1, 1, 2, 3, 3])


class Paths(TestCase):
    def test_immediate_and_miss(self):
        yes, no = values([1]*240), values([])
        self.assertTrue(yes["by12"] and yes["frozen"] and yes["sustained"])
        self.assertEqual(yes["time"], 11)
        self.assertEqual(no["time"], MISS)
        self.assertFalse(no["hit"] or no["accelerated"] or no["sustained"])
        self.assertEqual(no["time"] - yes["time"], 230)
        self.assertEqual(values([1]*240, initial=[1]*5+[-1]*5+[0]*2)["time"], 12)

    def test_exact_duration_and_late_hits(self):
        self.assertFalse(values([-1]*23)["sustained"])
        self.assertTrue(values([-1]*24)["sustained"])
        late = values([0]*217 + [1]*23)
        self.assertTrue(late["hit"])
        self.assertFalse(late["eligible"] or late["sustained"])
        self.assertTrue(values([0]*216 + [1]*24)["sustained"])
        recovered = values([-1]*12 + [0] + [1]*24)
        self.assertTrue(recovered["first_broke"] and recovered["sustained"])

    def test_revision(self):
        x = values([0]*12 + [1]*228)
        self.assertTrue(x["terminal"])
        self.assertFalse(x["frozen"])
        self.assertTrue(values([1] + [0]*23 + [-1])["changed"])
        self.assertFalse(values([1] + [0]*24 + [-1])["changed"])

    def test_acceleration_witness(self):
        votes = [1]*3 + [0]*5 + [1]*232
        a = counts(path(votes), 1)
        self.assertEqual([first(a >= k).item() for k in (4, 8, 12)], [3, 16, 20])
        self.assertTrue(values(votes)["accelerated"])
        self.assertFalse(values([1]*240)["accelerated"])
        self.assertFalse(values([1]*3 + [-1]*24)["finished"])

    def test_failed_and_redirected(self):
        v = [1]*7 + [0]*17
        self.assertTrue(values(v)["unresolved"])
        self.assertTrue(values(v + [1]*216)["returned"])
        self.assertTrue(values(v + [-1]*216)["redirected"])
        self.assertFalse(values([1]*12 + [0]*12 + [-1]*12)["failed"])
        self.assertFalse(values([1]*6 + [0]*18)["failed"])

    def test_survival(self):
        from .illustrate import survival
        for rule in RULES:
            for last in (4, 11):
                shift, adverse, favorable = survival(rule, last)
                self.assertTrue(0 < adverse < favorable < 1)
                self.assertGreater(shift, 1)
        self.assertTrue(survival("V", 4)[1] > .99)
        self.assertTrue(survival("V", 11)[2] < .01)

    def test_independent_event_counters(self):
        from .audit import recount
        # Crafted paths include switches, a break right at the boundary and
        # a second coalition reaching eight before the original one recovers.
        for votes in ([1]*11+[0]+[-1]*24, [-1]*23, [1]*7+[-1]*12+[1]*12,
                      [1]*4 + [-1]*9 + [1]*30, [0]*216+[-1]*24, [0]*240):
            group = path(votes)
            totals, curve = recount(group, False)
            events_one, curves = events(group)
            self.assertEqual(totals, {k: v.sum() for k, v in events_one.items()})
            np.testing.assert_array_equal(np.array(curve)[:, 1:], curves.T)


class Decisions(TestCase):
    def test_marks(self):
        for claim in LIMITS:
            b = bounds(claim)
            self.assertFalse(b["excluded"])
            for score, expected in [(b["lower"], "refuted"), (b["upper"], "reproduced"),
                                    (b["minimum"], "stated")]:
                self.assertEqual(verdict(claim, np.full(GROUPS, score))["status"], expected)
        with self.assertRaises(ValueError):
            verdict("L140", np.full(GROUPS, np.nan))

    def test_replay_checks_both_ends(self):
        with TemporaryDirectory() as temp:
            a, b = Path(temp)/"one", Path(temp)/"two"
            for folder in (a, b):
                folder.mkdir()
                for name in (REPORT, CURVES):
                    (folder/name).touch()
                (folder/ARCHIVE).write_bytes(gzip.compress(b"a"))
            compare(a, b)
            (b/ARCHIVE).write_bytes(gzip.compress(b"ab"))
            for old, new in [(a, b), (b, a)]:
                with self.assertRaises(ValueError):
                    compare(old, new)
