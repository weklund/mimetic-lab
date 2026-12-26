"""E3 boundaries, counterfactual coupling, archive integrity and full replay."""

import csv
from collections import Counter
from copy import deepcopy
import unittest

from eval.e2.model import NONE, Rules, State, World, advance, prestige, trigger
from .__main__ import ROOT, verify
from .followup import category, split
from .model import ACTIVE, ENTRY, FOLLOW, clear, control_draws, keys, remove, run, start
from .score import (compare, crisis, effects, measure, observe, pairs, policy_events,
                    summarize, verdict)


def star(n, v=0):
    return [v if i != v else NONE for i in range(n)]


class Interventions(unittest.TestCase):
    def test_clear_preserves_other_votes_and_state(self):
        votes = [2, 0, 1, 0, NONE]
        self.assertEqual(clear(votes, 0), [NONE, NONE, 1, NONE, NONE])
        self.assertEqual(votes, [2, 0, 1, 0, NONE])

    def test_model_repair_and_original_ids(self):
        w = World([[1, 2, 3], [0, 2, 3], [0, 1], [0, 1]], [1, 3], [0, 1, 0, 1])
        s = State([1, 2, 1, 0], [0, 1, 0, 1], [1, 0, 3, 1])
        new, state = remove(w, s, 1, [.5] * 4)
        self.assertEqual(new, World([[2, 3], [], [0], [0]], [NONE, 3], [0, 0, 0, 1]))
        self.assertEqual(state, State([3, NONE, 0, 0], [0, NONE, 0, 1], [-1, -1, 3, -1]))
        self.assertEqual(prestige(new, state.models), [2, 0, 0, 2])
        self.assertEqual(s.models, [1, 2, 1, 0])
        with self.assertRaises(ValueError):
            remove(new, state, 1, [.5] * 4)

    def test_isolates_compete_but_cannot_copy_or_target_departed(self):
        w = World([[1, 2], [0], [0]], [0, 2], [1, 0, 1])
        s = State([1, 0, 0], [0, 1, 1], star(3))
        w, s = remove(w, s, 0, [0]*3)
        rules = Rules(mu=1, alpha=1, eta=1, tau=None, decay=0)
        next_state = advance(w, s, rules, [[0]*9]*3)
        self.assertEqual(next_state, State([NONE]*3, [NONE, 1, 1], [NONE, 2, 1]))
        unheld = s._replace(desires=[NONE, 0, 0])
        self.assertEqual(advance(w, unheld, rules, [[0]*9]*3), unheld)

    def test_same_person_draw_gives_identical_paths(self):
        record = run((20, 3026, "shared_2"))
        self.assertTrue(measure(record)["same"])
        paths = record["followup"]["paths"]
        self.assertEqual(paths["selected"], paths["random"])
        self.assertEqual(paths["passive_selected"], paths["passive_random"])
        self.assertEqual(measure(record)["L19"], 0)


class Outcomes(unittest.TestCase):
    def test_trigger_differs_by_size_and_from_crisis(self):
        self.assertIsNone(trigger(star(20)[:-1] + [NONE]))
        self.assertEqual(trigger(star(40)[:-1] + [NONE]), 0)
        self.assertIsNone(trigger(star(40)[:-2] + [NONE]*2))
        self.assertFalse(crisis([NONE, 0, 0, 0, 0, NONE], 6))
        self.assertTrue(crisis([NONE, 0, 0, 0, 0, NONE], 5))

    def test_first_and_last_round_and_late_window(self):
        empty = [NONE]*6
        path = [star(6)] + [empty]*FOLLOW
        self.assertEqual(observe(path, 6, set())[:2], (100, 0))
        path[50] = path[51] = [1, 0, NONE, NONE, NONE, NONE]
        path[100] = star(6)
        self.assertEqual(observe(path, 6, set())[:2], (99, 6))
        path[1] = star(6)
        self.assertEqual(observe(path, 6, set())[:2], (0, 6))

    def test_at_risk_excludes_departed_and_residual_pairs(self):
        path = [[1, 0, NONE, NONE]] + [[1, 2, 1, NONE]]*FOLLOW
        _, _, risk, new = observe(path, 4, {3})
        self.assertEqual(risk, {(0, 2), (1, 2)})
        self.assertEqual(new, {(1, 2)})
        self.assertEqual(pairs([1, 0, 1, NONE]), {(0, 1), (1, 2)})
        with self.assertRaises(ValueError):
            observe(path, 4, {2})

    def test_reversal_of_a_past_vote_is_renewed(self):
        r = run((20, 3000, "shared_2"))
        past = [NONE, 2] + [NONE]*18
        r["targets"] = [past] * (ENTRY-1) + [star(20)]
        b = r["followup"]
        for name in b["paths"]:
            who = b["random_id"] if "random" in name else 0
            b["paths"][name] = [star(20) if name == "keep" else clear(star(20), who)]
            b["paths"][name] += [[NONE]*20]*FOLLOW
        b["paths"]["selected"][2] = [NONE, NONE, 1, 2] + [NONE]*16
        b["policy"], b["events"] = b["paths"]["selected"][1:], [[0, 0]]
        row = measure(r)
        self.assertEqual((row["trigger"], row["selected_renewed"], row["selected_first"]),
                         (600, 1, 1))
        r["targets"][0] = star(20)
        with self.assertRaises(ValueError):
            measure(r)

    def test_policy_cooldown_and_living_denominator(self):
        first = [NONE] + [2 if i != 2 else NONE for i in range(1, 20)]
        second = [NONE, NONE, NONE] + [1]*17
        ballots = [first]*10 + [second]*10 + [[NONE]*20]*80
        self.assertEqual(policy_events(20, 0, ballots, [None]+ballots),
                         [[0, 0], [10, 2], [20, 1]])

    def test_passive_gap_is_subtracted(self):
        row = dict(selected_wait=9, random_wait=0, clear_wait=12, selected_late=50,
                   random_late=150, passive_selected_late=5, passive_random_late=155)
        self.assertEqual(effects(row), dict(L18=9, L19=-50, L20=-3))

    def test_mean_and_sign_are_separate_requirements(self):
        self.assertIsNone(compare("L18", [100]*39)["passed"])
        self.assertFalse(compare("L18", [4]*40)["passed"])
        self.assertFalse(compare("L18", [100]*8 + [0]*32)["passed"])
        self.assertTrue(compare("L18", [100]*9 + [0]*31)["passed"])
        self.assertTrue(compare("L19", [50]*40)["passed"])
        self.assertFalse(compare("L19", [49]*40)["passed"])
        self.assertEqual(compare("L20", [0]*40)["p"], 1)
        self.assertEqual(verdict([{"passed": False}, {"passed": None}]), "stated")


class Evidence(unittest.TestCase):
    def test_grid_and_misses(self):
        self.assertEqual(len(set(keys())), 1600)
        with self.assertRaises(ValueError):
            start(20, 2999, "shared_1")
        inputs = start(*next(keys()))[0]
        miss = dict(**inputs, targets=[[NONE]*20]*600, followup=None)
        self.assertIsNone(measure(miss)["trigger"])
        with self.assertRaises(ValueError):
            measure(dict(miss, targets=miss["targets"][:-1]))
        with self.assertRaises(ValueError):
            summarize([miss, miss])

    def test_ordinary_branch_uses_original_draws(self):
        key = 20, 3000, "shared_2"
        record = run(key)
        _, world, state, rng = start(*key)
        b = record["followup"]
        self.assertEqual(control_draws(20, 3000)[0], b["random_id"])
        for expected in record["targets"] + b["paths"]["keep"][1:]:
            state = advance(world, state, Rules(), rng.random((20, 9)).tolist(),
                            require_shared=True)
            self.assertEqual(state.targets, expected)
        for name in ACTIVE:
            bad = deepcopy(record)
            bad["followup"]["paths"][name].pop()
            with self.assertRaises(ValueError):
                measure(bad)
        b["paths"]["passive_selected"][1] = star(20)
        with self.assertRaises(ValueError):
            measure(record)

    def test_holdout_analysis(self):
        with (ROOT / "outcomes.csv").open(newline="") as f:
            rows = list(split(csv.DictReader(f)))
        counts = Counter()
        for _, _, entry, m, *_ in rows:
            counts[entry] += m
        self.assertEqual(counts, {"exact": 1023, "abstention": 202, "accusation": 290})
        self.assertEqual([(arm, entry, m, round(c, 2))
                          for n, arm, entry, m, _, _, c in rows
                          if n == 40 and arm.endswith("_1")], [
            ("possession_1", "abstention", 22, 19.73),
            ("possession_1", "accusation", 100, -17.04),
            ("possession_1", "exact", 21, 20.05),
            ("shared_1", "abstention", 57, 18.60),
            ("shared_1", "accusation", 53, -11.09),
            ("shared_1", "exact", 67, 7.36),
        ])
        with self.assertRaises(ValueError):
            category({"n": 40, "exact": 1, "selected_votes": 1})

    def test_registered_replay(self):
        r = verify(replay=True)
        self.assertEqual((r["trials"], len(r["cells"]), len(r["checks"])), (1600, 8, 24))
        self.assertEqual(r["triggers"], sum(c["triggers"] for c in r["cells"]))
        for cell in r["cells"]:
            m, totals = cell["triggers"], cell["totals"]
            self.assertEqual(m + cell["misses"], 200)
            self.assertEqual(sum(cell["intervals"].values()), totals["removed"]-m)
            for name in ACTIVE:
                self.assertLessEqual(totals[name+"_quiet"], m)
                self.assertLessEqual(totals[name+"_first"] + totals[name+"_renewed"],
                                     totals[name+"_risk"])
        for claim in ("L18", "L19", "L20"):
            tests = [t for t in r["checks"] if t["claim"] == claim]
            self.assertEqual(len(tests), 8)
            self.assertEqual(r["verdicts"][claim], verdict(tests))
            for t in tests:
                self.assertEqual(t["pairs"], t["wins"] + t["ties"] + t["losses"])
