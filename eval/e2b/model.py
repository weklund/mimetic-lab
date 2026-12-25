"""E2b reuses E2's synchronous transition with a switch for shared desire."""

from dataclasses import asdict
from itertools import product

from eval.e2.model import Rules, advance, initialize, streams

SIZES = (20, 40)
SEEDS = range(1000, 1100)
ROUNDS = 600
SCORED = ("possession", "shared")
ARMS = {f"{kind}_{g}": Rules(gamma=g, alpha=0 if kind in ("fixed", "blocked") else .15)
        for kind in (*SCORED, "fixed", "delayed", "blocked")
        for g in ((1, 2) if kind in (*SCORED, "fixed") else (2,))}


def keys():
    return product(SIZES, SEEDS, ARMS)


def start(n, seed, arm):
    if n not in SIZES or seed not in SEEDS or arm not in ARMS:
        raise ValueError("outside E2b grid")
    world, state, rng = initialize(n, seed, False)
    if arm in ("delayed_2", "blocked_2"):
        m = len(world.holders)
        alternatives = streams(n, seed)[2].integers(m - 1, size=m).tolist()
        for obj, holder in enumerate(world.holders):
            pick = alternatives[obj]
            state.desires[holder] = pick + (pick >= obj)
    return world, state, rng


def inputs(n, seed, arm, world, state):
    return dict(n=n, seed=seed, arm=arm, rules=asdict(ARMS[arm]),
                require_shared=not arm.startswith("possession_"),
                graph=world.neighbors, holders=world.holders, initial=state._asdict())


def run(key):
    n, seed, arm = key
    world, state, rng = start(*key)
    record = inputs(*key, world, state)
    history = []
    for _ in range(ROUNDS):
        state = advance(world, state, ARMS[arm], rng.random((n, 9)).tolist(),
                        require_shared=record["require_shared"])
        history.append(state.targets)
    return dict(**record, targets=history)
