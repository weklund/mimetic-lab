"""M5. Exercise the Lean predictions against the unchanged E0 transitions."""

import unittest

import networkx as nx

from eval.enumeration import e0
from eval.enumeration.test_side_taking import find_block, orbit, quiet, step


def redirect(state, actor, target):
    assert actor != target and state[actor] != target
    return state[:actor] + (target,) + state[actor + 1:]


def visit(initial, successor, patch):
    """State indices through the first repetition, including round zero once."""
    seen = set()
    i = initial
    while i not in seen:
        seen.add(i)
        yield i
        i = patch.get(i, successor[i])


class TestFirstStone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graphs = list(e0.atlas().values())

    def test_initiation_and_confinement(self):
        # Every post-edit start with exactly one vote for v. At n >= 3
        # each has a legal predecessor in which v was absent.
        for graph in self.graphs:
            if not 3 <= len(graph) <= 5:
                continue
            states, _, victims, _ = e0.domain(len(graph))
            normal, edits = e0.transitions(graph)
            patches = [{}] + [p for p in edits if p]
            for k, s in enumerate(states):
                for patch in patches:
                    # Every successor uses only labels present now.
                    self.assertLessEqual(set(states[patch.get(k, normal[k])]), set(s))
                for v in set(s):
                    if s.count(v) != 1:
                        continue
                    a = s.index(v)
                    allowed = {a} | {i for i in graph if set(graph[i]) == {a}}
                    for patch in patches:
                        for j in visit(k, normal, patch):
                            self.assertTrue(all(t != v or i in allowed
                                                for i, t in enumerate(states[j])))
                    if quiet(graph, s, v):
                        shape = len(allowed | {v}) == len(graph)
                        self.assertEqual(v in victims[normal[k]], shape)
                        self.assertEqual(any(v in victims[j] for j in visit(k, normal, {})),
                                         shape)

    def test_center_and_competing_majority(self):
        graph = nx.Graph([(1, 0), (1, 2), (1, 3)])
        before = (1, 2, 3, 2)
        start = redirect(before, 1, 0)
        self.assertNotIn(0, before)
        self.assertTrue(quiet(graph, start, 0))
        self.assertEqual(orbit(graph, start), ([start, (1, 0, 0, 0)], 1))
        # Same shape, but the center copies a rival as its leaves switch.
        rival = redirect((2, 2, 1, 2), 1, 0)
        self.assertFalse(quiet(graph, rival, 0))
        self.assertEqual(orbit(graph, rival),
                         ([rival, (2, 2, 0, 0), (2, 0, 0, 2)], 1))

    def test_withdrawal_before_unanimity(self):
        graph = nx.cycle_graph(6)
        start = (1, 0, 3, 0, 0, 0)
        changed = redirect(start, 3, 4)
        self.assertEqual(step(graph, start), (1, 0, 0, 0, 0, 0))
        self.assertTrue(quiet(graph, changed, 0))
        self.assertEqual(find_block(graph, changed, 0), {2, 3})
        self.assertEqual(step(graph, changed), changed)

    def test_block_criterion(self):
        results = set()
        for graph in self.graphs:
            if not 3 <= len(graph) <= 4:
                continue
            states, index, victims, _ = e0.domain(len(graph))
            normal, _ = e0.transitions(graph)
            hits = [set().union(*(victims[j] for j in visit(k, normal, {})))
                    for k in range(len(states))]
            for k, s in enumerate(states):
                for d, v in enumerate(s):
                    if v not in hits[k]:
                        continue
                    for r in set(graph) - {d, v}:
                        edited = redirect(s, d, r)
                        if not quiet(graph, edited, v):
                            continue
                        block = find_block(graph, edited, v)
                        if block:
                            self.assertEqual({i for i in block if s[i] == v}, {d})
                        self.assertEqual(v not in hits[index[edited]], bool(block))
                        results.add(bool(block))
        self.assertEqual(results, {False, True})

    def test_repair_boundary(self):
        # All legal one-person withdrawals at unanimity on the atlas
        # representatives through six vertices with minimum degree >= 3.
        outcomes = set()
        for graph in self.graphs:
            minimum = min(dict(graph.degree).values())
            if minimum < 3:
                continue
            for v in graph:
                for target in set(graph) - {v}:
                    s = tuple(target if i == v else v for i in range(len(graph)))
                    self.assertEqual(step(graph, s), s)
                    for d in set(graph) - {v}:
                        for r in set(graph) - {v, d}:
                            edited = redirect(s, d, r)
                            after = step(graph, edited)
                            self.assertEqual(after[d], v)
                            common = (set(graph[v]) & set(graph[d])) - {r}
                            exposed = r == target and any(graph.degree(i) == 3
                                                          for i in common)
                            self.assertEqual(after != s, exposed)
                            outcomes.add((minimum, exposed))
                            if exposed and graph.degree(d) == 3 and d in graph[v]:
                                path, _ = orbit(graph, edited)
                                self.assertTrue(all(v not in e0.victims(x) for x in path))
        self.assertEqual(outcomes, {(3, False), (3, True), (4, False), (5, False)})

    def test_same_dissenter_two_rivals(self):
        graph = nx.complete_graph(4)
        s = (1, 0, 0, 0)
        self.assertEqual(orbit(graph, redirect(s, 3, 1)),
                         ([(1, 0, 0, 1), (1, 0, 1, 0)], 0))
        self.assertEqual(step(graph, redirect(s, 3, 2)), s)

    def test_delayed_recovery(self):
        # The two opposite rim vertices have a common neighbor of degree
        # three but no edge between them. The withdrawal lasts two rounds.
        graph = nx.cycle_graph(4)
        graph.add_edges_from((4, i) for i in range(4))
        s = (1, 0, 0, 0, 0)
        edited = redirect(s, 2, 1)
        self.assertEqual(orbit(graph, edited), ([edited, (1, 0, 0, 1, 0), s], 2))
