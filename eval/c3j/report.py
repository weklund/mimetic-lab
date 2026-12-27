"""Rebuild the C3j result tables, raw rates, mixture residuals and comparison figure."""

import argparse
import csv
from io import StringIO
import json

from .model import ARMS, ENVIRONMENTS, HERE, N, OPENINGS, RULES
from .score import MATCHED, PREDICTIONS

REPORT = HERE.parent/"models"/"c3j.md"
START = "<!-- C3j tables -->"
END = "<!-- End C3j tables -->"
FIELDS = ("hit", "opposed", "opposed_only", "sustained", "terminal", "terminal_opposed",
          "alex", "casey", "aligned_a", "aligned_b", "component_opposed")
NAMES = ("Sign", "Diminishing", "Linear", "Convex", "Threshold")


def rate(row, route, field="hit"):
    arms = MATCHED if route == "M" else [route]
    if field not in row[arms[0]]:
        return None
    return sum(row[k][field] for k in arms)/(len(arms)*N)


def residual(envs, route, field):
    lo, mid, hi = (rate(envs[e], route, field) for e in ENVIRONMENTS)
    return None if mid is None else mid-(lo+hi)/2


def csv_files(data):
    rates, effects, mixture = StringIO(), StringIO(), StringIO()
    w, x, y = [csv.writer(f, lineterminator="\n") for f in (rates, effects, mixture)]
    w.writerow(["rule", "opening", "environment", "route", *[k+"_pct" for k in FIELDS]])
    x.writerow(["rule", "opening", "metric", "estimate_pp", "lower_pp", "upper_pp"])
    y.writerow(["rule", "opening", "route", *[k+"_residual_pp" for k in FIELDS]])
    for r, doc in data.items():
        for o in OPENINGS:
            envs = doc["cells"][o]
            for route in (*ARMS, "M"):
                for e in ENVIRONMENTS:
                    v = [rate(envs[e], route, f) for f in FIELDS]
                    w.writerow([r, o, e, route, *[100*z if z is not None else "" for z in v]])
                v = [residual(envs, route, f) for f in FIELDS]
                y.writerow([r, o, route, *[100*z if z is not None else "" for z in v]])
            for k, row in doc["effects"][o].items():
                x.writerow([r, o, k, *[row[p]*100 for p in ("estimate", "lower", "upper")]])
    return {"rates.csv": rates.getvalue(), "effects.csv": effects.getvalue(),
            "mixture.csv": mixture.getvalue()}


def pp(x):
    return f"{100*x:.2f}".replace("-", "−")


def interval(row):
    return "{} [{}, {}]".format(*(pp(row[k]) for k in ("estimate", "lower", "upper")))


def tables(data):
    out = [START, "", "### Unanimity under each evidence environment", "",
           "Entries give the gain in percentage points for M over local voting, with simultaneous "
           "95% intervals. M averages routes 1100 and 0011. The opposed start is a stress test.", "",
           "| Opening | Response | Shared | Independent | Opposing |",
           "| --- | --- | ---: | ---: | ---: |"]
    for o in OPENINGS:
        for r, name in zip(RULES, NAMES, strict=True):
            vals = [interval(data[r]["effects"][o][e+".Matched"]) for e in ENVIRONMENTS]
            out.append(f"| {o} | {name} ({r}) | "+" | ".join(vals)+" |")
    out += ["", "### Under opposing directions", "",
            "M against the private-only control on hits, then M against local voting on "
            "seven-tick spells, final agreement and the reduction in named opposition. "
            "All entries are percentage points.", "",
            "| Opening | Rule | Pressure | Sustained | Terminal | Opposition reduction |",
            "| --- | --- | ---: | ---: | ---: | ---: |"]
    for o in OPENINGS[:2]:
        for r in RULES:
            values = data[r]["effects"][o]
            cols = [interval(values["opposing."+k]) for k in
                    ("Pressure", "Sustained", "Terminal", "Opposition")]
            out.append(f"| {o} | {r} | "+" | ".join(cols)+" |")
    out += ["", "### Claim decisions", "",
            "Both main openings must pass. MatchedLoss uses the five-point equivalence band. "
            "All other rows require a five-point minimum. Stated means unresolved.", "",
            "| Test | U | W | R | V | T |", "| --- | --- | --- | --- | --- | --- |"]
    for j, metric in enumerate(PREDICTIONS):
        cells = []
        for i, r in enumerate(RULES):
            key = f"L{246+5*j+i}"
            claim = data[r]["claims"][key]
            if claim["metric"] != metric:
                raise ValueError(key)
            cells.append(key+" "+claim["status"])
        out.append("| "+metric.replace(".", " · ")+" | "+" | ".join(cells)+" |")
    return "\n".join(out+["", END])


def diagram(doc):
    navy, teal, gray = "#152c40", "#00796d", "#607589"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 564" width="1000" height="564" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Convex response and unanimity by evidence environment</title>',
        '<desc id="desc">The share of worlds ever unanimous falls as evidence diverges. '
        'Local voting loses more than the two cross-group routes in both openings.</desc>',
        '<rect width="1000" height="564" fill="#fff"/>',
        '<g font-family="Helvetica, Arial, sans-serif">',
    ]

    def text(x, y, s, size=16, color=navy, bold=False, anchor="start"):
        weight = 700 if bold else 400
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'fill="{color}" text-anchor="{anchor}">{s}</text>')

    def rect(x, y, w, h, color):
        parts.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="3" fill="{color}"/>')

    text(30, 43, "How often did all twelve agree?", 30, bold=True)
    text(30, 73, "Convex response  /  At least one unanimous vote by tick 120  /  32,768 worlds per opening", 17, gray)
    rect(30, 95, 16, 16, gray)
    text(55, 109, "Local voting (0000)")
    rect(256, 95, 16, 16, teal)
    text(281, 109, "Cross-group voting (M, mean of 1100 and 0011)")
    for col, o in enumerate(OPENINGS[:2]):
        x = 30+col*490
        text(x, 160, o.title()+" opening", 22, bold=True)
        for i, env in enumerate(ENVIRONMENTS):
            row = doc["cells"][o][env]
            y = 199+i*112
            gain = pp(doc["effects"][o][env+".Matched"]["estimate"])
            text(x, y, env.title(), 17, bold=True)
            text(x+439, y, "+"+gain+" points", 16, teal, True, "end")
            for j, (route, color) in enumerate((("0000", gray), ("M", teal))):
                value = rate(row, route)
                top = y+12+j*30
                rect(x, top, 366, 23, "#edf2f5")
                rect(x, top, 366*value, 23, color)
                text(x+439, top+18, pp(value)+"%", 16, color, True, "end")
    text(30, 542, "Bars span 0–100%. Gains use unrounded rates. The independent arm mixes the two extremes.", 16, gray)
    return "\n".join(parts+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    data = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    files = {HERE/k: v for k, v in csv_files(data).items()}
    files[HERE/"evidence.svg"] = diagram(data["V"])
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    files[REPORT] = before+tables(data)+after
    for p, text in files.items():
        if check:
            if p.read_text() != text:
                raise ValueError(f"Stale file {p.name}")
        else:
            p.write_text(text)


if __name__ == "__main__":
    main()
