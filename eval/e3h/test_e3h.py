"""History, direction, matched controls and registered E3h decisions."""

from copy import deepcopy
from fractions import Fraction
from math import comb
import unittest

from eval.e2.model import NONE, State, World, prestige, rivalry
from eval.e3g.model import Memory as PreviousMemory, step as previous
from .__main__ import verify
from .model import (CONDITIONS, CONTEXTS, N, PRIMARY, RULES, Memory, keys,
                    path, run, start, step, withdraw)
from .score import (CELLS, CLAIMS, FLOORS, MARGINS, NAMES, TIME, cell, comparisons,
                    contrasts, decision, measure, partition)


class Rules(unittest.TestCase):
    def setUp(self):
        self.world = World([[1, 2], [0], [0, 3], [2]], [1, NONE], [0, 1, 0, 0])
        self.old = State([1, 0, 0, 2], [0, 0, 1, 1], [NONE]*4)
        self.draws = [[.6]*9 for _ in range(4)]
        self.extra = [[.6]*4 for _ in range(4)]
        self.invite = [.6]*4
        self.mem = Memory()

    def tick(self, g, s=None, w=None):
        return step(w or self.world, s or self.old, g, self.mem, 0,
                    self.draws, self.extra, self.invite)

    def test_history_requires_proposal_and_cannot_duplicate(self):
        self.extra[0][1] = .01
        self.tick("B")
        self.assertFalse(self.mem.history)
        self.draws[0][4] = .01
        new, counts = self.tick("B")
        self.assertEqual((counts["ordinary"], counts["historical"]), (1, 0))
        self.assertEqual(new.targets[:2], [NONE, 0])
        self.assertEqual(self.mem.history, {(0, 1): {0}})
        self.assertEqual(self.tick("B")[1]["historical"], 0)
        self.assertEqual(self.draws[0][3], .6)

    def test_withdrawal_retains_history_only_in_B(self):
        self.draws[0][3] = .09
        self.tick("B")
        before = deepcopy(self.mem)
        self.extra[1][0] = .01
        for g in ("A", "B", "K"):
            self.mem = deepcopy(before)
            w = withdraw(self.world, 0, g, self.mem)
            self.assertEqual(w.holders[0], NONE)
            self.assertEqual(self.world.holders[0], 1)
            self.assertEqual(prestige(w, self.old.models), prestige(self.world, self.old.models))
            self.assertFalse(self.mem.ordinary)
            after, events = self.tick(g, w=w)
            self.assertEqual(events["x_after"], int(g == "B"))
            self.assertEqual(after.targets[1], 0 if g == "B" else NONE)
        self.mem.history = {(0, 1): {0, 1}, (1, 2): {0}}
        withdraw(self.world, 0, "K", self.mem)
        self.assertEqual(self.mem.history, {(0, 1): {1}})

    def test_lost_desire_and_prestige_gap(self):
        self.mem.history = {(0, 1): {0}}
        self.extra[1][0] = .01
        changed = self.old._replace(desires=[1, 0, 1, 1])
        self.assertEqual(self.tick("B", changed)[1]["historical"], 1)
        self.assertEqual(self.tick("A", changed)[1]["historical"], 0)
        far = changed._replace(models=[1, NONE, 3, 2])
        self.assertEqual(self.tick("B", far)[1]["historical"], 0)
        self.assertEqual(self.tick("B", changed)[1]["historical"], 1)

    def test_retaliation_reads_only_old_votes(self):
        self.extra[1][0] = .01
        self.extra[0][1] = .01
        self.draws[0][3] = 0
        new, counts = self.tick("C")
        self.assertEqual(counts["retaliation"], 0)
        self.assertEqual(new.targets[:2], [1, NONE])
        again, counts = self.tick("C", new)
        self.assertEqual(counts["retaliation"], 1)
        self.assertEqual(again.targets[1], 0)
        self.extra[1][0] = .5
        self.assertEqual(self.tick("C", new)[1]["retaliation"], 0)

    def test_invitation_same_teacher_delayed_penalty_and_control(self):
        s = self.old._replace(desires=[1, 0, 1, 1])
        self.invite[0] = .1
        self.extra[1][0] = .1
        for g in ("D", "I"):
            self.mem = Memory()
            new, counts = self.tick(g, s)
            self.assertEqual(new.desires[0], 0)
            self.assertEqual((counts["invitation"], counts["threat"], counts["sanction"]),
                             (1, 1, 0))
            self.assertEqual(self.mem.pending, {(1, 0)} if g == "D" else set())
            self.invite[0] = .6
            w = withdraw(self.world, 0, g, self.mem)
            after, counts = self.tick(g, new._replace(models=[2, 0, 0, 2]), w)
            self.assertEqual(counts["sanction"], int(g == "D"))
            self.assertEqual(after.targets[1], 0 if g == "D" else NONE)
            self.assertEqual(self.tick(g, after, w)[1]["sanction"], 0)
            self.invite[0] = .1

    def test_no_sanction_without_invitation_and_threat(self):
        s = self.old._replace(desires=[1, 0, 1, 1])
        self.draws[0][2] = .01
        new, counts = self.tick("D", s)
        self.assertEqual(new.desires[0], 0)
        self.assertEqual(counts["threat"], 0)
        self.invite[0] = .01
        low = s._replace(models=[1, 0, 3, 2])
        self.assertEqual(self.tick("D", low)[1]["threat"], 0)
        self.draws[1][2] = .01
        self.assertEqual(self.tick("D", s)[1]["threat"], 0)  # teacher switches
        w = withdraw(self.world, 0, "D", self.mem)
        self.assertEqual(self.tick("D", s, w)[1]["invitation"], 0)

    def test_proposal_resolution_deduplicates(self):
        self.draws[0][3] = .01
        ranks = prestige(self.world, self.old.models)
        result = rivalry(self.world, self.old, ranks, RULES, self.draws,
                         extra_proposals=[(0, 1), (0, 2)])
        self.assertEqual(result[0], 2)  # .6 of sorted [1, 2], not [1, 1, 2]

    def test_baseline_matches_E3g(self):
        _, w, s, rng = start(N, 23000, PRIMARY)
        memory = PreviousMemory.fresh([NONE]*N)
        for _ in range(100):
            d = rng.random((N, 9)).tolist()
            saved = deepcopy(d)
            new, _ = step(w, s, "A", self.mem, 0, d, None, None)
            ref, _ = previous(w, s, d, "R", memory, 0, False)
            self.assertEqual((new, self.mem.ordinary), (ref, memory.rivals))
            self.assertEqual(d, saved)
            s = new

    def test_withdrawal_before_six(self):
        self.draws[0][3] = .01
        d = [(self.draws, self.extra, self.invite)] * 8
        before, _ = path(self.world, self.old, 0, "withdraw", "A", d)
        retained, _ = path(self.world, self.old, 0, "retain", "A", d)
        self.assertEqual(before["counts"]["ordinary"], 5)
        self.assertEqual(retained["counts"]["ordinary"], 8)
        with self.assertRaises(ValueError):
            path(self.world, self.old, 0, "retain", "K", d)


class Pairing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for key in keys():
            r = run(key)
            if r["fork"] and r["fork"]["paths"]:
                cls.record = r
                return
        raise AssertionError("no usable start")

    def test_grid_and_controls(self):
        self.assertEqual(len(list(keys())), 3200)
        self.assertEqual(len(NAMES), 22)
        for seed in (22999, 26200, 23000.0):
            with self.assertRaises(ValueError):
                start(N, seed, PRIMARY)
        row = measure(self.record)
        self.assertEqual(row["paths"], 22)
        for c in CONTEXTS:
            for u in CONDITIONS:
                i = f"{c}_{u}_I"
                self.assertEqual(row[i+"_sanction"], 0)
            self.assertEqual(row[c+"_withdraw_K_x_after"], 0)

    def test_reject_bad_archive(self):
        for fault in ("missing", "plan", "initial", "event", "vote"):
            r = deepcopy(self.record)
            fork = r["fork"]
            paths = fork["paths"]
            if fault == "missing":
                del paths["keep_withdraw_A"]
            if fault == "plan":
                fork["plan"]["x"] = NONE
            if fault == "initial":
                paths["erase_retain_C"]["ballots"][0][0] = 1
            if fault == "event":
                paths["erase_retain_I"]["counts"]["sanction"] = 1
            if fault == "vote":
                paths["erase_withdraw_D"]["ballots"][1][0] = 0
            with self.assertRaises(ValueError):
                measure(r)

    def test_partition_and_denominators(self):
        rows = [dict(x_target=a, y_target=b) for a, b in
                ((0, 0), (0, 1), (1, None), (None, 0), (None, None))]
        result = partition(rows, "x", "y")
        self.assertEqual([result[k] for k in CELLS], [1]*5)
        self.assertEqual(result["fraction"], .2)
        self.assertEqual(result["conditional"], .5)
        self.assertIsNone(partition(rows[-1:], "x", "y")["conditional"])
        self.assertEqual(cell(None, None), "neither")

    def test_signs_and_waiting(self):
        row = dict(a=0)
        for k in NAMES:
            row[k+"_target"], row[k+"_hit"] = 1, 10
        row["erase_withdraw_A_target"] = None
        row["erase_withdraw_A_hit"] = None
        row["erase_retain_A_target"] = 0
        row["erase_withdraw_B_target"] = 0
        row["erase_withdraw_D_target"] = 0
        v = contrasts(row)
        self.assertEqual([v[k] for k in CLAIMS], [0, 0, 0, 0, 0, 0, 1, 0, -1,
                                                91, 91, 91, 1, 1, 1, 2])


class Decisions(unittest.TestCase):
    def test_exact_tails_and_coverage(self):
        for claim, floor in FLOORS.items():
            sample = [1]*6 + [0]*34
            result = decision(claim, sample)
            p = Fraction(floor, 100)
            tail = 1 - sum(comb(40, k)*p**k*(1-p)**(40-k) for k in range(6))
            self.assertAlmostEqual(float(result["p"]), float(tail), places=9)
            self.assertEqual(result["passed"], tail <= Fraction(1, 320))
            self.assertFalse(decision(claim, [1]*floor + [0]*(100-floor))["passed"])
            self.assertIsNone(decision(claim, [1]*39)["passed"])
        self.assertFalse(decision("L80", [1]*8+[0]*32)["passed"])
        self.assertTrue(decision("L80", [1]*9+[0]*31)["passed"])
        for claim, margin in MARGINS.items():
            edge = [margin]*40 if claim in TIME else [1]*margin*5+[0]*(500-margin*5)
            self.assertTrue(decision(claim, edge)["passed"])
            self.assertFalse(decision(claim, edge+[0])["passed"])
            self.assertEqual(float(decision(claim, [0]*40)["p"]), 1)

    def test_registered_replay(self):
        r = verify(replay=True)
        n = r["selection"]["usable"]
        self.assertEqual(sum(r["coverage"].values()), 3200)
        self.assertEqual(sum(r["selection"].values()), r["coverage"]["accusation"])
        self.assertEqual(r["paths"], n*22)
        self.assertEqual(len(r["checks"]), 16)
        for key, left, right in comparisons():
            p = r["pairs"][key]
            self.assertEqual(sum(p[k] for k in CELLS), n)
            self.assertEqual(p["same"]+p["switch"]+p["lost"], r["branches"][left]["hits"])
            self.assertEqual(p["same"]+p["switch"]+p["gained"], r["branches"][right]["hits"])
        for t in r["checks"]:
            self.assertEqual(t["positive"]+t["zero"]+t["negative"], n)


class Exploratory(unittest.TestCase):
    def test_history_uses_old_desires_and_directed_draws(self):
        from .followup import history_proposals
        world = World([[], []], [NONE, 1], [1, 1])
        memory = Memory(history={(0, 1): {0, 1}})
        draws = [[.6]*9 for _ in range(2)]
        extra = [[.6, .01], [.02, .6]]
        for desires, expected in (([0, 0], 2), ([0, 1], 1), ([1, 1], 0)):
            old = State([NONE, NONE], desires, [NONE, NONE])
            self.assertEqual(history_proposals(world, old, memory, 0, draws, extra),
                             [expected, expected])
        # An eligible ordinary contest over the second object suppresses history.
        linked = State([1, NONE], [1, 1], [NONE, NONE])
        self.assertEqual(history_proposals(world, linked, memory, 0, draws, extra), [])

    def test_exploratory_replays(self):
        from .followup import analyze
        results = analyze()
        self.assertEqual(results["retaliation"], dict(
            switches=112, recipient_to_accuser=105, immediate_proposal_and_public_reply=105,
            third_person=7))
        self.assertEqual(results["rivalry"], dict(
            paths=61, proposals=149, both=128, one=14, neither=7,
            paths_without_shared_desire=10, paths_with_neither=3,
            changed_ballots=29, same=59, switch=1, gained=1,
            switch_with_both_at_every_proposal=1))
        self.assertEqual(results["sanctions"], dict(
            switches=870, target_received_proposal=868, already_at_least_as_prestigious=753,
            ballots_differed_before_withdrawal=641))
