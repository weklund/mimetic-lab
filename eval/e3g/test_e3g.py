"""Checks for history, interventions, registered decisions and full replay."""

from copy import deepcopy
from math import comb
import unittest

from eval.e2.model import NONE, State, World, advance, prestige
from eval.e3.model import FOLLOW
from eval.e3e.model import owners
from eval.e3f.model import step as previous
from .__main__ import verify
from .model import (ASSIGNMENTS, CONTEXTS, MECHANISMS, N, PRIMARY, RULES, WINDOWS,
                    Memory, feedback, keys, path, remember, run, setup, start, step)
from .score import MARGINS, contrasts, decision, measure, observe, verdict


class Mechanisms(unittest.TestCase):
    def setUp(self):
        self.world = World([[1, 2], [0], [0, 3], [2]], [1, NONE], [0, 1, 0, 0])
        self.old = State([1, 0, 3, 2], [0, 0, 1, 1], [NONE]*4)
        self.unlinked = self.old._replace(models=[2, 0, 3, 2])
        self.draws = [[.6]*9 for _ in range(4)]
        self.draws[0][3:5] = [.01, .01]
        self.memory = Memory.fresh([NONE]*4)

    def change(self, state, mechanism, pause=False):
        return step(self.world, state, self.draws, mechanism, self.memory, 0, pause)

    def test_transmitter_changes_only_at_adoption(self):
        source = self.memory.source
        initial = self.old._replace(desires=[1, 0, 1, 1])
        self.draws[0][2] = 0
        after, _ = self.change(initial, "O")
        self.assertEqual(after.desires, self.old.desires)
        self.assertEqual(after.targets, [NONE]*4)
        self.assertEqual(source[0], 1)
        remember(source, self.unlinked, self.unlinked)
        self.assertEqual(source[0], 1)
        remember(source, self.unlinked, initial)
        self.assertEqual(source[0], 2)
        remember(source, initial, after)
        self.assertEqual(source[0], 1)

    def test_current_and_original_admit_different_pairs(self):
        self.assertEqual(self.change(self.old, "O")[0].targets, [NONE]*4)
        self.assertEqual(self.change(self.old, "M")[0].targets[:2], [1, 0])
        self.memory.source[0] = 1
        self.assertEqual(self.change(self.unlinked, "M")[0].targets, [NONE]*4)
        after, flags = self.change(self.unlinked, "O")
        self.assertEqual(after.targets[:2], [1, 0])
        self.assertTrue(flags[2])
        self.memory.source[0] = 3
        self.assertEqual(self.change(self.unlinked, "O")[0].targets, [NONE]*4)

    def test_record_survives_switch_gap_pause_but_not_lost_desire(self):
        self.change(self.old, "R", pause=True)
        self.assertFalse(self.memory.rivals)
        self.draws[0][3:5] = [.10, .10]
        self.change(self.old, "R")
        self.assertFalse(self.memory.rivals)
        self.draws[0][4] = .01  # reverse proposal alone establishes memory
        self.change(self.old, "R")
        self.assertEqual(self.memory.rivals, {(0, 1, 0)})
        far = self.old._replace(models=[1, NONE, 3, 2])
        self.assertEqual(self.change(far, "R")[0].targets, [NONE]*4)
        self.assertEqual(self.change(self.unlinked, "R", pause=True)[0].targets, [NONE]*4)
        after, flags = self.change(self.unlinked, "R")
        self.assertTrue(flags[3])
        self.assertEqual(after.targets[1], 0)
        self.draws[0][2] = .01  # copy object 1 from the new model
        self.change(self.unlinked, "R")
        self.assertFalse(self.memory.rivals)
        self.assertEqual(self.change(self.unlinked, "R")[0].targets, [NONE]*4)

    def test_feedback_is_simultaneous_and_expires(self):
        old = State([2, 2, 3, 2], [1, 1, 0, 1], [NONE]*4)
        new = old._replace(models=[1, 0, 3, 2], desires=[0, 0, 0, 1])
        locks = self.memory.locks
        self.assertEqual(feedback(old, new, locks), (True, False))
        self.assertEqual(new.models[2], 0)  # both pupils adopted, lowest ID wins
        self.assertEqual(locks, [0, 0, 5, 0])
        for remaining in range(4, -1, -1):
            attempt = new._replace(desires=[0, 0, 1, 1])
            self.assertEqual(feedback(new, attempt, locks), (False, True))
            self.assertEqual(attempt.desires[2], 0)
            self.assertEqual(locks[2], remaining)
        attempt = new._replace(desires=[0, 0, 1, 1])
        feedback(new, attempt, locks)
        self.assertEqual(attempt.desires[2], 1)

    def test_feedback_during_pause_and_lock_refresh(self):
        self.draws[0][2] = 0
        state = self.old._replace(desires=[1, 0, 1, 1])
        self.memory.locks[1] = 2
        after, flags = self.change(state, "D", pause=True)
        self.assertTrue(flags[4])
        self.assertEqual(self.memory.locks[1], 5)
        self.assertEqual(after.targets, [NONE]*4)
        old = State([1, 2, 1, 2], [1, 0, 1, 1], [NONE]*4)
        new = State([1, 2, 1, 2], [0, 1, 1, 1], [NONE]*4)
        locks = [0]*4
        feedback(old, new, locks)
        self.assertEqual(locks, [0, 0, 5, 0])  # teacher 1 left object 0

    def test_current_rule_matches_e3f_and_preserves_draws(self):
        _, world, state, rng = start(N, 19000, PRIMARY)
        memory = Memory.fresh([NONE]*N)
        mask = world._replace(holders=[NONE]+world.holders[1:])
        for _ in range(80):
            d = rng.random((N, 9)).tolist()
            saved = deepcopy(d)
            for pause in (False, True):
                actual = step(world, state, d, "M", memory, 0, pause)[0]
                expected = previous(mask if pause else world, state, d, "M")
                self.assertEqual(actual, expected)
                self.assertEqual(d, saved)
            state = advance(world, state, RULES, d)

    def test_window_endpoints(self):
        intervals = dict(base=set(), early=set(range(1, 6)), next=set(range(6, 11)),
                         late=set(range(6, 101)), full=set(range(1, 101)))
        for name, rounds in intervals.items():
            self.assertEqual(set(WINDOWS[name]), rounds)
            ballots, _ = path(self.world, self.old, [NONE]*4, 0, "M", name, [self.draws]*100)
            first = next((t for t, votes in enumerate(ballots) if 1 in votes), None)
            self.assertEqual(first, next((t for t in range(1, 101) if t not in rounds), None))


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

    def test_entry_and_assignment(self):
        self.assertEqual(len(list(keys())), 3200)
        for seed in (18999, 22200, 19000.0):
            with self.assertRaises(ValueError):
                start(N, seed, PRIMARY)
        row = measure(self.record)
        self.assertEqual(row["paths"], 80)
        f = self.record["fork"]
        live, post, plan = World(**f["world"]), State(**f["state"]), f["plan"]
        for c in CONTEXTS:
            for a in ASSIGNMENTS:
                w, s, _ = setup(live, post, plan, a, c, "base")
                self.assertEqual((w.holders[plan["x"]], w.holders[plan["y"]]), owners(plan, a))
                self.assertEqual(prestige(w, s.models), prestige(live, post.models))
                self.assertEqual(s.targets.count(NONE), N-int(c == "keep"))

    def test_reject_invalid_archives(self):
        for fault in ("source", "diag", "missing", "ballot", "repair"):
            record = deepcopy(self.record)
            f = record["fork"]
            if fault == "source":
                f["source"][0] = 0
            if fault == "diag":
                f["diagnostics"]["keep_A_M"]["feedback"] = 1
            if fault == "missing":
                del f["paths"]["erase_B_R_late"]
            if fault == "ballot":
                f["paths"]["erase_A_O_full"][1][0] = 0
            if fault == "repair":
                f["world"]["bonus"][0] += 1
            with self.assertRaises(ValueError):
                measure(record)

    def test_exact_first_and_last(self):
        blank = [NONE]*N
        votes = [NONE, NONE]+[1]*(N-2)
        self.assertEqual(observe([blank, votes], blank, 0), (1, 1))
        self.assertEqual(observe([blank]*FOLLOW+[votes], blank, 0), (1, FOLLOW))
        self.assertEqual(observe([blank]*(FOLLOW+1), blank, 0), (None, None))
        with self.assertRaises(ValueError):
            observe([blank, votes, votes], blank, 0)

    def test_paired_directions(self):
        row = dict(a=0, b=1)
        for rule, winners in zip(MECHANISMS, ((0, None), (1, 0), (0, 1), (1, None)), strict=True):
            for a, winner in zip(ASSIGNMENTS, winners, strict=True):
                prefix = f"keep_{a}_{rule}_"
                for name, target in dict(base=winner, full=0, early=0, late=None).items():
                    row[prefix+name+"_target"] = target
        v = contrasts(row, "keep")
        self.assertEqual([v[f"L{k}"] for k in range(51, 55)], [.5, -1, 1, -.5])
        self.assertEqual([v[f"L{k}"] for k in range(55, 59)], [0, -.5, .5, -.5])
        self.assertEqual([v[f"L{k}"] for k in range(59, 63)], [.5]*4)
        self.assertEqual([v[f"L{k}"] for k in range(63, 66)], [1.5, .5, -1])


class Decisions(unittest.TestCase):
    def test_tails_margins_and_coverage(self):
        def test(values, claim="L51"):
            return decision(claim, "erase", values)
        self.assertIsNone(test([1]*39)["passed"])
        self.assertFalse(test([1]*9+[0]*31)["passed"])  # 1/512
        self.assertTrue(test([1]*10+[0]*30)["passed"])
        self.assertEqual(test([1]*11+[-1]+[0]*28)["p"], (comb(12, 11)+1)/2**12)
        self.assertEqual(test([0]*40)["p"], 1)
        for claim, margin in MARGINS.items():
            edge = [.5]*(margin*10) + [0]*(500-margin*10)
            self.assertTrue(test(edge, claim)["passed"])
            self.assertFalse(test(edge+[0], claim)["passed"])
        self.assertEqual(verdict([test([0]*40), test([1]*40)]), "refuted")
        self.assertEqual(verdict([test([]), test([1]*40)]), "stated")

    def test_registered_replay(self):
        r = verify(replay=True)
        n = r["selection"]["usable"]
        self.assertEqual(sum(r["coverage"].values()), 3200)
        self.assertEqual(sum(r["selection"].values()), r["coverage"]["accusation"])
        self.assertEqual(r["paths"], n*80)
        self.assertEqual(len(r["checks"]), 30)
        for test in r["checks"]:
            self.assertEqual(test["wins"]+test["ties"]+test["losses"], n)
        for c in CONTEXTS:
            for rule in MECHANISMS:
                events = r["events"][c][rule]
                for dist in (*events["targets"].values(), *events["onset"].values()):
                    self.assertEqual(sum(dist.values()), 2*n)


class FollowUp(unittest.TestCase):
    def test_switches_and_remembered_pairs(self):
        from .followup import analyze
        r = analyze()
        for rule, people, lost, gained in (("O", 985, 383, 107), ("R", 6, 2, 1),
                                          ("D", 1080, 124, 253)):
            counts = r["comparisons"][rule]
            self.assertEqual((counts["paths"], counts["different_people"],
                              counts["lost_agreement"], counts["gained_agreement"]),
                             (2722, people, lost, gained))
        d = r["comparisons"]["D"]
        self.assertEqual((d["into_holder"], d["away_from_holder"]), (229, 229))
        self.assertEqual(r["memory"], dict(any_object=779, changed_ballots=133,
                                           x_eligible=402, x_proposal=183))
