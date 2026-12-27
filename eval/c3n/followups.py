"""Exploratory C3n recurrence, switching and continuity. No changes to scoring."""

import argparse
import json
import math

from .model import ARMS, HERE, N, ROUTES, RULES
from .report import REPORT, encode

START, END = "<!-- C3n followups -->", "<!-- End C3n followups -->"


def partition(joint, index, continuous, n=N):
    if sum(map(sum, joint)) != n:
        raise ValueError("Joint denominator")
    row = joint[index]
    early = sum(row)
    same, other, neither = row[index], row[1-index], row[2]
    if not 0 <= continuous <= same:
        raise ValueError("Unbroken subset")
    return dict(worlds=n, early=early, same=same, other=other, neither=neither,
                continuous=continuous, renewed=same-continuous,
                establishment=early/n, recurrence=same/n,
                late_given_early=same/early if early else None,
                switch=other/early if early else None,
                missing=neither/early if early else None)


def split(p, single):
    change = p["recurrence"]-single["recurrence"]
    a, b = p["establishment"], single["establishment"]
    u, v = p["late_given_early"], single["late_given_early"]
    if u is None or v is None:
        return dict(change=change, establishment_term=None, conditional_term=None)
    first = (a-b)*(u+v)/2
    second = (u-v)*(a+b)/2
    if not math.isclose(first+second, change, rel_tol=0, abs_tol=1e-14):
        raise ValueError("Decomposition")
    return dict(change=change, establishment_term=first, conditional_term=second)


def collect():
    rows, contrasts = {}, {}
    for r in RULES:
        cells = json.loads((HERE/f"{r}.json").read_text())["cells"]
        runs = json.loads((HERE/f"{r}-episodes.json").read_text())
        for route in ROUTES:
            for i, target in enumerate("AO"):
                for arm in ARMS:
                    row = partition(cells[route][arm]["joint"], i, runs[route+"/"+arm][target])
                    rows[r, route, arm, target] = dict(rule=r, route=route, arm=arm, target=target, **row)
                for voter in "AB":
                    p, single = (rows[r, route, prefix+voter+"R", target] for prefix in "PL")
                    contrasts[r, route, voter, target] = dict(
                        rule=r, route=route, voter=voter, target=target, **split(p, single))
    return rows, contrasts


def tables(rows, contrasts):
    lines = [START, "", "### 1. Establishment and later agreement", "",
             "Let p be the probability of a target coming first in E and q the fraction of "
             "those worlds in which it also comes first in L. Recurrence equals p × q. "
             "We split its change into the change in p times average q and the change in q "
             "times average p, weighting the two schedules equally. Both terms use four "
             "minus one, even for the original target. They sum before rounding.", "",
             "| Route | Voter | Target | Early first, one → four | Late given early, one → four | "
             "Establishment (pp) | Conditional (pp) | Joint change (pp) |",
             "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    cells = [v for v in rows.values() if v["rule"] == "V" and v["route"] != "0000"]
    for (r, route, voter, target), d in contrasts.items():
        if r != "V" or route == "0000":
            continue
        pair = [rows[r, route, p+voter+"R", target] for p in "LP"]
        def rates(k):
            return " → ".join(f"{100*v[k]:.2f}%" for v in pair)
        terms = [f"{100*d[k]:+.3f}".replace("-", "−")
                 for k in ("establishment_term", "conditional_term", "change")]
        lines.append(f"| {route} | {voter} | {target} | {rates('establishment')} | "
                     f"{rates('late_given_early')} | " + " | ".join(terms) + " |")
    lines += ["", "In each comparison the early term accounts for more than the net change. "
              "The conditional term offsets part of it. Repeating a reversal puts many more "
              "worlds in the set where the alternative comes first early. Comparing those "
              "selected sets cannot isolate a causal effect on later agreement.", "",
              "### 2. How often did the first target change?", "",
              "Within each early target, the next three columns divide all early hits according "
              "to the first unanimous roster in L. A switch means the other target came first "
              "in L. The path between the windows may have switched several times.", "",
              "| Route | Arm | Early target | Early hits | Same | Other | Neither |",
              "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for c in cells:
        rates = " | ".join(f"{100*c[k]:.2f}%" for k in ("late_given_early", "switch", "missing"))
        lines.append(f"| {c['route']} | {c['arm']} | {c['target']} | {c['early']:,} | {rates} |")
    lines += ["", "For either early target the same target came first more often than the "
              "other target. In most worlds with an early hit neither target reached unanimity "
              "in L. Dropping those worlds would inflate both conditional rates.", "",
              "### 3. Did agreement last continuously?", "",
              "We replayed all ballots and checked their hashes and both first labels against "
              "the archived joint counts. For a repeated first target we counted every roster "
              "from its first E hit through tick 109, the first tick of L. If all showed that "
              "target, the run continued into L. Otherwise unanimity had to break and return "
              "by the first L hit. A return could have occurred before L began.", "",
              "| Route | Arm | Target | First in both | Unbroken | Renewed | Renewed share |",
              "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
    shares = []
    for c in cells:
        shares.append(100*c["renewed"]/c["same"])
        lines.append(f"| {c['route']} | {c['arm']} | {c['target']} | {c['same']:,} | "
                     f"{c['continuous']:,} | {c['renewed']:,} | {shares[-1]:.2f}% |")
    lines += ["", f"Across these cells **{min(shares):.2f}–{max(shares):.2f}%** of repeated "
              "first targets followed at least one break. A break includes a single blank. "
              "It need not involve unanimous support for the other target.", "", END]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    rows, contrasts = collect()
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    for p, contents in [(HERE/"recurrence.csv", encode(list(rows.values()))),
                        (HERE/"decomposition.csv", encode(list(contrasts.values()))),
                        (REPORT, before+tables(rows, contrasts)+after)]:
        if check:
            if p.read_text() != contents:
                raise ValueError(f"Stale {p.name}")
        else:
            p.write_text(contents)


if __name__ == "__main__":
    main()
