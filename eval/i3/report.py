"""Draw the minimum power curves from the archive and verify their crossings."""

import argparse
import csv
import gzip
from pathlib import Path

from eval.i2.exact import require
from eval.i2.transfer import RESPONSES

from .model import DELIVERY, POLICIES

HERE = Path(__file__).parent
STYLES = (("Uniform", "#20293e", "0"), ("Close first", "#006e68", "6 2"),
          ("Strong first", "#ba481f", "2 2"))
NAMES = ("Sign", "Diminishing", "Linear", "Convex", "Threshold")


def curves():
    data = {}
    with gzip.open(HERE/"grid.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            key = r["rule"], r["policy"], int(r["delivery"])
            data.setdefault(key, [[] for _ in range(101)])[int(r["percent"])].append(
                float(r["power"]))
    with (HERE/"crossings.csv").open() as f:
        index = {(r["rule"], r["policy"], int(r["delivery"])): r
                 for r in csv.DictReader(f) if r["route"] == "all" and r["rule"] != "all"}
    require(len(data) == len(index) == 30, "figure coverage")
    result = {}
    for key, grid in data.items():
        require(all(len(v) == 8 for v in grid), key)
        series = list(map(min, grid))
        # Independent scan of printed values at the registered conservative bound.
        first = next((str(i) for i, v in enumerate(series) if v >= .80000001), "")
        sustained = next((str(i) for i in range(101) if min(series[i:]) >= .80000001), "")
        require((first, sustained) == (index[key]["first"], index[key]["sustained"]), key)
        result[key] = series
    return result


def graphic(data):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 608" '
             'role="img" aria-labelledby="title desc">',
             '<title id="title">Detection power under partial control</title>',
             '<desc id="desc">Minimum power over eight settings for each rule, at '
             'full and half delivery. Each curve varies artificial offers from zero '
             'to all nonopposing worlds. The accompanying table lists crossings.</desc>',
             '<rect width="1140" height="608" fill="#fcfcfa"/>',
             '<g font-family="system-ui, sans-serif" fill="#20293e" font-size="14">']

    def text(x, y, label, size=14, bold=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                     f'font-size="{size}" font-weight="{bold}">{label}</text>')

    def line(x, y, x2, y2, stroke, width=1, dash="0"):
        parts.append(f'<path d="M{x} {y} L{x2} {y2}" fill="none" stroke="{stroke}" '
                     f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    text(28, 36, "How much display control is enough?", 26, 700)
    text(28, 63, "Minimum detection power across eight settings per rule   ·   512 independent worlds per trial", 16)
    for i, (name, color, dash) in enumerate((*STYLES, ("80% goal", "#7f7899", "4 4"))):
        x = 28 + 185*i
        line(x, 92, x+40, 92, color, 2.6, dash)
        text(x+49, 97, name)
    for row, delivery in enumerate(DELIVERY):
        top = 166+row*211
        text(28, top-14, f"{delivery}% delivery", 15, 700)
        for col, (name, rule) in enumerate(zip(NAMES, RESPONSES, strict=True)):
            left = 68+col*211
            if row == 0:
                text(left+96, 131, f"{rule} · {name}", 16, 650, "middle")
            for pct in (0, 50, 80, 100):
                y = top+(100-pct)*1.45
                line(left, y, left+192, y, "#7f7899" if pct == 80 else "#d5dce0",
                     1.4 if pct == 80 else 1, "4 4" if pct == 80 else "0")
                if not col:
                    text(left-9, y+5, f"{pct}%", 12, 400, "end")
            line(left, top, left, top+145, "#abb6bf")
            for p in (0, 50, 100):
                anchor = {0: "start", 50: "middle", 100: "end"}[p]
                text(left+p*1.92, top+163, f"{p}%", 12, 400, anchor)
            for policy, (_, color, dash) in zip(POLICIES, STYLES, strict=True):
                series = data[rule, policy, delivery]
                xy = " ".join(f"{left+i*1.92:.2f},{top+145*(1-v):.2f}"
                              for i, v in enumerate(series))
                parts.append(f'<polyline points="{xy}" stroke="{color}" stroke-width="2.4" '
                             f'stroke-dasharray="{dash}" fill="none"/>')
    text(570, 569, "Share of nonopposing worlds offered an artificial target", 16, 600, "middle")
    text(570, 594, "Natural opposing ballots are always randomized. Failed deliveries still count against the offer budget.", 14, 400, "middle")
    return "\n".join([*parts, "</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE/"power.svg"
    figure = graphic(curves())
    if args.check:
        require(path.read_text() == figure, "stale I3 graphic")
    else:
        path.write_text(figure)


if __name__ == "__main__":
    main()
