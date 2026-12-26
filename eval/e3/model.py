"""Matched E3 continuations. All vectors use original IDs, including after departure."""

from dataclasses import asdict
from itertools import product

from eval.e2.model import NONE, State, World, advance, initialize, streams, trigger
from eval.e2c.model import ARMS, SIZES

SEEDS = range(3000, 3200)
ENTRY, FOLLOW, COOLDOWN = 600, 100, 10
DELETIONS = ("selected", "random")
ACTIVE = (*DELETIONS, "clear", "keep")
PASSIVE = ("passive_selected", "passive_random")


def keys():
    return product(SIZES, SEEDS, ARMS)


def start(n, seed, arm):
    if (type(n) is not int or type(seed) is not int
            or n not in SIZES or seed not in SEEDS or arm not in ARMS):
        raise ValueError("outside the E3 grid")
    world, initial, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(ARMS[arm]),
                  require_shared=arm.startswith("shared_"), graph=world.neighbors,
                  holders=world.holders, initial=initial._asdict())
    return inputs, world, initial, rng


def clear(votes, victim):
    return [NONE if i == victim or v == victim else v for i, v in enumerate(votes)]


def remove(world, state, victim, repairs):
    """A vacant slot has no edges, model, desire, holdings or vote."""
    if state.desires[victim] == NONE:
        raise ValueError("person already removed")
    neighbors = [[] if i == victim else [j for j in adj if j != victim]
                 for i, adj in enumerate(world.neighbors)]
    holders = [NONE if i == victim else i for i in world.holders]
    bonus = world.bonus.copy()
    bonus[victim] = 0
    models = state.models.copy()
    desires = state.desires.copy()
    models[victim] = desires[victim] = NONE
    for i, model in enumerate(models):
        if model == victim:
            adj = neighbors[i]
            models[i] = adj[int(repairs[i] * len(adj))] if adj else NONE
    return (World(neighbors, holders, bonus),
            State(models, desires, clear(state.targets, victim)))


def control_draws(n, seed):
    control = streams(n, seed)[2]
    return int(control.integers(n)), control.random((FOLLOW + 1, n)).tolist()


def after(world, state, victim, random_id, repairs, rules, shared, rng):
    n = len(state.targets)
    branches = {name: remove(world, state, who, repairs[0])
                for name, who in zip(DELETIONS, (victim, random_id))}
    branches["clear"] = world, state._replace(targets=clear(state.targets, victim))
    branches["keep"] = world, state
    paths = {name: [s.targets] for name, (_, s) in branches.items()}
    for name in DELETIONS:
        paths["passive_" + name] = [paths[name][0]]

    # The policy follows selected exactly until a second deletion.
    policy = None
    ballots, events = [], [[0, victim]]
    alive = [i for i in range(n) if i != victim]
    for t in range(1, FOLLOW + 1):
        draws = rng.random((n, 9)).tolist()
        for name, (w, previous) in branches.items():
            updated = advance(w, previous, rules, draws, require_shared=shared)
            paths[name].append(updated.targets)
            branches[name] = w, updated
        for name in PASSIVE:
            paths[name].append([NONE if draws[i][8] < rules.decay else v
                                for i, v in enumerate(paths[name][-1])])
        if policy is None:
            w, current = branches["selected"]
        else:
            w, previous = policy
            current = advance(w, previous, rules, draws, require_shared=shared)
            policy = w, current
        ballots.append(current.targets)  # after decay, before any further deletion
        if t - events[-1][0] >= COOLDOWN:
            v = trigger([current.targets[i] for i in alive])
            if v is not None:
                policy = remove(w, current, v, repairs[t])
                alive.remove(v)
                events.append([t, v])
    return dict(random_id=random_id, paths=paths, policy=ballots, events=events)


def run(key):
    record, world, state, rng = start(*key)
    n, seed, arm = key
    rules = ARMS[arm]
    shared = record["require_shared"]
    history = []
    followup = None
    for _ in range(ENTRY):
        state = advance(world, state, rules, rng.random((n, 9)).tolist(),
                        require_shared=shared)
        history.append(state.targets)
        victim = trigger(state.targets)
        if victim is not None:
            followup = after(world, state, victim, *control_draws(n, seed), rules, shared, rng)
            break
    return dict(**record, targets=history, followup=followup)
