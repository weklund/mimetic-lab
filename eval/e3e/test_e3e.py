"""E3e implementation, crossover, archive and registered decision checks."""

from copy import deepcopy
from math import comb
import unittest

import networkx as nx
import numpy as np

from eval.e2.model import NONE, State, World, advance, prestige
from eval.e3.model import FOLLOW
from .__main__ import verify
from .model import (ASSIGNMENTS, CONTEXTS, N, PRIMARY, RULES, keys, owners, path,
                    run, select, setup, start, transfer, variants)
from .score import MARGINS, contrasts, decision, measure, observe, summarize, verdict


def exact(person, v=0):
    return [NONE if i in (person, v) else person for i in range(N)]


def usable_record():
    for key in keys():
        trial = run(key)
        if trial["fork"] and trial["fork"]["paths"] and all(trial["fork"]["plan"]["edges"]):
            return trial
    raise AssertionError("no usable record with both transfers")


class Interventions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = usable_record()
        f = cls.record["fork"]
        cls.world = World(**f["world"])
        cls.state = State(**f["state"])
        cls.plan = f["plan"]

    def test_grid_and_order(self):
        grid = list(keys())
        self.assertEqual(len(set(grid)), 3200)
        self.assertEqual(grid[0], (40, 11000, "possession_2"))
        self.assertEqual(grid[-1], (40, 14199, "possession_2"))
        for bad in ((40, 10999, PRIMARY), (40, 14200, PRIMARY), (40, 11000, "shared_2"),
                    (20, 11000, PRIMARY)):
            with self.assertRaises(ValueError):
                start(*bad)
        with self.assertRaises(ValueError):
            summarize([])
        ids = [i for i in range(N) if self.state.desires[i] != NONE]
        seq = np.random.SeedSequence([40, self.record["seed"]]).spawn(4)[3]
        self.assertEqual(self.plan["order"], np.random.default_rng(seq).permutation(ids).tolist())

    def test_focal_set_and_gates(self):
        row = measure(self.record)
        self.assertEqual(len({row[k] for k in ("a", "b", "c", "accuser", "original", "removed")}), 6)
        self.assertGreaterEqual(row["demand"], 3)
        self.assertEqual(self.state.desires.count(row["y"]), 0)
        self.assertNotIn(row["c"], self.world.holders)
        v, h, w = (row[k] for k in ("removed", "accuser", "original"))
        for mode in ("no_X", "no_Y"):
            desires = [i % 20 for i in range(N)]
            if mode == "no_Y":
                desires[20:] = [row["x"]]*20
                desires[row["x"]] = row["x"]
                if v < 20:
                    desires[21] = v
            desires[v] = NONE
            plan = select(self.world, self.state._replace(desires=desires), v, h, w, 11000)
            self.assertEqual(plan["reason"], mode)
        missing = dict(self.plan, edges=[None, [2, 3]], panels=[[1], [2, 3]])
        self.assertEqual(list(variants(missing)), ["base", "bare", "split", "pause"])

    def test_swaps_bonus_and_demand(self):
        p, live, post = self.plan, self.world, self.state
        before = deepcopy((p, live, post))
        x, y, c = p["x"], p["y"], p["c"]
        for assignment in ASSIGNMENTS:
            i, j = owners(p, assignment)
            for variant in ("base", "bare", "split"):
                w, state, _ = setup(live, post, p, assignment, "erase", variant)
                self.assertEqual(w.holders[x], i)
                self.assertEqual(w.holders[y], c if variant == "bare" else j)
                self.assertEqual(w.bonus, [int(m in w.holders) for m in range(N)])
                self.assertEqual(state.models, post.models)
                self.assertEqual(state.targets, [NONE]*N)
                redirects = p["seekers"][:len(p["seekers"])//2] if variant == "split" else []
                self.assertEqual(state.desires, [y if m in redirects else obj
                                                for m, obj in enumerate(post.desires)])
        self.assertEqual((p, live, post), before)

    def test_rewiring_keeps_graph_and_model_constraints(self):
        for assignment in ASSIGNMENTS:
            i, j = owners(self.plan, assignment)
            for variant, delta in (("thin", -2), ("thick", 2)):
                w, s, _ = setup(self.world, self.state, self.plan, assignment, "keep", variant)
                graph = nx.Graph()
                graph.add_nodes_from(self.plan["order"])
                for m, neighbors in enumerate(w.neighbors):
                    self.assertEqual(neighbors, sorted(set(neighbors)-{m}))
                    self.assertEqual(len(neighbors) - len(self.world.neighbors[m]),
                                     delta if m == i else -delta if m == j else 0)
                    for q in neighbors:
                        self.assertIn(m, w.neighbors[q])
                        graph.add_edge(m, q)
                    if s.models[m] != NONE:
                        self.assertIn(s.models[m], neighbors)
                self.assertTrue(nx.is_connected(graph))
                self.assertEqual(prestige(w, s.models), prestige(self.world, self.state.models))
        self.assertIsNone(transfer([[1], [0, 2], [1]], [1, 0, 1], [0, 1, 2], 1, 2))

    def test_pause_and_protection_expire(self):
        # A separate ordinary run with only the proposal draws disabled for X.
        p = self.plan
        draws = np.random.default_rng(97).random((FOLLOW, N, 9)).tolist()
        for assignment in ASSIGNMENTS:
            i, _ = owners(p, assignment)
            for variant in ("pause", "protect"):
                paths = path(self.world, self.state, p, assignment, "keep", variant, draws)
                w, s, _ = setup(self.world, self.state, p, assignment, "keep", "base")
                panel = [m for m in p["order"] if m in w.neighbors[i]][:2]
                for t, ballot in enumerate(paths[1:], 1):
                    d = deepcopy(draws[t-1])
                    if t <= 5 and variant == "pause":
                        for m, obj in enumerate(s.desires):
                            if obj == p["x"]:
                                d[m][3:5] = [1.0, 1.0]
                    s = advance(w, s, RULES, d)
                    if t <= 5 and variant == "protect":
                        for m in panel:
                            if s.targets[m] == i:
                                s.targets[m] = NONE
                    self.assertEqual(s.targets, ballot)

    def test_tampering(self):
        for field in ("panels", "control", "history", "missing"):
            bad = deepcopy(self.record)
            f = bad["fork"]
            if field == "panels":
                f["plan"]["panels"] = [[], []]
            elif field == "control":
                f["paths"]["keep_A_relabel"].pop()
            elif field == "history":
                f["paths"]["erase_B_base"][0][1] = 1
            else:
                del f["paths"]["erase_A_split"]
            with self.assertRaises(ValueError):
                measure(bad)


class Scoring(unittest.TestCase):
    def test_first_agreement_before_diagnostic(self):
        empty = [NONE]*N
        observation = [empty, exact(1)] + [exact(2)]*19
        self.assertEqual(observe(observation, empty, 0, 1, []), (1, 1, 0))
        self.assertEqual(observe([empty]*100+[exact(3)], empty, 0, 3, []), (3, 100, 0))
        self.assertEqual(observe([empty]*101, empty, 0, 3, []), (None, None, 0))
        for bad in (observation[:-1], observation+[empty], [empty]*100):
            with self.assertRaises(ValueError):
                observe(bad, empty, 0, 1, [])
        with self.assertRaises(ValueError):
            observe(observation, empty, 0, 1, [3, 4])

    def test_paired_scores_and_missing_branches(self):
        plan = dict(a=1, b=2, c=3)
        ids = dict(A=dict(base=1, bare=3, split=2, pause=None, thin=1, thick=3, protect=1),
                   B=dict(base=None, bare=3, split=2, pause=2, thin=1, thick=2, protect=1))
        self.assertEqual(contrasts(ids, plan), dict(L37=.5, L38=.5, L39=.5,
                                                   L40=0, L41=0, L42=0))
        for paths in ids.values():
            for key in ("thin", "thick", "protect"):
                del paths[key]
        self.assertEqual(contrasts(ids, plan), dict(L37=.5, L38=.5, L39=.5, L40=0))
        same = dict(base=1, bare=1, split=1, pause=1)
        self.assertTrue(all(x == 0 for x in contrasts(dict(A=same, B=same), plan).values()))

    def test_margins_ties_and_exact_cutoff(self):
        for claim in MARGINS:
            self.assertIsNone(decision(claim, "keep", [1]*39)["passed"])
            self.assertEqual(decision(claim, "keep", [0]*40)["p"], 1)
            self.assertFalse(decision(claim, "keep", [1]*7+[0]*33)["passed"])
            self.assertTrue(decision(claim, "keep", [1]*8+[0]*32)["passed"])
        for k in (19, 20):
            test = decision("L38", "erase", [.5]*k + [0]*(100-k))
            self.assertEqual(test["passed"], k == 20)
        t = decision("L37", "keep", [.25]*10+[-.25]*2+[0]*48)
        self.assertEqual((t["wins"], t["ties"], t["losses"]), (10, 48, 2))
        self.assertEqual(t["p"], sum(comb(12, i) for i in range(3))/4096)

    def test_both_contexts_required(self):
        for left, right, status in [(None, False, "stated"), (False, True, "refuted"),
                                    (True, True, "reproduced")]:
            self.assertEqual(verdict([dict(passed=left), dict(passed=right)]), status)


class Evidence(unittest.TestCase):
    def test_registered_replay(self):
        r = verify(replay=True)
        self.assertEqual(r["trials"], 3200)
        self.assertEqual(sum(r["coverage"].values()), 3200)
        self.assertEqual(r["coverage"]["accusation"], sum(r["selection"].values()))
        n = r["selection"]["usable"]
        self.assertEqual(sum(r["transfers"].values()), n)
        self.assertEqual(r["label_checks"], 2*n)
        self.assertEqual(r["paths"], 4*(4*n + 2*r["transfers"]["both"] + r["panels"]))
        self.assertTrue(20*r["paths"] <= r["updates"] <= 100*r["paths"])
        self.assertEqual(len(r["checks"]), 12)
        for claim in MARGINS:
            checks = [t for t in r["checks"] if t["claim"] == claim]
            self.assertEqual([t["context"] for t in checks], list(CONTEXTS))
            self.assertEqual(r["verdicts"][claim], verdict(checks))
            for t in checks:
                m = {"L41": r["transfers"]["both"], "L42": r["panels"]}.get(claim, n)
                self.assertEqual(t["observations"], m)
                self.assertEqual(t["wins"] + t["ties"] + t["losses"], m)
        for events in r["events"].values():
            self.assertEqual(events["protect"]["early_i"], 0)
            for e in events.values():
                self.assertEqual(e["hits"] + e["miss"], e["paths"])
                self.assertEqual(sum(e[k] for k in ("i", "j", "c", "other")), e["hits"])


class FollowUp(unittest.TestCase):
    def test_desire_windows_and_substitution(self):
        from .followup import analyze
        groups, shifts = analyze()
        for timing, sizes, effects in (("entry", [539, 560, 273], [9.2764, 25.2319]),
                                       ("window", [474, 582, 316], [8.4388, 24.0506])):
            self.assertEqual([groups[f"{timing}_{k}"]["n"] for k in range(3)], sizes)
            for context, effect in zip(CONTEXTS, effects, strict=True):
                self.assertAlmostEqual(groups[timing+"_0"][context+"_L38"], effect, places=4)
        for context, counts in (("keep", [736, 37, 33, 4, 3]), ("erase", [1026, 54, 47, 7, 2])):
            r = shifts[context]
            self.assertEqual([r[k] for k in ("veto", "away", "another", "miss", "into")], counts)
            self.assertEqual((r["paths"], r["panel"], r["early"]), (2744, 0, 0))
