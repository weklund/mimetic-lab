"""Transition, pairing, evidence and decision checks for E3f."""

from copy import deepcopy
from math import comb
import unittest

from eval.e2.model import NONE, State, World, advance, prestige
from eval.e3.model import FOLLOW
from eval.e3e.model import owners, setup
from .__main__ import verify
from .model import (ASSIGNMENTS, CONTEXTS, GATES, N, PRIMARY, RULES, SEEDS,
                    keys, path, run, start, step)
from .score import MARGINS, contrasts, decision, measure, observe, opportunities, verdict


class Proposals(unittest.TestCase):
    def setUp(self):
        # Only person 0 wants a held object distinct from their own.
        self.world = World([[1, 2], [0], [0, 3], [2]], [1, NONE], [0, 1, 0, 0])
        self.state = State([1, 0, 3, 2], [0, 0, 1, 1], [NONE]*4)
        self.draws = [[.6]*9 for _ in range(4)]
        self.draws[0][3:5] = [.01, .01]

    def test_nested_gates_and_direction(self):
        for wants, link, expected in ((False, False, "P"), (False, True, "P"),
                                      (True, False, "PS"), (True, True, "PSM")):
            s = deepcopy(self.state)
            if not wants:
                s.desires[1] = 1
            if not link:
                s.models[0] = 2  # holder still models the seeker
            for gate in GATES:
                actual = step(self.world, s, self.draws, gate)
                self.assertEqual(actual.targets[:2], [1, 0] if gate in expected else [-1, -1])
        with self.assertRaises(ValueError):
            step(self.world, s, self.draws, "unknown")

    def test_old_state_before_copying_or_switching(self):
        s = self.state._replace(desires=[0, 1, 1, 1])
        self.draws[1][2] = 0
        for g in ("S", "M"):
            after = step(self.world, s, self.draws, g)
            self.assertEqual(after.desires[1], 0)
            self.assertEqual(after.targets, [NONE]*4)
        self.draws[0][:2] = [0, 0]
        s = self.state._replace(models=[2, 0, 3, 2])
        after = step(self.world, s, self.draws, "M")
        self.assertEqual(after.models[0], 1)
        self.assertEqual(after.targets, [NONE]*4)

    def test_prestige_and_both_independent_directions(self):
        far = self.state._replace(models=[1, NONE, 3, 2])
        for gate in GATES:
            self.assertEqual(step(self.world, far, self.draws, gate).targets, [NONE]*4)
            for u, v, expected in ((.01, .10, [1, -1]), (.10, .01, [-1, 0])):
                draws = deepcopy(self.draws)
                draws[0][3:5] = [u, v]
                self.assertEqual(step(self.world, self.state, draws, gate).targets[:2], expected)

    def test_pause_only_x_through_five(self):
        # Isolate the two contests so H3 cannot copy a ballot between them.
        world = World([[1], [0], [3], [2]], [1, 3], [0, 1, 0, 1])
        self.draws[2][3:5] = [.01, .01]
        for g in GATES:
            ballots = path(world, self.state, 0, g, "pause", [self.draws]*6)
            self.assertEqual(ballots[1:6], [[-1, -1, 3, 2]]*5)
            self.assertEqual(ballots[6], [1, 0, 3, 2])
        self.assertEqual(world.holders, [1, 3])

    def test_opportunities_count_pairs_before_proposal_resolution(self):
        world = World([[1], [0], [3], [2]], [1, 3], [0, 1, 0, 1])
        plan = dict(a=1, b=3, c=2, x=0, y=1)
        draws = [self.draws]*5
        paths = {"keep_A_P_base": path(world, self.state, 0, "P", "base", draws)}
        counts = opportunities(world, self.state, plan, draws, paths)
        # Both holdings are desired by their owners only in A. Only the
        # desirer at 0 draws proposals, in both directions over X.
        for g in GATES:
            self.assertEqual(counts[f"A_{g}_all"], 10)
            self.assertEqual(counts[f"A_{g}_x"], 5)
            self.assertEqual(counts[f"A_{g}_proposals"], 10)
        self.assertEqual(counts["B_P_x"], 10)
        self.assertEqual(counts["B_S_x"], 0)
        self.assertEqual(counts["B_M_x"], 0)

    def test_legacy_steps_and_independent_mask(self):
        _, world, s, rng = start(N, SEEDS.start, PRIMARY)
        for _ in range(80):
            d = rng.random((N, 9)).tolist()
            masked = deepcopy(d)
            for k, obj in enumerate(s.desires):
                if s.models[k] != world.holders[obj]:
                    masked[k][3:5] = [.99, .99]
            for g, draws in (("P", d), ("S", d), ("M", masked)):
                expected = advance(world, s, RULES, draws, require_shared=g != "P")
                self.assertEqual(step(world, s, d, g), expected)
            s = step(world, s, d, "P")


class Pairing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for key in keys():
            record = run(key)
            if record["fork"] and record["fork"]["paths"]:
                cls.record = record
                break
        else:
            raise AssertionError("no usable start")

    def test_grid_and_invariants(self):
        self.assertEqual(len(list(keys())), 3200)
        for seed in (14999, 18200, 15000.0):
            with self.assertRaises(ValueError):
                start(N, seed, PRIMARY)
        f = self.record["fork"]
        live, post, plan = World(**f["world"]), State(**f["state"]), f["plan"]
        row = measure(self.record)
        self.assertEqual(row["paths"], 24)
        for a in ASSIGNMENTS:
            i, j = owners(plan, a)
            for c in CONTEXTS:
                world, state, _ = setup(live, post, plan, a, c, "base")
                self.assertEqual([world.holders[plan[k]] for k in ("x", "y")], [i, j])
                self.assertEqual(prestige(world, state.models), prestige(live, post.models))
                self.assertEqual(state.targets.count(NONE), N - int(c == "keep"))
            for k in ("all", "x", "proposals"):
                counts = [row[f"{a}_{g}_{k}"] for g in GATES]
                self.assertEqual(counts, sorted(counts, reverse=True))

    def test_detect_bad_plan_branch_and_ballot(self):
        for fault in ("missing", "repair", "plan", "ballot"):
            record = deepcopy(self.record)
            f = record["fork"]
            if fault == "missing":
                del f["paths"]["keep_A_M_base"]
            if fault == "repair":
                f["world"]["bonus"][0] += 1
            if fault == "plan":
                f["plan"]["x"] = f["plan"]["y"]
            if fault == "ballot":
                f["paths"]["erase_B_S_pause"][1][0] = 0
            with self.assertRaises(ValueError):
                measure(record)

    def test_first_hit_horizon_and_vacancy(self):
        blank = [NONE]*N
        def exact(i):
            return [i if j not in (0, i) else NONE for j in range(N)]
        self.assertEqual(observe([blank, exact(1)]+[exact(2)]*4, blank, 0), (1, 1))
        self.assertEqual(observe([blank]*FOLLOW+[exact(1)], blank, 0), (1, FOLLOW))
        self.assertEqual(observe([blank]*(FOLLOW+1), blank, 0), (None, None))
        with self.assertRaises(ValueError):
            observe([blank, exact(1)], blank, 0)
        with self.assertRaises(ValueError):
            observe([blank]*FOLLOW+[exact(0)], blank, 0)

    def test_half_units_and_differences_of_differences(self):
        row = dict(a=0, b=1)
        for g, outcomes in zip(GATES, ((0, 1), (0, None), (1, 0)), strict=True):
            for a, target in zip(ASSIGNMENTS, outcomes, strict=True):
                row[f"keep_{a}_{g}_base_target"] = target
                row[f"keep_{a}_{g}_pause_target"] = 1
        self.assertEqual(contrasts(row, "keep"), dict(
            L43=1, L44=.5, L45=-1, L46=.5, L47=0, L48=-.5, L49=.5, L50=1.5))


class Decisions(unittest.TestCase):
    def test_thresholds_ties_and_coverage(self):
        def test(values, claim="L43"):
            return decision(claim, "erase", values)
        self.assertIsNone(test([1]*39)["passed"])
        tied = test([0]*40)
        self.assertEqual((tied["p"], tied["passed"]), (1, False))
        self.assertFalse(test([1]*8+[0]*32)["passed"])  # 1/256 > 1/320
        self.assertTrue(test([1]*9+[0]*31)["passed"])
        self.assertEqual(test([1]*10+[-1]+[0]*29)["p"], (comb(11, 10)+1)/2**11)
        for claim, margin in MARGINS.items():
            edge = [.5]*(margin*10) + [0]*(500-margin*10)
            self.assertTrue(test(edge, claim)["passed"])
            self.assertFalse(test(edge+[0], claim)["passed"])
        self.assertEqual(verdict([tied, test([1]*40)]), "refuted")
        self.assertEqual(verdict([tied, test([])]), "stated")

    def test_registered_replay(self):
        results = verify(replay=True)
        n = results["selection"]["usable"]
        self.assertEqual(sum(results["coverage"].values()), 3200)
        self.assertEqual(sum(results["selection"].values()), results["coverage"]["accusation"])
        self.assertEqual(results["paths"], n*24)
        self.assertEqual(len(results["checks"]), 16)
        for t in results["checks"]:
            self.assertEqual(t["wins"] + t["ties"] + t["losses"], n)
        for c in CONTEXTS:
            for g in GATES:
                e = results["events"][c][g]
                for v in ("base", "pause"):
                    self.assertEqual(sum(e[v+"_"+k] for k in ("i", "j", "other", "miss")), 2*n)
                self.assertLessEqual(e["changed"], e["proposed"])
                self.assertLessEqual(e["proposed"], e["opportunity"])
                self.assertLessEqual(e["exposed_i"], e["opportunity"])
                self.assertLessEqual(e["opportunity"], 2*n)


class FollowUp(unittest.TestCase):
    def test_desire_sources_and_first_accusations(self):
        from .followup import analyze
        report = analyze()
        self.assertEqual(report["early"], dict(pairs=2291, mutual=731, holder=997,
                                               other=1196, initial=98))
        self.assertEqual(report["selected"], dict(over_X=576, other_object=22))
        self.assertEqual(report["no_early_opportunity"], dict(over_X=324, other_object=20))
