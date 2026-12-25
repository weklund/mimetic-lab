"""Registered L2 checks plus hand-built transition and scoring cases."""

import unittest

from eval.e2.__main__ import diagnostics, participation, read_archive, series, verify
from eval.e2.model import (
    NONE, SIZES, Rules, State, World, advance, h3,
    initialize, prestige, rivalry, trigger,
)
from eval.e2.score import decision, summarize, validate
from eval.judge.judge_common import load_series


class Mechanics(unittest.TestCase):
    def test_registration_boundaries(self):
        hits = {(n, arm): 11 if arm == "full" else 1 for n in (5, 10, 20)
                for arm in ("full", "linear", "no_mediation")}
        self.assertTrue(decision(hits)["passed"])
        for key in hits:
            altered = hits.copy()
            altered[key] = 10 if key[1] == "full" else 2
            self.assertFalse(decision(altered)["passed"])
        with self.assertRaises(ValueError):
            summarize([])

    def test_threshold_and_abstention(self):
        for n in SIZES:
            exact = [NONE] + [0] * (n - 1)
            self.assertEqual(trigger(exact), 0)
            exact[-1] = NONE
            self.assertEqual(trigger(exact), 0 if n == 40 else None)
            exact[-2] = NONE
            self.assertIsNone(trigger(exact))
        self.assertIsNone(trigger([NONE, 0, NONE, NONE, NONE]))

    def test_h3_filters_self_and_counts_provisional_vote(self):
        # Weights are 2:1 or 4:1. At 0.7, linear and squared draws disagree.
        old = [NONE, 2, 1, NONE, 0]
        self.assertEqual(h3(0, [1, 2, 3, 4], old, 1, 1, .7), 2)
        self.assertEqual(h3(0, [1, 2, 3, 4], old, 1, 2, .7), 1)
        self.assertEqual(h3(0, [3, 4], old, NONE, 2, .2), NONE)

    def test_pairing(self):
        for n in SIZES:
            g, original, rng = initialize(n, 7, False)
            h, seeded, control = initialize(n, 7, True)
            self.assertEqual(g, h)
            self.assertEqual(len(g.holders), n // 2)
            self.assertEqual(len(set(g.holders)), n // 2)
            self.assertEqual(original.models, seeded.models)
            self.assertEqual(original.desires, seeded.desires)
            self.assertEqual(original.targets, [NONE] * n)
            self.assertTrue(all(i != x and 0 <= x < n for i, x in enumerate(seeded.targets)))
            self.assertEqual(rng.random((n, 9)).tolist(), control.random((n, 9)).tolist())

    def setUp(self):
        self.g = World([[1], [0, 2], [1]], [0, 2], [1, 0, 1])
        self.s = State([1, 0, 1], [0, 0, 0], [NONE] * 3)
        self.draws = [[.9] * 9 for _ in range(3)]

    def test_no_within_round_cascade(self):
        self.draws[1][3] = 0
        self.draws[2][6] = 0
        new = advance(self.g, self.s, Rules(), self.draws)
        self.assertEqual(new.targets, [NONE, 0, NONE])
        self.assertEqual(self.s.targets, [NONE] * 3)
        self.assertEqual(advance(self.g, new, Rules(), self.draws).targets[2], 0)
        self.assertEqual(advance(self.g, self.s, Rules(decay=1), self.draws).targets,
                         [NONE] * 3)

    def test_rivalry_distance_and_conflicting_proposals(self):
        # Both rivals want the same holder. Their reverse proposals can collide.
        for j in (1, 2):
            self.draws[j][4] = 0
        rank = prestige(self.g, self.s.models)
        result = rivalry(self.g, self.s, rank, Rules(), self.draws)
        self.assertEqual(result, [2, NONE, NONE])
        self.draws[0][5] = 0
        self.assertEqual(rivalry(self.g, self.s, rank, Rules(), self.draws)[0], 1)
        self.assertEqual(rivalry(self.g, self.s, [4, 0, 0], Rules(), self.draws)[0], NONE)
        self.assertEqual(rivalry(self.g, self.s, [4, 0, 0], Rules(tau=None), self.draws)[0], 1)

    def test_mediation_changes_inertia_without_self_targeting(self):
        s = self.s._replace(targets=[1, 0, 1])
        self.draws[1][6] = 0
        self.draws[1][7] = .4
        self.assertEqual(advance(self.g, s, Rules(), self.draws).targets[1], 0)
        s = self.s._replace(targets=[2, 0, NONE])
        self.assertEqual(advance(self.g, s, Rules(), self.draws).targets[1], 2)
        self.assertEqual(advance(self.g, s, Rules(mediation=0), self.draws).targets[1], 0)

    def test_inline_series(self):
        trial = dict(n=5, targets=[[NONE]*5, [NONE, 0, NONE, 1, NONE],
                                   [NONE, 0, NONE, NONE, NONE], [1, 0, 0, 0, 0]])
        data, err = load_series({"series": series(trial)}, None)
        self.assertIsNone(err)
        self.assertEqual(data["eligible_ids"], [[], [1, 3], [1], list(range(5))])
        self.assertEqual(data["top_targets"], [[], [0, 1], [0], [1, 0, 0, 0, 0]])
        self.assertEqual(data["modal_target_id"], [None, 0, 0, 0])
        # A lone voter and four votes with a dissenting victim separate the denominators.
        self.assertEqual(data["modal_agreement"], [0, .5, 1, .8])
        self.assertEqual(data["top_target_share"], [0, .5, 1, .8])
        self.assertEqual(data["e2_nonvictim_share"], [0, .25, .25, 1])


class Evidence(unittest.TestCase):
    def test_replay_grid_and_coverage(self):
        result = verify(replay=True)
        self.assertEqual(result["trials"], 720)
        self.assertEqual(len(result["cells"]), 36)
        self.assertEqual(len(result["l2"]["checks"]), 9)
        for cell in result["cells"]:
            self.assertEqual(cell["full_only"] + cell["control_only"] +
                             cell["both"] + cell["neither"], 20)
            if cell["arm"] == "no_rivalry":
                self.assertEqual(cell["hostile"], 0)

    def test_exploratory_timing(self):
        for row in diagnostics():
            self.assertEqual(row["full_faster"] + row["tie"] + row["full_slower"],
                             row["both_hit"])
            if row["n"] == 20 and row["arm"] == "linear":
                self.assertEqual(row["full_faster"], 20)

    def test_participation(self):
        rows = list(participation())
        self.assertEqual(len(rows), 720)
        for r in rows:
            if r["victim"] is None:
                self.assertFalse(r["hit"])
                self.assertIsNone(r["abstainers"])
                self.assertIsNone(r["other_targets"])
            else:
                self.assertEqual(r["abstainers"] + r["other_targets"], int(not r["hit"]))
                self.assertNotEqual(r["victim_target"], r["victim"])
        full = [r for r in rows if r["n"] == 40 and r["arm"] == "full"]
        self.assertEqual([sum(r[k] for r in full)
                          for k in ("hit", "abstainers", "other_targets")], [5, 5, 10])
        no_copy = [r for r in rows if r["n"] < 40 and r["arm"] == "no_desire_copy"]
        self.assertEqual(sum(not r["shared_with_holder"] and r["hit"] for r in no_copy), 16)

    def test_reject_corruption(self):
        trials = read_archive()
        try:
            record = next(trials)
        finally:
            trials.close()
        for change in ({"hit_round": -1}, {"targets": []}, {"targets": [[0]*5]},
                       {"rules": {}}, {"victim_features": {"contested": "bad"}}):
            with self.assertRaises(ValueError):
                validate({**record, **change})
        with self.assertRaises(ValueError):
            summarize([record, record])
