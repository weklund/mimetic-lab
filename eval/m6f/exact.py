"""Population results, all corner checks and exact observational matches."""

import csv
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

import numpy as np

from .laws import FULL, PANELS, ROWS, UNIT, WORLDS, law, probes, profile, timing


def cross(a, b, c, d):
    return a*b-c*d


def minimum_box(effects, m):
    return [((1-m)*x-m, (1-m)*x+m) for x in effects]


def corners(box):
    values = [cross(*r) for r in product(*box)]
    return min(values), max(values)


def threshold(effects):
    value = cross(*effects)
    if min(effects) < 0 or value <= 0:
        return None
    return value/(value+sum(effects))


def boundary(source, rule, panel, effects):
    t = threshold(effects)
    if t is None:
        return None
    epsilon = Q(1, 1000000)
    low = [corners(minimum_box(effects, m))[0] for m in (t-epsilon, t, t+epsilon)]
    return dict(source=source, rule=rule, panel=panel, threshold=t, below=low[0], at=low[1],
                above=low[2], verified=low[0] > 0 == low[1] > low[2])


def prior():
    path = Path(__file__).resolve().parent.parent/"m6e"
    with (path/"recording.csv").open() as f:
        effects = {r["rule"]: tuple(Q(r[k]) for k in ("J_strong", "T_neutral", "T_strong", "J_neutral"))
                   for r in csv.DictReader(f)}
    bounds = [boundary("M6e", k, "private", e) for k, e in effects.items()]
    with (path/"loss.csv").open() as f:
        rows = list(csv.DictReader(f))
    ok = (len(rows) == 21 and all(corners(minimum_box(effects[r["rule"]], Q(r["loss_pct"])/100))
                                  == (Q(r["minimum"]), Q(r["maximum"])) for r in rows))
    return [r for r in bounds if r is not None], ok


def arm_rows(cells, missing):
    ranges = []
    for i in range(0, len(cells), 2):
        x, y = [Q(int(cells[j, 0]), UNIT) for j in (i, i+1)]
        p, q = [Q(int(missing[j]), UNIT) for j in (i, i+1)]
        observed = y*(1-q)-x*(1-p)
        ranges.append((y-x, observed-p, observed+q))
    return ranges


def costs():
    rows = []
    for label, stage in product(ROWS, (2, 3)):
        cells, loss, shared = law(stage, label)
        ranges = arm_rows(cells, loss)
        if stage == 2:
            ordered = [ranges[k] for k in (7, 4, 5, 6)]
            effect = cross(*(r[0] for r in ordered))
            low, high = corners([r[1:] for r in ordered])
            t = threshold([r[0] for r in ordered])
        else:
            x, y = ranges
            effect = y[0]-x[0]
            low, high = y[1]-x[2], y[2]-x[1]
            t = effect/(effect+2) if effect > 0 else None
        rows.append(dict(row=label, design="timing" if stage == 2 else "audience", shared=shared,
                         effect=effect, minimum=low, maximum=high, common_threshold=t or ""))
    return rows


def tables():
    cells, panels, matches = [], [], []
    boundaries, old_ok = prior()
    for r in WORLDS:
        law_r = timing(r)
        for (panel, task, strong, shown), row in zip(FULL, law_r, strict=True):
            t, o, b = (Q(int(x), UNIT) for x in row)
            cells.append(dict(rule=r, panel=panel, task=task, strong=strong, shown=shown,
                              target=t, other=o, insufficient=b))
        for i, panel in enumerate(PANELS):
            ix = i*12
            sub = law_r[ix:ix+12]
            d = [Q(int(y-x), UNIT) for x, y in zip(sub[::2, 0], sub[1::2, 0], strict=True)]
            effects = d[5], d[2], d[3], d[4]
            panels.append(dict(rule=r, panel=panel, NR=d[0], SR=d[1], NT=d[2], ST=d[3],
                               NJ=d[4], SJ=d[5], C=cross(*effects), JR=d[5]-d[1], TR=d[3]-d[1]))
            check = boundary("M6f", r, panel, effects)
            if check:
                boundaries.append(check)
        values = [Q(int(x), UNIT) for x in probes(r)]
        equal = {key: "".join(x for x in WORLDS if np.array_equal(law_r[:k], timing(x)[:k]))
                 for key, k in (("early", 12), ("closed", 24), ("all_panels", 48))}
        complete = "".join(x for x in equal["all_panels"] if np.array_equal(probes(r), probes(x)))
        matches.append(dict(rule=r, **equal, complete=complete, guess=values[0],
                            recall=values[1], load=values[2], gap=values[1]-values[2]))
    budget = costs()
    c = {(r["rule"], r["panel"]): r["C"] for r in panels}
    m = {r["rule"]: r for r in matches}
    b = {(r["row"], r["design"]): r for r in budget}
    old = {r["rule"]: r["threshold"] for r in boundaries if r["source"] == "M6e"}
    gates = {
        "L878": (c["I","E"] == c["I","L"] == c["A","E"] == Q(48, 10000)
                 and c["A","L"] == 0 and "A" in m["I"]["early"]),
        "L885": (m["I"]["complete"] == "IH" and "D" in m["I"]["closed"]
                 and all(not np.array_equal(timing("I")[k:k+12], timing("D")[k:k+12])
                         for k in (24, 36))),
        "L886": ([r for r in m if m[r]["guess"] > Q(1, 2)] == ["G"]
                 and all(m["D"]["gap"] > m[r]["gap"] for r in m if r != "D")
                 and c["A","L"] == c["D","O"] == 0 and c["A","O"] > 0 and c["D","L"] > 0),
        "L890": np.array_equal(profile("I"), profile("H")),
        "L893": (old_ok and all(r["verified"] for r in boundaries)
                 and old == {"I": Q(2,117), "A": Q(2,117), "P": Q(1,126), "W": Q(1,321)}),
        "L894": (b["base","audience"]["common_threshold"] == Q(1,21)
                 and all(b[k,"timing"]["minimum"] <= 0 <= b[k,"timing"]["maximum"]
                         for k in ("three", "joint")) and b["three","audience"]["minimum"] > 0),
    }
    return {"cells.csv": cells, "contrasts.csv": panels, "matches.csv": matches,
            "thresholds.csv": boundaries, "budgets.csv": budget}, gates
