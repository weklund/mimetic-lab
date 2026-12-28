"""Check the research tables, synthetic screens, planning figure and claim statuses."""

import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import re

from .design import ARMS, assign, first_reader, pool, require, screen
from .sensitivity import diagnostic, population_bounds
from .study import summary

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent/"models"/"m6a.md"


def screens():
    lines = ["# Ballot walkthrough · synthetic draft", "",
             "These are local text previews. The headings are for reviewers. "
             "A reader would see one version only. No one is receiving these answers.", "",
             "The examples fix A as the first option. Both orders occur equally often. "
             "The first four observer screens use the same source. The fifth shows a different reader. "
             "The final screen shows an outage. The research team keeps assignment in a separate record.",
             ""]
    seats = assign(32, 8, 17, pool(2))
    examples = [("First reader", first_reader("A"))]
    examples.extend((arm, screen(seats[2*j])) for j, arm in enumerate(ARMS))
    examples.extend([("VS with a B nomination", screen(seats[14])),
                     ("PS with a display failure", screen(seats[2], failed_display=True))])
    for title, view in examples:
        lines += ["## "+title, ""]
        for key, field in view.items():
            if key == "choices":
                lines.extend("- ○ "+x for x in field)
            elif key == "controls":
                lines.append(" · ".join(field))
            else:
                lines.append(f"**{field}**" if key in ("audience", "question") else field)
            lines.append("")
    return "\n".join(lines)


def figure(lookup):
    """Show observed grid points with no interpolation between design sizes."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 470" role="img">',
             '<title>Detecting a ten-point audience interaction with complete synthetic ballots</title>',
             '<desc>Blocked variation lowers power most for smaller samples. '
             'The private equivalence diagnostic needs more observations.</desc>',
             '<rect width="920" height="470" fill="#f9f8f4"/>',
             '<g font-family="system-ui, sans-serif" fill="#172e41">']

    def label(x, y, value, size=14, anchor="start", weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                     f'font-weight="{weight}">{value}</text>')

    label(30, 37, "How often does the study detect a ten-point gap?", 24, weight=700)
    label(30, 65, "Complete synthetic ballots   ·   16 observers per first reader   ·   16,384 trials per design", 15)
    colors = ("#14736B", "#B85134", "#625695")
    for x, title, color in zip((38, 266, 538),
                               ("Constant effect", "Varying effect by block",
                                "Constant effect + private equivalence"), colors):
        parts.append(f'<circle cx="{x}" cy="99" r="6" fill="{color}"/>')
        label(x+13, 104, title, 15)
    for pct in range(0, 101, 20):
        y = 389-2.45*pct
        line = 'stroke="#476276" stroke-dasharray="6 5"' if pct == 80 else 'stroke="#d3dada"'
        parts.append(f'<path d="M74 {y:.1f}H893" {line}/>')
        label(62, y+5, f"{pct}%", anchor="end")
    for i, n in enumerate((800, 1600, 3200, 3904, 4800, 6880, 12800)):
        x = 132+i*117
        label(x, 414, f"{n:,}", anchor="middle", weight=600)
        for j, (case, event) in enumerate((("audience", "positive"), ("block_gap", "positive"),
                                            ("audience", "joint"))):
            h = 245*lookup[case, n, 16][event]
            parts.append(f'<rect x="{x-33+23*j}" y="{389-h:.2f}" width="20" height="{h:.2f}" '
                         f'fill="{colors[j]}"/>')
    label(482, 448, "Assigned observers per experiment", 16, "middle", 600)
    return "\n".join(parts+["</g></svg>", ""])


def tables(rows, decisions):
    data = {(r["case"], r["n"], r["k"]): summary(r) for r in rows}
    baseline = ["| Artificial case | D input | Positive | Negative | Reject zero | Coverage | Private equivalent | Both | Naive positive |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in list(data.values())[:14]:
        rates = " | ".join(f"{r[key]:.2%}" for key in
                           ("positive", "negative", "reject", "coverage", "equivalent", "joint",
                            "naive_positive"))
        baseline.append(f'| {r["case"]} | {100*r["truth"]:.0f} | {rates} |')
    samples = ["| Observers | Blocks | First readers | Constant | Varying | Private equivalent¹ | Both¹ | Both² |",
               "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for n in (800, 1600, 3200, 3904, 4800, 6880, 12800):
        a, b = (data[case, n, 16] for case in ("audience", "block_gap"))
        samples.append(f'| {n:,} | {n//32} | {n//16} | {a["positive"]:.2%} | {b["positive"]:.2%} '
                       f'| {a["equivalent"]:.2%} | {a["joint"]:.2%} | {b["joint"]:.2%} |')
    scores = ["| Claim | Check | Result | Rule | Allowance | Verdict |",
              "| --- | --- | ---: | ---: | ---: | --- |"]
    exact = ("Assignment and disclosure", "Ballot recovery", "Missing completions", "Planning and quantiles")
    for i, r in enumerate(decisions):
        if i < 4:
            values = f"{exact[i]} | Pass | All | Exact"
        else:
            values = (f'{r["test"]} | {float(r["value"]):.2%} | {r["rule"]} {float(r["target"]):.0%}'
                      f' | ±{100*float(r["allowance"]):.0f} pp')
        scores.append(f'| {r["claim"]} | {values} | {r["verdict"]} |')
    losses = ["| Skips in each cell | Lower bound | Upper bound |",
              "| ---: | ---: | ---: |"]
    for r in (0, 1, 2, 3, 4, 5):
        lo, hi = population_bounds(.10, r/100)
        losses.append(f"| {r}% | {100*lo:.2f} | {100*hi:.2f} |")
    return data, dict(samples=samples, baseline=baseline, scores=scores, losses=losses)


def artifacts():
    rows = json.loads((HERE/"trials.json").read_text())["designs"]
    with (HERE/"verdicts.csv").open() as f:
        decisions = list(csv.DictReader(f))
    statuses = {r["claim"]: r["verdict"] for r in decisions}
    require(set(statuses) == {f"L{i}" for i in range(775, 789)}, "claim set changed")
    claims = (HERE.parents[1]/"claims"/"claims.yaml").read_text()
    for key, status in {"L774": "stated", **statuses}.items():
        record = claims.split(f"  - id: {key}\n")[1].split("  - id: ")[0]
        require(re.findall(r"^    status: (\S+)$", record, flags=re.M) == [status], key+" differs")
    data, sections = tables(rows, decisions)
    loss = next(r for r in rows if r["case"] == "loss")
    calls, mean, threshold = diagnostic(loss)
    require(calls == 314 and threshold == Fraction(1, 21)
            and float(mean) == data["loss", 3200, 16]["minimum"], "loss cross-check failed")
    report = PAPER.read_text()
    for name, table in sections.items():
        start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
        require(report.count(start) == report.count(end) == 1, "missing or repeated section")
        before, rest = report.split(start)
        report = before + start + "\n" + "\n".join(table) + "\n" + end + rest.split(end)[1]
    return {PAPER: report, HERE/"screens.md": screens(), HERE/"power.svg": figure(data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for path, content in artifacts().items():
        if args.write:
            path.write_text(content)
        else:
            require(path.read_bytes() == content.encode(), path.name+" differs")
        print(path.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
