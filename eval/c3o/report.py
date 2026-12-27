"""Generate the C3o tables and figure from the archived observations and predictions."""

import argparse
import csv
import json
from collections import Counter
from io import StringIO

from .model import ARMS, HERE, N, ROUTES, RULES
from .score import TESTS, score

REPORT = HERE.parent/"models"/"c3o.md"
START, END = "<!-- C3o results -->", "<!-- End C3o results -->"
QUESTIONS = {"Natural shift": (0, 1, 2), "Early hidden-position effect": (11, 12),
             "Persistent hidden-position effect": (11, 12, 13, 14)}


def claim(rule, j):
    return "L"+str(483+5*j+RULES.index(rule))


def encode(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def result(doc, j):
    return doc["claims"][claim(doc["rule"], j)]


def combined(doc, indices):
    labels = [result(doc, j) for j in indices]
    if "refuted" in labels:
        return "refuted"
    return "stated" if "stated" in labels else "reproduced"


def depth(doc):
    if combined(doc, QUESTIONS["Natural shift"]) != "reproduced":
        return "No established natural shift"
    states = [result(doc, j) for j in range(7, 11)]
    k = max([0]+[j+1 for j, v in enumerate(states) if v != "reproduced"])+1
    kind = "sharp" if all(x == "refuted" for x in states[:k-1]) else "sufficient"
    return f"{k} ({kind})"


def export(data, refs):
    cells, intervals, verdicts = [], [], []
    for rule, doc in data.items():
        if doc["claims"] != score(rule, doc["effects"]):
            raise ValueError("Inconsistent verdicts")
        for j, (k, field, mode) in enumerate(TESTS):
            verdicts.append(dict(claim=claim(rule, j), rule=rule, depth=k, field=field,
                                 region=mode, status=result(doc, j)))
        for key, arms in doc["cells"].items():
            route, voter = key.split("/")
            ref = refs[rule][key]
            for a in ARMS:
                c = arms[a]
                row = dict(rule=rule, route=route, voter=voter, arm=a, worlds=N)
                for f in ("EA", "EO", "LA", "LO", "B"):
                    row[f+"_count"] = c[f]
                    row[f] = c[f]/(N*(2 if f == "B" else 12))
                for f in "EL":
                    row[f] = (row[f+"A"]-row[f+"O"])/2
                row["D"] = 1-row["LA"]-row["LO"]
                for f in ("EA", "EO", "LA", "LO", "E", "L", "D", "B"):
                    row[f+"_conditional"] = ref["conditional"][a][f]
                    row[f+"_integrated"] = ref["integrated"].get(a, {}).get(f)
                cells.append(row)
        for e in doc["effects"]:
            key = e["route"]+"/"+e["voter"]
            name = "-".join(e[k] for k in ("treatment", "control", "field"))
            ref = refs[rule][key]["effects"][name]
            ids = [claim(rule, j) for j, (k, f, _) in enumerate(TESTS)
                   if k == e["depth"] and f == e["field"]]
            row = dict(rule=rule, claims=" ".join(ids), scored=int(bool(ids) and e["route"] != "0000"), **e)
            for kind in ("conditional", "integrated"):
                value = ref.get(kind)
                row[kind] = value
                row[kind+"_outside"] = None if value is None else int(not e["lower"] <= value <= e["upper"])
            intervals.append(row)
    return {HERE/"cells.csv": encode(cells), HERE/"intervals.csv": encode(intervals),
            HERE/"verdicts.csv": encode(verdicts)}


def selected(doc, k, f):
    return [e for e in doc["effects"] if e["route"] != "0000" and
            e["depth"] == k and e["field"] == f]


def pp(x):
    if x == 0:
        return "0"
    digits = 6 if abs(100*x) < .0005 else 3
    return f"{100*x:+.{digits}f}".replace("-", "−")


def span(doc, k, f):
    values = [e["estimate"] for e in selected(doc, k, f)]
    if min(values) == max(values):
        return pp(values[0])
    return f"{pp(min(values))} to {pp(max(values))}"


def tables(data):
    totals = Counter(v for d in data.values() for v in d["claims"].values())
    lines = [START, "", "### Registered simulation decisions", "",
             f"Of 75 predictions, **{totals['reproduced']} reproduced, {totals['refuted']} were "
             f"refuted and {totals['stated']} {'remains' if totals['stated'] == 1 else 'remain'} stated**. "
             "Stated means unresolved. "
             "The theorem is separate. IDs run from left to right in rule order.", "",
             "| IDs | Comparison | Field | Region | U | W | R | V | T |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for j, (k, f, mode) in enumerate(TESTS):
        desc = {"0": "Natural", "H": "Hidden"}.get(k, "Match "+k)
        region = "≥1" if mode == "min" else "within ±1"
        labels = " | ".join(result(data[r], j) for r in RULES)
        lines.append(f"| {claim('U', j)}–{claim('T', j)[1:]} | {desc} | {f} | {region} | {labels} |")
    lines += ["", "### Joint requirements", "",
              "| Rule | Natural shift | Matching depth | Early hidden effect | Persistent hidden effect |",
              "| --- | --- | --- | --- | --- |"]
    for r, doc in data.items():
        base, immediate, late = [combined(doc, group) for group in QUESTIONS.values()]
        lines.append(f"| {r} | {base} | {depth(doc)} | {immediate} | {late} |")
    lines += ["", "### Late target balance by matching depth", "",
              "Ranges of point estimates in percentage points over the connected comparisons. "
              "Depth zero uses four comparisons. Each positive depth includes eight, covering both "
              "directions. Five is an exact control.", "",
              "| Newest pairs matched | U | W | R | V | T |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for k in "012345":
        lines.append(f"| {k} | "+" | ".join(span(data[r], k, "L") for r in RULES)+" |")
    lines += ["", "### Swapping the hidden pairs", "",
              "HA minus HO, in percentage points. Each range covers four comparisons.", "",
              "| Rule | B at 49 | E at 53–64 | L at 109–120 | D at 109–120 |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for r in RULES:
        lines.append(f"| {r} | "+" | ".join(span(data[r], "H", f) for f in "BELD")+" |")
    lines += ["", "### Convex response in detail", "",
              "Percentage points with simultaneous 95% bounds. P1 − L holds the newest pair "
              "at its L value. P − L1 holds it at its P value. The same convention applies "
              "to every depth.", "",
              "| Comparison | Field | 1100 voter A | 1100 voter B | 0011 voter A | 0011 voter B |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for k, fs in [("0", "ELD"), *((str(i), "L") for i in range(1, 6)), ("H", "BELD")]:
        for f in fs:
            rows = {}
            for e in selected(data["V"], k, f):
                label = e["treatment"]+" − "+e["control"]
                rows.setdefault(label, []).append(
                    f"{pp(e['estimate'])} [{pp(e['lower'])}, {pp(e['upper'])}]")
            for name, cols in rows.items():
                lines.append(f"| {name} | {f} | "+" | ".join(cols)+" |")
    return "\n".join(lines+["", END])


def diagram(doc):
    """Two interventions with distinct roles. Show individual bounds on a common scale."""
    ink, teal, rust, gray = "#15354A", "#006D60", "#AC4622", "#465F70"
    line, paper = "#D2DFE1", "#F9FBFB"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="976" '
           'viewBox="0 0 1160 976" role="img" aria-labelledby="title desc">',
           '<title id="title">Which past votes can still change the simulated group?</title>',
           '<desc id="desc">A swap of the third and sixth pairs preserves visible votes '
           'at tick 48. The third pair becomes visible at 49. In the separate matching '
           'experiment under convex response, matching the two newest pairs brings late '
           'target balance within one percentage point. Whether one suffices remains open. '
           'Five give identical future rosters under shared inputs.</desc>']

    def box(x, y, w, h, color, radius=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    def text(x, y, label, size=16, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{label}</text>')

    def stroke(x, y, u, v, color, width=1):
        svg.append(f'<path d="M{x:.2f} {y} L{u:.2f} {v}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-linecap="round"/>')

    box(0, 0, 1160, 976, paper)
    svg.append('<g font-family="Arial, Helvetica, sans-serif">')
    text(38, 36, "C3o   /   THE MEMORY OF THE CROWD", 15, teal, 700)
    text(38, 80, "Which past votes can still change the simulated group?", 32, ink, 700)
    text(38, 122, "1    Swap two pairs while holding the next visible posts fixed", 21, ink, 700)
    text(38, 152, "Each column represents a pair of ballots after tick 47. The two histories have identical group totals.", 17, gray)
    for j, label in enumerate(("Pair age", "Visible at 48", "HA", "HO", "At tick 49")):
        text(38, 197+35*j, label, 16, gray, 700)
    for age in range(1, 7):
        cx = 130+151*age
        hidden = age in (3, 6)
        text(cx, 197, str(age), 17, ink, 700, "middle")
        text(cx, 232, "No" if hidden else "Yes", 16, gray, 500, "middle")
        for j in range(2):
            is_alt = (age == 3) == (j == 0)
            box(cx-70, 245+j*35, 140, 30, (teal if is_alt else rust) if hidden else "#E5ECEE", 5)
            label = ("Alternative" if is_alt else "Original") if hidden else "Unchanged"
            text(cx, 266+j*35, label, 16, "white" if hidden else gray, 600, "middle")
        label = {1: "Visible", 2: "Hidden", 3: "Now visible", 4: "Visible",
                 5: "Hidden", 6: "Gone"}[age]
        text(cx, 337, label, 16, teal if age == 3 else gray, 700 if hidden else 400, "middle")
    stroke(38, 365, 1122, 365, line)
    text(38, 405, "2    Match the newest pairs between the two reversal schedules", 21, ink, 700)
    text(38, 436, "Convex response, ticks 109–120. Two pairs suffice for the shaded ±1 point band. Whether one suffices is open.", 17, gray)
    text(38, 481, "Pairs matched", 16, gray, 700)
    text(906, 481, "Estimate range (points)", 16, gray, 700)

    def x(p):
        return 236+350*p

    box(x(-.1), 498, 385, 390, "#DDEDE7")
    for p in [0, .25, .5, .75, 1, 1.25, 1.5, 1.75]:
        stroke(x(p), 498, x(p), 888, "#83A497" if p in (0, 1) else line, 1.5 if p in (0, 1) else 1)
        text(x(p), 481, f"{p:g}", 16, gray, 500, "middle")
    for k in range(6):
        y = 530+65*k
        rows = selected(doc, str(k), "L")
        stroke(38, y-32, 1120, y-32, line)
        text(38, y+6, {0: "0   Natural", 5: "5   Exact"}.get(k, str(k)), 17, ink, 600)
        for j, e in enumerate(rows):
            cy = y+(j-(len(rows)-1)/2)*6
            color = ink if k in (0, 5) else teal if e["control"] == "L" else rust
            stroke(x(100*e["lower"]), cy, x(100*e["upper"]), cy, color, 2)
            svg.append(f'<circle cx="{x(100*e["estimate"]):.2f}" cy="{cy}" r="2.7" fill="{color}"/>')
        text(906, y+6, span(doc, str(k), "L"), 16, ink, 600)
    stroke(38, 888, 1120, 888, line)
    text(38, 921, "Each dot shows a late target balance difference with simultaneous 95% bounds. Both voters and routes are shown.", 16, gray)
    text(38, 950, "Teal holds the copied pairs at their one-reversal values. Orange holds them at their four-reversal values.", 16, gray)
    return "\n".join(svg+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    docs = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    refs = {r: json.loads((HERE/f"{r}-benchmark.json").read_text()) for r in RULES}
    files = export(docs, refs)
    files[HERE/"memory.svg"] = diagram(docs["V"])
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
