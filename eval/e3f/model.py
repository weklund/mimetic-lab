"""E3f. Compare three rivalry rules from a common possession entry."""

from dataclasses import asdict
from itertools import product

from eval.e2.model import NONE, advance, initialize, trigger
from eval.e3.model import ENTRY, FOLLOW, control_draws, remove
from eval.e3d.model import N, PRIMARY, exact
from eval.e3e.model import ARMS, ASSIGNMENTS, CONTEXTS, RULES, WINDOW, select, setup

SEEDS = range(15000, 18200)
GATES = ("P", "S", "M")
VARIANTS = ("base", "pause")


def keys():
    return ((N, seed, PRIMARY) for seed in SEEDS)


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or seed not in SEEDS or arm != PRIMARY):
        raise ValueError("outside the E3f grid")
    world, state, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(RULES), graph=world.neighbors,
                  holders=world.holders, initial=state._asdict())
    return inputs, world, state, rng


def step(world, state, draws, gate):
    if gate not in GATES:
        raise ValueError("unknown rivalry rule")
    return advance(world, state, RULES, draws, require_shared=gate != "P",
                   require_model=gate == "M")


def path(world, state, x, gate, variant, draws):
    # Only proposal generation reads owners. Prestige reads the unchanged bonus.
    early = world
    if variant == "pause":
        mask = world.holders.copy()
        mask[x] = NONE
        early = world._replace(holders=mask)
    elif variant != "base":
        raise ValueError("unknown path")
    ballots = [state.targets]
    reached = False
    for t, d in enumerate(draws, 1):
        state = step(early if t <= WINDOW else world, state, d, gate)
        ballots.append(state.targets)
        reached = reached or exact(state.targets) is not None
        if reached and t >= WINDOW:
            break
    return ballots


def follow(live, post, plan, rng):
    draws = rng.random((FOLLOW, N, 9)).tolist()
    paths = {}
    for context, assignment in product(CONTEXTS, ASSIGNMENTS):
        world, state, _ = setup(live, post, plan, assignment, context, "base")
        for gate, variant in product(GATES, VARIANTS):
            key = f"{context}_{assignment}_{gate}_{variant}"
            paths[key] = path(world, state, plan["x"], gate, variant, draws)
    return paths


def run(key):
    inputs, world, state, rng = start(*key)
    _, seed, _ = key
    history, fork = [], None
    for _ in range(ENTRY):
        state = advance(world, state, RULES, rng.random((N, 9)).tolist())
        history.append(state.targets)
        v = trigger(state.targets)
        if v is None:
            continue
        h = next((i for i, j in enumerate(state.targets) if i != v and j != v), None)
        if h is not None and state.targets[h] != NONE:
            _, repairs = control_draws(N, seed)
            live, post = remove(world, state, v, repairs[0])
            plan = select(live, post, v, h, state.targets[h], seed)
            paths = follow(live, post, plan, rng) if plan["reason"] == "usable" else None
            fork = dict(trigger=state._asdict(), world=live._asdict(), state=post._asdict(),
                        plan=plan, paths=paths)
        break
    return dict(**inputs, targets=history, fork=fork)
