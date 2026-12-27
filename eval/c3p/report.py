"""Regenerate C3p summaries and figure, with no new trials or decisions."""

import argparse
import csv
import json
from collections import Counter
from io import StringIO

from .model import ARMS, HERE, KEYS, M, N, RULES, SCALE
from .score import COUNT, DEN, ORDERS, SETS, TESTS, claim, score

REPORT = HERE.parent/"models"/"c3p.md"
START, END = "<!-- C3p results -->", "<!-- End C3p results -->"
FIELDS = ("B48", "B49", "B50", "E", "DE", "L", "DL")
LABELS = ("Initial ballots", "Next ballots", "Last display", "Original paths",
          "Interchanged paths", "Mean over paths", "Every path",
          "Early balance", "Early balance", "Early balance", "Early division",
          "Late balance", "Late balance", "Late balance", "Late division")
REGIONS = dict(min="≥1", reverse="≤−1", positive=">0", eq="within ±1", division="within ±1")


def encode(rows):
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def contributions(order, means):
    drops = {}
    mask = 0
    for i in order:
        next_mask = mask+(1 << (int(i)-1))
        drops["age"+i] = means[next_mask]-means[mask]
        mask = next_mask
    return {k: drops[k] for k in sorted(drops)}


def export(docs, refs):
    arms, intervals, paths, values, decisions = [], [], [], [], []
    for r, doc in docs.items():
        if score(r, doc["cells"]) != doc["claims"]:
            raise ValueError("Verdict changed")
        for j, (_, mode) in enumerate(TESTS):
            decisions.append(dict(claim=claim(r, j), rule=r, test=LABELS[j], region=mode,
                                  status=doc["claims"][claim(r, j)]))
        for route, voter in KEYS:
            key = route+"/"+voter
            cell = doc["cells"][key]
            ref = refs[r][key]
            who = dict(rule=r, route=route, voter=voter, scored=int(route != "0000"))
            for arm in ARMS:
                row = dict(**who, arm=arm, worlds=M)
                for f, count in cell["counts"][arm].items():
                    row[f] = count/(M*(2 if f.startswith("B") else 12))
                for f in ("E", "L"):
                    row[f] = (row[f+"A"]-row[f+"O"])/2
                    row["D"+f] = 1-row[f+"A"]-row[f+"O"]
                for f, p in ref["cells"][arm].items():
                    row[f+"_integrated"] = p
                arms.append(row)
            for bg in "PL":
                for f in FIELDS:
                    data = cell["direct"][bg][f]
                    ids = [claim(r, j) for j, (k, mode) in enumerate(TESTS)
                           if k not in SETS and ("D"+k if mode == "division" else k) == f]
                    z = ref["effects"][bg][f]
                    intervals.append(dict(**who, worlds=M, field=f, background=bg, order="",
                                          claims=" ".join(ids), estimate=data["estimate"],
                                          variance=data["variance"], lower=data["lower"],
                                          upper=data["upper"], integrated=z,
                                          outside=int(not data["lower"] <= z <= data["upper"])))
            means = [v/(N*SCALE) for v in cell["sums"]]
            for mask, mu in enumerate(means):
                ages = "".join(str(j+1) for j in range(5) if mask & 2**j)
                values.append(dict(**who, worlds=N, mask=mask, from_P=ages or "none", balance=mu))
            for order in (*ORDERS, "mean"):
                data = cell["orders"][order]
                ids = [claim(r, j) for j, (k, _) in enumerate(TESTS) if k in SETS and order in SETS[k]]
                intervals.append(dict(**who, worlds=N, field="G", background="", order=order,
                                      claims=" ".join(ids), **data, integrated=None, outside=None))
                if order != "mean":
                    increments = contributions(order, means)
                    if (abs(increments["age4"]-increments["age3"]-data["estimate"]) > 1e-12 or
                            abs(sum(increments.values())-(means[-1]-means[0])) > 1e-12):
                        raise ValueError("Path decomposition")
                    paths.append(dict(**who, order=order, **increments, G=data["estimate"]))
    if len(intervals) != COUNT or len(decisions) != 75 or len(paths) != 3600:
        raise ValueError("Incomplete tables")
    return {HERE/(name+".csv"): encode(rows) for name, rows in [
        ("cells", arms), ("intervals", intervals), ("hybrids", values),
        ("contributions", paths), ("verdicts", decisions)]}


def pp(x):
    if x == 0:
        return "0"
    digits = 6 if abs(100*x) < .0005 else 3
    return f"{100*x:+.{digits}f}".replace("-", "−")


def span(numbers):
    a, b = pp(min(numbers)), pp(max(numbers))
    return a if a == b else a+" to "+b


def estimate(e):
    return f"{pp(e['estimate'])} [{pp(e['lower'])}, {pp(e['upper'])}]"


def connected(doc):
    return {k: v for k, v in doc["cells"].items() if not k.startswith("0000")}


def joint(doc, *indices):
    results = [doc["claims"][claim(doc["rule"], j)] for j in indices]
    if "refuted" in results:
        return "refuted"
    return "stated" if "stated" in results else "reproduced"


def tables(docs):
    count = Counter(x for doc in docs.values() for x in doc["claims"].values())
    lines = [START, "", "### Registered decisions", "",
             f"Of 75 predictions, **{count['reproduced']} reproduced, "
             f"{count['refuted']} were refuted and {count['stated']} remained stated**. "
             "Stated means unresolved. L558 is separate. IDs follow rule order across the row.", "",
             "| Claims | Test | Points | U | W | R | V | T |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for j, (_, mode) in enumerate(TESTS):
        values = " | ".join(joint(d, j) for d in docs.values())
        lines.append(f"| {claim('U', j)}–{claim('T', j)[1:]} | {LABELS[j]} | {REGIONS[mode]} | {values} |")
    lines += ["", "### Joint tests", "",
              "| Rule | B48 and early minimum | Both plus late minimum | Division within one point twice |",
              "| --- | --- | --- | --- |"]
    for r, d in docs.items():
        lines.append(f"| {r} | {joint(d, 0, 8)} | {joint(d, 0, 8, 12)} | {joint(d, 10, 14)} |")
    for title, fields in [("Alternative share of new ballots", FIELDS[:3]),
                          ("Balance and division after the swap", FIELDS[3:])]:
        lines += ["", "### "+title, "", "F minus S, range of eight connected estimates in points.", "",
                  "| Rule | "+" | ".join(fields)+" |", "| --- |"+" ---: |"*len(fields)]
        for r, d in docs.items():
            rows = [c["direct"][b] for c in connected(d).values() for b in "PL"]
            lines.append(f"| {r} | "+" | ".join(span([row[f]["estimate"] for row in rows])
                                                for f in fields)+" |")
    lines += ["", "### Convex response across matching orders", "",
              "Age 4 contribution minus age 3, in points with simultaneous 95% limits. "
              "The last row averages the 120 orders in each world before computing uncertainty.", "",
              "| Path | 1100 A | 1100 B | 0011 A | 0011 B |",
              "| --- | ---: | ---: | ---: | ---: |"]
    cells = [docs["V"]["cells"][r+"/"+v]["orders"] for r, v in KEYS if r != "0000"]
    for name in (*SETS["original"], *SETS["switch"], "mean"):
        lines.append(f"| {name} | "+" | ".join(estimate(c[name]) for c in cells)+" |")
    lines += ["", "Each row below counts orders within a single comparison. "
              "A positive interval lies entirely above zero. A nonpositive interval ends at or below zero. "
              "Shared histories and repeated contributions make these counts dependent.", "",
              "| Route | Voter | Range of estimates | Positive | Nonpositive | Unresolved |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for (route, voter), orders in zip(KEYS[2:], cells, strict=True):
        rows = [orders[k] for k in ORDERS]
        plus = sum(e["lower"] > 0 for e in rows)
        minus = sum(e["upper"] <= 0 for e in rows)
        values = span([e["estimate"] for e in rows])
        lines.append(f"| {route} | {voter} | {values} | {plus} | {minus} | {120-plus-minus} |")
    return "\n".join(lines+["", END])

def chart(docs):
    """Timing diagram plus the four connected convex comparisons for each path."""
    ink, dim, teal, rust = "#132F49", "#455F72", "#006D62", "#AB4524"
    grid, paper = "#D4DFE4", "#F9FBFC"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="948" '
           'viewBox="0 0 1160 948" role="img" aria-labelledby="title desc">',
           '<title id="title">Seeing the alternative first and assigning credit to an older vote</title>',
           '<desc id="desc">Every response rule gives the alternative an initial advantage that '
           'reverses on the last display. With convex response the fourth pair contributes more '
           'than the third in the original paths and less when their matching order is reversed. '
           'Every mean interval over all orders includes zero.</desc>']

    def box(x, y, w, h, color, radius=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{radius}"/>')

    def label(x, y, text, size=16, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')

    def line(a, b, x, y, color=grid, width=1):
        svg.append(f'<path d="M{a:.2f} {b} L{x:.2f} {y}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-linecap="round"/>')

    box(0, 0, 1160, 948, paper)
    svg.append('<g font-family="Arial, Helvetica, sans-serif">')
    label(38, 34, "C3p   /   THE TIMING OF INFLUENCE", 15, teal, 700)
    label(38, 78, "A head start that disappears", 34, ink, 700)
    label(38, 113, "1    Show each side twice, changing which side appears first", 21, ink, 700)
    labels = (("Alternative", "Both", "Original"), ("Original", "Both", "Alternative"))
    label(38, 199, "F   Alternative first", 17, ink, 600)
    label(38, 244, "S   Original first", 17, ink, 600)
    label(38, 293, "Alternative vote share", 17, ink, 600)
    label(38, 317, "F minus S, points", 15, dim)
    for j, f in enumerate(FIELDS[:3]):
        x = 393+280*j
        label(x, 157, f"Tick {48+j}", 17, dim, 600, "middle")
        for i in range(2):
            name = labels[i][j]
            color = {"Alternative": teal, "Both": "#DFE8EE", "Original": rust}[name]
            box(x-126, 175+i*45, 252, 37, color, 5)
            label(x, 200+i*45, name, 17, ink if name == "Both" else "white", 600, "middle")
        values = [c["direct"][bg][f]["estimate"] for doc in docs.values()
                  for c in connected(doc).values() for bg in "PL"]
        label(x, 297, span(values), 18, teal if j < 2 else rust, 700, "middle")
    label(38, 359, "Ranges cover both connected routes, both voters, both histories and all five response rules.", 16, dim)
    label(38, 385, "None retained a one-point advantage in target balance at ticks 53–64 or 109–120.", 16, dim)
    line(38, 411, 1122, 411)
    label(38, 451, "2    Change the order used to measure each pair’s contribution", 21, ink, 700)
    label(38, 483, "Convex response. Age 4 minus age 3 contribution to late target balance, in percentage points.", 17, dim)
    label(38, 531, "Order from L to P", 16, dim, 600)
    label(901, 531, "Estimate range", 16, dim, 600)

    def pos(z):
        return 583+3600*z

    for z in (-.08, -.04, 0, .04, .08):
        label(pos(z), 531, f"{z:g}".replace("-", "−"), 15, dim, 500, "middle")
        line(pos(z), 547, pos(z), 853, dim if not z else grid, 1.6 if not z else 1)
    cells = [docs["V"]["cells"][r+"/"+v]["orders"] for r, v in KEYS if r != "0000"]
    for i, name in enumerate((*SETS["original"], *SETS["switch"], "mean")):
        y = 578+61*i
        line(38, y-31, 1122, y-31)
        caption = "Mean of 120" if name == "mean" else " → ".join(name)
        label(38, y+6, caption, 17, ink, 600)
        rows = [c[name] for c in cells]
        for j, e in enumerate(rows):
            h = y-15+10*j
            color = teal if e["lower"] > 0 else rust if e["upper"] < 0 else ink
            line(pos(100*e["lower"]), h, pos(100*e["upper"]), h, color, 2.2)
            svg.append(f'<circle cx="{pos(100*e["estimate"]):.2f}" cy="{h}" r="3.4" fill="{color}"/>')
        label(901, y+6, span([e["estimate"] for e in rows]), 16, ink, 600)
    line(38, 853, 1122, 853)
    label(38, 890, "Each row shows estimates and simultaneous 95% bounds for 1100 A, 1100 B, 0011 A and 0011 B, top to bottom.", 16, dim)
    label(38, 918, "Positive values assign more of the gap to age 4. Negative values assign more to age 3.", 16, dim)
    return "\n".join(svg+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    docs = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    refs = {r: json.loads((HERE/f"{r}-benchmark.json").read_text()) for r in RULES}
    files = export(docs, refs)
    files[HERE/"timing.svg"] = chart(docs)
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    files[REPORT] = before+tables(docs)+after
    for p, data in files.items():
        if args.check:
            if p.read_text() != data:
                raise ValueError(f"Stale {p.name}")
        else:
            p.write_text(data)


if __name__ == "__main__":
    main()
