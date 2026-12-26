"""Independent R1 rules. No imports from the reference simulators or scorers."""

from dataclasses import dataclass
from typing import NamedTuple

import networkx as nx
import numpy as np


@dataclass(frozen=True)
class Setting:
    n: int = 40
    graph: str = "small-world"
    order: str = "synchronous"
    resist: bool = False
    copy: float | None = .15
    hostility: float = .10
    decay: float = .02


GRID = {
    "reference": Setting(),
    "ring": Setting(graph="ring"),
    "hubs": Setting(graph="hubs"),
    "smaller": Setting(n=30),
    "larger": Setting(n=60),
    "fixed": Setting(order="fixed"),
    "shuffled": Setting(order="shuffled"),
    "resist": Setting(resist=True),
    "heterogeneous": Setting(copy=None),
    "slow-copy": Setting(copy=.05),
    "fast-copy": Setting(copy=.30),
    "low-hostility": Setting(hostility=.05),
    "high-hostility": Setting(hostility=.20),
    "more-decay": Setting(decay=.04),
    "combined": Setting(graph="hubs", order="shuffled", resist=True),
}


class Population(NamedTuple):
    links: list
    owner: list
    bonus: list


class State(NamedTuple):
    models: list
    desires: list
    votes: list


def generator(n, seed, child):
    sequence = np.random.SeedSequence([n, seed], spawn_key=(child,))
    return np.random.Generator(np.random.PCG64(sequence))


def initial(config, seed):
    n = config.n
    if config.graph == "hubs":
        graph = nx.barabasi_albert_graph(n, 3, seed=seed)
    else:
        p = 0 if config.graph == "ring" else .15
        graph = nx.connected_watts_strogatz_graph(n, 6, p, seed=seed)
    links = [sorted(graph[i]) for i in range(n)]
    gen = generator(n, seed, 0)
    owner = gen.choice(n, n//2, replace=False).tolist()
    models = [int(gen.choice(adj)) for adj in links]
    desires = gen.integers(n//2, size=n).tolist()
    return (Population(links, owner, [int(i in owner) for i in range(n)]),
            State(models, desires, [-1]*n))


class Tape:
    """Cache each absolute round once. Extra event streams use relative time."""

    def __init__(self, config, seed):
        self.config = config
        n = config.n
        self.update, self.extra, self.invite, self.order, self.refusal = (
            generator(n, seed, i) for i in (1, 4, 5, 6, 7))
        self.rounds = []
        self.events = []

    def round(self, t):
        c = self.config
        while len(self.rounds) < t:
            order = self.order.permutation(c.n).tolist() if c.order == "shuffled" else range(c.n)
            veto = self.refusal.random(c.n).tolist() if c.resist else None
            self.rounds.append((self.update.random((c.n, 9)).tolist(), order, veto))
        return self.rounds[t-1]

    def event(self, t):
        n = self.config.n
        while len(self.events) < t:
            self.events.append((self.extra.random((n, n)), self.invite.random(n)))
        return self.events[t-1]


def ranks(pop, models):
    weight = pop.bonus.copy()
    for m in models:
        if m >= 0:
            weight[m] += 1
    return weight


def choose(weights, draw):
    if len(weights) == 1:
        return next(iter(weights))
    threshold = draw * sum(weights.values())
    cumulative = 0
    for j in sorted(weights):
        cumulative += weights[j]
        if cumulative > threshold:
            return j
    raise ValueError("empty or invalid weighted choice")


def publish(pop, old, proposals, gamma, synchronous, frame, decay):
    """Only publication reads changes earlier in a sequential sweep."""
    draws, order, veto = frame
    votes = old.votes.copy()
    public = old.votes if synchronous else votes
    for i in order:
        if old.desires[i] < 0:
            continue
        u = draws[i]
        choice = old.votes[i]
        if i in proposals:
            options = sorted(proposals[i])
            choice = options[int(u[5]*len(options))]
        m = old.models[i]
        if m >= 0 and u[6] < .5 and public[m] >= 0 and public[m] != i:
            choice = public[m]
        support = {} if choice < 0 else {choice: 1}
        for j in pop.links[i]:
            v = public[j]
            if v >= 0 and v != i:
                support[v] = support.get(v, 0) + 1
        if not support or (veto is not None and old.votes[i] < 0 and veto[i] < .5):
            votes[i] = -1
        else:
            if gamma == 2 and len(support) > 1:
                support = {k: v*v for k, v in support.items()}
            votes[i] = choose(support, u[7])
        if u[8] < decay:
            votes[i] = -1
    return votes


def transition(pop, old, tape, t, gamma=2, *, rule=None, age=0, memory=((), ())):
    """One update. I and D use spell memory and an expiring sanction queue."""
    c = tape.config
    frame = tape.round(t)
    draws = frame[0]
    status = ranks(pop, old.models)
    models, desires = old.models.copy(), old.desires.copy()
    proposals = {}
    recorded, pending = memory
    next_record = set(recorded)
    lessons = []
    if rule:
        extra, invites = tape.event(age)
        for r, d in pending:
            if extra[r, d] < .5:
                proposals.setdefault(r, set()).add(d)
    for i, obj in enumerate(old.desires):
        if obj < 0:
            continue
        u, adj, m = draws[i], pop.links[i], old.models[i]
        if u[0] < .10 and adj:
            models[i] = choose({j: status[j]+1 for j in adj}, u[1])
        if m >= 0:
            alpha = c.copy if c.copy is not None else (.25 if i % 2 else .05)
            offer = old.desires[m]
            if u[2] < alpha:
                desires[i] = offer
            if rule and offer != obj and pop.owner[offer] >= 0 and invites[i] < .25:
                desires[i] = offer
                lessons.append((m, i, offer))
        r = pop.owner[obj]
        if r < 0 or r == i or abs(status[i]-status[r]) > 1:
            continue
        if rule and (old.desires[r] != obj or (m != r and (i, r, obj) not in recorded)):
            continue
        for a, b, chance in ((i, r, u[3]), (r, i, u[4])):
            if chance < c.hostility:
                proposals.setdefault(a, set()).add(b)
                if rule:
                    next_record.add((i, r, obj))
    votes = publish(pop, old, proposals, gamma, c.order == "synchronous", frame, c.decay)
    queue = set()
    if rule == "D" and lessons:
        after = ranks(pop, models)
        queue = {(r, d) for r, d, obj in lessons
                 if desires[r] == obj and after[d] >= after[r]}
    remaining = {(d, r, obj) for d, r, obj in next_record
                 if pop.owner[obj] == r and desires[d] == desires[r] == obj}
    return State(models, desires, votes), (remaining, queue)


def clear(state, who):
    return state._replace(votes=[-1 if i == who or j == who else j
                                  for i, j in enumerate(state.votes)])


def delete(pop, state, who, repair):
    links = [[j for j in adj if j != who and i != who] for i, adj in enumerate(pop.links)]
    owner = [-1 if i == who else i for i in pop.owner]
    bonus = pop.bonus.copy()
    bonus[who] = 0
    models, desires = state.models.copy(), state.desires.copy()
    models[who] = desires[who] = -1
    for i, adj in enumerate(links):
        if models[i] == who:
            models[i] = adj[int(repair[i] * len(adj))] if adj else -1
    return Population(links, owner, bonus), State(models, desires, clear(state, who).votes)
