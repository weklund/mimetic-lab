"""Registered E2 transition. All proposals read the same previous state."""

from collections import Counter
from dataclasses import asdict, dataclass
from typing import NamedTuple

import networkx as nx
import numpy as np


SIZES = (5, 10, 20, 40)
SEEDS = range(20)
HORIZON = 600
NONE = -1


@dataclass(frozen=True)
class Rules:
    mu: float = .10
    beta: int = 1
    alpha: float = .15
    eta: float = .10
    tau: int | None = 1
    mediation: float = .50
    gamma: int = 2
    decay: float = .02
    seeded: bool = False


ARMS = {
    "full": Rules(),
    "no_mediation": Rules(mediation=0),
    "linear": Rules(gamma=1),
    "neither": Rules(mediation=0, gamma=1),
    "no_prestige": Rules(beta=0),
    "all_near": Rules(tau=None),
    "seeded": Rules(seeded=True),
    "no_rivalry": Rules(eta=0),
    "no_desire_copy": Rules(alpha=0),
}


class World(NamedTuple):
    neighbors: list[list[int]]
    holders: list[int]  # object -> owner
    bonus: list[int]


class State(NamedTuple):
    models: list[int]
    desires: list[int]
    targets: list[int]


def streams(n, seed):
    children = np.random.SeedSequence([n, seed]).spawn(3)
    return tuple(np.random.Generator(np.random.PCG64(child)) for child in children)


def initialize(n, seed, seeded):
    init, updates, control = streams(n, seed)
    graph = nx.connected_watts_strogatz_graph(n, min(6, n - 1), .15, seed=seed)
    neighbors = [sorted(graph[i]) for i in range(n)]
    holders = init.choice(n, size=n // 2, replace=False).tolist()
    world = World(neighbors, holders, [int(i in holders) for i in range(n)])
    models = [int(init.choice(adj)) for adj in neighbors]
    desires = init.integers(n // 2, size=n).tolist()
    targets = [NONE] * n
    if seeded:
        targets = [x + int(x >= i) for i, x in enumerate(control.integers(n - 1, size=n).tolist())]
    return world, State(models, desires, targets), updates


def prestige(world, models):
    counts = world.bonus.copy()
    for m in models:
        if m != NONE:
            counts[m] += 1
    return counts


def weighted(weights, u):
    """Inverse CDF over sorted IDs. Only positive integer weights enter."""
    cut = u * sum(weights.values())
    for candidate in sorted(weights):
        cut -= weights[candidate]
        if cut < 0:
            return candidate
    raise ValueError("expected positive weights and 0 <= draw < 1")


def rivalry(world, state, rank, rules, draws, *, require_shared=False, require_model=False,
            extra_proposals=()):
    proposals = [set() for _ in state.targets]
    # E3h can supply additional directions before the usual set-based resolution.
    for speaker, target in extra_proposals:
        proposals[speaker].add(target)
    for i, obj in enumerate(state.desires):
        # In E3 a departed actor has no desire and leaves objects unheld.
        if obj == NONE:
            continue
        holder = world.holders[obj]
        if holder == NONE or i == holder:
            continue
        if rules.tau is not None and abs(rank[i] - rank[holder]) > rules.tau:
            continue
        # E2b gates both proposals on the same old-state desire match.
        if require_shared and state.desires[holder] != obj:
            continue
        # E3f can additionally require the holder to be the desirer's current model.
        if require_model and state.models[i] != holder:
            continue
        if draws[i][3] < rules.eta:
            proposals[i].add(holder)
        if draws[i][4] < rules.eta:
            proposals[holder].add(i)
    return [sorted(opts)[int(draws[i][5] * len(opts))] if opts else state.targets[i]
            for i, opts in enumerate(proposals)]


def h3(i, neighbors, old, choice, gamma, draw):
    counts = Counter(old[j] for j in neighbors if old[j] not in (NONE, i))
    if choice not in (NONE, i):
        counts[choice] += 1
    if not counts:
        return NONE
    return weighted({t: c ** gamma for t, c in counts.items()}, draw)


def advance(world, old, rules, draws, *, require_shared=False, require_model=False,
            extra_proposals=()):
    """Nine draws per person per round, including skipped stages."""
    models = old.models.copy()
    desires = old.desires.copy()
    choices = old.targets
    if not rules.seeded:
        rank = prestige(world, old.models)
        for i, adj in enumerate(world.neighbors):
            if adj and draws[i][0] < rules.mu:
                weights = {j: (1 + rank[j]) ** rules.beta for j in adj}
                models[i] = weighted(weights, draws[i][1])
            if old.models[i] != NONE and draws[i][2] < rules.alpha:
                desires[i] = old.desires[old.models[i]]
        choices = rivalry(world, old, rank, rules, draws, require_shared=require_shared,
                          require_model=require_model, extra_proposals=extra_proposals)

    targets = []
    for i, adj in enumerate(world.neighbors):
        modeled = old.targets[old.models[i]] if old.models[i] != NONE else NONE
        choice = choices[i]
        if draws[i][6] < rules.mediation and modeled not in (NONE, i):
            choice = modeled
        target = h3(i, adj, old.targets, choice, rules.gamma, draws[i][7])
        targets.append(NONE if draws[i][8] < rules.decay else target)
    return State(models, desires, targets)


def exact_target(votes):
    """Every actor except the target must name that person. Input has no self votes."""
    for v in votes[:2]:
        if v >= 0 and votes.count(v) == len(votes) - 1:
            return v
    return None


def trigger(targets):
    """First eligible victim, using integer comparisons before any deletion."""
    n = len(targets)
    counts = Counter(targets)
    counts.pop(NONE, None)
    if not counts:
        return None
    v, votes = counts.most_common(1)[0]
    # votes/(n-1) >= min(19/20, (n-1)/n). At most one qualifies here.
    if 20 * votes >= 19 * (n - 1) or n * votes >= (n - 1) ** 2:
        return v
    return None


def features(world, state, victim, first_targets):
    p = prestige(world, state.models)
    contested = any(i != victim and world.holders[obj] == victim
                    for i, obj in enumerate(state.desires))
    return dict(degree=len(world.neighbors[victim]), followers=state.models.count(victim),
                prestige_rank=1 + sum(x > p[victim] for x in p),
                contested=contested, initially_targeted=victim in first_targets)


def run(n, seed, arm):
    if n not in SIZES or seed not in SEEDS or arm not in ARMS:
        raise ValueError("outside registered E2 grid")
    rules = ARMS[arm]
    world, initial, rng = initialize(n, seed, rules.seeded)
    state = initial
    history = []
    onset = 0 if rules.seeded else None
    first_targets = set(initial.targets) - {NONE}
    victim = None
    for t in range(1, HORIZON + 1):
        state = advance(world, state, rules, rng.random((n, 9)).tolist())
        history.append(state.targets)
        if onset is None and any(x != NONE for x in state.targets):
            onset = t
            first_targets = set(state.targets) - {NONE}
        victim = trigger(state.targets)
        if victim is not None:
            break
    info = None if victim is None else features(world, state, victim, first_targets)
    hit = victim is not None and state.targets.count(victim) == n - 1
    return dict(n=n, seed=seed, arm=arm, rules=asdict(rules), graph=world.neighbors,
                holders=world.holders, initial=initial._asdict(), targets=history,
                final_models=state.models, final_desires=state.desires, onset=onset,
                hit_round=len(history) if hit else None, trigger_victim=victim,
                victim_features=info)
