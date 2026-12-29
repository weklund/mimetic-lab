"""Exact fixed and adaptive guarantees on a finite set of compatible worlds."""

from functools import cache
from itertools import combinations
from math import inf

from .model import bits


@cache
def bundles(menu):
    questions = tuple(bits(menu))
    return tuple(sum(group) for n in range(len(questions) + 1)
                 for group in combinations(questions, n))


def grouped(answers, state, mask):
    groups = {}
    for i in state:
        groups.setdefault(answers[i] & mask, []).append(i)
    return {k: tuple(v) for k, v in groups.items()}


def canonical(labels):
    """Cost depends only on the partition, including across selection settings."""
    keys = {}
    return tuple(keys.setdefault(label, len(keys)) for label in labels)


class Solver:
    def __init__(self, answers, labels):
        self.answers = answers
        self.labels = labels
        # These caches are private to one report and target partition.
        self.memo = {}
        self.results = {}

    def settled(self, state):
        return all(self.labels[i] == self.labels[state[0]] for i in state)

    def fixed(self, state, menu):
        # Different labels have to disagree on some question in the bundle.
        conflicts = {self.answers[i] ^ self.answers[j] for i, j in combinations(state, 2)
                     if self.labels[i] != self.labels[j]}
        best = next((b.bit_count() for b in bundles(menu)
                     if all(b & conflict for conflict in conflicts)), inf)
        # Check minimality a second way, partitioning by answers at each budget.
        direct = next((b.bit_count() for b in bundles(menu)
                       if all(self.settled(group) for group in
                              grouped(self.answers, state, b).values())), inf)
        if direct != best:
            raise ValueError("fixed cost disagreement")
        return best

    def adaptive(self, state, menu):
        key = state, menu
        if key not in self.memo:
            best = 0 if self.settled(state) else inf
            choice = None
            if best:
                for bit in bits(menu):
                    yes = tuple(i for i in state if self.answers[i] & bit)
                    if not yes or len(yes) == len(state):
                        continue
                    no = tuple(i for i in state if not self.answers[i] & bit)
                    # A question already asked is constant in each child.
                    cost = 1 + max(self.adaptive(yes, menu), self.adaptive(no, menu))
                    if cost < best:
                        best, choice = cost, bit
            self.memo[key] = best, choice
        return self.memo[key][0]

    def costs(self, state, menu):
        if not state:
            raise ValueError("empty record")
        if (state, menu) not in self.results:
            fixed = self.fixed(state, menu)
            adaptive = self.adaptive(state, menu)
            if (adaptive == inf) != (fixed == inf):
                raise ValueError("strategy feasibility disagreement")
            self.results[state, menu] = fixed, adaptive
        return self.results[state, menu]

    def replay(self):
        """Check every visited subproblem using direct answer partitions."""
        for (state, menu), (value, choice) in self.memo.items():
            if self.settled(state):
                if (value, choice) != (0, None):
                    raise ValueError("unnecessary check")
                continue
            options = {}
            for bit in bits(menu):
                branches = grouped(self.answers, state, bit)
                if len(branches) == 2:
                    options[bit] = 1 + max(self.memo[g, menu][0] for g in branches.values())
            if value != min(options.values(), default=inf) or options.get(choice, inf) != value:
                raise ValueError("adaptive recurrence disagreement")

    def tree(self, state, menu, questions, labels):
        """Readable witness for the first strict saving, including the answer branches."""
        cost = self.adaptive(state, menu)
        if not cost:
            return {"value": labels[state[0]]}
        if cost == inf:
            raise ValueError("no policy")
        bit = self.memo[state, menu][1]
        return {"ask": questions.name(bit), "answers": {
            str(int(bool(answer))): self.tree(group, menu, questions, labels)
            for answer, group in grouped(self.answers, state, bit).items()}}
