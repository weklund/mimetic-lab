"""Generate the report graphic only from published rates and verify first crossings."""

import argparse
import csv
import json
from pathlib import Path

from .exact import require

HERE = Path(__file__).parent
LABELS = (("C", "Copying chain"), ("H", "Middle expert"), ("D", "Changing signal"),
          ("W", "Weaker copying"), ("J", "Shared judgment"), ("S", "Shuffled expert"))


def rows(name):
    with (HERE/name).open() as file:
        return {(r["truth"], int(r["groups"])): r for r in csv.DictReader(file)}


def check_summary(rates):
    balanced, selective = [], []
    for n in range(1, 513):
        c, j = rates["C", n], rates["J", n]
        balanced.append((float(c["forced_c"])+float(j["forced_j"]))/2)
        selective.append(min(float(c["call_c"]), float(j["call_j"])) >= .8 and
                         max(float(c["call_j"]), float(j["call_c"])) <= .05)
    first = {str(t): next((n for n, p in enumerate(balanced, 1) if p >= t/100), None)
             for t in (80, 90)}
    first["selective"] = next((n for n, ok in enumerate(selective, 1) if ok), None)
    require(first == json.loads((HERE/"summary.json").read_text())["first"], first)


def figure(rates, probes):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 540" '
             'role="img" aria-labelledby="title desc">',
             '<title id="title">Two decisions at 256 independent groups</title>',
             '<desc id="desc">Copying, the middle expert and the external signal all '
             'receive a copying label in 83.63 percent of trials. Randomizing the '
             'display yields 91.50 percent detection for copying and 3.95 percent '
             'false positives for each of those two rivals.</desc>',
             '<rect width="940" height="540" fill="#fbfcfe"/>',
             '<g font-family="system-ui, sans-serif" fill="#162840" font-size="16">',
             '<text x="28" y="36" font-size="24" font-weight="650">'
             'Two decisions at 256 independent groups</text>']
    colors = ("#245799", "#ac4c19")
    for x, color, label in zip((28, 457), colors,
                               ("Ordered votes · calls copying",
                                "Random display · detects influence"), strict=True):
        parts.append(f'<rect x="{x}" y="61" width="23" height="12" fill="{color}"/>')
        parts.append(f'<text x="{x+32}" y="73">{label}</text>')
    for n in range(0, 101, 20):
        x = 238+6*n
        parts.append(f'<path d="M{x},117 V508" stroke="#dae1eb"/>')
        parts.append(f'<text x="{x}" y="106" text-anchor="middle">{n}%</text>')
    for j, (r, label) in enumerate(LABELS):
        y = 138+66*j
        parts.append(f'<text x="28" y="{y+11}" font-weight="550">{label}</text>')
        values = rates[r, 256]["call_c"], probes[r, 256]["rejection"]
        for i, v in enumerate(values):
            pct = 100*float(v)
            width = pct*6
            line = y+21*i
            parts.append(f'<rect x="238" y="{line-11}" width="{width:.3f}" height="14" '
                         f'fill="{colors[i]}"/>')
            parts.append(f'<text x="{246+width:.3f}" y="{line+1}" font-size="15">'
                         f'{pct:.2f}%</text>')
    parts.append('</g></svg>')
    return "\n".join(parts)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rates = rows("recovery.csv")
    check_summary(rates)
    svg = figure(rates, rows("probes.csv"))
    path = HERE/"decisions.svg"
    if args.check:
        require(path.read_text() == svg, "figure")
    else:
        path.write_text(svg)


if __name__ == "__main__":
    main()
