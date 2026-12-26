"""E3b branches only if the first E3 trigger has a competing vote, preserving original actor IDs."""

from dataclasses import asdict
from itertools import product

from eval.e2.model import NONE, advance, initialize, trigger
from eval.e3.model import ARMS, ENTRY, FOLLOW, clear, control_draws, remove

N = 40
SEEDS = range(4000, 4600)
BRANCHES = ("remove_keep", "remove_erase", "clear_keep", "clear_erase")


def keys():
    return product((N,), SEEDS, ARMS)


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or seed not in SEEDS or arm not in ARMS):
        raise ValueError("outside the E3b grid")
    world, initial, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(ARMS[arm]),
                  require_shared=arm.startswith("shared_"), graph=world.neighbors,
                  holders=world.holders, initial=initial._asdict())
    return inputs, world, initial, rng


def fork(world, state, victim, holdout, repairs):
    """Lock the trigger, then modify only the holdout's single outgoing vote."""
    def intervene(vote):
        votes = state.targets.copy()
        votes[holdout] = vote
        removed = remove(world, state._replace(targets=votes), victim, repairs)
        cleared = world, state._replace(targets=clear(votes, victim))
        return removed, cleared

    other = state.targets[holdout]
    if other in (NONE, victim, holdout) or holdout == victim:
        raise ValueError("expected an accusation against another survivor")
    kept = intervene(other)
    erased = intervene(NONE)
    if intervene(victim) != erased:
        raise ValueError("alignment and abstention left different states")
    return dict(remove_keep=kept[0], remove_erase=erased[0],
                clear_keep=kept[1], clear_erase=erased[1])


def follow(branches, rules, shared, rng):
    paths = {name: [s.targets] for name, (_, s) in branches.items()}
    for _ in range(FOLLOW):
        draws = rng.random((N, 9)).tolist()
        for name, (world, state) in branches.items():
            updated = advance(world, state, rules, draws, require_shared=shared)
            paths[name].append(updated.targets)
            branches[name] = world, updated
    return paths


def run(key):
    inputs, world, state, rng = start(*key)
    _, seed, arm = key
    rules = ARMS[arm]
    shared = inputs["require_shared"]
    history, paths = [], None
    for _ in range(ENTRY):
        state = advance(world, state, rules, rng.random((N, 9)).tolist(),
                        require_shared=shared)
        history.append(state.targets)
        v = trigger(state.targets)
        if v is None:
            continue
        # At N=40 there can be at most one non-target who did not name v.
        h = next((i for i, vote in enumerate(state.targets)
                  if i != v and vote != v), None)
        if h is not None and state.targets[h] != NONE:
            _, repairs = control_draws(N, seed)
            branches = fork(world, state, v, h, repairs[0])
            paths = follow(branches, rules, shared, rng)
        break
    return dict(**inputs, targets=history, paths=paths)
