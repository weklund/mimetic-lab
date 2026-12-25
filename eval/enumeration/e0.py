"""Exhaustive synchronous E0 census. See eval/models/e0-design.md."""

import argparse
from collections import Counter
import csv
from functools import lru_cache
from itertools import combinations, product
from math import log2
import json
from pathlib import Path
import sys
from typing import NamedTuple

import networkx as nx

from .majority import majority_vertex_step


def atlas():
    return {g.name: g for g in nx.graph_atlas_g() if 2 <= len(g) <= 6 and nx.is_connected(g)}


def victims(state):
    # All n targets are legal. For n=2 both labels qualify.
    return tuple(i for i in range(len(state)) if state.count(i) == len(state) - 1)


def choices(graph, state):
    """H2 with ordinary thresholds, and any one-person deviations at this step."""
    normal = list(state)
    deviations = {}
    for i in graph:
        counts = Counter(state[j] for j in graph[i])
        if not counts:
            continue
        t = max(counts, key=counts.get)
        high = counts[t]
        # Count all labels before the veto. Never promote a runner-up.
        if t == i or t == state[i] or list(counts.values()).count(high) != 1:
            continue
        if high * 2 > graph.degree(i):
            normal[i] = t
        else:
            deviations[i] = t
    return tuple(normal), deviations


def h2_step(graph, state, low=None):
    ordinary, changes = choices(graph, state)
    if low not in changes:
        return ordinary
    return ordinary[:low] + (changes[low],) + ordinary[low + 1:]


class Outcome(NamedTuple):
    period: int
    fixed_victims: tuple
    ever: bool

    @property
    def category(self):
        if self.period > 1:
            return "two_cycle" if self.period == 2 else "longer_cycle"
        return "single" if self.fixed_victims else "split"


def classify(successor, targets):
    """Classify the entire functional graph once, including hits on any cycle."""
    result = [None] * len(successor)
    for root in range(len(successor)):
        if result[root] is not None:
            continue
        path, positions = [], {}
        i = root
        while result[i] is None and i not in positions:
            positions[i] = len(path)
            path.append(i)
            i = successor[i]
        if result[i] is None:
            cycle = path[positions[i]:]
            path = path[:positions[i]]
            match = targets[i] if len(cycle) == 1 else ()
            outcome = Outcome(len(cycle), match, any(targets[j] for j in cycle))
            for j in cycle:
                result[j] = outcome
        for j in reversed(path):
            child = result[successor[j]]
            result[j] = child._replace(ever=True) if targets[j] and not child.ever else child
    return result


@lru_cache(maxsize=5)
def domain(n):
    states = list(product(*[[j for j in range(n) if j != i] for i in range(n)]))
    index = {s: i for i, s in enumerate(states)}
    targets = [victims(s) for s in states]
    deranged = [i for i, s in enumerate(states) if len(set(s)) == n]
    return states, index, targets, deranged


def transitions(graph):
    """Store the ordinary successor and a sparse patch for each low placement."""
    states, index, targets, deranged = domain(len(graph))
    ordinary = []
    edits = [dict() for _ in graph]
    for j, state in enumerate(states):
        nxt, changes = choices(graph, state)
        if nxt != majority_vertex_step(graph, state, allow_self_target=False):
            raise AssertionError(("H1 vs H2 control", graph.name, state))
        ordinary.append(index[nxt])
        for i, t in changes.items():
            edits[i][j] = index[nxt[:i] + (t,) + nxt[i + 1:]]
        for v in targets[j]:
            protected = all(i == state[v] for i in graph if set(graph[i]) == {v})
            if (nxt == state) != protected:
                raise AssertionError(("T1", graph.name, state, v))
    for j in deranged:
        state = states[j]
        expected = list(state)
        for i in graph:
            if graph.degree(i) == 1:
                vote = state[next(iter(graph[i]))]
                if vote != i:
                    expected[i] = vote
        if states[ordinary[j]] != tuple(expected) or any(j in e for e in edits):
            raise AssertionError(("T2", graph.name, state))
    return ordinary, edits


def paired(graph):
    """Yield the H1 control and the paired attractors for each permanent placement."""
    targets = domain(len(graph))[2]
    ordinary, edits = transitions(graph)
    base = classify(ordinary, targets)
    for i, patch in enumerate(edits):
        if not patch:
            # Identical successor on every legal state implies identical orbits.
            yield i, base, base
            continue
        other = ordinary.copy()
        for j, nxt in patch.items():
            other[j] = nxt
        yield i, base, classify(other, targets)


def tally(outcomes):
    counts = Counter(o.category for o in outcomes)
    return Counter(single=counts["single"], split=counts["split"],
                   two_cycle=counts["two_cycle"], longer_cycle=counts["longer_cycle"],
                   ever=sum(o.ever for o in outcomes), total=len(outcomes))


def add_counts(bucket, outcomes, deranged):
    bucket.setdefault("all", Counter()).update(tally(outcomes))
    bucket.setdefault("derangements", Counter()).update(tally([outcomes[j] for j in deranged]))


def census(graphs):
    rows, agents = {}, []
    for name, graph in graphs.items():
        n = len(graph)
        states, _, _, deranged = domain(n)
        row = rows.setdefault(n, dict(graphs=0, h1={}, h2_none={}, h2_one={},
                                      pivot_multiplicity=Counter()))
        row["graphs"] += 1
        multiplicity = [0] * len(states)
        max_degree = max(dict(graph.degree).values())
        for i, base, changed in paired(graph):
            if i == 0:
                add_counts(row["h1"], base, deranged)
                add_counts(row["h2_none"], base, deranged)
            add_counts(row["h2_one"], changed, deranged)
            gains = losses = retargeted = never = 0
            example = ""
            if changed is not base:
                for j, (old, new) in enumerate(zip(base, changed)):
                    if new.fixed_victims and not old.fixed_victims:
                        multiplicity[j] += 1
                        gains += 1
                        never += not old.ever
                        if not example:
                            example = "".join(map(str, states[j]))
                    elif old.fixed_victims and not new.fixed_victims:
                        losses += 1
                    elif old.fixed_victims != new.fixed_victims:
                        retargeted += 1
            agents.append(dict(atlas=name, n=n, vertex=i, degree=graph.degree(i),
                               max_degree=max_degree, starts=len(states), gains=gains,
                               no_prior_hit=never, losses=losses, retargets=retargeted,
                               example=example))
        row["pivot_multiplicity"].update(multiplicity)
    return {"schema": "mimetic-lab.e0.v1", "is_official": False, "by_n": rows}, agents


def certificate(graph, start, low, victim):
    """Evaluate L6 from the starting votes only. None means outside its domain."""
    counts = {i: Counter(start[j] for j in graph[i]) for i in graph}
    if graph.degree(low) < 2 or any(k > 1 for t, k in counts[low].items() if t != victim):
        return None
    if any(2 * k > graph.degree(i) for i in graph
           for t, k in counts[i].items() if t != victim):
        return None
    pending = [i for i in graph if i != victim and start[i] != victim]
    blocks = []
    for size in range(1, len(pending) + 1):
        for group in combinations(pending, size):
            outside = {i: sum(j != victim and j not in group for j in graph[i])
                       for i in group}
            if all(2 * outside[i] <= graph.degree(i) for i in group):
                blocks.append(dict(group=group, opens=outside.get(low, 0) >= 2))
    return dict(victim=victim, blocks=blocks, tips=bool(blocks) and
                all(b["opens"] for b in blocks))


def series(steps):
    """Trial-schema series with one unit of outgoing hostility per agent."""
    n = len(steps[0])
    ids = list(range(n))
    full = [n] * len(steps)
    counts = [[s.count(t) for t in ids] for s in steps]
    ranked = [sorted(c, reverse=True) for c in counts]
    share = [c[0] / n for c in ranked]
    return dict(
        t=list(range(len(steps))), n_alive=full, alive_ids=[ids] * len(steps),
        eligible_count=full, eligible_ids=[ids] * len(steps), top_targets=steps,
        received_aggression=counts, system_tension=full, modal_agreement=share,
        top_target_share=share, top_R=[c[0] for c in ranked], mean_R=[1] * len(steps),
        # At least two targets are present because self-targeting is forbidden.
        convergence_ratio=[c[0] / c[1] for c in ranked],
        aggression_entropy=[-sum((x / n) * log2(x / n) for x in c if x) for c in counts],
        aggression_gini=[sum(abs(x - y) for x in c for y in c) / (2 * n * n) for c in counts],
    )


def replay(graph, start, low):
    """Trace from round zero to first repeat, with post-update series for load_series."""
    path, seen = [], {}
    state = start
    while state not in seen:
        seen[state] = len(path)
        path.append(state)
        if low is None:
            state = majority_vertex_step(graph, state, allow_self_target=False)
        else:
            state = h2_step(graph, state, low)
    entry = seen[state]
    steps = path[1:] + [state]
    period = len(path) - entry
    return dict(low=low, steps_completed=len(steps), cycle_entry=entry, period=period,
                fixed_victims=victims(state) if period == 1 else (),
                first_hit=next((t for t, s in enumerate(path) if victims(s)), None),
                series=series(steps))


def case(graph, start):
    if start not in domain(len(graph))[1]:
        raise ValueError("Expected one legal non-self target per vertex")
    baseline = replay(graph, start, None)
    runs = [replay(graph, start, i) for i in range(len(graph))]
    for r in runs:
        r["certificates"] = [c for v in range(len(graph))
                             if (c := certificate(graph, start, r["low"], v)) is not None]
    pivots = [r["low"] for r in runs if r["fixed_victims"] and not baseline["fixed_victims"]]
    return dict(is_official=False, graph=graph.name, edges=sorted(graph.edges),
                start=start, h1=baseline, h2_one=runs, pivots=pivots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="regenerate the two census files")
    mode.add_argument("--case", nargs=2, metavar=("ATLAS", "TARGETS"))
    args = parser.parse_args()
    graphs = atlas()
    if args.case:
        name, digits = args.case
        try:
            result = case(graphs[name], tuple(map(int, digits)))
        except (KeyError, ValueError):
            parser.error("Expected a connected atlas graph and legal targets, e.g. G50 10023")
        json.dump(result, sys.stdout, indent=2)
        print()
        return
    report, agents = census(graphs)
    folder = Path(__file__).parent
    (folder / "e0-results.json").write_text(json.dumps(report, indent=2) + "\n")
    with (folder / "e0-agents.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(agents[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(agents)


if __name__ == "__main__":
    main()
