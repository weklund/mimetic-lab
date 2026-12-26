"""Matched interventions after one removal, with ownership assigned both ways."""

from collections import Counter
from dataclasses import asdict
from itertools import combinations

from eval.e2.model import NONE, advance, initialize, trigger
from eval.e3.model import ARMS as SETTINGS, ENTRY, FOLLOW, control_draws, remove
from eval.e3d.model import N, PRIMARY, exact, stream

ARMS = {PRIMARY: SETTINGS[PRIMARY]}
RULES = ARMS[PRIMARY]
SEEDS = range(11000, 14200)
CONTEXTS = ("keep", "erase")
ASSIGNMENTS = ("A", "B")
WINDOW, DIAGNOSTIC = 5, 20


def keys():
    return ((N, seed, PRIMARY) for seed in SEEDS)


def start(n, seed, arm):
    if (type(n) is not int or n != N or type(seed) is not int
            or seed not in SEEDS or arm != PRIMARY):
        raise ValueError("outside the E3e grid")
    world, state, rng = initialize(n, seed, False)
    inputs = dict(n=n, seed=seed, arm=arm, rules=asdict(RULES), graph=world.neighbors,
                  holders=world.holders, initial=state._asdict())
    return inputs, world, state, rng


def rewire(graph, src, dst, pair):
    """Replace two edges without modifying the original graph."""
    adj = [set(g) for g in graph]
    for m in pair:
        adj[src].remove(m)
        adj[m].remove(src)
        adj[dst].add(m)
        adj[m].add(dst)
    return [sorted(g) for g in adj]


def transfer(graph, models, order, src, dst):
    possible = [m for m in order if m in graph[src] and m != dst and m not in graph[dst]
                and models[m] != src and models[src] != m]
    for pair in combinations(possible, 2):
        adj = rewire(graph, src, dst, pair)
        seen, queue = {src}, [src]
        while queue:
            for j in adj[queue.pop()]:
                if j not in seen:
                    seen.add(j)
                    queue.append(j)
        if seen == set(order):
            return list(pair)
    return None


def select(world, state, v, h, w, seed):
    order = stream(seed, 3).permutation([i for i in range(N) if i != v]).tolist()
    pool = [i for i in order if i not in (h, w)]
    owns = {owner: obj for obj, owner in enumerate(world.holders) if owner != NONE}
    demand = Counter(state.desires[i] for i in order)
    owners = [i for i in pool if i in owns]
    a = max(owners, key=lambda i: demand[owns[i]], default=None)
    b = next((i for i in owners if not demand[owns[i]]), None)
    c = next((i for i in pool if i not in owns), None)
    if a is None or demand[owns[a]] < 3:
        return dict(order=order, reason="no_X")
    if b is None or c is None:
        return dict(order=order, reason="no_Y" if b is None else "no_c")
    x, y = owns[a], owns[b]
    seekers = [i for i in order if state.desires[i] == x]
    graph = world.neighbors
    edges = [transfer(graph, state.models, order, i, j) for i, j in ((a, b), (b, a))]
    panels = [[m for m in order if m in graph[i]][:2] for i in (a, b)]
    return dict(order=order, reason="usable", a=a, b=b, c=c, x=x, y=y,
                seekers=seekers, edges=edges, panels=panels)


def variants(plan):
    yield from ("base", "bare", "split", "pause")
    if all(plan["edges"]):
        yield from ("thin", "thick")
    if all(len(panel) == 2 for panel in plan["panels"]):
        yield "protect"


def owners(plan, assignment):
    a, b = plan["a"], plan["b"]
    return (a, b) if assignment == "A" else (b, a)


def setup(live, post, plan, assignment, context, variant):
    i, j = owners(plan, assignment)
    x, y, c = plan["x"], plan["y"], plan["c"]
    graph = live.neighbors
    holders, bonus = live.holders.copy(), live.bonus.copy()
    holders[x], holders[y] = i, j
    desires = post.desires.copy()
    panel = []
    if variant == "bare":
        holders[y] = c
        bonus[j], bonus[c] = 0, 1
    elif variant == "split":
        seekers = plan["seekers"]
        for m in seekers[:len(seekers)//2]:
            desires[m] = y
    elif variant in ("thin", "thick"):
        src, dst = (i, j) if variant == "thin" else (j, i)
        pair = plan["edges"][int(src == plan["b"])]
        graph = rewire(graph, src, dst, pair)
    elif variant == "protect":
        panel = plan["panels"][int(i == plan["b"])]
    elif variant == "relabel":
        holders[x], holders[y] = j, i
        desires = [{x: y, y: x}.get(obj, obj) for obj in desires]
    elif variant not in ("base", "pause"):
        raise ValueError("unknown intervention")
    world = live._replace(neighbors=graph, holders=holders, bonus=bonus)
    votes = post.targets.copy() if context == "keep" else [NONE]*N
    state = post._replace(desires=desires, targets=votes)
    return world, state, panel


def path(live, post, plan, assignment, context, variant, draws):
    world, state, panel = setup(live, post, plan, assignment, context, variant)
    i, _ = owners(plan, assignment)
    early = world
    if variant == "pause":
        # Only rivalry reads holders in advance(). Prestige reads the unchanged bonus.
        mask = world.holders.copy()
        mask[plan["x"]] = NONE
        early = world._replace(holders=mask)
    ballots = [state.targets]
    reached = False
    for t, d in enumerate(draws, 1):
        state = advance(early if t <= WINDOW else world, state, RULES, d)
        if panel and t <= WINDOW:
            for m in panel:
                if state.targets[m] == i:
                    state.targets[m] = NONE
        ballots.append(state.targets)
        reached = reached or exact(state.targets) is not None
        if reached and t >= DIAGNOSTIC:
            break
    return ballots


def follow(live, post, plan, rng):
    draws = rng.random((FOLLOW, N, 9)).tolist()
    paths = {}
    for context in CONTEXTS:
        for assignment in ASSIGNMENTS:
            for variant in variants(plan):
                key = f"{context}_{assignment}_{variant}"
                paths[key] = path(live, post, plan, assignment, context, variant, draws)
        control = path(live, post, plan, "A", context, "relabel", draws)
        if control != paths[f"{context}_A_base"]:
            raise ValueError("label exchange changed ballots")
        paths[f"{context}_A_relabel"] = control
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
