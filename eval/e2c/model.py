"""E2c matched histories and the five-round intervention at the first exact hit."""

from dataclasses import asdict, replace
from itertools import product

from eval.e2.model import Rules, advance, exact_target, initialize

SIZES = (20, 40)
SEEDS = range(2000, 2200)
RULES = ("possession", "shared")
GAMMAS = (1, 2)
ARMS = {f"{rule}_{g}": Rules(gamma=g) for rule, g in product(RULES, GAMMAS)}
ENTRY = 600
FOLLOW = 100
BRANCH = 5
ROUNDS = ENTRY + FOLLOW


def keys():
    return product(SIZES, SEEDS, ARMS)


def start(n, seed, arm):
    if (type(n) is not int or type(seed) is not int
            or n not in SIZES or seed not in SEEDS or arm not in ARMS):
        raise ValueError("outside the E2c grid")
    world, initial, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(ARMS[arm]),
                  require_shared=arm.startswith("shared_"), graph=world.neighbors,
                  holders=world.holders, initial=initial._asdict())
    return inputs, world, initial, rng


def run(key):
    record, world, state, rng = start(*key)
    rules = ARMS[record["arm"]]
    strict = record["require_shared"]
    no_decay = replace(rules, decay=0)
    history, branch = [], []
    fork = None
    for t in range(1, ROUNDS + 1):
        draws = rng.random((record["n"], 9)).tolist()
        state = advance(world, state, rules, draws, require_shared=strict)
        history.append(state.targets)
        if fork is None:
            if t <= ENTRY and exact_target(state.targets) is not None:
                # advance creates a new state. The next iteration starts both at T.
                fork = state
        elif len(branch) < BRANCH:
            fork = advance(world, fork, no_decay, draws, require_shared=strict)
            branch.append(fork.targets)
    return dict(**record, targets=history, without_decay=branch)
