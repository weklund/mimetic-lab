"""Preregistered E2c endpoints. All follow-up is relative to a first eligible hit."""

from collections import Counter
from math import comb

from eval.e2.model import NONE
from .model import ARMS, BRANCH, ENTRY, FOLLOW, GAMMAS, ROUNDS, RULES, SEEDS, SIZES, keys, start

MARGINS = {"L15": 15, "L16": 20, "L17": 10}
MIN_PAIRS = 40


def tally(votes, n):
    if len(votes) != n or any(type(x) is not int or x == i or not NONE <= x < n
                              for i, x in enumerate(votes)):
        raise ValueError("illegal target vector")
    counts = Counter(votes)
    counts.pop(NONE, None)
    return counts


def unanimous(counts, n):
    return next((v for v, k in counts.items() if k == n - 1), None)


def outcomes(n, history, branch):
    """Reconstruct the two forecasts, the initial spell and all identity changes."""
    if len(history) != ROUNDS:
        raise ValueError("incomplete ordinary horizon")
    forecasts = {}
    hit = victim = None
    later = []
    for t, votes in enumerate(history, 1):
        counts = tally(votes, n)
        if hit is not None:
            if t <= hit + FOLLOW:
                later.append(unanimous(counts, n))
            continue
        if t > ENTRY or not counts:
            continue
        if len(forecasts) < 2:
            high = max(counts.values())
            leaders = [v for v, k in counts.items() if k == high]
            choice = (t, min(leaders), len(leaders) > 1)
            forecasts.setdefault("onset", choice)
            if 5 * high >= n - 1:
                forecasts.setdefault("early", choice)
        victim = unanimous(counts, n)
        if victim is not None:
            hit = t

    if len(branch) != (0 if hit is None else BRANCH):
        raise ValueError("branch does not match the first-hit window")
    row = dict(hit=hit, victim=victim)
    for name in ("onset", "early"):
        time, target, tie = forecasts.get(name, (None, None, None))
        eligible = hit is not None and time < hit
        row[name + "_round"] = time
        row[name + "_target"] = target
        row[name + "_tie"] = tie
        row[name + "_correct"] = target == victim if eligible else None

    # A miss has no follow-up. Use null rather than counting it as stability.
    row.update(first_break=None, return_after_break=None, replacement=None,
               same_at_100=None, no_further_hit=None, no_decay_5=None)
    for k in (1, 5, 20, 100):
        row[f"survive_{k}"] = None
    if hit is None:
        return row

    alternative = [unanimous(tally(votes, n), n) for votes in branch]
    row["no_decay_5"] = all(v == victim for v in alternative)
    row["first_break"] = gap = next(
        (d for d, v in enumerate(later, 1) if v != victim), None)
    row["return_after_break"] = gap is not None and victim in later[gap:]
    row["replacement"] = any(v not in (None, victim) for v in later)
    row["same_at_100"] = later[-1] == victim
    row["no_further_hit"] = all(v is None for v in later)
    for k in (1, 5, 20, 100):
        row[f"survive_{k}"] = gap is None or gap > k
    return row


def measure(record):
    n, seed, arm = (record[k] for k in ("n", "seed", "arm"))
    expected, *_ = start(n, seed, arm)
    if {k: v for k, v in record.items() if k not in ("targets", "without_decay")} != expected:
        raise ValueError("inputs differ from registration")
    return dict(n=n, seed=seed, arm=arm,
                **outcomes(n, record["targets"], record["without_decay"]))


def cell(n, arm, rows):
    hits = [r for r in rows if r["hit"] is not None]
    counts = dict(n=n, arm=arm, runs=len(rows), hits=len(hits), misses=len(rows)-len(hits))
    for name in ("onset", "early"):
        valid = [r for r in hits if r[name + "_correct"] is not None]
        correct = sum(r[name + "_correct"] for r in valid)
        counts[name] = dict(eligible=len(valid), tied=sum(r[name + "_tie"] for r in valid),
                            simultaneous=len(hits)-len(valid), correct=correct,
                            accuracy=correct/len(valid) if valid else None,
                            yield_per_start=correct/len(rows))
    counts["breaks"] = sum(r["first_break"] is not None for r in hits)
    for label in ("survive_1", "survive_5", "survive_20", "survive_100", "no_decay_5",
                  "return_after_break", "replacement", "same_at_100", "no_further_hit"):
        counts[label] = sum(r[label] for r in hits)
    return counts


def compare(claim, n, stratum, pairs):
    """Pairs in direction of predicted advantage. L17 compares replacement rates
    as linear minus squared, so a win is a replacement only under linear copying.
    """
    scored = [(a, b) for a, b in pairs if a is not None and b is not None]
    m = len(scored)
    wins = sum(a and not b for a, b in scored)
    losses = sum(b and not a for a, b in scored)
    discordant = wins + losses
    num = sum(comb(discordant, k) for k in range(wins, discordant + 1))
    den = 2 ** discordant
    material = 100 * (wins - losses) >= MARGINS[claim] * m if m else False
    directional = 320 * num <= den
    return dict(claim=claim, n=n, stratum=stratum, pairs=m,
                first=sum(a for a, _ in scored), second=sum(b for _, b in scored),
                wins=wins, ties=m-wins-losses, losses=losses,
                difference_pp=100*(wins-losses)/m if m else None, p=num/den,
                material=material, directional=directional,
                passed=material and directional if m >= MIN_PAIRS else None)


def verdict(checks):
    if any(c["passed"] is None for c in checks):
        return "inconclusive"
    return "reproduced" if all(c["passed"] for c in checks) else "refuted"


def summarize(records):
    grid = {}
    for record in records:
        key = tuple(record[k] for k in ("n", "seed", "arm"))
        if key in grid:
            raise ValueError(f"duplicate trajectory {key}")
        grid[key] = measure(record)
    if grid.keys() != set(keys()):
        raise ValueError("incomplete E2c grid")

    cells, checks, descriptive = [], [], []
    for n in SIZES:
        arms = {a: [grid[n, s, a] for s in SEEDS] for a in ARMS}
        cells.extend(cell(n, a, rows) for a, rows in arms.items())
        for g in GAMMAS:
            zipped = list(zip(arms[f"shared_{g}"], arms[f"possession_{g}"]))
            checks.append(compare("L15", n, f"gamma_{g}",
                                  [(a["early_correct"], b["early_correct"]) for a, b in zipped]))
            both = [(a, b) for a, b in zipped if a["hit"] and b["hit"]]
            descriptive.append(dict(n=n, gamma=g, pairs=len(both),
                                    shared=sum(a["replacement"] for a, b in both),
                                    possession=sum(b["replacement"] for a, b in both)))
        for arm, rows in arms.items():
            checks.append(compare("L16", n, arm,
                                  [(r["no_decay_5"], r["survive_5"]) for r in rows]))
        for rule in RULES:
            pairs = zip(arms[rule + "_1"], arms[rule + "_2"])
            checks.append(compare("L17", n, rule,
                                  [(a["replacement"], b["replacement"]) for a, b in pairs]))
    decisions = {c: verdict([x for x in checks if x["claim"] == c]) for c in MARGINS}
    return (dict(schema="mimetic-lab.e2c.v1", registration="d26e0b4", is_official=False,
                 trials=len(grid), rounds=ROUNDS, branches=sum(c["hits"] for c in cells),
                 verdicts=decisions, checks=checks, cells=cells,
                 descriptive_replacement_by_rule=descriptive),
            [grid[key] for key in keys()])
