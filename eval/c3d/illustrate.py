"""Recreate the report figure and the post-run conditional survival calculation."""

import argparse
import csv
from pathlib import Path

import numpy as np

from .model import GROUPS, PEOPLE, RULES, pressure

HERE = Path(__file__).parent


def survival(rule, last):
    """Given full unanimity and H, keeping it leaves every next exposure at 11."""
    shift = pressure(rule, np.array([11.]), last).item()

    def same(x):
        a = 2**((shift+x)/2)
        return a/(a + 1/a + 2)

    return shift, *((p*same(1) + (1-p)*same(-1))**PEOPLE for p in (1/3, 2/3))


def table():
    rows = ["calibration,rule,shift_at_11,hold_opposed,hold_aligned"]
    for last in (4, 11):
        for rule in RULES:
            numbers = ",".join(f"{v:.10f}" for v in survival(rule, last))
            rows.append(f"{last},{rule},{numbers}")
    return "\n".join(rows) + "\n"


def figure():
    lines = (("V", "Convex", "#9f371d"), ("R", "Linear", "#0b6b64"),
             ("W", "Diminishing", "#7150a2"))
    with (HERE / "trajectories.csv").open() as f:
        data = [r for r in csv.DictReader(f)
                if r["setting"] == "primary" and r["memory"] == "full"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 372" role="img">',
           '<title>Full memory with one initial supporter and calibration through four</title>',
           '<desc>Almost every linear group reaches unanimity. Fewer than one in six '
           'are unanimous at the end. The convex groups almost all stay together.</desc>',
           '<rect width="960" height="372" fill="#fcfbf7"/>',
           '<g font-family="system-ui, sans-serif" fill="#203039" font-size="14">']
    for j, (_, name, color) in enumerate(lines):
        x = 265 + 160*j
        out.append(f'<rect x="{x}" y="20" width="22" height="5" fill="{color}"/>')
        out.append(f'<text x="{x+30}" y="28">{name}</text>')
    for col, (field, title) in enumerate((("ever", "Reached unanimity by this update"),
                                          ("unanimous", "Unanimous at this update"))):
        x = 64 + 477*col
        out.append(f'<text x="{x}" y="66" font-size="19" font-weight="600">{title}</text>')
        for pct in range(0, 101, 25):
            y = 300 - 2.1 * pct
            out.append(f'<path d="M{x},{y}h380" stroke="#ccd3d3"/>')
            out.append(f'<text x="{x-10}" y="{y+5}" text-anchor="end">{pct}%</text>')
        for tick in range(0, 241, 60):
            out.append(f'<text x="{x + 380*tick/240}" y="324" text-anchor="middle">{tick}</text>')
        out.append(f'<text x="{x+190}" y="351" text-anchor="middle">Updates</text>')
        for rule, _, color in lines:
            points = [f"{x},300"]
            for r in data:
                if r["rule"] == rule:
                    u = int(r["update"])
                    y = 300 - 210 * int(r[field])/GROUPS
                    points.append(f"{x + 380*u/240:.2f},{y:.2f}")
            coords = " ".join(points)
            out.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.7" '
                       f'stroke-linejoin="round" points="{coords}"/>')
    return "\n".join(out + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, text in (("crowd.svg", figure()), ("survival.csv", table())):
        if args.check:
            if text != (HERE/name).read_text():
                raise ValueError(name)
        else:
            (HERE/name).write_text(text)
