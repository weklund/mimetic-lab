"""Regenerate C3n decision tables, figure and machine-readable results."""

import argparse
import csv
import json
from collections import Counter
from io import StringIO

from .model import ARMS, FIELDS, HERE, N, ROUTES, RULES
from .score import TESTS, combine, score

REPORT = HERE.parent/"models"/"c3n.md"
START, END = "<!-- C3n results -->", "<!-- End C3n results -->"
JOINT = tuple(a+b for a in "AON" for b in "AON")
QUESTIONS = {
    "Displacement": (0, 1),
    "Persistence with similar division": (0, 1, 3, 4, 5),
    "Extended persistence": (0, 1, 3, 4, 5, 6, 7, 8),
    "Convergence at X": (8, 9, 10),
    "Recurrence": (11, 12),
}


def claim(rule, j):
    return "L"+str(417+5*j+RULES.index(rule))


def joint(cell):
    return dict(zip(JOINT, (x for row in cell["joint"] for x in row), strict=True))


def encode(rows):
    f = StringIO()
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue()


def export(data, refs):
    cells, effects, tables = [], [], []
    for r, doc in data.items():
        if score(r, doc["effects"]) != doc["claims"]:
            raise ValueError("Claims do not match interval decisions")
        for route in ROUTES:
            ref = refs[r][route]
            for arm in ARMS:
                cell = doc["cells"][route][arm]
                info = dict(rule=r, route=route, arm=arm, worlds=N)
                row = dict(info)
                for f, count in cell["counts"].items():
                    row.update({f+"_count": count, f: count/(12*N), f+"_numerical": ref["cells"][arm][f]})
                cells.append(row)
                for pair, count in joint(cell).items():
                    tables.append(dict(**info, early=pair[0], late=pair[1], count=count,
                                       probability=count/N, numerical=ref["cells"][arm][pair]))
        for e in doc["effects"]:
            route, field = e["route"], e["field"]
            key = e["voter"]+"-"+field
            ref = refs[r][route]
            ids = [claim(r, j) for j, (f, _) in enumerate(TESTS) if f == field]
            effects.append(dict(rule=r, claims=" ".join(ids), scored=int(route != "0000"),
                                **e, numerical=ref["effects"][key],
                                outside=int(key in ref["outside"])))
    return {HERE/"cells.csv": encode(cells), HERE/"intervals.csv": encode(effects),
            HERE/"first-targets.csv": encode(tables)}


def pp(value):
    return f"{value*100:+.3f}".replace("-", "−")


def tables(data):
    labels = Counter(x for d in data.values() for x in d["claims"].values())
    lines = [START, "", "### All 65 preregistered predictions", "",
             f"**{labels['reproduced']} reproduced, {labels['refuted']} refuted, "
             f"{labels['stated']} stated.** Each row assigns consecutive IDs from left to right. "
             "A stated claim remains unresolved. Test decisions use unrounded intervals.", "",
             "| IDs | Field | Test | U | W | R | V | T |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]

    def result(r, j):
        return data[r]["claims"][claim(r, j)]

    for j, (field, mode) in enumerate(TESTS):
        rule = {"min": "≥1", "eq": "within ±1", "positive": ">0"}[mode]
        values = " | ".join(result(r, j) for r in RULES)
        lines.append(f"| {claim('U', j)}–{claim('T', j)[1:]} | {field} | {rule} | {values} |")
    lines += ["", "### Joint requirements", "",
              "| Question | U | W | R | V | T |", "| --- | --- | --- | --- | --- | --- |"]
    for label, indices in QUESTIONS.items():
        vals = [combine([result(r, j) for j in indices]) for r in RULES]
        lines.append(f"| {label} | " + " | ".join(vals) + " |")
    lines += ["", "### Convex response V on the two connected routes", "",
              "Percentage points with simultaneous 95% intervals. A positive O or OO means "
              "less agreement for the original after four assignments. A positive A or AA means "
              "more for the alternative. D is the change in division.", "",
              "| Field | 1100 voter A | 1100 voter B | 0011 voter A | 0011 voter B |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for field in FIELDS:
        columns = [f"{pp(e['estimate'])} [{pp(e['lower'])}, {pp(e['upper'])}]"
                   for e in data["V"]["effects"] if e["route"] != "0000" and e["field"] == field]
        lines.append("| "+field+" | "+" | ".join(columns)+" |")
    lines += ["", "### Absolute levels under V", "",
              "Percentages of world-ticks for each window, then percentages of worlds for "
              "recurrence. AA and OO require the same first target in E and L.", "",
              "| Route | Arm | "+" | ".join(FIELDS)+" |", "| --- | --- |"+" ---: |"*11]
    for route in ROUTES[1:]:
        for arm in ARMS:
            row = data["V"]["cells"][route][arm]
            vals = [row["counts"][f]/12 for f in FIELDS[:9]] + [joint(row)[f] for f in FIELDS[9:]]
            lines.append(f"| {route} | {arm} | "+" | ".join(f"{100*v/N:.3f}" for v in vals)+" |")
    return "\n".join(lines+["", END])


def diagram(doc):
    """Four separate simultaneous intervals per row, on a common point scale."""
    ink, muted, line = "#132F42", "#486174", "#CDDBDF"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="762" '
           'viewBox="0 0 1160 762" role="img" aria-labelledby="title desc">',
           '<title id="title">How long does the shift in target last?</title>',
           '<desc id="desc">Four versus one reversal under convex response. In ticks '
           '109–120, both target shifts exceed one percentage point while division is '
           'within one point. In ticks 229–240 all three differences fit within one point. '
           'Four separate simultaneous intervals per row.</desc>',
           '<rect width="1160" height="762" fill="#F9FBFB"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def text(x, y, value, size=16, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    def stroke(x, y, u, v, color, width=1):
        svg.append(f'<path d="M{x:.2f} {y} L{u:.2f} {v}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-linecap="round"/>')

    def x(points):
        return 432+78*points

    text(36, 36, "C3n   /   CONVEX RESPONSE   •   TWO CONNECTED ROUTES", 15, "#066557", 700)
    text(36, 81, "How long does the shift in target last?", 33, ink, 700)
    text(36, 113, "Four reversals compared with one at the same final tick. Differences in percentage points.", 18, muted)
    text(36, 157, "Window and outcome", 16, muted, 700)
    text(945, 157, "Estimate range", 16, muted, 700)
    for j, (w, ticks) in enumerate(zip("ELX", ("36–47", "109–120", "229–240"), strict=True)):
        y = 180+166*j
        svg.append(f'<rect x="{x(-1)}" y="{y}" width="156" height="154" fill="#E0ECE9"/>')
        for p in range(-2, 7):
            stroke(x(p), y, x(p), y+154, "#748E95" if p == 0 else line, 1.6 if p == 0 else 1)
            if j == 0:
                text(x(p), 157, str(p).replace("-", "−"), 16, muted, 500, "middle")
        stroke(36, y, 1124, y, line)
        text(36, y+24, "TICKS "+ticks, 15, muted, 700)
        for q, (key, label, color) in enumerate([
            ("A", "Alternative gain", "#006D60"),
            ("O", "Original loss", "#A94725"),
            ("D", "Division change", "#3B5290")]):
            top = y+49+41*q
            text(36, top+5, label, 17, color, 600)
            rows = [e for e in doc["effects"] if e["route"] != "0000" and e["field"] == w+key]
            for k, e in enumerate(rows):
                cy = top-12+8*k
                stroke(x(100*e["lower"]), cy, x(100*e["upper"]), cy, color, 2)
                svg.append(f'<circle cx="{x(100*e["estimate"]):.2f}" cy="{cy}" r="3" fill="{color}"/>')
            values = [100*e["estimate"] for e in rows]
            text(945, top+5, f"{min(values):+.3f} to {max(values):+.3f}".replace("-", "−"), 16, ink)
    stroke(36, 678, 1124, 678, line)
    text(36, 710, "Dots show estimates with simultaneous 95% intervals. Each row shows 1100 A, 1100 B, 0011 A and 0011 B from top to bottom.", 16, muted)
    text(36, 737, "Shading marks ±1 point. Original loss is one minus four. Alternative gain and division change are four minus one.", 16, muted)
    return "\n".join(svg+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    docs = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    refs = {r: json.loads((HERE/f"{r}-benchmark.json").read_text()) for r in RULES}
    files = export(docs, refs)
    files[HERE/"identity.svg"] = diagram(docs["V"])
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    files[REPORT] = before+tables(docs)+after
    for p, contents in files.items():
        if check:
            if p.read_text() != contents:
                raise ValueError(f"Stale {p.name}")
        else:
            p.write_text(contents)


if __name__ == "__main__":
    main()
