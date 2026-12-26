"""E3b eligibility, matched interventions, decision boundaries and complete replay."""

import csv
import unittest

from eval.e2.model import NONE, advance
from eval.e3.model import control_draws
from .__main__ import ROOT, verify
from .followup import identities
from .model import ARMS, BRANCHES, ENTRY, FOLLOW, N, fork, keys, run, start
from .score import compare, effects, entry, measure, observe, summarize, verdict


def star(v, gone=(), count=None):
    votes = [NONE] * N
    for i in [j for j in range(N) if j != v and j not in gone][:count]:
        votes[i] = v
    return votes


def trigger_votes():
    votes = star(0)
    votes[0] = 1  # victim's outgoing vote is free
    votes[1] = 2
    return votes


class Intervention(unittest.TestCase):
    def test_adaptive_entry_and_holdouts(self):
        self.assertEqual(entry([star(0)]), ("exact", 0, None, None))
        self.assertEqual(entry([star(0, count=38)]), ("abstention", 0, 39, None))
        self.assertEqual(entry([trigger_votes()]), ("accusation", 0, 1, 2))
        short = [star(0, count=37)] * ENTRY
        self.assertEqual(entry(short)[0], "miss")
        short[-1] = trigger_votes()
        self.assertEqual(entry(short)[0], "accusation")
        with self.assertRaises(ValueError):
            entry([star(0), trigger_votes()])
        with self.assertRaises(ValueError):
            entry(short + [star(0)])
        with self.assertRaises(ValueError):
            entry(short[:-1])

    def test_identity_and_one_changed_vote(self):
        _, world, state, _ = start(N, 4000, "shared_1")
        state = state._replace(targets=trigger_votes())
        repairs = control_draws(N, 4000)[1][0]
        b = fork(world, state, 0, 1, repairs)
        self.assertEqual(state.targets, trigger_votes())
        for treatment in ("clear", "remove"):
            w, kept = b[treatment + "_keep"]
            z, erased = b[treatment + "_erase"]
            self.assertEqual(w, z)
            self.assertEqual(kept.models, erased.models)
            self.assertEqual(kept.desires, erased.desires)
            self.assertEqual(erased.targets, [NONE]*N)
            self.assertEqual(kept.targets, [NONE, 2] + [NONE]*(N-2))
        self.assertEqual(b["clear_keep"][0], world)
        self.assertEqual(b["remove_keep"][0].neighbors[0], [])
        with self.assertRaises(ValueError):
            fork(world, state._replace(targets=star(0)), 0, 1, repairs)

    def test_grid_and_ineligible_branches(self):
        self.assertEqual(len(set(keys())), 2400)
        with self.assertRaises(ValueError):
            start(20, 4000, "shared_1")
        with self.assertRaises(ValueError):
            start(N, 4600, "shared_1")
        inputs = start(*next(keys()))[0]
        r = dict(**inputs, targets=[star(1)], paths=None)
        self.assertNotIn("L21", measure(r))
        with self.assertRaises(ValueError):
            measure(dict(r, paths={}))
        with self.assertRaises(ValueError):
            measure(dict(r, targets=[trigger_votes()]))
        with self.assertRaises(ValueError):
            summarize([r, r])
        with self.assertRaises(ValueError):
            summarize([])


class Endpoints(unittest.TestCase):
    def setUp(self):
        self.blank = [NONE]*N
        self.path = [self.blank]*(FOLLOW+1)

    def observe(self, name="remove_erase"):
        return observe(self.path, name, 0, 1, 2)

    def test_original_pair_excluded_in_both_directions(self):
        self.path[0] = [NONE, 2] + [NONE]*(N-2)
        self.path[1] = [NONE, 2, 1, 2, 5, 4] + [NONE]*(N-6)
        self.path[5] = [NONE, NONE, 3] + [NONE]*(N-3)
        self.path[6] = star(7, [0])
        a = self.observe("remove_keep")
        self.assertEqual((a["pairs"], a["reciprocal"], a["targets"]), (2, 1, 5))
        self.assertEqual(a["hit"], 6)

    def test_strict_cutoffs_and_first_crossing_identity(self):
        self.path[1] = star(2, [0], 30)
        self.path[2] = star(2, [0], 31)
        self.path[3] = star(4, [0])
        a = self.observe()
        self.assertEqual((a["wait"], a["crossing"], a["focus"], a["on_w"]), (1, 2, 2, 1))
        self.assertEqual((a["hit"], a["unanimous"]), (3, 4))
        b = self.observe("clear_erase")
        self.assertEqual((b["crossing"], b["exact"], b["on_w"]), (3, 0, 0))
        self.path[1] = star(2, count=32)
        self.assertEqual(self.observe("clear_erase")["wait"], 0)

    def test_misses_last_update_and_no_extra_round(self):
        a = self.observe()
        self.assertEqual((a["wait"], a["crossing"], a["hit"], a["exact"]), (100, None, None, 0))
        self.path[-1] = star(1, [0])
        self.assertEqual(self.observe()["wait"], 99)
        self.assertEqual(self.observe()["hit"], 100)
        self.path.append(self.blank)
        with self.assertRaises(ValueError):
            self.observe()

    def test_reject_vacant_slot_and_bad_intervention(self):
        with self.assertRaises(ValueError):
            self.observe("remove_keep")
        self.path[1] = star(0)
        with self.assertRaises(ValueError):
            self.observe()
        self.path[1] = star(2)
        with self.assertRaises(ValueError):
            self.observe()

    def test_orientation_of_four_benefits(self):
        row = dict(remove_keep_pairs=10, remove_erase_pairs=2, remove_keep_wait=9,
                   remove_erase_wait=30, clear_erase_wait=16, clear_keep_wait=3,
                   remove_keep_exact=0, remove_erase_exact=1)
        self.assertEqual(effects(row), dict(L21=8, L22=21, L23=-1, L24=8))

    def test_margins_sign_tail_and_coverage(self):
        self.assertFalse(compare("L22", [100]*8 + [0]*32)["passed"])
        self.assertTrue(compare("L22", [100]*9 + [0]*31)["passed"])
        self.assertFalse(compare("L23", [1]*9 + [0]*91)["passed"])
        self.assertTrue(compare("L23", [1]*10 + [0]*90)["passed"])
        self.assertTrue(compare("L21", [5]*40)["passed"])
        self.assertFalse(compare("L24", [4]*40)["passed"])
        self.assertEqual(compare("L23", [0]*40)["p"], 1)
        few = compare("L21", [6]*39)
        self.assertIsNone(few["passed"])
        self.assertEqual(verdict([few, {"passed": False}]), "stated")


class Evidence(unittest.TestCase):
    def test_indexed_draws_and_unchanged_dynamics(self):
        key = (40, 4014, "shared_2")
        r = run(key)
        _, world, state, rng = start(*key)
        for expected in r["targets"]:
            state = advance(world, state, ARMS[key[2]], rng.random((N, 9)).tolist(),
                            require_shared=True)
            self.assertEqual(state.targets, expected)
        _, v, h, _ = entry(r["targets"])
        repairs = control_draws(N, key[1])[1][0]
        branches = fork(world, state, v, h, repairs)
        draws = rng.random((FOLLOW, N, 9)).tolist()
        for name, (w, s) in branches.items():
            for t, d in enumerate(draws, 1):
                s = advance(w, s, ARMS[key[2]], d, require_shared=True)
                self.assertEqual(s.targets, r["paths"][name][t])
        r["paths"].pop("clear_keep")
        with self.assertRaises(ValueError):
            measure(r)

    def test_paired_first_exact_identities(self):
        with (ROOT / "outcomes.csv").open(newline="") as f:
            groups = identities(csv.DictReader(f))
        self.assertEqual(len(groups), 8)
        self.assertEqual(groups["remove", "possession_2"],
                         dict(starts=261, kept=234, erased=234, both=218,
                              different=142, toward=130, away=0))
        for c in groups.values():
            self.assertLessEqual(c["toward"] + c["away"], c["different"])
            self.assertLessEqual(c["different"], c["both"])
            self.assertLessEqual(c["both"], min(c["kept"], c["erased"]))
            self.assertLessEqual(c["kept"] + c["erased"] - c["both"], c["starts"])

    def test_registered_replay(self):
        r = verify(replay=True)
        self.assertEqual((r["trials"], len(r["cells"]), len(r["checks"])), (2400, 4, 14))
        self.assertEqual(r["eligible"], sum(c["coverage"]["accusation"] for c in r["cells"]))
        for cell in r["cells"]:
            self.assertEqual(sum(cell["coverage"].values()), 600)
            self.assertEqual(set(cell["totals"]), set(BRANCHES))
            for b in cell["totals"].values():
                self.assertLessEqual(b["exact"], b["crossed"])
                self.assertLessEqual(b["on_w"], b["crossed"])
                self.assertLessEqual(b["crossed"], cell["coverage"]["accusation"])
                self.assertLessEqual(b["reciprocal"], b["pairs"])
        for claim, n in (("L21", 4), ("L22", 4), ("L23", 4), ("L24", 2)):
            tests = [t for t in r["checks"] if t["claim"] == claim]
            self.assertEqual(len(tests), n)
            self.assertEqual(r["verdicts"][claim], verdict(tests))
            for t in tests:
                self.assertEqual(t["pairs"], t["wins"]+t["ties"]+t["losses"])
                if claim == "L24":
                    self.assertTrue(t["arm"].endswith("_1"))
