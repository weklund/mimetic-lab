"""Verify archive integrity, generate the report tables and compare claim statuses."""

import argparse
import csv
from fractions import Fraction as Q
import io
import json
from pathlib import Path
import re

from .audit import verify_laws
from .laws import FIELDS, HISTORIES, RULES, require
from .sample import BUDGETS, EVENTS, GRID, SEED, TRIALS
from .study import archive

ROOT = Path(__file__).resolve().parent
REPORT = ROOT.parent/"models"/"m6c.md"
NAMES = dict(N="No effect", E="Evaluation", F="Focal label", L="Learning", M="Hostility", D="Duty")


def verify():
    raw = [json.loads(s) for s in (ROOT/"counts.jsonl").read_text().splitlines()]
    for row, (i, j) in zip(raw, GRID, strict=True):
        require((row["n"], row["uptake_pct"]) == BUDGETS[j] and row["rule"] == RULES[i]
                and row["seed"] == [SEED, i, j] and row["trials"] == TRIALS, "series mismatch")
        require(tuple(row["events"]) == EVENTS and all(0 <= v <= TRIALS for v in row["events"].values()),
                "event mismatch")
        h = row["histories"]
        require(len(h) == 4 and all(len(a) == len(HISTORIES) and min(a) >= 0
                                    and sum(a) == row["n"]//4*TRIALS for a in h), "history totals")
        e = row["events"]
        require(e["strict"] <= min(e["resistance"], e["simple"])
                and e["simple"] <= min(e["persistence"], e["action"], e["residual"]), "nested screens")
    files = archive(raw)
    for path, value in files.items():
        require((ROOT/path).read_bytes() == value.encode(), f"archive mismatch {path}")
    verify_laws()
    ledger = list(csv.DictReader(io.StringIO(files["verdicts.csv"])))
    status = {r["claim"]: r["verdict"] for r in ledger}
    claims = (ROOT.parents[1]/"claims"/"claims.yaml").read_text()
    design = (REPORT.parent/"m6c-design.md").read_text()
    prereg = dict(re.findall(r"^\* (L\d+)\. (.+)$", design, re.M))
    require(set(status) == set(prereg), "preregistered set changed")
    for key, result in {"L774": "stated", **status}.items():
        parts = claims.split(f"  - id: {key}\n")
        require(len(parts) == 2, "missing or duplicate "+key)
        block = parts[1].split("  - id: ")[0]
        require(re.findall(r"^    status: (\S+)$", block, re.M) == [result], key+" disagrees")
        if key in prereg:
            require("    statement: >\n      "+prereg[key]+"\n    source:" in block, key+" changed")
    effects = {tuple(r[k] for k in FIELDS): r for r in csv.DictReader(io.StringIO(files["contrasts.csv"]))
               if r["arm"] == "delta"}
    rates = {(r["rule"], r["n"], r["uptake_pct"]): r["events"] for r in raw}
    return status, effects, rates


def pct(count):
    return f"{count/TRIALS:.2%}"


def tables(status, effects, rates):
    def delta(rule, key, audience="gone", time="delay", record="neutral", price="paid"):
        return Q(effects[rule, "10", audience, time, record, price][key])

    def points(rule, values):
        return "| "+NAMES[rule]+" | "+" | ".join(f"{float(100*v):+.2f}" if v else "0.00"
                                                 for v in values)+" |"

    follow = ["| Rule | Stay now | Gone now | Stay later | Gone later | Both judgments T, gone later |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    action = ["| Rule | T free | T paid | Change with price | O paid | Any paid | T both times and paid against T |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    challenge = ["| Rule | T judgment after challenge | Paid against T with neutral record | Paid against T after challenge | Above half the original effect (R) |",
                 "| --- | ---: | ---: | ---: | ---: |"]
    for r in RULES:
        y = [delta(r, "y", a, t) for t in ("now", "delay") for a in ("stay", "gone")]
        follow.append(points(r, y+[delta(r, "tt")]))
        free, paid = delta(r, "z", price="free"), delta(r, "z")
        action.append(points(r, [free, paid, paid-free, delta(r, "other"),
                                 delta(r, "any_action"), delta(r, "ttt")]))
        z = delta(r, "z", record="strong")
        challenge.append(points(r, [delta(r, "y", record="strong"), paid, z, z-paid/2]))
    power = ["| Rule | Total N | Initial shift | Persistence | Action | Residual | Simple | Strict |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in "FLMD":
        for n, u in BUDGETS:
            if r != "M" and (n, u) not in ((4800, 10), (12800, 10)):
                continue
            events = rates[r, n, u]
            shown = [pct(events[k]) for k in ("persistence", "action", "residual", "simple", "strict")]
            power.append(f"| {NAMES[r]} | {n:,} | {u} points | "+" | ".join(shown)+" |")
    decisions = ["| Verdict | Count | Claims |", "| --- | ---: | --- |"]
    for v in ("reproduced", "refuted", "stated"):
        ids = [k for k in status if status[k] == v]
        decisions.append(f"| {v.capitalize()} | {len(ids)} | {', '.join(ids)} |")
    return {"follow": follow, "action": action, "challenge": challenge,
            "power": power, "decisions": decisions}


def figure(rates):
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 390" role="img" aria-labelledby="t d">',
            '<title id="t">Which synthetic rules pass both screens?</title>',
            '<desc id="d">At 12,800 observers the stricter test excludes learning in these trials. '
            'It accepts fewer than half of hostility and duty trials. The report lists the trial pass rates.</desc>',
            '<rect width="860" height="390" rx="12" fill="#f6f8fb"/>',
            '<g font-family="system-ui,sans-serif" fill="#122535">',
            '<text x="24" y="37" font-size="22" font-weight="bold">How often did each rule pass?</text>',
            '<text x="24" y="64" font-size="15">12,800 synthetic observers per trial · 16,384 trials per rule · full strength</text>']
    for x, event, label, fill in ((165, "simple", "Simple screen", "#5267a4"),
                                  (519, "strict", "Strict screen", "#067266")):
        rows.append(f'<text x="{x}" y="108" font-size="17" font-weight="600">{label}</text>')
        for i, rule in enumerate("FLMD"):
            y = 132+i*53
            value = rates[rule, 12800, 10][event]
            if event == "simple":
                rows.append(f'<text x="24" y="{y+17}" font-size="16">{NAMES[rule]}</text>')
            rows.extend([f'<rect x="{x}" y="{y}" width="228" height="22" fill="#dfe6ed"/>',
                         f'<rect x="{x}" y="{y}" width="{228*value/TRIALS:.3f}" height="22" fill="{fill}"/>',
                         f'<text x="{x+304}" y="{y+17}" font-size="16" text-anchor="end">{pct(value)}</text>'])
    rows.extend(['<text x="24" y="361" font-size="14">Each bar spans 0–100%. Zero passes in this run does not imply zero probability.</text>',
                 '</g></svg>'])
    return "\n".join(rows)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    status, effects, rates = verify()
    body = REPORT.read_text()
    for key, lines in tables(status, effects, rates).items():
        start, end = f"<!-- {key} -->", f"<!-- /{key} -->"
        require(body.count(start) == body.count(end) == 1, "report markers "+key)
        before, tail = body.split(start)
        _, after = tail.split(end)
        body = before+start+"\n"+"\n".join(lines)+"\n"+end+after
    for path, content in ((REPORT, body), (ROOT/"screens.svg", figure(rates))):
        if args.write:
            path.write_text(content)
        else:
            require(path.read_bytes() == content.encode(), f"stale file {path.name}")
        print(path.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
