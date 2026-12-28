"""Registered decisions, complete grids and archival replay for I7."""

import csv
import io
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from itertools import product

from .audit import audit
from .laws import (BUDGETS, FULL, HIGH, LINKED, LOW, PAIRS, R, RATES, SHARE, T,
                   Design, check, designs, exact)
from .recovery import ANALYSTS, TRIALS, rates, simulate

RADIUS = Q(16, 1000)


def score(value, target, allowance=RADIUS):
    if value-allowance >= target:
        return "reproduced"
    if value+allowance < target:
        return "refuted"
    return "stated"


def accuracy(rows):
    return (rows[0]["correct"]+rows[1]["correct"])/2


def joint(rows):
    # A simultaneous lower (upper) bound on every component bounds their minimum.
    return min(accuracy(rows)-Q(4, 5), *(r["coverage"]-Q(1, 2) for r in rows),
               *(r["margin"] for r in rows))


def index_counts(counts):
    grid = designs()
    check(counts["trials"] == TRIALS and counts["designs"] == [list(map(str, d)) for d in grid],
          "plans")
    data = {}
    for row in counts["outputs"]:
        root, pair, i, side = row["seed"]
        key = PAIRS[pair][2], grid[i], row["analyst"]
        slots = data.setdefault(key, [None, None])
        check(root == 107041 and slots[side] is None, "stream")
        slots[side] = rates(row)
    check(len(data) == 4*len(grid) and all(all(v) for v in data.values()), "complete results")
    return data


def matched(data, arm, z, a, p, analyst, r=0):
    primary = data[arm, Design(z, a, p, T, T, r), analyst][0]
    copier = data[arm, Design(z, a, p, LOW, LOW), analyst][1]
    return primary, copier


def paired(u=T, v=T, r=0, n=2048):
    return Design(n, n, n, u, v, r)


def metrics(data, arm):
    def get(d, name="independent"):
        return data[arm, d, name]

    for z, a in BUDGETS:
        linked = accuracy(get(Design(z, a, a, HIGH, LOW)))
        broad = accuracy(get(Design(z, a, 0, HIGH, LOW)))
        yield "overlap at "+str(z+4*a), linked-broad, Q(3, 100), 2*RADIUS
    def witness(p):
        return accuracy(matched(data, arm, 1024, 256, p, "independent"))

    yield "matched overlap", witness(256)-witness(0), LOW, 2*RADIUS
    for plan in (Design(2048, 512, 512, HIGH, LOW), paired(HIGH, LOW), paired(HIGH, HIGH, n=4096)):
        name = f"joint slack z={plan.z} a={plan.a} v={plan.v}"
        yield name, joint(get(plan)), Q(0), RADIUS

    false = get(paired(r=SHARE))[0]["call_copier"]
    yield "sharing increase", false-get(paired())[0]["call_copier"], Q(15, 100), 2*RADIUS
    flexible = get(paired(r=SHARE), "flexible")[0]
    yield "flexible reduction", false-flexible["call_copier"], Q(15, 100), 2*RADIUS
    if arm == "C":
        yield "flexible abstention", flexible["abstain"], Q(9, 10), RADIUS
        yield "quarter accuracy", accuracy(get(paired(r=Q(1, 4)))), Q(4, 5), RADIUS


def verdicts(data):
    out = [dict(claim="L755", arm="", test="exact grid", value=Q(1), target=Q(1),
                allowance=Q(0), status="reproduced")]
    for arm in "BC":
        for i, (test, value, target, allowance) in enumerate(metrics(data, arm)):
            number = 756+2*i+int(arm == "C") if i < 8 else 772+i-8
            out.append(dict(claim=f"L{number}", arm=arm, test=test, value=value, target=target,
                            allowance=allowance, status=score(value, target, allowance)))
    return sorted(out, key=lambda row: row["claim"])


def archive(data):
    for arm, d, name in product("BC", designs(), ANALYSTS):
        rows = data[arm, d, name]
        for side, row in enumerate(rows):
            yield dict(arm=arm, **d._asdict(), cost=d.z+4*d.a, analyst=name,
                       truth=PAIRS["BC".index(arm)][side], accuracy=accuracy(rows),
                       joint=score(joint(rows), 0), **row)


def comparisons(data):
    plans = [(2, z, a, p, Q(0)) for z, a in BUDGETS for p in (0, a//4, a//2, a)]
    plans.extend((4, 2048, 2048, 2048, r) for r in R)
    for question, z, a, p, r in plans:
        for arm, name in product("BC" if question == 2 else "C", ANALYSTS):
            rows = matched(data, arm, z, a, p, name, r)
            yield dict(question=question, arm=arm, z=z, a=a, p=p, primary_r=str(r),
                       analyst=name, primary_correct=rows[0]["correct"], copier_correct=rows[1]["correct"],
                       accuracy=accuracy(rows), false_copier=rows[0]["call_copier"],
                       true_copier=rows[1]["call_copier"])


def crossings(data):
    def record(path, u, v, hits):
        return dict(arm=arm, analyst=name, path=path, u=str(u), v=str(v),
                    first=str(hits[0]) if hits else "none", qualifying=" ".join(map(str, hits)))
    for arm, name in product("BC", ANALYSTS):
        for v in (LOW, HIGH):
            for path, grid in (("checks", LINKED), ("pairs", FULL)):
                hits = []
                for n in grid:
                    d = Design(2048 if path == "checks" else n, n, n, HIGH, v)
                    if score(joint(data[arm, d, name]), 0) == "reproduced":
                        hits.append(n)
                yield record(path, HIGH, v, hits)
        for u, v in RATES:
            hits = [r for r in R if score(data[arm, paired(u, v, r), name][0]["call_copier"],
                                          LOW) == "reproduced"]
            yield record("false copier", u, v, hits)


def csv_file(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{float(v):.10f}" if isinstance(v, Q) else v for k, v in row.items()})
    return stream.getvalue()


def dump(data):
    return json.dumps(data, sort_keys=True, indent=2)+"\n"


def tables(counts):
    data = index_counts(counts)
    return {"recovery.csv": csv_file(list(archive(data))), "matched.csv": csv_file(list(comparisons(data))),
            "crossings.csv": csv_file(list(crossings(data))), "verdicts.csv": csv_file(verdicts(data))}


def evidence():
    algebra = exact()
    validation = audit()
    grid = designs()
    tasks = [(pair, i, design, side) for pair in range(2)
             for i, design in enumerate(grid) for side in range(2)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [row for batch in pool.map(simulate, tasks) for row in batch]
    counts = dict(trials=TRIALS, designs=[list(map(str, d)) for d in grid], outputs=rows)
    return {"exact.json": dump(algebra), "audit.json": dump(validation),
            "counts.json": dump(counts), **tables(counts)}
