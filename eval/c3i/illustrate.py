"""Rebuild the C3i graph illustration, route data and decision tables."""

import argparse
import json
from pathlib import Path

from .routes import ROUTES, components, panel

HERE = Path(__file__).parent
REPORT = HERE.parent / "models" / "c3i.md"
RULES = {"U": "Sign", "W": "Diminishing", "R": "Linear", "V": "Convex", "T": "Threshold"}
STARTS = ("primary", "split", "opposed")
START, END = "<!-- C3i tables -->", "<!-- End C3i tables -->"


def pp(f):
    return f"{f*100:.2f}".replace("-", "−")


def diagram(result):
    ink, blue, pale, gray = "#142f44", "#036979", "#c6ece8", "#536777"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="595" '
        'viewBox="0 0 1100 595" role="img" aria-labelledby="title desc">',
        '<title id="title">Who can reach voter A0?</title>',
        '<desc id="desc">Two cross-group sources on every panel. With 1001 only six voters '
        'are connected to A0. With 1010 all twelve are connected. The convex hit rates '
        'in the primary opening are 68.20% and 79.53% respectively.</desc>',
        '<rect width="1100" height="595" fill="white"/>',
        '<g font-family="Helvetica, Arial, sans-serif">',
    ]

    def text(x, y, s, size=18, color=ink, bold=False, anchor="start"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'fill="{color}" text-anchor="{anchor}">{s}</text>')

    def dot(x, y, color):
        border = 'stroke="#95aab4" stroke-width="2" stroke-dasharray="4 4"' if color == "white" else ""
        lines.append(f'<circle cx="{x}" cy="{y}" r="26" fill="{color}" {border}/>')

    text(31, 45, "Who can reach voter A0?", 33, bold=True)
    text(31, 81, "Both routes show two votes from the other group at every turn. All four display ages are fixed.", 20, gray)
    for x, color, name in [(33, ink, "Recipient"), (218, blue, "Direct source"),
                           (452, pale, "Indirect source"), (699, "white", "No path to A0")]:
        lines.append(f'<rect x="{x}" y="109" width="19" height="19" rx="5" '
                     f'fill="{color}" stroke="#8ba3ac"/>')
        text(x+29, 125, name, 18, gray)
    for offset, route, label in ((0, "1001", "Two components of six"), (530, "1010", "One connected group")):
        center = 285+offset
        lines.append(f'<rect x="{30+offset}" y="151" width="510" height="332" rx="14" fill="#f3f7f8"/>')
        text(center, 190, route+"   ·   "+label, 22, ink, True, "middle")
        direct = {(g, t % 6) for g, t in panel(route, 0, 0)}
        reached = next(c for c in components(route) if (0, 0) in c)
        for g in range(2):
            for i in range(6):
                v = g, i
                color = ink if v == (0, 0) else blue if v in direct else pale if v in reached else "white"
                x, y = center-200+i*80, 245+g*75
                dot(x, y, color)
                text(x, y+6, "AB"[g]+str(i), 18, "white" if color in (ink, blue) else ink, True, "middle")
        lags = " and ".join(str(age) for age, bit in zip((1,2,4,5), route) if bit == "1")
        text(center, 379, "Other group at ages "+lags, 18, gray, False, "middle")
        rate = result["cells"]["primary"][route]["hit"]/result["worlds"]
        text(center, 436, pp(rate)+"%", 35, blue, True, "middle")
        text(center, 464, "reached unanimity", 17, gray, False, "middle")
    text(31, 524, "Convex response   ·   Primary opening   ·   32,768 worlds per route   ·   120 paired updates", 18, ink, True)
    text(31, 560, "Colors show possible paths over successive turns. The registered comparison averages three", 18, gray)
    text(31, 584, "connected routes. Route 1010 is one of them.", 18, gray)
    return "\n".join([*lines, "</g>", "</svg>", ""])


def summaries(data):
    out = ["### Contact levels", "",
           "The baseline column is a hit percentage for 0000. The next four columns give changes in "
           "percentage points from that baseline. Two averages the five connected two-cross routes. "
           "Four is 1111. The last column compares Four with One directly.", "",
           "| Start | Rule | Baseline % | One | Two | Three | Four | Extra |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for o in STARTS:
        for r, result in data.items():
            effects = result["effects"][o]
            values = [result["cells"][o]["0000"]["hit"]/result["worlds"]]
            values.extend(effects[k]["estimate"] for k in ("One", "Two", "Three", "1111", "Extra"))
            out.append(f"| {o} | {r} | " + " | ".join(map(pp, values)) + " |")
    out.extend(["", "### Registered comparisons with equal adjacent overlap", "",
                "Matched and Reach give changes in whole-group hits. Opposition gives the fall in "
                "opposing named groups. All entries are percentage points with simultaneous 95% intervals.", "",
                "| Start | Rule | Matched | Reach | Opposition |", "| --- | --- | ---: | ---: | ---: |"])
    for o in STARTS:
        for r, result in data.items():
            values = []
            for key in ("Matched", "Reach", "Opposition"):
                row = result["effects"][o][key]
                values.append(f"{pp(row['estimate'])} [{pp(row['lower'])}, {pp(row['upper'])}]")
            out.append(f"| {o} | {r} | " + " | ".join(values) + " |")
    out.extend(["", "### Claim decisions", "",
                "The first four tests and Extra require primary and split separately. The fifth tests "
                "Matched from the opposed start alone. Extra uses the ±5 band. All other tests use a "
                "five-point minimum.", "",
                "| Rule | One | Matched | Reach | Opposition | Opposed start | Extra |",
                "| --- | --- | --- | --- | --- | --- | --- |"])
    for r, result in data.items():
        cells = [f"{key} {row['status']}" for key, row in sorted(result["claims"].items())]
        out.append(f"| {r} · {RULES[r]} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def details(data):
    rows = ["opening,rule,route,hit_pct,opposed_pct,opposed_only_pct,component_opposed_pct,"
            "both_internal_pct,terminal_pct,sustained_pct,hit_gain_pp,lower_pp,upper_pp"]
    metrics = ("hit", "opposed", "opposed_only", "component_opposed",
               "both_internal", "terminal", "sustained")
    for o in STARTS:
        for r, result in data.items():
            for route in ROUTES:
                cell = result["cells"][o][route]
                values = [str(100*cell[k]/result["worlds"]) if k in cell else "" for k in metrics]
                effect = result["effects"][o].get(route)
                values += [str(100*effect[k]) if effect else "" for k in ("estimate", "lower", "upper")]
                rows.append(",".join([o, r, route, *values]))
    return "\n".join(rows)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    before, rest = REPORT.read_text().split(START)
    _, after = rest.split(END)
    doc = before+START+"\n\n"+summaries(data)+"\n\n"+END+after
    for path, value in ((REPORT, doc), (HERE/"reach.svg", diagram(data["V"])),
                        (HERE/"comparisons.csv", details(data))):
        if args.check:
            if path.read_text() != value:
                raise ValueError(f"Stale {path.name}")
        else:
            path.write_text(value)


if __name__ == "__main__":
    main()
