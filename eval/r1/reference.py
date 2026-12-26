"""Compare R1 against the original modules on all prescribed reference seeds."""

from collections import Counter

from eval.e2 import model as e2
from eval.e3 import model as e3
from eval.e3c import model as e3c
from eval.e3e import model as e3e
from eval.e3h import model as e3h
from .experiment import START, trial


def check(seed):
    traces = {}
    row = trial(("reference", seed), traces)
    n = 40
    comparisons = Counter()

    def require(test, where):
        if not test:
            raise ValueError(f"reference mismatch at {seed} in {where}")

    def compare(name, ballots):
        observed = traces[name]
        require(observed == ballots[:len(observed)], name)
        # Early stopping must occur on the first exact target.
        if name not in ("selected", "random", "clear"):
            exact = e2.exact_target if name in ("linear", "squared") else e3e.exact
            first = next((t for t, votes in enumerate(ballots[1:], 1)
                          if exact(votes) is not None), len(ballots)-1)
            require(first == len(observed)-1, name+" stop")
        else:
            require(len(observed) == len(ballots) == 101, name+" length")
        comparisons[name] += 1
        comparisons["updates"] += len(observed)-1

    world, initial, rng = e2.initialize(n, seed, False)
    draws = rng.random((700, n, 9)).tolist()
    entry = None
    for gamma, name in enumerate(("linear", "squared"), 1):
        old = initial
        rules = e2.Rules(gamma=gamma)
        ballots = [old.targets]
        for t in range(1, 601):
            old = e2.advance(world, old, rules, draws[t-1])
            ballots.append(old.targets)
            v = e2.trigger(old.targets)
            if gamma == 2 and v is not None and entry is None:
                entry = (t, v, old)
            if e2.exact_target(old.targets) is not None:
                break
        compare(name, ballots)
    if entry is None:
        require(row["entry"] == "miss", "miss")
        return comparisons
    t, v, at = entry
    require((t, v, at) == (row["trigger"], row["removed"], traces["at"]), "entry")
    random_id, repairs = e3.control_draws(n, seed)
    live, post = e3.remove(world, at, v, repairs[0])
    require((random_id, live, post) == (row["random"], traces["live"], traces["post"]), "repair")
    future = draws[t:t+100]

    def ordinary(name, pop, state):
        votes = [state.targets]
        for d in future:
            state = e2.advance(pop, state, rules, d)
            votes.append(state.targets)
        compare(name, votes)

    ordinary("selected", live, post)
    ordinary("random", *e3.remove(world, at, random_id, repairs[0]))
    ordinary("clear", world, at._replace(targets=e3.clear(at.targets, v)))
    h = next((i for i, j in enumerate(at.targets) if i != v and j != v), None)
    if h is None or at.targets[h] < 0:
        require(row["entry"] == ("exact" if h is None else "abstention"), "holdout")
        return comparisons
    w = at.targets[h]
    candidates = e3c.candidates(seed, v, h, w)
    require([h, w, candidates] == [row["h"], row["w"], row["candidates"]], "nominees")
    branches = e3c.redirect(live, post, h, *candidates)
    for name in ("name_a", "name_b"):
        ordinary(name, *branches[name])
    plan = e3e.select(live, post, v, h, w, seed)
    require(plan["reason"] == row["selection"], "coverage")
    if plan["reason"] != "usable":
        return comparisons
    require([plan[k] for k in ("a", "b", "x", "y")] == row["assignment"], "holdings")
    for c in e3e.CONTEXTS:
        for a in e3e.ASSIGNMENTS:
            compare(c+"_"+a, e3e.path(live, post, plan, a, c, "base", future))
    more = list(zip(future, e3h.stream(seed, 4).random((100, n, n)),
                    e3h.stream(seed, 5).random((100, n)), strict=True))
    for g in ("I", "D"):
        result, _ = e3h.path(live, post._replace(targets=[-1]*n), plan["x"], "withdraw", g, more)
        compare(g, result["ballots"])
    return comparisons


def verify():
    totals = Counter()
    for seed in range(START, START+64):
        totals.update(check(seed))
    if len(totals) != 14:  # 13 paths and the update count
        raise ValueError("incomplete branch coverage")
    return totals


if __name__ == "__main__":
    print(verify())
