"""Seed-level contrasts, uncertainty across seeds, and the registered six cells."""

from collections import Counter
import csv
import io
import json
from math import sqrt
from statistics import NormalDist, mean, stdev

from .archive import ROOT, records
from .engine import GRID
from .experiment import START, SUBSET

MARGINS = {"L82": 20, "L83": 5, "L84": 20, "L85_keep": 10, "L85_erase": 10, "L86": 5}
PRIMARY_Z = NormalDist().inv_cdf(1-.05/12)
STRESS_Z = NormalDist().inv_cdf(.975)
CATEGORIES = ("same", "switch", "lost", "gained", "neither")


def effect(a, b, first, second):
    """Twice the average advantage of being assigned the intervention."""
    return int(first == a) - int(second == a) + int(second == b) - int(first == b)


def identity(i, d):
    if i is None:
        return "neither" if d is None else "gained"
    return "lost" if d is None else ("same" if i == d else "switch")


def outcome(record, alternative=False):
    paths = record["paths"]
    endpoint = "near" if alternative else "hit"
    concentration = "sustained" if alternative else "cross"

    def who(name):
        hit = paths[name][endpoint]
        return hit[1] if hit else None

    def wait(name):
        t = paths[name][concentration]
        return t-1 if t is not None else 100

    row = {}
    for arm in ("linear", "squared"):
        hit = paths[arm][endpoint]
        row[arm] = hit[0]-1 if hit else 600
    if record["entry"] == "miss":
        return row
    row["L83"] = wait("selected") - wait("random")
    row["vs_clear"] = wait("selected") - wait("clear")
    row["late_pairs"] = (paths["random"]["late"] - paths["selected"]["late"])/50
    if record["entry"] != "one":
        return row
    row["L84"] = effect(*record["candidates"], who("name_a"), who("name_b")) / 2
    if record["selection"] != "usable":
        return row
    a, b = record["assignment"][:2]
    for c in ("keep", "erase"):
        row["L85_"+c] = effect(a, b, who(c+"_A"), who(c+"_B")) / 2
    row["pair"] = identity(who("I"), who("D"))
    row["L86"] = int(row["pair"] == "switch")
    return row


def classify(name, n, lo, hi):
    if n < 60:
        return "sparse"
    if lo is None:
        return "uncertain"
    margin = MARGINS[name]
    if hi < 0:
        return "reversed"
    if name == "L86":
        if lo > margin:
            return "supported"
        if hi <= margin:
            return "below"
    elif lo >= margin:
        return "supported"
    elif hi < margin:
        return "below"
    return "uncertain"


def interval(name, rows, z):
    scale = 1 if name == "L83" else 100
    if name == "L82":
        n = len(rows)
        base = mean(r["linear"] for r in rows) if n else 0
        if not base:
            return dict(n=n, estimate=None, low=None, high=None,
                        label=classify(name, n, None, None))
        ratio = mean(r["squared"] for r in rows) / base
        point = 1-ratio
        values = [(r["squared"]-ratio*r["linear"])/base for r in rows]
    else:
        values = [r[name] for r in rows if name in r]
        n = len(values)
        if not n:
            return dict(n=0, estimate=None, low=None, high=None, label="sparse")
        point = mean(values)
    if name == "L86":
        factor = 1+z*z/n
        center = (point+z*z/(2*n))/factor
        half = z*sqrt(point*(1-point)/n + z*z/(4*n*n))/factor
        lo, hi = max(0, center-half)*scale, min(1, center+half)*scale
    elif n < 2 or min(values) == max(values):
        lo = hi = None
    else:
        half = z*stdev(values)/sqrt(n)
        lo, hi = scale*(point-half), scale*(point+half)
    # Classify before rounding. Avoid platform-dependent last digits in the archive.
    return dict(n=n, estimate=round(point*scale, 10),
                low=None if lo is None else round(lo, 10),
                high=None if hi is None else round(hi, 10),
                label=classify(name, n, lo, hi))


def panel(rows, primary):
    z = PRIMARY_Z if primary else STRESS_Z
    pairs = Counter(r["pair"] for r in rows if "pair" in r)
    diagnostics = {}
    for name in ("linear", "squared", "vs_clear", "late_pairs"):
        values = [r[name] for r in rows if name in r]
        diagnostics[name] = mean(values) if values else None
    return dict(cells={key: interval(key, rows, z) for key in MARGINS},
                pairs={k: pairs[k] for k in CATEGORIES}, means=diagnostics)


def verdicts(cells):
    result = {}
    for i in range(82, 87):
        key = f"L{i}"
        labels = {v["label"] for k, v in cells.items() if k.split("_")[0] == key}
        if labels & {"below", "reversed"}:
            result[key] = "refuted"
        elif labels == {"supported"}:
            result[key] = "reproduced"
        else:
            result[key] = "stated"
    return result


def summarize(source):
    panels = {setting: [] for setting in (*GRID, "subset")}
    ledger = []
    updates = branches = 0
    for record in source:
        name = record["setting"]
        seed = record["seed"]
        paths = record["paths"]
        expected = {"linear", "squared"}
        if record["entry"] != "miss":
            expected.update(("selected", "random", "clear"))
        if record["entry"] == "one":
            expected.update(("name_a", "name_b"))
            if record["selection"] == "usable":
                expected.update(("keep_A", "keep_B", "erase_A", "erase_B", "I", "D"))
        if paths.keys() != expected:
            raise ValueError(f"missing or extra path {name} {seed}")
        branches += len(paths)
        for key, p in paths.items():
            cap = 600 if key in ("linear", "squared") else 100
            if not 1 <= p["rounds"] <= cap or len(bytes.fromhex(p["digest"])) != 32:
                raise ValueError("invalid path evidence")
            if "hit" in p:
                for obs in (p["hit"], p["near"]):
                    if obs and not (1 <= obs[0] <= p["rounds"] and 0 <= obs[1] < GRID[name].n):
                        raise ValueError("invalid hit")
                if p["rounds"] != (p["hit"][0] if p["hit"] else cap) or (p["hit"] and not p["near"]):
                    raise ValueError("wrong stopping rule")
            elif p["rounds"] != 100 or (p["sustained"] and
                                         not (p["cross"] and p["cross"] < p["sustained"] <= 100)):
                raise ValueError("invalid concentration history")
            updates += p["rounds"]
        row = dict(setting=name, seed=seed, entry=record["entry"],
                   selection=record.get("selection", ""), **outcome(record))
        alt = outcome(record, True)
        ledger.append({**row, **{"alt_"+k: v for k, v in alt.items()}})
        panels[name].append((row, alt))
        if name == "reference" and seed < START+SUBSET:
            panels["subset"].append((row, alt))

    results = {}
    for name, observations in panels.items():
        standard, alternative = zip(*observations)
        entries = Counter(r["entry"] for r in standard)
        selection = Counter(r["selection"] for r in standard)
        results[name] = dict(
            starts=len(standard),
            entry={k: entries[k] for k in ("miss", "exact", "abstention", "one", "multiple")},
            selection={k: selection[k] for k in ("no_X", "no_Y", "no_c", "usable")},
            standard=panel(standard, name == "reference"), alternative=panel(alternative, False))
    return dict(trials=len(ledger), paths=branches, updates=updates,
                verdicts=verdicts(results["reference"]["standard"]["cells"]),
                settings=results), ledger


def render(root=ROOT):
    results, ledger = summarize(records(root))
    out = io.StringIO()
    columns = list(dict.fromkeys(k for r in ledger for k in r))
    writer = csv.DictWriter(out, columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(ledger)
    return {"outcomes.csv": out.getvalue(),
            "results.json": json.dumps(results, indent=2, allow_nan=False)+"\n"}


def verify(root=ROOT):
    for name, content in render(root).items():
        if content != (root/name).read_text():
            raise ValueError(f"archived {name} disagrees with seed records")
