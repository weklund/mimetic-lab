"""Draw the registered primary hit rates directly from the audited counts."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).parent
COLORS = {"A": "#276699", "S": "#168375", "R": "#b74d26"}


def figure(result):
    n = result["groups_per_cell"]
    cells = result["cells"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 478" role="img">',
             '<title>Probability of ever reaching unanimity within 240 updates</title>',
             '<desc>Increasing total weight raises unanimity in all three panels. '
             'At weight seven the newest four outperform a random four.</desc>',
             '<rect width="960" height="478" fill="#fcfbf7"/>',
             '<g font-family="system-ui,sans-serif" font-size="15" fill="#162e39">']
    for j, (p, label) in enumerate(zip("ASR", ("All eleven", "Random four", "Newest four"))):
        x = 228 + 195*j
        parts.append(f'<rect x="{x}" y="21" width="15" height="15" fill="{COLORS[p]}"/>')
        parts.append(f'<text x="{x+23}" y="34">{label}</text>')
    for x, rules, title in [(90, "UWRVT", "Five rules equally weighted"),
                            (555, "R", "Linear response")]:
        parts.append(f'<text x="{x}" y="79" font-size="20" font-weight="600">{title}</text>')
        for tick in (0, 25, 50, 75, 100):
            start = x + 3*tick
            parts.append(f'<path d="M{start},103v315" stroke="#d4dede"/>')
            parts.append(f'<text x="{start}" y="441" text-anchor="middle">{tick}%</text>')
        for j, w in enumerate((4, 7, 11)):
            y = 112 + 108*j
            parts.append(f'<text x="{x-11}" y="{y+29}" text-anchor="end">Weight</text>')
            parts.append(f'<text x="{x-11}" y="{y+50}" font-weight="600" '
                         f'text-anchor="end">{w}</text>')
            for i, panel in enumerate("ASR"):
                count = sum(cells[f"primary/{panel}{w}/{r}"]["hit"] for r in rules)
                pct = 100*count/(n*len(rules))
                a = y + 26*i
                parts.append(f'<rect x="{x}" y="{a}" width="{3*pct:.3f}" height="19" '
                             f'fill="{COLORS[panel]}"/>')
                parts.append(f'<text x="{x+7+3*pct:.3f}" y="{a+15}">{pct:.2f}%</text>')
    return "\n".join(parts + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    file = HERE/"visibility.svg"
    output = figure(json.loads((HERE/"results.json").read_text()))
    if args.check:
        if file.read_text() != output:
            raise ValueError("Chart differs from audited counts")
    else:
        file.write_text(output)
