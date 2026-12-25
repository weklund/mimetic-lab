"""Score complete post-decay trajectories under registration 0792079."""

from collections import Counter
from math import comb
from statistics import median

from eval.e2.model import NONE
from .model import ARMS, ROUNDS, SCORED, SEEDS, SIZES, inputs, keys, start


def trajectory(n, history):
    """Use one-based observation times and keep the first leader fixed."""
    if len(history) != ROUNDS:
        raise ValueError("incomplete horizon")
    onset = hit = victim = anchor = leader = None
    for t, votes in enumerate(history, 1):
        if len(votes) != n or any(type(x) is not int or x == i or not NONE <= x < n
                                  for i, x in enumerate(votes)):
            raise ValueError("illegal target vector")
        if hit is not None or votes.count(NONE) == n:
            continue
        if onset is None:
            onset = t
        if anchor is None:
            counts = Counter(votes)
            counts.pop(NONE, None)
            high = max(counts.values())
            if 5 * high >= n - 1:
                anchor = t
                leader = min(v for v, c in counts.items() if c == high)
        # Any unanimous victim must be named by actor 0 or actor 1.
        for v in votes[:2]:
            if v != NONE and votes.count(v) == n - 1:
                hit, victim = t, v
                break

    c0 = c2 = c4 = first = second = None
    available = anchor is not None and anchor + 4 <= ROUNDS
    if available:
        c0, c2, c4 = (history[anchor - 1 + offset].count(leader) for offset in (0, 2, 4))
        first, second = c2 - c0, c4 - c2
    return dict(onset=onset, hit=hit, victim=victim, wait=ROUNDS if hit is None else hit - 1,
                anchor=anchor, leader=leader, window=available, c0=c0, c2=c2, c4=c4,
                gain1=first, gain2=second, accelerates=available and second > first > 0)


def measure(record):
    n, seed, arm = key = tuple(record[k] for k in ("n", "seed", "arm"))
    world, initial, _ = start(*key)
    expected = inputs(*key, world, initial)
    if {k: v for k, v in record.items() if k != "targets"} != expected:
        raise ValueError("unregistered inputs")
    d = initial.desires
    shared = any(d[h] == obj and d.count(obj) > 1 for obj, h in enumerate(world.holders))
    if arm in ("delayed_2", "blocked_2") and any(
            d[h] == obj for obj, h in enumerate(world.holders)):
        raise ValueError("holder intervention failed")
    row = trajectory(n, record["targets"])
    if expected["require_shared"] and not shared:
        if row["onset"] == 1 or (ARMS[arm].alpha == 0 and row["onset"] is not None):
            raise ValueError("hostility without an eligible shared desire")
    return dict(n=n, seed=seed, arm=arm, initial_shared=shared, **row)


def sign_test(wins, losses):
    """Exact one-sided tail. Use integer arithmetic for the 1/160 comparison."""
    m = wins + losses
    numerator = sum(comb(m, i) for i in range(wins, m + 1))
    denominator = 2 ** m
    return numerator / denominator, 160 * numerator <= denominator


def compare(claim, linear, squared):
    if len(linear) != 100 or len(squared) != 100:
        raise ValueError("expected 100 pairs")
    if claim == "L13":
        differences = [x["wait"] - y["wait"] for x, y in zip(linear, squared)]
        baseline = sum(x["wait"] for x in linear)
        saved = sum(differences)
        effect = dict(reduction=saved / baseline if baseline else None)
        material = baseline > 0 and 5 * saved >= baseline
    elif claim == "L14":
        differences = [y["accelerates"] - x["accelerates"] for x, y in zip(linear, squared)]
        effect = dict(extra_per_100=sum(differences))
        material = sum(differences) >= 10
    else:
        raise ValueError("unknown claim")
    wins = sum(x > 0 for x in differences)
    losses = sum(x < 0 for x in differences)
    p, directional = sign_test(wins, losses)
    return dict(claim=claim, wins=wins, ties=100-wins-losses, losses=losses, **effect,
                p=p, material=material, directional=directional, passed=material and directional)


def cell(n, arm, rows):
    hits = [x["hit"] for x in rows if x["hit"] is not None]
    return dict(n=n, arm=arm, trials=len(rows),
                initial_shared=sum(x["initial_shared"] for x in rows),
                hostile=sum(x["onset"] is not None for x in rows), hits=len(hits),
                mean_wait=sum(x["wait"] for x in rows) / len(rows),
                median_hit=median(hits) if hits else None,
                windows=sum(x["window"] for x in rows),
                accelerating=sum(x["accelerates"] for x in rows))


def summarize(records):
    grid = {}
    for record in records:
        key = tuple(record[k] for k in ("n", "seed", "arm"))
        if key in grid:
            raise ValueError(f"duplicate trial {key}")
        grid[key] = measure(record)
    if grid.keys() != set(keys()):
        raise ValueError("incomplete grid")

    cells, checks = [], []
    for n in SIZES:
        arms = {arm: [grid[n, s, arm] for s in SEEDS] for arm in ARMS}
        cells.extend(cell(n, arm, rows) for arm, rows in arms.items())
        for rule in SCORED:
            for claim in ("L13", "L14"):
                check = compare(claim, arms[rule + "_1"], arms[rule + "_2"])
                checks.append(dict(n=n, rule=rule, **check))
    verdict = {name: all(c["passed"] for c in checks if c["claim"] == name)
               for name in ("L13", "L14")}
    return (dict(schema="mimetic-lab.e2b.v1", registration="0792079", is_official=False,
                 trials=len(grid), rounds=ROUNDS, passed=verdict, checks=checks, cells=cells),
            [grid[key] for key in keys()])
