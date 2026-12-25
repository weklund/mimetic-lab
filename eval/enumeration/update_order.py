"""M5b schedule audit. See eval/models/update-order-design.md."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import permutations
import json
from math import factorial
from pathlib import Path

from .e0 import atlas, victims
from .majority import majority_vertex_step


def step(graph, state):
    return majority_vertex_step(graph, state, allow_self_target=False)


def replace(state, i, x):
    return state[:i] + (x,) + state[i + 1:]


def withdrawals(graph):
    """One edit per (v, choice of v, d, r), starting at a fixed point."""
    people = range(len(graph))
    for v in people:
        for choice in people:
            if choice == v:
                continue
            base = tuple(choice if i == v else v for i in people)
            if step(graph, base) != base:
                continue
            for d in people:
                if d == v:
                    continue
                for r in people:
                    if r != d and r != v:
                        yield v, choice, d, r


def edited(n, v, choice, d, r):
    base = tuple(choice if i == v else v for i in range(n))
    return replace(base, d, r)


def label(state):
    """At n >= 3 at most one person can receive n-1 votes."""
    found = victims(state)
    return str(found[0]) if found else "split"


def category(result, v):
    if result in ("split", "cycle"):
        return result
    return "original" if result == str(v) else "different"


def simultaneous(graph, start):
    path, seen = [], {}
    state = start
    while state not in seen:
        seen[state] = len(path)
        path.append(state)
        state = step(graph, state)
    period = len(path) - seen[state]
    return dict(result=label(state) if period == 1 else "cycle", period=period, path=path)


@lru_cache(maxsize=4)
def orders(n):
    return tuple(permutations(range(n)))


class Search:
    """Cache one graph's effective-change DAG. No idle edges or time cutoff."""

    def __init__(self, graph):
        self.graph = graph
        self.edges = tuple(graph.edges)
        self.moves = {}
        self.ends = {}

    def discord(self, state):
        return sum(state[i] != state[j] for i, j in self.edges)

    def fair(self, state):
        if state in self.ends:
            return self.ends[state]
        # All single-actor choices here see the same state. The next
        # lookup uses the revised state, even within the same permutation.
        nxt = step(self.graph, state)
        children = tuple(replace(state, i, x) if x != state[i] else state
                         for i, x in enumerate(nxt))
        self.moves[state] = children
        ends = set()
        before = self.discord(state)
        for child in children:
            if child == state:
                continue
            if self.discord(child) >= before:
                raise AssertionError(("nondecreasing change", state, child))
            ends.update(self.fair(child))
        self.ends[state] = frozenset(ends or {state})
        return self.ends[state]

    def prefix(self, state, end):
        """An effective prefix to the requested terminal, extendible by any fair tail."""
        if end not in self.fair(state):
            raise ValueError("unreachable endpoint")
        path = []
        while state != end:
            i, state = next((i, t) for i, t in enumerate(self.moves[state])
                            if t != state and end in self.ends[t])
            path.append(i)
        return path

    def compare(self, state):
        """Return terminal vectors with permutation counts and all fair terminals."""
        fair = self.fair(state)
        hist = Counter()
        moves = self.moves
        for order in orders(len(state)):
            current = state
            while True:
                before = current
                for i in order:
                    current = moves[current][i]
                # Strict descent means equality here implies an idle sweep.
                if current == before:
                    break
            hist[current] += 1
        if not hist.keys() <= fair:
            raise AssertionError(("missing fair endpoint", state, hist, fair))
        return hist, fair


def vector(s):
    return "".join(map(str, s))


def case(graph, v, choice, d, r):
    if (v, choice, d, r) not in withdrawals(graph):
        raise ValueError("expected a legal withdrawal from an H1 fixed point")
    s = edited(len(graph), v, choice, d, r)
    search = Search(graph)
    hist, fair = search.compare(s)
    return dict(graph=graph.name, victim=v, victim_target=choice, dissenter=d, rival=r,
                start=vector(s), synchronous=simultaneous(graph, s),
                fair_terminals=[dict(state=vector(t), result=label(t),
                                     effective_prefix=search.prefix(s, t),
                                     repeated_orders=hist[t]) for t in sorted(fair)])


def signature(labels, v):
    return "+".join(sorted({category(t, v) for t in labels}))


def census():
    by_n = {}
    witnesses = {}
    for name, graph in atlas().items():
        n = len(graph)
        if n < 3:
            continue
        row = by_n.setdefault(str(n), dict(
            graphs=0, graphs_with_edits=0, withdrawals=0, simultaneous=Counter(),
            repeated_orders=Counter(), repeated_sets=Counter(), fair_sets=Counter(),
            fair_multiple_vectors=0, fair_multiple_outcomes=0,
            missed_vectors=0, missed_outcomes=0, missed_victims=0))
        row["graphs"] += 1
        search = Search(graph)
        edits = list(withdrawals(graph))
        row["graphs_with_edits"] += int(bool(edits))
        for edit in edits:
            v = edit[0]
            s = edited(n, *edit)
            hist, fair = search.compare(s)
            actual = {label(t) for t in fair}
            repeated = {label(t) for t in hist}
            sync = simultaneous(graph, s)["result"]
            row["withdrawals"] += 1
            row["simultaneous"][category(sync, v)] += 1
            for t, count in hist.items():
                row["repeated_orders"][category(label(t), v)] += count
            row["repeated_sets"][signature(repeated, v)] += 1
            kinds = signature(actual, v)
            row["fair_sets"][kinds] += 1
            if kinds == "different+original+split" and "all_three" not in witnesses:
                witnesses["all_three"] = [name, *edit]
            for key, flag in [
                ("fair_multiple_vectors", len(fair) > 1),
                ("fair_multiple_outcomes", len(actual) > 1),
                ("missed_vectors", bool(fair - hist.keys())),
                ("missed_outcomes", bool(actual - repeated)),
                ("missed_victims", bool(actual - repeated - {"split"})),
            ]:
                if flag:
                    row[key] += 1
                    if key not in witnesses:
                        witnesses[key] = [name, *edit]
    for n, row in by_n.items():
        if sum(row["repeated_orders"].values()) != factorial(int(n)) * row["withdrawals"]:
            raise AssertionError(("incomplete coverage", n))
    return dict(schema="mimetic-lab.update-order.v1", is_official=False,
                by_n=by_n, first_examples=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--case", nargs=5, metavar=("GRAPH", "V", "CHOICE", "D", "R"))
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.case:
        name, *values = args.case
        graph = atlas().get(name)
        if graph is None or len(graph) < 3:
            parser.error("expected an atlas representative of size 3 through 6")
        try:
            result = case(graph, *map(int, values))
        except ValueError as e:
            parser.error(str(e))
    else:
        result = census()
    data = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.write:
        Path(__file__).with_name("update-order-results.json").write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
