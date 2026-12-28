"""Registered I6 contrasts, decisions and complete archive."""

import csv
import io
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q

from .audit import audit
from .laws import (BUDGET, FIFTH, H, MATCHED, PAIRS, REPEATS, TENTH, Design, algebra,
                   check, correlation, designs, marginal)
from .recovery import ANALYSTS, ROOT, TRIALS, recover

RADIUS = Q(11, 1000)
TESTS = (
    ("pairs estimate", Q(9, 10)),
    ("pairs accuracy", Q(4, 5)),
    ("five accuracy", Q(4, 5)),
    ("shared accuracy", Q(3, 4)),
    ("false nine minus one", Q(15, 100)),
    ("false matched error", Q(15, 100)),
    ("false independent minus shared", Q(15, 100)),
    ("singles minus pairs", Q(3, 100)),
    ("audited minus better unaudited", Q(3, 100)),
)


def score(value, target, allowance):
    if value-allowance >= target:
        return "reproduced"
    if value+allowance < target:
        return "refuted"
    return "stated"


def simulate(task):
    pair, idx, design = task
    rows = [dict(recover(pair, idx, design, side)) for side in (0, 1)]
    return {(PAIRS[pair][2], design, name): (rows[0][name], rows[1][name])
            for name in ANALYSTS}


def balanced(rows):
    return (rows[0]["force_primary"]+rows[1]["force_copier"])/2


def worst_estimate(rows):
    return min(row["within"] for row in rows)


def metrics(results, arm):
    def get(h, k, e=TENTH, analyst="independent"):
        return results[arm, Design(h, e, k=k), analyst]

    def false(h, k, e=TENTH, analyst="independent"):
        return get(h, k, e, analyst)[0]["call_copier"]

    def budget(h, i):
        return balanced(results[arm, Design(h, TENTH, *BUDGET[i]), "shared"])

    yield worst_estimate(get(0, 2))
    yield balanced(get(0, 2))
    yield balanced(get(0, 5, FIFTH))
    yield balanced(get(TENTH, 5, analyst="shared"))
    yield false(FIFTH, 9)-false(FIFTH, 1)
    h, e = MATCHED[-1]
    yield false(h, 5, e)-false(0, 5, FIFTH)
    yield false(FIFTH, 9)-false(FIFTH, 9, analyst="shared")
    yield budget(0, 0)-budget(0, 1)
    yield budget(FIFTH, 4)-max(budget(FIFTH, 0), budget(FIFTH, 1))


def verdicts(results):
    # L730–L732 are proof obligations. Python cannot award a Lean verdict.
    out = [dict(claim="L733", arm="", test="exact identities", value=Q(1),
                allowance=Q(0), minimum=Q(1), status="reproduced")]
    by_arm = [tuple(metrics(results, arm)) for arm in "BC"]
    for i, ((name, minimum), b, c) in enumerate(zip(TESTS, *by_arm, strict=True)):
        allowance = RADIUS if i < 4 else 2*RADIUS
        for side, value in enumerate((b, c)):
            out.append(dict(claim=f"L{734+2*i+side}", arm="BC"[side], test=name, value=value,
                            allowance=allowance, minimum=minimum, status=score(value, minimum, allowance)))
    return out


def crossings(results):
    rows = []
    for arm in "BC":
        for e in (Q(1, 20), TENTH, FIFTH):
            hits = []
            for k in REPEATS:
                cell = results[arm, Design(0, e, k=k), "independent"]
                if balanced(cell)-RADIUS >= Q(4, 5) and worst_estimate(cell)-RADIUS >= Q(9, 10):
                    hits.append(k)
            rows.append(dict(arm=arm, e=e, first=hits[0] if hits else "none",
                             qualifying=" ".join(map(str, hits))))
    return rows


def archive(results):
    for (arm, d, name), rows in results.items():
        for side, row in enumerate(rows):
            yield dict(arm=arm, h=d.h, e=d.e, u=marginal(d.h, d.e), rho=correlation(d.h, d.e),
                       groups=d.m, k=d.k, audits=d.audits, cost=d.k*d.m+4*d.audits,
                       analyst=name, truth=PAIRS["BC".index(arm)][side],
                       accuracy=balanced(rows), **row)


def counts(results):
    data = []
    for (arm, d, name), rows in results.items():
        for side, row in enumerate(rows):
            fields = {key: p*TRIALS*(2 if key.startswith("force") else 1)
                      for key, p in row.items() if key != "wrong_among_calls"}
            check(all(p.denominator == 1 for p in fields.values()), "integer archive")
            data.append(dict(seed=[ROOT, "BC".index(arm), designs().index(d), side],
                             analyst=name, **{key: int(v) for key, v in fields.items()}))
    return dict(trials=TRIALS, designs=[list(map(str, d)) for d in designs()], outputs=data)


def csv_file(rows):
    def fmt(x):
        return f"{float(x):.10f}" if isinstance(x, Q) else x

    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: fmt(v) for k, v in row.items()} for row in rows)
    return out.getvalue()


def dump(data):
    return json.dumps(data, sort_keys=True, indent=2)+"\n"


def evidence():
    exact = algebra()
    draws = audit()
    grid = designs()
    check(len(grid) == 75 and all(d.h in H for d in grid), "design grid")
    tasks = [(pair, i, design) for pair in (0, 1) for i, design in enumerate(grid)]
    results = {}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for batch in pool.map(simulate, tasks):
            results.update(batch)
    check(len(results) == 300, "complete experiment")
    return {"exact.json": dump(exact), "audit.json": dump(draws),
            "counts.json": dump(counts(results)), "recovery.csv": csv_file(list(archive(results))),
            "crossings.csv": csv_file(crossings(results)), "verdicts.csv": csv_file(verdicts(results))}
