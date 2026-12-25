"""Finite cross-checks for L1 and L3-L5. See eval/models/side-taking.md."""

from collections import Counter
from itertools import combinations, permutations, product
import unittest

import networkx as nx

from eval.enumeration.majority import majority_vertex_step


def step(graph, targets):
    return majority_vertex_step(graph, targets, allow_self_target=False)


def holdouts(targets, victim):
    return {i for i, t in enumerate(targets) if i != victim and t != victim}


def pulse(targets, victim, responders):
    return tuple(victim if i != victim and i in responders else t
                 for i, t in enumerate(targets))


def quiet(graph, targets, victim):
    for i in graph:
        counts = Counter(targets[j] for j in graph[i])
        if any(t != victim and 2 * count > len(graph[i])
               for t, count in counts.items()):
            return False
    return True


def find_block(graph, targets, victim):
    """Check the static inequalities independently of the trajectory."""
    pending = sorted(holdouts(targets, victim))
    for size in range(1, len(pending) + 1):
        for group in combinations(pending, size):
            if all(2 * sum(a != victim and a not in group for a in graph[i])
                   <= len(graph[i]) for i in group):
                return set(group)
    return set()


def orbit(graph, state):
    """Follow the finite deterministic orbit exactly through first repetition."""
    seen = {}
    while state not in seen:
        seen[state] = len(seen)
        state = step(graph, state)
    return list(seen), seen[state]


class TestSideTaking(unittest.TestCase):
    def test_visibility_swap(self):
        initial = (1, 2, 3, 4, 5, 0)
        start = pulse(initial, 0, {1, 3})
        self.assertEqual(start, (1, 0, 3, 0, 5, 0))
        self.assertEqual(step(nx.empty_graph(6), start), start)  # hidden votes

        # All labelled six-cycles with the same two neighbors of 0.
        # Fix the orientation by visiting 1 first. The Lean pair swaps 2 and 3.
        for interior in permutations((2, 3, 4)):
            cycle = (0, 1, *interior, 5)
            with self.subTest(cycle=cycle):
                graph = nx.cycle_graph(cycle)
                self.assertEqual(step(graph, initial), initial)
                self.assertTrue(quiet(graph, start, 0))
                adjacent = graph.has_edge(2, 4)
                self.assertEqual(find_block(graph, start, 0), {2, 4} if adjacent else set())
                expected = start if adjacent else (1, 0, 0, 0, 0, 0)
                self.assertEqual(step(graph, start), expected)
                self.assertEqual(step(graph, expected), expected)
                # A different direct response can reproduce this snapshot.
                responders = {i for i, t in enumerate(expected) if t == 0}
                self.assertEqual(pulse(initial, 0, responders), expected)

    def test_competing_majorities(self):
        graph, start = nx.complete_graph(4), (1, 0, 0, 1)
        self.assertFalse(quiet(graph, start, 0))
        self.assertFalse(find_block(graph, start, 0))
        self.assertEqual(orbit(graph, start), ([start, (1, 0, 1, 0)], 0))

    def test_veto_after_plurality(self):
        # At threshold 1/2 on a triangle, one vote qualifies. Count ties first.
        graph, state = nx.cycle_graph(3), (1, 2, 0)

        def plurality(i, exclude_self_first):
            counts = Counter(state[j] for j in graph[i]
                             if not exclude_self_first or state[j] != i)
            winners = [t for t, c in counts.items() if 2 * c >= len(graph[i])]
            if len(winners) == 1 and winners[0] != i:
                return winners[0]
            return state[i]

        self.assertEqual(tuple(plurality(i, False) for i in graph), state)
        self.assertEqual(tuple(plurality(i, True) for i in graph), (2, 0, 1))
        self.assertEqual(step(graph, state), state)

    def test_h1_atlas(self):
        totals = Counter()
        for graph in nx.graph_atlas_g():
            n = len(graph)
            if not 2 <= n <= 5 or not nx.is_connected(graph):
                continue
            totals["graphs"] += 1
            choices = [[j for j in range(n) if i != j] for i in range(n)]
            for state in product(*choices):
                totals["starts"] += 1
                path, cycle_at = orbit(graph, state)
                nxt = path[1] if len(path) > 1 else state
                if len(set(state)) == n:
                    for i in graph:
                        a = next(iter(graph[i]))
                        changes = len(graph[i]) == 1 and state[a] != i
                        self.assertEqual(nxt[i], state[a] if changes else state[i])
                for v in graph:
                    info = (graph.name, state, v)
                    pending = holdouts(state, v)
                    if not pending:
                        safe = all(i == state[v] for i in graph if set(graph[i]) == {v})
                        self.assertEqual(nxt == state, safe, info)
                    block = find_block(graph, state, v)
                    left = [holdouts(x, v) for x in path]
                    if block:
                        self.assertTrue(all(block <= group for group in left), info)
                    if quiet(graph, state, v):
                        totals["quiet"] += 1
                        self.assertEqual(cycle_at, len(path) - 1, info)
                        self.assertEqual(bool(left[-1]), bool(block), info)
                        if not block:
                            self.assertLessEqual(cycle_at, len(pending), info)
                        for x, group in zip(path, left):
                            self.assertTrue(quiet(graph, x, v), info)
                            self.assertLessEqual(group, pending, info)
                            direct = {i for i, t in enumerate(x) if t == v}
                            self.assertEqual(pulse(state, v, direct), x, info)
                            pending = group
                    elif not block and all(left):
                        totals["unblocked_misses"] += 1
        self.assertEqual(totals, dict(graphs=30, starts=22007, quiet=32518,
                                      unblocked_misses=1789))

    def test_deletion(self):
        comparisons = 0
        for n in range(2, 6):
            choices = [[None] + [j for j in range(n) if i != j] for i in range(n)]
            for state in product(*choices):
                edges = {(i, j) for i, j in enumerate(state) if j is not None}
                after = [{e for e in edges if w not in e} for w in range(n)]
                pairs = [{frozenset(e) for e in remaining} for remaining in after]
                for v, w in permutations(range(n), 2):
                    comparisons += 1
                    h = len(holdouts(state, v))
                    self.assertLessEqual(len(after[v]), h)
                    star = sum(t == v for i, t in after[w])
                    self.assertLessEqual(n - 2 - h, star)
                    self.assertLessEqual(star, len(pairs[w]))
                    if 2 * h + 2 < n:
                        self.assertLess(len(after[v]), len(after[w]))
                        self.assertLess(len(pairs[v]), len(pairs[w]))
        self.assertEqual(comparisons, 65742)


if __name__ == "__main__":
    unittest.main()
