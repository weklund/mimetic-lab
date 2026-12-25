"""Score only a complete E2 grid. These are lab results, not Black verdicts."""

from collections import Counter
from dataclasses import asdict
from statistics import median

from .model import ARMS, HORIZON, NONE, SEEDS, SIZES, State, features, initialize


def validate(trial):
    """Reconstruct the endpoint and first observed hostility from all votes."""
    n, seed, arm = (trial[k] for k in ("n", "seed", "arm"))
    rules = ARMS[arm]
    world, initial, _ = initialize(n, seed, rules.seeded)
    if (trial["rules"] != asdict(rules) or trial["graph"] != world.neighbors
            or trial["holders"] != world.holders or trial["initial"] != initial._asdict()):
        raise ValueError("inputs differ from registration")
    history = trial["targets"]
    if not 1 <= len(history) <= HORIZON:
        raise ValueError("invalid horizon")
    onset = 0 if rules.seeded else None
    first = set(initial.targets) - {NONE}
    victim = hit = None
    for t, row in enumerate(history, 1):
        if len(row) != n or any(type(x) is not int or not NONE <= x < n or x == i
                                for i, x in enumerate(row)):
            raise ValueError("illegal vote")
        counts = Counter(x for x in row if x != NONE)
        if counts and onset is None:
            onset, first = t, set(counts)
        for v, k in counts.items():
            if k / (n - 1) >= min(.95, (n - 1) / n):
                if t != len(history):
                    raise ValueError("continued after first trigger")
                victim = v
                if all(i == v or x == v for i, x in enumerate(row)):
                    hit = t
    if victim is None and len(history) != HORIZON:
        raise ValueError("incomplete trial")
    if arm == "no_rivalry" and onset is not None:
        raise ValueError("hostility without a source")
    if (onset, victim, hit) != (trial["onset"], trial["trigger_victim"], trial["hit_round"]):
        raise ValueError("recorded endpoint disagrees with votes")
    end = State(trial["final_models"], trial["final_desires"], history[-1])
    if (len(end.models) != n or len(end.desires) != n or
            any(x not in world.neighbors[i] for i, x in enumerate(end.models)) or
            any(x not in range(n // 2) for x in end.desires)):
        raise ValueError("illegal final model or desire")
    info = None if victim is None else features(world, end, victim, first)
    if info != trial["victim_features"]:
        raise ValueError("inconsistent victim features")


def decision(hits):
    """No rounding or pooling. A missing cell cannot yield a verdict."""
    checks = []
    for n in (5, 10, 20):
        for arm in ("full", "no_mediation", "linear"):
            count = hits[n, arm]
            if type(count) is not int or not 0 <= count <= 20:
                raise ValueError("invalid hit count")
            checks.append(dict(n=n, arm=arm, hits=count,
                               passed=count >= 11 if arm == "full" else count <= 1))
    return dict(passed=all(c["passed"] for c in checks), checks=checks)


def middle(xs):
    return median(xs) if xs else None


def summarize(trials):
    expected = {(n, arm, seed) for n in SIZES for arm in ARMS for seed in SEEDS}
    grid = {}
    for trial in trials:
        key = trial["n"], trial["arm"], trial["seed"]
        if key not in expected or key in grid:
            raise ValueError(f"unexpected or duplicate trial {key}")
        validate(trial)
        grid[key] = {k: trial[k] for k in ("onset", "hit_round", "victim_features")}
    if set(grid) != expected:
        raise ValueError(f"incomplete grid, missing {len(expected - grid.keys())} trials")

    cells, hits = [], {}
    for n in SIZES:
        full = {s for s in SEEDS if grid[n, "full", s]["hit_round"] is not None}
        for arm in ARMS:
            rows = [grid[n, arm, s] for s in SEEDS]
            positive = {s for s in SEEDS if grid[n, arm, s]["hit_round"] is not None}
            hits[n, arm] = len(positive)
            times = [x["hit_round"] for x in rows if x["hit_round"] is not None]
            starts = [x["onset"] for x in rows if x["onset"] is not None]
            info = [x["victim_features"] for x in rows if x["victim_features"] is not None]
            cells.append(dict(n=n, arm=arm, trials=len(rows), hostile=len(starts),
                              median_onset=middle(starts), hits=len(times),
                              median_hit_round=middle(times), triggers=len(info),
                              full_only=len(full - positive), control_only=len(positive - full),
                              both=len(full & positive), neither=len(SEEDS) - len(full | positive),
                              median_degree=middle([x["degree"] for x in info]),
                              median_followers=middle([x["followers"] for x in info]),
                              median_prestige_rank=middle([x["prestige_rank"] for x in info]),
                              contested=sum(x["contested"] for x in info),
                              initially_targeted=sum(x["initially_targeted"] for x in info)))
    return dict(schema="mimetic-lab.e2.v1", is_official=False,
                trials=len(grid), l2=decision(hits), cells=cells)
