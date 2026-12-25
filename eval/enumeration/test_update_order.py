"""M5b finite checks independent of the Lean proofs."""

from collections import Counter
from itertools import permutations
import json
from math import factorial
from pathlib import Path
import unittest

import networkx as nx

from eval.enumeration import e0
from eval.enumeration import update_order as audit
from eval.enumeration.test_side_taking import find_block, quiet


def local(g, s, i):
    """Direct H1 count. Do not call the census or the synchronous implementation."""
    counts = Counter(s[j] for j in g[i])
    for t, votes in counts.items():
        if 2 * votes > g.degree(i) and t != i:
            return s[:i] + (t,) + s[i + 1:]
    return s


def run_order(g, s, order):
    for _ in range(g.number_of_edges() + 1):
        start = s
        for i in order:
            s = local(g, s, i)
        if start == s:
            return s
    raise AssertionError("exceeded the change bound")


class TestUpdateOrder(unittest.TestCase):
    def test_clique_and_wheel(self):
        clique = nx.complete_graph(4)
        wheel = nx.cycle_graph(4)
        wheel.add_edges_from((4, i) for i in range(4))
        for g, start, period, expected in [
            (clique, (1, 0, 0, 1), 2, {(1, 0, 0, 0): 12, (1, 0, 1, 1): 12}),
            (wheel, (1, 0, 1, 0, 0), 1,
             {(1, 0, 0, 0, 0): 100, (1, 0, 1, 1, 1): 20}),
        ]:
            self.assertEqual(audit.simultaneous(g, start)["period"], period)
            hist, ends = audit.Search(g).compare(start)
            self.assertEqual(hist, expected)
            self.assertEqual(ends, set(expected))
            self.assertEqual(Counter(run_order(g, start, p)
                                     for p in permutations(g)), expected)

    def test_three_outcomes_and_prefixes(self):
        g = e0.atlas()["G30"]
        start = (1, 0, 0, 1, 0)
        report = audit.case(g, 0, 1, 3, 1)
        self.assertEqual(report["start"], "10010")
        self.assertEqual(report["synchronous"]["period"], 2)
        self.assertEqual({row["state"]: row["repeated_orders"]
                          for row in report["fair_terminals"]},
                         {"10000": 60, "10001": 20, "10111": 40})
        for row in report["fair_terminals"]:
            s = start
            for i in row["effective_prefix"]:
                t = local(g, s, i)
                self.assertNotEqual(t, s)
                s = t
            self.assertEqual(audit.vector(s), row["state"])
            self.assertTrue(all(local(g, s, i) == s for i in g))
        self.assertEqual(run_order(g, start, [0, 1, 2, 3, 4]), (1, 0, 0, 0, 0))
        self.assertEqual(run_order(g, start, [0, 1, 2, 4, 3]), (1, 0, 1, 1, 1))
        self.assertEqual(run_order(g, start, [0, 1, 4, 3, 2]), (1, 0, 0, 0, 1))

    def test_all_legal_starts_and_quiet_criterion(self):
        # Includes states outside the one-withdrawal census.
        for g in e0.atlas().values():
            if not 3 <= len(g) <= 4:
                continue
            search = audit.Search(g)
            for start in e0.domain(len(g))[0]:
                seen, todo, terminal = {start}, [start], set()
                while todo:
                    s = todo.pop()
                    next_states = {local(g, s, i) for i in g} - {s}
                    if not next_states:
                        terminal.add(s)
                    todo.extend(next_states - seen)
                    seen.update(next_states)
                self.assertEqual(search.fair(start), terminal)
                for v in g:
                    if quiet(g, start, v):
                        self.assertEqual(all(v in e0.victims(t) for t in terminal),
                                         not find_block(g, start, v))

    def test_invalid_edits_and_unstable_baselines(self):
        g = nx.star_graph(3)
        for args in [(0, 1, 2, 1), (1, 2, 1, 0), (1, 2, 3, 3), (1, 2, 3, 1)]:
            with self.assertRaises(ValueError):
                audit.case(g, *args)
        with self.assertRaises(ValueError):
            audit.Search(nx.complete_graph(4)).prefix((1, 0, 0, 0), (1, 0, 1, 1))

    def test_census(self):
        data = audit.census()
        expected = Path(__file__).with_name("update-order-results.json")
        self.assertEqual(data, json.loads(expected.read_text()))
        # Independent domain count from T1. A leaf attached to v forces
        # v's own target. Two such leaves rule out a stable baseline.
        counts = Counter()
        for g in e0.atlas().values():
            n = len(g)
            if n < 3:
                continue
            for v in g:
                leaves = sum(g.degree(i) == 1 for i in g[v])
                choices = n - 1 if leaves == 0 else int(leaves == 1)
                counts[n] += choices * (n - 1) * (n - 2)
        self.assertEqual(counts, {3: 20, 4: 378, 5: 4536, 6: 61520})
        for n, count in counts.items():
            row = data["by_n"][str(n)]
            self.assertEqual(row["withdrawals"], count)
            for key in ("simultaneous", "repeated_sets", "fair_sets"):
                self.assertEqual(sum(row[key].values()), count)
            self.assertEqual(sum(row["repeated_orders"].values()), factorial(n) * count)
            self.assertLessEqual(row["missed_victims"], row["missed_outcomes"])
            self.assertLessEqual(row["missed_outcomes"], row["missed_vectors"])
