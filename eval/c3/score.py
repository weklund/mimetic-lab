"""Open a committed key only after publication of predictions. Score all cases."""

from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
from itertools import product
import json
from math import sqrt
from statistics import NormalDist, mean, stdev

from .design import GRAPHS, LABELS, VIEWS
from .generate import CONDITIONS, GENERATORS, N, assignment, encoded

Z = NormalDist().inv_cdf(1 - .05 / 38)
ZG = NormalDist().inv_cdf(1 - .05 / 76)


def open_key(root, key):
    data = key.read_bytes()
    if sha256(data).hexdigest() != (root / "commitment.txt").read_text().strip():
        raise ValueError("answer key differs from commitment")
    master = json.loads(data)["master"]
    keys = assignment(master)
    if data != encoded(master, keys):
        raise ValueError("inconsistent shuffle")
    return master, keys


def wilson(p, n):
    a = ZG**2 / n
    center = (p + a/2) / (1+a)
    half = ZG * sqrt((p*(1-p) + a/4) / n) / (1+a)
    return max(0., center-half), min(1., center+half)


def component(estimate, interval, lower, upper):
    status = "stated"
    if interval is not None:
        lo, hi = interval
        if lo >= lower and hi <= upper:
            status = "reproduced"
        elif hi < lower or lo > upper:
            status = "refuted"
    return dict(estimate=estimate, interval=interval, allowed=[lower, upper], status=status)


def decisions(cases):
    def label(g, r, i, v):
        return cases["reference", g, r, i][VIEWS.index(v)]

    def macro(v):
        return [100*mean(label(g, r, i, v) == r for g, r in product(GRAPHS, LABELS))
                for i in range(N)]

    def paired(v, other, lower, upper):
        values = macro(v)
        if other:
            values = [x-y for x, y in zip(values, macro(other), strict=True)]
        center = mean(values)
        width = Z * stdev(values) / sqrt(N)
        ci = [center-width, center+width] if width else None
        return component(center, ci, lower, upper)

    def rate(r, prediction, lower, upper):
        rates = [mean(label(g, r, i, "D") == prediction for i in range(N)) for g in GRAPHS]
        bounds = [wilson(p, N) for p in rates]
        ci = [100 * mean(pair) for pair in zip(*bounds)]
        return component(100 * mean(rates), ci, lower, upper)

    specs = {
        "L101": {"S-T": paired("S", "T", -3, 3)},
        "L102": {"P-S": paired("P", "S", 5, 100)},
        "L103": {"D-P": paired("D", "P", 10, 100)},
        "L104": {"D": paired("D", None, 70, 100)},
        "L105": {r: rate(r, r, 60, 100) for r in ("M", "F")},
        "L106": {r: rate(r, r, 50, 100) for r in ("MK", "QK")},
        "L107": {r: rate(r, "M", 0, 5) for r in GENERATORS if r != "M"},
        "L108": {"U": rate("U", "?", 50, 100)},
    }
    output = {}
    for key, parts in specs.items():
        states = {p["status"] for p in parts.values()}
        status = ("refuted" if "refuted" in states else
                  "reproduced" if states == {"reproduced"} else "stated")
        output[key] = dict(status=status, components=parts)
    return output


def summary(cases):
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(["condition", "graph", "view", "truth", *LABELS, "?", "n",
                  "coverage", "correct_all", "correct_labeled", "called_M"])
    for cond, graph, view in product(CONDITIONS, (*GRAPHS, "both"), VIEWS):
        graphs = GRAPHS if graph == "both" else (graph,)
        counts = defaultdict(Counter)
        for g, rule, i in product(graphs, GENERATORS, range(N)):
            vote = cases[cond, g, rule, i][VIEWS.index(view)]
            counts[rule][vote] += 1
        correct = sum(counts[r][r] for r in LABELS)
        counts["known"] = sum((counts[r] for r in LABELS), Counter())
        for r in (*GENERATORS, "known"):
            row = counts[r]
            total = row.total()
            labeled = total - row["?"]
            hits = correct if r == "known" else row[r]
            out.writerow([cond, graph, view, r, *(row[x] for x in (*LABELS, "?")), total,
                          labeled/total, hits/total if r != "U" else "",
                          hits/labeled if labeled and r != "U" else "", row["M"]/total])
    return text.getvalue()


def score(root, keys):
    lines = (root / "predictions.txt").read_text().splitlines()
    cases = {}
    for key, line in zip(keys, lines, strict=True):
        votes = line.split()
        if len(votes) != len(VIEWS) or set(votes) - set(LABELS) - {"?"}:
            raise ValueError("invalid prediction")
        if set(votes[:3]) & {"M", "F"}:
            raise ValueError("base ambiguity control failed")
        cases[key[1:]] = votes
    if len(cases) != len(CONDITIONS)*len(GRAPHS)*len(GENERATORS)*N:
        raise ValueError("incomplete grid")
    return {"results.json": json.dumps(decisions(cases), indent=2, allow_nan=False) + "\n",
            "confusion.csv": summary(cases)}
