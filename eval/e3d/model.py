"""E3d. Freeze survivor ranks, then vary every legal choice by one accuser."""

from collections import Counter
from dataclasses import asdict

import numpy as np

from eval.e2.model import NONE, advance, initialize, prestige, trigger
from eval.e3.model import ARMS, ENTRY, FOLLOW, control_draws, remove
from eval.e3b.model import N

PRIMARY = "possession_2"
SEEDS = {arm: range(7000, 10200 if arm == PRIMARY else 7400) for arm in ARMS}
FORECASTS = {"L31": "rivals", "L32": "prior", "L33": "degree",
             "L34": "high", "L35": "low"}


def keys():
    # Interleave settings on the common block of seeds.
    return ((N, seed, arm) for seed in SEEDS[PRIMARY] for arm in ARMS if seed in SEEDS[arm])


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or arm not in SEEDS or seed not in SEEDS[arm]):
        raise ValueError("outside the E3d grid")
    world, state, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(ARMS[arm]),
                  require_shared=arm.startswith("shared_"), graph=world.neighbors,
                  holders=world.holders, initial=state._asdict())
    return inputs, world, state, rng


def stream(seed, child):
    key = np.random.SeedSequence([N, seed], spawn_key=(child,))
    return np.random.Generator(np.random.PCG64(key))


def forecasts(world, models, desires, before, seed, arm):
    """Only repaired attributes and pre-trigger ballots are available here."""
    ids = [i for i, obj in enumerate(desires) if obj != NONE]
    if len(ids) != N - 1:
        raise ValueError("expected one removal")
    order = stream(seed, 3).permutation(ids).tolist()
    status = prestige(world, models)
    prior = Counter(x for votes in before for x in votes if x != NONE)
    rivals = [set() for _ in desires]
    for i in ids:
        obj = desires[i]
        j = world.holders[obj]
        if j in (i, NONE) or abs(status[i] - status[j]) > ARMS[arm].tau:
            continue
        if arm.startswith("shared_") and desires[j] != obj:
            continue
        rivals[i].add(j)
        rivals[j].add(i)
    values = dict(rivals=list(map(len, rivals)), prior=[prior[i] for i in range(N)],
                  degree=list(map(len, world.neighbors)), prestige=status)
    ranked, ties = {}, {}
    for label in FORECASTS.values():
        feature = values["prestige" if label in ("high", "low") else label]
        ranks = sorted(order, key=feature.__getitem__, reverse=label not in ("degree", "low"))
        ranked[label] = ranks
        ties[label] = feature[ranks[4]] == feature[ranks[5]]
    return dict(values=values, order=order, ranked=ranked, ties=ties)


def choices(v, h):
    return [NONE] + [i for i in range(N) if i not in (v, h)]


def exact(votes):
    # At most two exceptions (vacancy and target). The first three contain a hit.
    for j in votes[:3]:
        if j != NONE and votes.count(j) == N - 2:
            return j
    return None


def sweep(world, state, v, h, arm, rng):
    """One common continuation. Each path ends at its own first hit or +100."""
    active, paths = {}, []
    for recipient in choices(v, h):
        votes = state.targets.copy()
        votes[h] = recipient
        active[recipient] = state._replace(targets=votes)
        paths.append(dict(recipient=recipient, ballots=[votes]))
    by_id = {p["recipient"]: p["ballots"] for p in paths}
    for _ in range(FOLLOW):
        draws = rng.random((N, 9)).tolist()
        # Exact coalescence within an update. Never share across rounds or sweeps.
        cache = {}
        for recipient in list(active):
            old = active[recipient]
            key = tuple(map(tuple, old))
            if key not in cache:
                cache[key] = advance(world, old, ARMS[arm], draws,
                                     require_shared=arm.startswith("shared_"))
            updated = cache[key]
            by_id[recipient].append(updated.targets)
            if exact(updated.targets) is None:
                active[recipient] = updated
            else:
                del active[recipient]
        if not active:
            break
    return paths


def run(key):
    inputs, world, state, rng = start(*key)
    _, seed, arm = key
    history, fork = [], None
    for _ in range(ENTRY):
        state = advance(world, state, ARMS[arm], rng.random((N, 9)).tolist(),
                        require_shared=inputs["require_shared"])
        history.append(state.targets)
        v = trigger(state.targets)
        if v is None:
            continue
        h = next((i for i, j in enumerate(state.targets) if i != v and j != v), None)
        if h is not None and state.targets[h] != NONE:
            _, repairs = control_draws(N, seed)
            live, post = remove(world, state, v, repairs[0])
            frozen = forecasts(live, post.models, post.desires, history[:-1], seed, arm)
            paths = sweep(live, post, v, h, arm, rng)
            ids = {exact(p["ballots"][-1]) for p in paths}
            repeat = None
            if len(ids) == 1 and None not in ids:
                repeat = sweep(live, post, v, h, arm, stream(seed, 4))
            fork = dict(trigger=state._asdict(), world=live._asdict(), state=post._asdict(),
                        forecasts=frozen, paths=paths, repeat=repeat)
        break
    return dict(**inputs, targets=history, fork=fork)
