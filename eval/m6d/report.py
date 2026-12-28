"""Verify archive integrity, generate the report tables and compare claim statuses."""

import argparse
import csv
from fractions import Fraction as Q
import io
import json
from pathlib import Path
import re

from .audit import verify_laws
from .laws import HISTORIES, RULES, require
from .sample import BUDGETS, EVENTS, GRID, SEED, TRIALS
from .study import archive

ROOT = Path(__file__).resolve().parent
REPORT = ROOT.parent/"models"/"m6d.md"
NAMES = dict(N="No effect", F="Focal label", L="Learning", D="Contingent duty",
             M="Persistent hostility", P="Partial obligation", I="Internal duty", S="Contingent hostility")


def verify():
    raw = [json.loads(s) for s in (ROOT/"counts.jsonl").read_text().splitlines()]
    for row, (i, j) in zip(raw, GRID, strict=True):
        require((row["n"], row["private_pct"]) == BUDGETS[j] and row["rule"] == RULES[i]
                and row["seed"] == [SEED, i, j] and row["trials"] == TRIALS, "series mismatch")
        require(tuple(row["events"]) == EVENTS and all(0 <= v <= TRIALS for v in row["events"].values()),
                "event mismatch")
        h = row["histories"]
        require(len(h) == 8 and all(len(a) == len(HISTORIES) and min(a) >= 0
                                    and sum(a) == row["n"]//8*TRIALS for a in h), "history totals")
        e = row["events"]
        require(e["release_both"] <= min(e["release_y"], e["release_z"])
                and e["both_z"] <= min(e["limited_z"], e["open_z"]), "joint events")
    files = archive(raw)
    for path, value in files.items():
        require((ROOT/path).read_bytes() == value.encode(), f"archive mismatch {path}")
    verify_laws()
    ledger = list(csv.DictReader(io.StringIO(files["verdicts.csv"])))
    status = {r["claim"]: r["verdict"] for r in ledger}
    claims = (ROOT.parents[1]/"claims"/"claims.yaml").read_text()
    design = (REPORT.parent/"m6d-design.md").read_text()
    prereg = dict(re.findall(r"^\* (L\d+)\. (.+)$", design, re.M))
    require(set(status) == set(prereg), "preregistered set changed")
    for key, result in {"L774": "stated", **status}.items():
        parts = claims.split(f"  - id: {key}\n")
        require(len(parts) == 2, "missing or duplicate "+key)
        block = parts[1].split("  - id: ")[0]
        require(re.findall(r"^    status: (\S+)$", block, re.M) == [result], key+" disagrees")
        if key in prereg:
            require("    statement: >\n      "+prereg[key]+"\n    source:" in block, key+" changed")
    effects = {(r["rule"], int(r["private_pct"])): r
               for r in csv.DictReader(io.StringIO(files["contrasts.csv"])) if r["record"] == "strong"}
    rates = {(r["rule"], r["n"], r["private_pct"]): r["events"] for r in raw}
    return status, effects, rates


def pct(count):
    return f"{count/TRIALS:.2%}"


def tables(status, effects, rates):
    def points(rule, keys):
        values = [100*Q(effects[rule, 10][k]) for k in keys]
        return "| "+NAMES[rule]+" | "+" | ".join(f"{float(v):+.2f}" if v else "0.00" for v in values)+" |"

    release = ["| Rule | Reduction in judgment effect | Reduction in action effect |",
               "| --- | ---: | ---: |"]
    for r in RULES+"IS":
        release.append(points(r, ("release_y", "release_z")))
    privacy = ["| Rule | N | Initial private shift | Raw gap | Known adjustment | Estimated adjustment |",
               "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for r in "DMP":
        for n, u in BUDGETS:
            e = rates[r, n, u]
            cols = [pct(e[k]) for k in ("raw_y", "known", "adjusted")]
            privacy.append(f"| {NAMES[r]} | {n:,} | {u} points | "+" | ".join(cols)+" |")
    action = ["| Rule | T limited | T open | Change | O open | Any open | Signed effect after withholding |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in RULES:
        action.append(points(r, ("limited_z", "open_z", "menu_z", "open_other", "open_any", "open_w")))
    decisions = ["| Verdict | Count | Claims |", "| --- | ---: | --- |"]
    for v in ("reproduced", "refuted", "stated"):
        ids = [k for k in status if status[k] == v]
        decisions.append(f"| {v.capitalize()} | {len(ids)} | {', '.join(ids)} |")
    return dict(release=release, privacy=privacy, action=action, decisions=decisions)


def figure(rates):
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 356" role="img" aria-labelledby="t d">',
            '<title id="t">A public advantage can start before the challenge</title>',
            '<desc id="d">Detection of greater public retention under half private uptake. '
            'Adjustment removes most positive calls under persistent hostility, while retaining '
            'many under contingent duty. Exact rates are in the accompanying table.</desc>',
            '<rect width="890" height="356" rx="12" fill="#f5f7fa"/>',
            '<g font-family="system-ui,sans-serif" fill="#172a3e">',
            '<text x="24" y="37" font-size="22" font-weight="bold">How often did the public advantage test turn positive?</text>',
            '<text x="24" y="65" font-size="15">51,200 synthetic observers per trial · Initial shift of 10 points in public and 5 in private</text>']
    for x, event, label, fill in ((212, "raw_y", "Raw follow-up gap", "#5268a2"),
                                  (550, "adjusted", "Adjusted for initial shift", "#00726b")):
        rows.append(f'<text x="{x}" y="112" font-size="17" font-weight="600">{label}</text>')
        for i, rule in enumerate("MDP"):
            y = 137+i*54
            count = rates[rule, 51200, 5][event]
            if event == "raw_y":
                rows.append(f'<text x="24" y="{y+17}" font-size="16">{NAMES[rule]}</text>')
            rows.extend([f'<rect x="{x}" y="{y}" width="222" height="22" fill="#dee5ec"/>',
                         f'<rect x="{x}" y="{y}" width="{222*count/TRIALS:.3f}" height="22" fill="{fill}"/>',
                         f'<text x="{x+303}" y="{y+17}" font-size="16" text-anchor="end">{pct(count)}</text>'])
    rows.extend(['<text x="24" y="321" font-size="14">Each scale runs from 0 to 100% of 8,192 trials. Only persistent hostility has equal retention in this comparison.</text>',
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
    for path, content in ((REPORT, body), (ROOT/"privacy.svg", figure(rates))):
        if args.write:
            path.write_text(content)
        else:
            require(path.read_bytes() == content.encode(), f"stale file {path.name}")
        print(path.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
