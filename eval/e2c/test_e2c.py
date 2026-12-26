"""Boundary cases, intervention checks and complete E2c replay."""

import csv
from dataclasses import replace
import unittest

from eval.e2.model import NONE, advance
from .__main__ import ROOT, verify
from .followup import horizons
from .model import ARMS, BRANCH, ENTRY, FOLLOW, ROUNDS, SEEDS, SIZES, keys, run, start
from .score import cell, compare, measure, outcomes, summarize, verdict


def votes(v, count=19, n=20):
    row = [NONE] * n
    for i in [j for j in range(n) if j != v][:count]:
        row[i] = v
    return row


class Endpoints(unittest.TestCase):
    def setUp(self):
        self.empty = [NONE] * 20
        self.path = [self.empty] * ROUNDS
        self.branch = [votes(0)] * BRANCH

    def test_first_and_early_leaders_are_distinct(self):
        self.path[0] = votes(1, 1)
        self.path[1] = votes(2, 3)
        # 3 appears first, but 2 wins the tie.
        self.path[2] = [3, 3, 3, 2, 3, 2, 2, 2] + [NONE] * 12
        self.path[3] = votes(7, 10)
        self.path[4] = votes(2)
        r = outcomes(20, self.path, [votes(2)] * 5)
        self.assertEqual((r["onset_round"], r["onset_target"], r["onset_correct"]),
                         (1, 1, False))
        self.assertEqual((r["early_round"], r["early_target"], r["early_tie"],
                          r["early_correct"]), (3, 2, True, True))

    def test_same_round_is_not_a_forecast(self):
        self.path[0] = votes(0)
        r = outcomes(20, self.path, self.branch)
        self.assertEqual((r["hit"], r["victim"]), (1, 0))
        self.assertIsNone(r["onset_correct"])
        self.assertIsNone(r["early_correct"])
        self.assertTrue(r["no_further_hit"])
        self.assertFalse(r["replacement"])
        self.assertTrue(r["no_decay_5"])
        self.assertFalse(r["survive_1"])

    def test_last_entry_and_last_replacement(self):
        self.path[599:] = [votes(0)] * 101
        self.path[699] = votes(1)
        r = outcomes(20, self.path, self.branch)
        self.assertEqual((r["hit"], r["first_break"]), (600, 100))
        self.assertTrue(r["survive_20"] and r["replacement"])
        self.assertFalse(r["survive_100"] or r["same_at_100"] or r["return_after_break"])

    def test_round_601_and_near_unanimity_are_misses(self):
        path = [votes(0, 38, 40)] * 600 + [votes(0, 39, 40)] * 100
        r = outcomes(40, path, [])
        self.assertEqual(r["early_target"], 0)
        for k in ("victim", "hit", "early_correct", "replacement", "survive_1",
                  "no_further_hit", "no_decay_5"):
            self.assertIsNone(r[k])
        with self.assertRaises(ValueError):
            outcomes(40, path, [path[-1]]*5)

    def test_gap_return_and_switch_can_coexist(self):
        self.path[1:102] = [votes(0)] * 101
        self.path[6] = self.empty
        self.path[9] = votes(12)
        self.branch[2] = self.empty
        r = outcomes(20, self.path, self.branch)
        self.assertEqual(r["first_break"], 5)
        self.assertTrue(r["survive_1"] and r["return_after_break"])
        self.assertFalse(r["survive_5"] or r["no_decay_5"])
        self.assertTrue(r["replacement"] and r["same_at_100"])

    def test_return_alone_and_outside_window(self):
        self.path[0:101] = [votes(0)] * 101
        self.path[6] = votes(0, 18)
        self.path[101] = votes(1)
        r = outcomes(20, self.path, self.branch)
        self.assertTrue(r["return_after_break"] and r["survive_5"])
        self.assertFalse(r["replacement"] or r["survive_20"])

    def test_reject_bad_histories(self):
        self.path[0] = votes(0)
        for path, branch in ((self.path[:-1], self.branch), (self.path, []),
                             (self.path, self.branch[:-1] + [[0]*20]),
                             (self.path[:-1] + [[0]*20], self.branch)):
            with self.assertRaises(ValueError):
                outcomes(20, path, branch)


class Decisions(unittest.TestCase):
    def test_eligible_pairs_only(self):
        pairs = [(True, False)]*7 + [(False, False)]*32
        small = compare("L15", 20, "gamma_1", pairs + [(None, True), (False, None)])
        self.assertEqual(small["pairs"], 39)
        self.assertIsNone(small["passed"])
        self.assertEqual(verdict([small, dict(passed=False)]), "inconclusive")
        all_tied = compare("L17", 20, "shared", [(False, False)] * 40)
        self.assertEqual((all_tied["ties"], all_tied["p"], all_tied["passed"]), (40, 1, False))

    def test_exact_thresholds_and_margins(self):
        for wins in (8, 9):
            pairs = [(True, False)] * wins + [(True, True)] * (40 - wins)
            check = compare("L16", 40, "shared_1", pairs)
            self.assertTrue(check["material"])
            self.assertEqual(check["p"], 1 / 2**wins)
            self.assertEqual(check["passed"], wins == 9)
        for claim, threshold in [("L15", 15), ("L16", 20), ("L17", 10)]:
            for w in (threshold - 1, threshold):
                pairs = [(True, False)] * w + [(True, True)] * (100 - w)
                self.assertEqual(compare(claim, 20, "", pairs)["passed"], w == threshold)

    def test_cell_denominators(self):
        hit = outcomes(20, [votes(1, 4), votes(1)] + [[NONE]*20]*698, [votes(1)]*5)
        miss = outcomes(20, [[NONE]*20]*700, [])
        c = cell(20, "shared_2", [miss, hit])
        self.assertEqual(c["hits"], 1)
        self.assertEqual(c["early"]["accuracy"], 1)
        self.assertEqual(c["early"]["yield_per_start"], .5)
        self.assertEqual(c["no_further_hit"], 1)


class Evidence(unittest.TestCase):
    def test_pairing_and_grid(self):
        self.assertEqual((ENTRY, FOLLOW, ROUNDS, BRANCH), (600, 100, 700, 5))
        self.assertEqual((SIZES, SEEDS), ((20, 40), range(2000, 2200)))
        self.assertEqual(len(set(keys())), 1600)
        for n in SIZES:
            _, w, state, rng = start(n, 2001, "shared_1")
            draws = rng.random((n, 9)).tolist()
            for arm in ARMS:
                inputs, world, initial, stream = start(n, 2001, arm)
                self.assertEqual((w, state), (world, initial))
                self.assertEqual(stream.random((n, 9)).tolist(), draws)
                self.assertEqual(inputs["require_shared"], arm.startswith("shared"))
                self.assertEqual(inputs["rules"]["gamma"], int(arm[-1]))

    def test_branch_reuses_draws_starting_after_hit(self):
        key = (20, 2000, "shared_2")
        record = run(key)
        t = measure(record)["hit"]
        self.assertIsNotNone(t)
        _, world, state, rng = start(*key)
        rules = ARMS[key[2]]
        for step in range(t + 5):
            state = advance(world, state, rules if step < t else replace(rules, decay=0),
                            rng.random((20, 9)).tolist(), require_shared=True)
            expected = record["targets"][step] if step < t else record["without_decay"][step-t]
            self.assertEqual(state.targets, expected)
        with self.assertRaises(ValueError):
            measure({**record, "require_shared": False})
        with self.assertRaises(ValueError):
            summarize([record, record])
        with self.assertRaises(ValueError):
            summarize([])

    def test_matched_forecast_horizons(self):
        with (ROOT / "outcomes.csv").open(newline="") as f:
            self.assertEqual(list(horizons(csv.DictReader(f))), [
                (20, 1, 192, 4, 110.5, 153, 7, 32),
                (20, 2, 200, 3, 11, 156, 16, 28),
                (40, 1, 67, 51, 367, 54, 2, 11),
                (40, 2, 200, 7, 39.5, 176, 0, 24),
            ])

    def test_registered_replay(self):
        r = verify(replay=True)
        self.assertEqual((r["trials"], len(r["cells"]), len(r["checks"])), (1600, 8, 16))
        self.assertEqual(r["branches"], sum(c["hits"] for c in r["cells"]))
        for c in r["cells"]:
            self.assertEqual(c["hits"] + c["misses"], 200)
            self.assertEqual(c["breaks"] + c["survive_100"], c["hits"])
            self.assertLessEqual(c["return_after_break"], c["breaks"])
            self.assertLessEqual(c["replacement"], c["breaks"])
        for claim, number in (("L15", 4), ("L16", 8), ("L17", 4)):
            tests = [c for c in r["checks"] if c["claim"] == claim]
            self.assertEqual(len(tests), number)
            self.assertEqual(r["verdicts"][claim], verdict(tests))
            for c in tests:
                self.assertEqual(c["pairs"], c["wins"] + c["ties"] + c["losses"])
                self.assertEqual(c["first"] - c["second"], c["wins"] - c["losses"])
