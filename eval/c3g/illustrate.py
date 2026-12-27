"""Render the C3g response comparison and both numerical report tables."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).parent
DOC = HERE.parent / "models" / "c3g.md"
FIGURE = HERE / "reinforcement.svg"
FAMILIES = {"U": "Sign", "W": "Diminishing", "R": "Linear", "V": "Convex", "T": "Threshold"}
START = "<!-- C3g tables -->"
END = "<!-- End C3g tables -->"


def points(value):
    return f"{value*100:.2f}".replace("-", "−")


def chart(intervals):
    ink, gray, blue, red = "#142e46", "#50657a", "#075f86", "#aa461f"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="616" '
        'viewBox="0 0 1120 616" role="img" aria-labelledby="title desc">',
        '<title id="title">Earlier repeats minus earlier first display</title>',
        '<desc id="desc">Primary opening. The convex gap drops from 13.04 to 2.11 points '
        'when the schedule advances both interventions by three turns in total. '
        'Intervals include the five-point boundary in the latter case.</desc>',
        '<rect width="1120" height="616" fill="#ffffff"/>',
        '<g font-family="Helvetica, Arial, sans-serif">',
    ]

    def label(x, y, s, size=18, color=ink, weight=400, anchor="start"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'text-anchor="{anchor}" fill="{color}">{s}</text>')

    def x(p):
        return 386 + p*32

    def mark(px, y, grid, color):
        if grid == "P":
            lines.append(f'<circle cx="{px}" cy="{y}" r="6.5" fill="{color}"/>')
        else:
            lines.append(f'<path d="M{px} {y-8}l8 8-8 8-8-8z" fill="{color}"/>')

    label(30, 43, "How much more do earlier repeats contribute?", 30, weight=700)
    label(30, 76, "Difference in whole-group unanimity by turn 240   ·   Primary opening   ·   Percentage points", 19, gray)
    mark(39, 111, "P", blue)
    label(57, 117, "P    Two turns per display", 18, blue, 600)
    mark(353, 111, "M", red)
    label(372, 117, "M    Three turns in total", 18, red, 600)
    lines.append('<rect x="695" y="101" width="24" height="18" fill="#e3eee9"/>')
    label(729, 117, "Within five points of zero", 18, gray)
    lines.append('<rect x="226" y="140" width="320" height="370" fill="#e3eee9"/>')
    for tick in (-5, 0, 5, 10, 15):
        color = "#708494" if tick == 0 else "#b5c6ce"
        lines.append(f'<path d="M{x(tick)} 140v370" stroke="{color}" stroke-width="1.5"/>')
        label(x(tick), 538, str(tick).replace("-", "−"), 17, gray, 500, "middle")
    for i, (rule, name) in enumerate(FAMILIES.items()):
        center = 177 + i*74
        label(30, center+7, rule, 20, gray, 600)
        label(63, center+7, name, 20, weight=600)
        lines.append(f'<path d="M30 {center+37}h1060" stroke="#d6e1e7"/>')
        for grid, offset, color in (("P", -14, blue), ("M", 14, red)):
            y = center+offset
            row = intervals[f"primary/{grid}/{rule}/D"]
            left, right = (round(x(100*row[k]), 2) for k in ("lower", "upper"))
            lines.append(f'<path d="M{left} {y}H{right}M{left} {y-5}v10M{right} {y-5}v10" '
                         f'stroke="{color}" stroke-width="3"/>')
            mark(round(x(100*row["estimate"]), 2), y, grid, color)
            label(1080, y+6, points(row["estimate"]), 19, color, 600, "end")
    label(30, 574, "Positive values favor earlier repeats. Negative values favor an earlier first display.", 17, gray)
    label(30, 599, "Whiskers show simultaneous 95% intervals over all 150 registered estimates.", 17, gray)
    return "\n".join([*lines, "</g>", "</svg>", ""])


def tables(result):
    output = [
        "### Decisions for L166 through L190", "",
        "The last column uses the claim map vocabulary. A stated result remains unresolved. "
        "All estimates and limits are percentage points, rounded only for display.", "",
        "| Claim | Opening | Grid | Rule | Effect | Criterion | Estimate | Simultaneous 95% interval | Status |",
        "| --- | --- | --- | --- | --- | --- | ---: | ---: | --- |",
    ]
    for name, claim in sorted(result["claims"].items()):
        opening, grid, rule, metric = claim["key"].split("/")
        target = "±5" if claim["criterion"] == "equivalence" else "≥ 5"
        entry = result["intervals"][claim["key"]]
        low, high = points(entry["lower"]), points(entry["upper"])
        output.append(f"| {name} | {opening} | {grid} | {rule} | {metric} | {target} | "
                      f"{points(entry['estimate'])} | [{low}, {high}] | {claim['status']} |")
    for opening in ("primary", "split"):
        output.extend(["", f"### {opening.title()} opening by schedule", "",
                       "| Grid | Rule | EE % | EL % | LE % | LL % | A | B | D | J | I |",
                       "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
        for grid in "PCM":
            for rule in FAMILIES:
                rates = [result["cells"][f"{opening}/{grid}{arm}/{rule}"]["hit"]
                         / result["groups_per_cell"] for arm in ("EE", "EL", "LE", "LL")]
                effects = [result["intervals"][f"{opening}/{grid}/{rule}/{k}"]["estimate"]
                           for k in "ABDJI"]
                values = " | ".join(map(points, rates+effects))
                output.append(f"| {grid} | {rule} | {values} |")
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = json.loads((HERE/"results.json").read_text())
    text = DOC.read_text()
    before, rest = text.split(START)
    _, after = rest.split(END)
    report = before + START + "\n\n" + tables(result) + "\n\n" + END + after
    for path, value in ((DOC, report), (FIGURE, chart(result["intervals"]))):
        if args.check:
            if path.read_text() != value:
                raise ValueError(f"Stale {path.name}")
        else:
            path.write_text(value)


if __name__ == "__main__":
    main()
