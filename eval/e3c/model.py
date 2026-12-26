"""Paired nomination of two alternative survivors, with original and erased controls."""

from collections import Counter
from dataclasses import asdict
from itertools import product

import numpy as np

from eval.e2.model import NONE, advance, initialize, prestige, trigger
from eval.e3.model import ARMS, ENTRY, control_draws, remove
from eval.e3b.model import N, follow

SEEDS = range(5000, 6200)
BRANCHES = ("name_a", "name_b", "original", "erase")


def keys():
    return product((N,), SEEDS, ARMS)


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or seed not in SEEDS or arm not in ARMS):
        raise ValueError("outside the E3c grid")
    world, state, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(ARMS[arm]),
                  require_shared=arm.startswith("shared_"), graph=world.neighbors,
                  holders=world.holders, initial=state._asdict())
    return inputs, world, state, rng


def candidates(seed, v, h, w):
    if len({v, h, w}) != 3 or not {v, h, w} <= set(range(N)):
        raise ValueError("need three distinct actors")
    ids = [i for i in range(N) if i not in (v, h, w)]
    child = np.random.SeedSequence([N, seed]).spawn(4)[3]
    return np.random.Generator(np.random.PCG64(child)).choice(ids, size=2, replace=False).tolist()


def attributes(world, state, history, ids):
    status = prestige(world, state.models)
    prior = Counter(v for votes in history[:-1] for v in votes if v != NONE)
    return [dict(prestige=status[i], degree=len(world.neighbors[i]), prior=prior[i])
            for i in ids]


def redirect(world, state, h, a, b):
    """The repaired state still holds the original h -> w accusation."""
    w = state.targets[h]
    if (len({h, w, a, b}) != 4 or any(i not in range(N) or state.desires[i] == NONE
                                      for i in (h, w, a, b))
            or state.targets.count(NONE) != N-1):
        raise ValueError("invalid residual vote or alternative")
    branches = {}
    for name, target in zip(BRANCHES, (a, b, w, NONE), strict=True):
        votes = state.targets.copy()
        votes[h] = target
        branches[name] = world, state._replace(targets=votes)
    return branches


def run(key):
    inputs, world, state, rng = start(*key)
    _, seed, arm = key
    rules, shared = ARMS[arm], inputs["require_shared"]
    history, fork = [], None
    for _ in range(ENTRY):
        state = advance(world, state, rules, rng.random((N, 9)).tolist(),
                        require_shared=shared)
        history.append(state.targets)
        v = trigger(state.targets)
        if v is None:
            continue
        h = next((i for i, j in enumerate(state.targets) if i != v and j != v), None)
        if h is not None and state.targets[h] != NONE:
            w = state.targets[h]
            _, repairs = control_draws(N, seed)
            live, post = remove(world, state, v, repairs[0])
            a, b = candidates(seed, v, h, w)
            features = attributes(live, post, history, (a, b))
            paths = follow(redirect(live, post, h, a, b), rules, shared, rng)
            fork = dict(trigger=state._asdict(), world=live._asdict(), state=post._asdict(),
                        a=a, b=b, features=features, paths=paths)
        break  # Never seek a later, more convenient trigger.
    return dict(**inputs, targets=history, fork=fork)
