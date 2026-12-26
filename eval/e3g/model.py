"""E3g. Source memory, persistence, reciprocal imitation and timing."""

from dataclasses import asdict, dataclass
from itertools import product

from eval.e2.model import NONE, advance, initialize, prestige, trigger
from eval.e3.model import ENTRY, FOLLOW, control_draws, remove
from eval.e3d.model import N, PRIMARY, exact
from eval.e3e.model import ARMS, ASSIGNMENTS, CONTEXTS, RULES, WINDOW, select, setup
from eval.e3f.followup import remember

SEEDS = range(19000, 22200)
MECHANISMS = ("M", "O", "R", "D")
WINDOWS = {"base": range(0), "early": range(1, 6), "next": range(6, 11),
           "late": range(6, FOLLOW+1), "full": range(1, FOLLOW+1)}
ONSET = ("eligible", "proposal", "ballot")
ACTIVATION = ("former", "remembered", "feedback", "blocked")


def keys():
    return ((N, seed, PRIMARY) for seed in SEEDS)


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or seed not in SEEDS or arm != PRIMARY):
        raise ValueError("outside the E3g grid")
    world, state, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(RULES), graph=world.neighbors,
                  holders=world.holders, initial=state._asdict())
    return inputs, world, state, rng


@dataclass
class Memory:
    source: list[int]
    rivals: set[tuple[int, int, int]]
    locks: list[int]

    @classmethod
    def fresh(cls, source):
        return cls(source.copy(), set(), [0]*len(source))


def feedback(old, new, locks):
    """Apply existing locks, collect simultaneous adoptions, then redirect teachers."""
    blocked = False
    for k, remaining in enumerate(locks):
        if remaining:
            blocked |= new.desires[k] != old.desires[k]
            new.desires[k] = old.desires[k]
            locks[k] -= 1
    pupils = {}
    for d, obj in enumerate(new.desires):
        r = old.models[d]
        if r != NONE and obj != old.desires[d] and new.desires[r] == obj:
            pupils.setdefault(r, d)  # increasing original ID
    for r, d in pupils.items():
        new.models[r] = d
        locks[r] = WINDOW
    return bool(pupils), blocked


def step(world, old, draws, mechanism, memory, x, pause):
    """Mask only the two proposal draws for denied pairs, before E2 resolution."""
    if mechanism not in MECHANISMS:
        raise ValueError("unknown mechanism")
    rank = prestige(world, old.models)
    filtered = draws.copy()
    eligible = proposal = former = remembered = False
    for d, obj in enumerate(old.desires):
        if obj == NONE:
            continue
        r = world.holders[obj]
        # advance(require_shared=True) already skips every such pair.
        if (r in (NONE, d) or old.desires[r] != obj
                or abs(rank[d] - rank[r]) > RULES.tau):
            continue
        linked = old.models[d] == r
        if mechanism == "O":
            allowed = memory.source[d] == r
        elif mechanism == "R":
            allowed = linked or (d, r, obj) in memory.rivals
        else:
            allowed = linked
        if not allowed or (pause and obj == x):
            # The gate in rivalry() is strictly below eta. No new draw is consumed.
            filtered[d] = draws[d][:3] + [RULES.eta]*2 + draws[d][5:]
            continue
        proposed = draws[d][3] < RULES.eta or draws[d][4] < RULES.eta
        if obj == x:
            eligible = True
            proposal |= proposed
        if mechanism == "O":
            former |= not linked
        if mechanism == "R":
            remembered |= not linked
            if proposed:
                memory.rivals.add((d, r, obj))

    new = advance(world, old, RULES, filtered, require_shared=True)
    response = blocked = False
    if mechanism == "O":
        remember(memory.source, old, new)
    elif mechanism == "R":
        memory.rivals = {(d, r, obj) for d, r, obj in memory.rivals
                         if new.desires[d] == obj == new.desires[r]}
    elif mechanism == "D":
        response, blocked = feedback(old, new, memory.locks)
    return new, (eligible, proposal, former, remembered, response, blocked)


def path(world, state, source, x, mechanism, variant, draws):
    memory = Memory.fresh(source)
    ballots = [state.targets]
    diag = dict.fromkeys(ONSET + ACTIVATION)
    window = WINDOWS[variant]
    for t, d in enumerate(draws, 1):
        state, flags = step(world, state, d, mechanism, memory, x, t in window)
        ballots.append(state.targets)
        if variant == "base":
            for key, active in zip(("eligible", "proposal") + ACTIVATION, flags, strict=True):
                if active and diag[key] is None:
                    diag[key] = t
            if diag["ballot"] is None and world.holders[x] in state.targets:
                diag["ballot"] = t
        if exact(state.targets) is not None:
            break
    return ballots, diag


def follow(live, post, source, plan, rng):
    draws = rng.random((FOLLOW, N, 9)).tolist()
    paths, diagnostics = {}, {}
    for context, a in product(CONTEXTS, ASSIGNMENTS):
        world, state, _ = setup(live, post, plan, a, context, "base")
        for mechanism, variant in product(MECHANISMS, WINDOWS):
            key = f"{context}_{a}_{mechanism}"
            ballots, diag = path(world, state, source, plan["x"], mechanism, variant, draws)
            paths[key+"_"+variant] = ballots
            if variant == "base":
                diagnostics[key] = diag
    return paths, diagnostics


def run(key):
    inputs, world, state, rng = start(*key)
    _, seed, _ = key
    history, fork = [], None
    source = [NONE]*N
    for _ in range(ENTRY):
        old = state
        state = advance(world, old, RULES, rng.random((N, 9)).tolist())
        remember(source, old, state)
        history.append(state.targets)
        v = trigger(state.targets)
        if v is None:
            continue
        h = next((i for i, j in enumerate(state.targets) if i != v and j != v), None)
        if h is not None and state.targets[h] != NONE:
            _, repairs = control_draws(N, seed)
            live, post = remove(world, state, v, repairs[0])
            plan = select(live, post, v, h, state.targets[h], seed)
            paths = diagnostics = None
            if plan["reason"] == "usable":
                paths, diagnostics = follow(live, post, source, plan, rng)
            fork = dict(trigger=state._asdict(), world=live._asdict(), state=post._asdict(),
                        source=source, plan=plan, paths=paths, diagnostics=diagnostics)
        break
    return dict(**inputs, targets=history, fork=fork)
