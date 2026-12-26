"""E3h. Object withdrawal, enduring rivalry, direct retaliation, invitation and sanction."""

from dataclasses import asdict, dataclass, field

from eval.e2.model import NONE, advance, initialize, prestige, trigger
from eval.e3.model import ENTRY, FOLLOW, control_draws, remove
from eval.e3d.model import N, PRIMARY, exact, stream
from eval.e3e.model import ARMS, CONTEXTS, RULES, WINDOW, select

SEEDS = range(23000, 26200)
CONDITIONS = {"retain": "ABCDI", "withdraw": "ABCDIK"}
EVENTS = ("ordinary", "historical", "x_after", "retaliation", "invitation", "threat", "sanction")


def keys():
    return ((N, seed, PRIMARY) for seed in SEEDS)


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or seed not in SEEDS or arm != PRIMARY):
        raise ValueError("outside the E3h grid")
    world, state, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(RULES), graph=world.neighbors,
                  holders=world.holders, initial=state._asdict())
    return inputs, world, state, rng


@dataclass
class Memory:
    ordinary: set = field(default_factory=set)  # (desirer, holder, object)
    history: dict = field(default_factory=dict)  # unordered pair -> objects
    pending: set = field(default_factory=set)  # (teacher, pupil), next update only


def withdraw(world, x, mechanism, memory):
    holders = world.holders.copy()
    holders[x] = NONE
    memory.ordinary = {event for event in memory.ordinary if event[2] != x}
    if mechanism == "K":
        memory.history = {pair: objects - {x} for pair, objects in memory.history.items()
                          if objects - {x}}
    return world._replace(holders=holders)


def ordinary(world, old, draws, ranks, memory):
    """E3g R. Disable only denied contests and record raw proposals before resolution."""
    eligible = set()
    proposed = []
    for d, obj in enumerate(old.desires):
        if obj == NONE:
            continue
        r = world.holders[obj]
        if (r in (NONE, d) or old.desires[r] != obj
                or abs(ranks[d] - ranks[r]) > RULES.tau):
            continue  # the shared E2 transition already excludes these
        event = d, r, obj
        if old.models[d] != r and event not in memory.ordinary:
            draws[d] = draws[d][:3] + [RULES.eta]*2 + draws[d][5:]
            continue
        eligible.add((min(d, r), max(d, r)))
        for u in draws[d][3:5]:
            if u < RULES.eta:
                proposed.append(event)
    return eligible, proposed


def step(world, old, mechanism, memory, x, ordinary_draws, extra, invitations):
    """All opportunities read old state. Draws have stable original ID indices."""
    if mechanism not in CONDITIONS["withdraw"]:
        raise ValueError("unknown mechanism")
    draws = ordinary_draws.copy()
    ranks = prestige(world, old.models)
    eligible, proposed = ordinary(world, old, draws, ranks, memory)
    events = dict.fromkeys(EVENTS, 0)
    events["ordinary"] = len(proposed)
    additional = set()
    invited = []
    if mechanism in ("B", "K"):
        for pair, objects in memory.history.items():
            u, v = pair
            if pair in eligible or abs(ranks[u]-ranks[v]) > RULES.tau:
                continue
            for speaker, target in ((u, v), (v, u)):
                if extra[speaker][target] < RULES.eta:
                    additional.add((speaker, target))
                    events["x_after"] += x in objects and world.holders[x] == NONE
        events["historical"] = len(additional)
        for d, r, obj in proposed:
            memory.history.setdefault((min(d, r), max(d, r)), set()).add(obj)
    elif mechanism == "C":
        for accuser, target in enumerate(old.targets):
            if target != NONE and extra[target][accuser] < .50:
                additional.add((target, accuser))
        events["retaliation"] = len(additional)
    elif mechanism in ("D", "I"):
        if mechanism == "D":
            additional = {(r, d) for r, d in memory.pending if extra[r][d] < .50}
            events["sanction"] = len(additional)
        for d, r in enumerate(old.models):
            if r == NONE:
                continue
            obj = old.desires[r]
            if (obj != NONE and obj != old.desires[d] and world.holders[obj] != NONE
                    and invitations[d] < .25):
                invited.append((r, d, obj))
                draws[d] = draws[d][:2] + [0.] + draws[d][3:]
        events["invitation"] = len(invited)

    new = advance(world, old, RULES, draws, require_shared=True, extra_proposals=additional)
    memory.ordinary.update(proposed)
    memory.ordinary = {(d, r, obj) for d, r, obj in memory.ordinary
                       if new.desires[d] == obj == new.desires[r]}
    memory.pending.clear()
    if invited:
        after = prestige(world, new.models)
        for r, d, obj in invited:
            if new.desires[d] != obj:
                raise ValueError("invited pupil failed to adopt")
            if new.desires[r] == obj and after[d] >= after[r]:
                events["threat"] += 1
                if mechanism == "D":
                    memory.pending.add((r, d))
    return new, events


def path(world, state, x, condition, mechanism, draws):
    if mechanism not in CONDITIONS[condition]:
        raise ValueError("unregistered branch")
    memory = Memory()
    ballots = [state.targets]
    counts = dict.fromkeys(EVENTS, 0)
    traces = []
    for t, (d, extra, invitations) in enumerate(draws, 1):
        if condition == "withdraw" and t == WINDOW+1:
            world = withdraw(world, x, mechanism, memory)
        state, events = step(world, state, mechanism, memory, x, d, extra, invitations)
        ballots.append(state.targets)
        for k in counts:
            counts[k] += events[k]
        if mechanism in ("D", "I"):
            traces.append((state.desires, state.models))
        if exact(state.targets) is not None:
            break
    return dict(ballots=ballots, counts=counts), traces


def follow(world, post, x, seed, rng):
    draws = list(zip(rng.random((FOLLOW, N, 9)).tolist(),
                     stream(seed, 4).random((FOLLOW, N, N)),
                     stream(seed, 5).random((FOLLOW, N)), strict=True))
    paths = {}
    for context in CONTEXTS:
        state = post if context == "keep" else post._replace(targets=[NONE]*N)
        for condition, mechanisms in CONDITIONS.items():
            traces = {}
            for mechanism in mechanisms:
                key = f"{context}_{condition}_{mechanism}"
                paths[key], traces[mechanism] = path(world, state, x, condition, mechanism, draws)
            if any(a != b for a, b in zip(traces["D"], traces["I"])):
                raise ValueError("sanctions changed models or desires")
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
            paths = follow(live, post, plan["x"], seed, rng) if plan["reason"] == "usable" else None
            fork = dict(trigger=state._asdict(), world=live._asdict(), state=post._asdict(),
                        plan=plan, paths=paths)
        break
    return dict(**inputs, targets=history, fork=fork)
