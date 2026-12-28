"""Regenerate research tables and check the ledger without rerunning the sweep."""

import argparse
import csv
from io import StringIO
import json
from pathlib import Path
import re

from .audit import cross_check
from .common import TRIALS, require
from .study import csv_text, summary, verdicts

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent/"models"/"m6b.md"


def verify():
    raw = [json.loads(s) for s in (HERE/"counts.jsonl").read_text().splitlines()]
    require(len(raw) == 291 and len({tuple(x["seed"]) for x in raw}) == 113, "wrong sample count")
    groups = [[r for r in raw if r["question"] == i] for i in range(1, 4)]
    ledger = (HERE/"verdicts.csv").read_text()
    gates = json.loads((HERE/"exact.json").read_text())
    require(ledger == csv_text(verdicts(gates, groups)), "ledger disagrees with event counts")
    for i, name in enumerate(("loss", "choice", "recovery"), 1):
        summaries = [summary(i, {k: v for k, v in r.items() if k not in ("question", "seed", "trials")})
                     for r in groups[i-1]]
        require(csv_text(summaries) == (HERE/(name+".csv")).read_text(), "rate table differs")
    decisions = list(csv.DictReader(StringIO(ledger)))
    statuses = {r["claim"]: r["verdict"] for r in decisions}
    claims = (HERE.parents[1]/"claims"/"claims.yaml").read_text()
    for key, status in {"L774": "stated", **statuses}.items():
        records = claims.split(f"  - id: {key}\n")
        require(len(records) == 2, "missing or duplicate "+key)
        block = records[1].split("  - id: ")[0]
        require(re.findall(r"^    status: (\S+)$", block, re.M) == [status], key+" disagrees")
    print("Independent event counts", cross_check(raw))
    return groups, decisions


def pct(n):
    return f"{n/TRIALS:.2%}"


def tables(groups, decisions):
    loss, choice, recovery = groups
    series = {(r["half_points"], r["pattern"]): r["events"]["positive"] for r in loss
              if r["profile"] == "independent" and r["n"] == 4800}
    steps = (0, 1, 2, 4, 6, 8, 10)
    patterns = ("random", "shy_match", "shy_other", "inflate", "attenuate")
    data = {s: [series[s, name if s else "complete"] for name in patterns] for s in steps}
    power = ["| Expected skips | Random | Matching shy | Other shy | Inflate | Attenuate |",
             "| ---: | ---: | ---: | ---: | ---: | ---: |"]
    for s, values in data.items():
        power.append(f"| {s/2:g}% | " + " | ".join(map(pct, values))+" |")
    naming = ["| Synthetic case | Target | Any name | Target among namers | Both margins |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for row in choice:
        if row["n"] == 4800:
            e = row["events"]
            vals = [pct(e[k]) for k in ("T_positive", "A_positive", "q_positive", "both_positive")]
            naming.append(f'| {row["case"]} | '+" | ".join(vals)+" |")
    records = {(r["panel"], r["size"], r["n"], r["strength"], r["rule"]): r["events"]
               for r in recovery}
    panels = ["| Panel | Fitted rules | N | Gain | Lowest correct | Highest wrong | Focal called M |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for panel, size in (("Original", 5), ("Singles", 5), ("Singles", 6), ("Joint", 6)):
        for n, strength in ((400, 10), (1600, 10), (4800, 10), (1600, 5)):
            indexed = [records[panel, size, n, strength, r] for r in "MEPLCR"[:size]]
            good = min(x["correct"] for x in indexed)
            bad = max(x["wrong"] for x in indexed)
            focal = records[panel, size, n, strength, "F"]["M"]
            panels.append(f"| {panel} | {size} | {n:,} | {strength} | {pct(good)} | {pct(bad)} | {pct(focal)} |")
    scores = ["| Claim | Check | Observed | Requirement | Allowance | Claim verdict |",
              "| --- | --- | ---: | ---: | ---: | --- |"]
    names = ("Loss limits and witness", "Naming identity and switches", "Matched laws", "Minimum probes")
    for i, row in enumerate(decisions):
        if i < 4:
            fields = f"{names[i]} | Pass | All | Exact"
        else:
            op = "≥" if row["rule"] == ">=" else "≤"
            fields = (f'{row["test"]} | {pct(int(row["count"]))} | {op} {float(row["target"]):.0%}'
                      f' | ±{100*float(row["allowance"]):.1f} pp')
        scores.append(f'| {row["claim"]} | {fields} | {row["verdict"]} |')
    return data, dict(power=power, naming=naming, panels=panels, scores=scores)


def chart(data):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 506" role="img">',
             '<title>Detection probability at 4,800 independent synthetic observers</title>',
             '<desc>At three percent loss the same ballots give 59.68 percent detection under '
             'inflating selection, 25.73 under random loss and 8.51 under attenuating selection.</desc>',
             '<rect width="940" height="506" fill="#faf9f5"/>',
             '<g font-family="system-ui,sans-serif" fill="#172e41">']

    def label(x, y, msg, color="#172e41", size=15, weight=400, anchor="start"):
        lines.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                     f'font-weight="{weight}" text-anchor="{anchor}">{msg}</text>')

    label(28, 39, "Who skips changes what we can detect", size=26, weight=700)
    label(28, 68, "Power to detect a ten-point audience interaction   ·   4,800 independent synthetic observers")
    for y in range(0, 101, 20):
        v = 421-2.8*y
        style = 'stroke="#6a7a80" stroke-dasharray="6 4"' if y == 80 else 'stroke="#d7dedc"'
        lines.append(f'<path d="M81 {v}H894" {style}/>')
        label(69, v+5, f"{y}%", anchor="end")
    for s in data:
        x = 85+80*s
        label(x, 447, f"{s/2:g}%", anchor="middle")
    lines.append('<path d="M565 141V421" stroke="#90a0ad" stroke-dasharray="4 5"/>')
    for j, color, name, x in ((3, "#194d87", "Inflating selection", 35),
                              (0, "#007769", "Random loss", 300),
                              (4, "#b54427", "Attenuating selection", 532)):
        lines.append(f'<path d="M{x} 103h30" stroke="{color}" stroke-width="4"/>')
        label(x+40, 108, name, color=color, weight=600)
        pts = [(85+80*s, 421-280*v[j]/TRIALS) for s, v in data.items()]
        xy = " ".join(f"{x},{y:.2f}" for x,y in pts)
        lines.append(f'<polyline points="{xy}" stroke="{color}" stroke-width="3" fill="none"/>')
        for x, y in pts:
            lines.append(f'<circle cx="{x}" cy="{y:.2f}" r="4.5" fill="{color}"/>')
            if x == 565:
                label(x+12, round(y)-8, pct(data[6][j]), color, 16, 700)
    label(485, 485, "Expected skips in each cell", weight=600, anchor="middle")
    return "\n".join(lines+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data, sections = tables(*verify())
    paper = REPORT.read_text()
    for key, values in sections.items():
        a, b = f"<!-- {key} -->", f"<!-- /{key} -->"
        require(paper.count(a) == paper.count(b) == 1, "section missing or repeated")
        left, rest = paper.split(a)
        paper = left+a+"\n"+"\n".join(values)+"\n"+b+rest.split(b)[1]
    for path, contents in ((REPORT, paper), (HERE/"power.svg", chart(data))):
        if args.write:
            path.write_text(contents)
        else:
            require(path.read_bytes() == contents.encode(), path.name+" differs")
        print(path.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
