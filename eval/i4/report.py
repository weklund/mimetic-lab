"""Draw selective recovery from the public archive and check its denominators."""

import argparse
import csv
from pathlib import Path

from .laws import BUDGETS, PRIMARY, require

HERE = Path(__file__).parent
STYLES = (("AC", "Reliability only", "#a34819", "2 4"),
          ("BC", "Two contrasting arms", "#006e68", "7 3"),
          ("ABCD", "All four arms", "#253e80", "0"))


def series():
    data = {}
    with (HERE/"public.csv").open() as file:
        for row in csv.DictReader(file):
            force = [float(row["force_"+k]) for k in PRIMARY]
            calls = [float(row["call_"+k]) for k in PRIMARY]
            require(abs(sum(force)-1) < 3e-10, "forced mass")
            require(abs(sum(calls)+float(row["unresolved"])-1) < 3e-10, "selective mass")
            rate = float(row["call_"+row["truth"][-1]])
            require(rate == float(row["correct"]), "correct column")
            require(abs(sum(calls)-rate-float(row["wrong"])) < 3e-10, "wrong column")
            data[row["truth"], row["design"], int(row["n"])] = rate
    require(len(data) == 111, "row count")
    return data


def figure(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1070 496" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">When does a confident label recover the rule?</title>',
           '<desc id="desc">Correct selective decision rates by sample size for imitation, '
           'learning and coordination. Unresolved trials remain in the denominator. '
           'The horizontal guide marks the 80 percent correct goal.</desc>',
           '<rect width="1070" height="496" fill="#fbfcfd"/>',
           '<g font-family="system-ui, sans-serif" fill="#182d43">']

    def text(x, y, label, size=14, bold=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                   f'font-weight="{bold}" font-size="{size}">{label}</text>')

    def line(x, y, end, color, width=1, dash="0"):
        svg.append(f'<path d="M{x} {y} H{end}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    text(28, 37, "When does a confident label recover the rule?", 26, 700)
    text(28, 65, "Chance of a correct selective decision across all trials, including those left unresolved", 16)
    for x, (arm, name, color, dash) in zip((28, 302, 644), STYLES, strict=True):
        line(x, 97, x+44, color, 3, dash)
        text(x+55, 102, f"{arm} · {name}", 15, 550)
    for j, (rule, name) in enumerate(zip(PRIMARY, ("Imitation", "Learning", "Coordination"),
                                          strict=True)):
        left = 74+335*j
        text(left+138, 146, name, 18, 650, "middle")
        for pct in (0, 25, 50, 80, 100):
            y = 392-pct*2.2
            line(left, y, left+275, "#86809c" if pct == 80 else "#d6dce4",
                 1.5 if pct == 80 else 1, "5 4" if pct == 80 else "0")
            if j == 0:
                text(left-10, y+5, f"{pct}%", 13, 400, "end")
        for i, n in enumerate(BUDGETS):
            text(left+i*55, 418, n, 14, 400, "middle")
        for design, _, color, dash in STYLES:
            points = [(left+i*55, 392-220*data[rule, design, n]) for i, n in enumerate(BUDGETS)]
            pairs = " ".join(f"{x},{y:.2f}" for x, y in points)
            svg.append(f'<polyline points="{pairs}" stroke="{color}" stroke-width="2.8" '
                       f'stroke-dasharray="{dash}" fill="none"/>')
            for x, y in points:
                svg.append(f'<circle cx="{x}" cy="{y:.2f}" r="3.3" fill="{color}"/>')
    text(535, 452, "Independent groups per trial, split equally across the included arms", 16, 550, "middle")
    text(535, 480, "The dashed guide marks 80% correct. The separate 5% ceiling on wrong calls is checked in the tables.", 14, 400, "middle")
    return "\n".join([*svg, "</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = figure(series())
    path = HERE/"recovery.svg"
    if args.check:
        require(path.read_text() == text, "stale figure")
    else:
        path.write_text(text)


if __name__ == "__main__":
    main()
