"""R1 path construction, stopping rules and per-path evidence."""

from collections import Counter
from hashlib import sha256

from .engine import GRID, Tape, clear, delete, generator, initial, transition

START = 30000
SUBSET = 320
FULL = 1024


def keys(setting):
    if setting not in GRID:
        raise ValueError(setting)
    return [(setting, seed) for seed in range(
        START, START + (FULL if setting == "reference" else SUBSET))]


def winner(votes):
    counts = Counter(votes)
    counts.pop(-1, None)
    if not counts:
        return -1, 0
    top = max(counts, key=counts.get)
    return top, counts[top]


def plan(pop, state, removed, h, w, seed):
    n = len(state.votes)
    order = generator(n, seed, 3).permutation([i for i in range(n) if i != removed])
    ids = [int(i) for i in order if i != h and i != w]
    held = {person: obj for obj, person in enumerate(pop.owner) if person >= 0}
    demand = Counter(state.desires)
    owners = [i for i in ids if i in held]
    a = max(owners, key=lambda i: demand[held[i]], default=None)
    b = next((i for i in owners if demand[held[i]] == 0), None)
    if a is None or demand[held[a]] < 3:
        return "no_X", None
    if b is None:
        return "no_Y", None
    if all(i in held for i in ids):
        return "no_c", None
    return "usable", [a, b, held[a], held[b]]


def path(pop, state, tape, start, name, capture, x=None):
    entry = name in ("linear", "squared")
    respite = name in ("selected", "random", "clear")
    rule = name if name in ("I", "D") else None
    possible = len(state.votes) - state.desires.count(-1) - 1
    horizon = 600 if entry else 100
    memory = ((), ())
    trigger = None
    counts = dict(hit=None, near=None)
    if respite:
        counts = dict(cross=None, sustained=None, late=0)
    previous = False
    digest = sha256()
    if capture is not None:
        capture[name] = [state.votes]
    for age in range(1, horizon+1):
        if rule and age == 6:
            owners = pop.owner.copy()
            owners[x] = -1
            pop = pop._replace(owner=owners)
            memory = ({z for z in memory[0] if z[2] != x}, memory[1])
        state, memory = transition(pop, state, tape, start+age, 1 if name == "linear" else 2,
                                   rule=rule, age=age, memory=memory)
        ballot = state.votes
        digest.update(bytes(v + 1 for v in ballot))
        if capture is not None:
            capture[name].append(ballot)
        v, count = winner(ballot)
        if respite:
            high = 5*count > 4*possible
            if high and counts["cross"] is None:
                counts["cross"] = age
            if high and previous and counts["sustained"] is None:
                counts["sustained"] = age
            previous = high
            if age > 50:
                counts["late"] += len({(min(i, j), max(i, j))
                                       for i, j in enumerate(ballot) if j >= 0})
            continue
        if name == "squared" and trigger is None:
            if 20*count >= 19*possible or (possible+1)*count >= possible**2:
                trigger = (age, v, state)
        if counts["near"] is None and 10*count >= 9*possible:
            counts["near"] = [age, v]
        if count == possible:
            counts["hit"] = [age, v]
            break
    return dict(**counts, rounds=age, digest=digest.hexdigest()), trigger


def trial(key, capture=None):
    setting, seed = key
    config = GRID[setting]
    n = config.n
    pop, state = initial(config, seed)
    tape = Tape(config, seed)
    paths = {}
    record = dict(setting=setting, seed=seed, entry="miss", paths=paths)
    for branch in ("linear", "squared"):
        paths[branch], event = path(pop, state, tape, 0, branch, capture)
    if event is None:
        return record
    t, v, at = event
    control = generator(n, seed, 2)
    random_id, repair = int(control.integers(n)), control.random(n)
    live, post = delete(pop, at, v, repair)
    record.update(trigger=t, removed=v, random=random_id)
    if capture is not None:
        capture.update(at=at, live=live, post=post)

    def follow(name, world, start, x=None):
        paths[name], _ = path(world, start, tape, t, name, capture, x)

    follow("selected", live, post)
    follow("random", *delete(pop, at, random_id, repair))
    follow("clear", pop, clear(at, v))
    remaining = [(i, j) for i, j in enumerate(post.votes) if j >= 0]
    if not remaining:
        record["entry"] = "exact" if at.votes.count(v) == n-1 else "abstention"
        return record
    if len(remaining) > 1:
        record["entry"] = "multiple"
        return record
    (h, w), = remaining
    pool = [i for i in range(n) if i not in (v, h, w)]
    candidates = generator(n, seed, 3).choice(pool, size=2, replace=False).tolist()
    record.update(entry="one", h=h, w=w, candidates=candidates)
    for name, person in zip(("name_a", "name_b"), candidates, strict=True):
        votes = post.votes.copy()
        votes[h] = person
        follow(name, live, post._replace(votes=votes))

    reason, assignment = plan(live, post, v, h, w, seed)
    record["selection"] = reason
    if assignment is None:
        return record
    record["assignment"] = assignment
    a, b, x, y = assignment
    owners = live.owner.copy()
    owners[x], owners[y] = b, a
    exchanged = live._replace(owner=owners)
    erased = post._replace(votes=[-1]*n)
    for context, entry in (("keep", post), ("erase", erased)):
        follow(context+"_A", live, entry)
        follow(context+"_B", exchanged, entry)
    for rule in ("I", "D"):
        follow(rule, live, erased, x)
    return record
