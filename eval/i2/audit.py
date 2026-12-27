"""Fresh ballot simulations and independent aggregation checks. No tuning."""

import numpy as np

from eval.c3m.model import assignments
from eval.c3o.model import lookup
from eval.c3p.model import evolve

from .exact import N, PATHS, RULES, cutoff, probability, require
from .transfer import ARMS, DESIGNS, RESPONSES, ROUTES

BUNDLES, WORLDS = 16384, 32768
ROOT = 96240


def stream(stage, *indices):
    seed = np.random.SeedSequence([ROOT, stage, *indices])
    return np.random.Generator(np.random.PCG64(seed))


def triples(rule, rng, shape, randomize):
    def draw():
        return rng.random(shape)

    display = draw() < .5 if randomize else np.zeros(shape, dtype=bool)
    if rule in "CW":
        rate = 1/3 if rule == "C" else 1/6
        first = draw() < .5
        second = np.where(draw() < rate, first, draw() < .5)
        third = np.where(draw() < rate, np.where(display, first, second), draw() < .5)
    elif rule == "J":
        p = np.where(draw() < 7/9, draw(), .5)
        first, second, third = (draw() < p for _ in range(3))
    elif rule in "HS":
        signal = draw() < .5
        expert = rng.integers(3, size=shape) if rule == "S" else 1
        first, second, third = (signal ^ ((expert != j) & (draw() >= 2/3))
                                for j in range(3))
    elif rule == "D":
        first = draw() < .5
        second = first ^ (draw() >= 2/3)
        third = second ^ (draw() >= 2/3)
    else:
        raise ValueError(rule)
    return first, second, third, np.where(display, first, second)


def classify(a, b, c, tie_coin):
    """Only chronological public ballots and tie coins reach this decision."""
    adjacent = (a != c).sum(axis=1)
    alternating = ((a == c) & (a != b)).sum(axis=1)
    log_lr = adjacent*np.log(6/5)+alternating*np.log(3/5)
    forced = (log_lr > 0) | ((log_lr == 0) & tie_coin)
    call_c, call_j = log_lr >= np.log(19), log_lr <= -np.log(19)
    return np.array([forced.sum(), call_c.sum(), call_j.sum(), (~(call_c | call_j)).sum()])


def triple_counts(rule):
    rng = stream(0, RULES.index(rule))
    probe_rng = stream(1, RULES.index(rule))
    totals = np.zeros(4, dtype=np.int64)
    paths = np.zeros(8, dtype=np.int64)
    rejected = 0
    cut = np.array([cutoff(m) for m in range(N+1)])
    for _ in range(BUNDLES//256):
        a, b, c, _ = triples(rule, rng, (256, 256), False)
        totals += classify(a, b, c, rng.random(256) < .5)
        paths += np.bincount((4*a+2*b+c).ravel(), minlength=8)
        a, b, c, display = triples(rule, probe_rng, (256, N), True)
        m = (a != b).sum(axis=1)
        k = ((a != b) & (c == display)).sum(axis=1)
        rejected += int((k >= cut[m]).sum())
    return paths, totals, rejected


def history(rule, route, arm, rng):
    """Independently simulate the C3p clock. The integrated kernel is never sampled."""
    signs = np.where(rng.random((156, WORLDS)) < 2/3, 1, -1).astype("i1")
    signs[1::2] *= -1
    dates = np.array([6, 18, 6, 18]) + 6*rng.integers(2, size=(WORLDS, 4))
    plan = assignments(arm, dates)
    original = np.ones((12, WORLDS), dtype="i1")
    for g in (0, 1):
        original[10+g] = plan[0, g][0]
    tape = evolve(original, 1, 78, route, (signs, rng.random(signs.shape), dates),
                  lookup(rule), plan)
    paired = tape.reshape(-1, 2, WORLDS)
    background = sum(paired[-age, 0 if bit == "1" else 1]
                     for age, bit in zip((2, 4, 5), route[1:], strict=True))
    return paired[-1], background


def forward(rule, route, arm, ids):
    pair, background = history(rule, route, arm, stream(2, *ids))
    plus, nonblank = lookup(rule)
    for j, design in enumerate(DESIGNS):
        rng = stream(3, *ids, j)
        natural = design == "natural"
        eligible = pair[0]*pair[1] == -1 if natural else np.ones(WORLDS, dtype=bool)

        def sign():
            if natural:
                return np.where(rng.random(WORLDS) < .5, pair[0], pair[1])
            return np.where(rng.random(WORLDS) < .5, 1, -1)

        scored = sign()
        for label, seen in (("power", scored), ("sham", sign())):
            if natural:
                seen = np.where(eligible, seen, pair[1-int(route[0])])
            index = background+seen+4+9*(rng.random(WORLDS) >= 2/3)
            u = rng.random(WORLDS)
            ballot = np.where(u < plus[index], 1, np.where(u < nonblank[index], -1, 0))
            yield j, design, label, [int(eligible.sum()), int((eligible & (ballot == scored)).sum()),
                                     int((eligible & (ballot == -scored)).sum())]


def category_rejections(rng, info, q):
    matches, misses, _ = rng.multinomial(N, [info*q, info*(1-q), 1-info], BUNDLES).T
    cut = np.array([cutoff(m) for m in range(N+1)])
    return int((matches >= cut[matches+misses]).sum())


def audit(curves, probes, cells):
    """Archive integer counts. Stop on any discrepancy beyond the fixed tolerance."""
    logs = {}
    gaps = []

    def record(name, obs, expected, n):
        require(name not in logs, name)
        logs[name] = list(map(int, obs))
        for count, p in zip(obs, expected, strict=True):
            gap = abs(int(count)/n-float(p))
            require(gap <= .025, (name, count, n, p, gap))
            gaps.append(gap)

    for rule in RULES:
        paths, totals, rejected = triple_counts(rule)
        record(rule+"/paths", paths, [probability(rule, x) for x in PATHS], BUNDLES*256)
        record(rule+"/classification", totals, curves[rule][256], BUNDLES)
        record(rule+"/probe", [rejected], [probes[rule][N]], BUNDLES)
    for rule in RESPONSES:
        for route in ROUTES:
            for arm in ARMS:
                ids = (RESPONSES.index(rule), ROUTES.index(route), ARMS.index(arm))
                for j, design, label, obs in forward(rule, route, arm, ids):
                    key = (rule, route, arm, design)
                    name = "/".join((*key, label))
                    row = cells[key]
                    info = row["informative"]
                    q = row["agreement"] if label == "power" else .5
                    record(name+"/world", obs, [row["eligible"], info*q, info*(1-q)], WORLDS)
                    rng = stream(4, *ids, j, int(label == "sham"))
                    count = category_rejections(rng, info, q)
                    record(name+"/bundle", [count], [row[label]], BUNDLES)
    require(len(gaps) == 718, "audit coverage")
    return dict(root=ROOT, worlds=WORLDS, bundles=BUNDLES, comparisons=len(gaps),
                max_gap=round(max(gaps), 9), counts=logs)
