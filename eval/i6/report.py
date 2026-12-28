"""Check archived denominators, compare the clean I5 endpoint and render I6."""

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent


def read(path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


def equivalence_table(counts):
    """Pair two different h values in arm C, retaining each truth's forced credit."""
    credits = {}
    for row in counts["outputs"]:
        _, arm, index, side = row["seed"]
        h, e, m, k, audits = counts["designs"][index]
        if (arm, e, m, audits) != (1, "1/10", "512", "0") or h != ("4/27", "0")[side]:
            continue
        key = int(k), row["analyst"], side
        if key in credits:
            raise ValueError(f"duplicate equivalence row {key}")
        credits[key] = row[("force_primary", "force_copier")[side]]

    # Forced counts are in half units. Give the two truths equal weight.
    lines = []
    for k in (1, 2, 3, 5, 9):
        rates = []
        for analyst in ("independent", "shared"):
            correct = sum(credits[k, analyst, side] for side in (0, 1))
            rates.append(f"{correct/(4*counts['trials']):.2%}")
        lines.append(f"| {k} | {rates[0]} | {rates[1]} |")
    return "\n".join(lines)


def verify(rows):
    clean = {r["truth"]: r for r in read(ROOT.parent/"i5"/"recovery.csv")
             if r["measured"] == "128" and r["mode"] == "calibrated" and float(r["error"]) == 0}
    gaps = []
    for r in rows:
        primary, copier, abstain = [float(r[k]) for k in ("call_primary", "call_copier", "abstain")]
        if abs(primary+copier+abstain-1) > 2e-10:
            raise ValueError("selective denominator")
        if abs(float(r["force_primary"])+float(r["force_copier"])-1) > 2e-10:
            raise ValueError("forced denominator")
        wrong = primary if r["truth"].startswith("G") else copier
        if primary+copier:
            if abs(wrong-float(r["wrong_among_calls"])*(primary+copier)) > 2e-10:
                raise ValueError("wrong conditional error")
        elif r["wrong_among_calls"]:
            raise ValueError("no calls issued")
        if r["k"] == "0":
            # The 128 exact cue records have no shared or downstream noise.
            for key in ("force_primary", "force_copier", "call_primary", "call_copier", "abstain"):
                baseline = clean[r["truth"]]["unresolved" if key == "abstain" else key]
                gaps.append(abs(float(r[key])-float(baseline)))
    if len(rows) != 600 or len(gaps) != 200 or max(gaps) > .011:
        raise ValueError("incomplete table or I5 baseline discrepancy")
    print(f"Verified {len(rows)} rows and {len(gaps)} I5 comparisons, max gap {max(gaps):.6f}")


def draw(rows):
    data = {(r["arm"], int(r["k"]), r["analyst"]): float(r["call_copier"])
            for r in rows if r["truth"] in ("L", "S") and r["groups"] == "512"
            and float(r["h"]) == .2 and float(r["e"]) == .1}
    ink, muted, rust, teal = "#122f3e", "#445e70", "#bc492c", "#00766c"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 610" '
           'role="img" aria-labelledby="title description">',
           '<title id="title">False confidence from repeated evidence</title>',
           '<desc id="description">With nine reports, ignoring shared error leads to false '
           'copier labels on 61.18% of learning trials and 63.39% of coordination trials. '
           'Modeling shared error brings each below 0.5% with over 99% abstention.</desc>',
           '<rect width="1100" height="610" fill="#f7f9fb"/>',
           '<g font-family="Helvetica, Arial, sans-serif">']

    def label(x, y, value, size=16, color=ink, bold=False, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{value}</text>')

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h}" rx="2" fill="{color}"/>')

    label(34, 45, "When repeated reports make the wrong answer look convincing", 29, bold=True)
    label(34, 78, "Share of all trials under the named rule confidently labeled copying at odds of at least 19 to 1", 19)
    for x, color, name in ((34, rust, "Assumes independent errors"), (342, teal, "Allows a shared error")):
        rect(x, 102, 18, 12, color)
        label(x+26, 114, name, 17, color, True)
    label(1064, 114, "512 groups per trial", 17, muted, anchor="end")
    for arm, offset, title in (("B", 24, "Learning"), ("C", 562, "Coordination")):
        rect(offset, 143, 514, 390, "#ffffff")
        label(offset+19, 178, title, 23, ink, True)
        label(offset+19, 208, "Reports", 15, muted)
        x0 = offset+95
        for t in (0, 20, 40, 60):
            x = x0+5.2*t
            label(x, 208, f"{t}%", 15, muted, anchor="middle")
            rect(x, 220, 1, 293, "#d6e0e7")
        for i, k in enumerate((1, 2, 3, 5, 9)):
            y = 245+60*i
            label(offset+46, y+7, k, 18, bold=True, anchor="middle")
            for j, (name, color) in enumerate((("independent", rust), ("shared", teal))):
                p = data[arm, k, name]
                width = 520*p
                rect(x0, y-16+21*j, width, 13, color)
                label(x0+width+8, y-4+21*j, f"{p:.2%}", 16, color, True)
    label(34, 566, "Each original record has a 20% chance of error. Each reading independently flips that record 10% of the time.", 17, muted)
    label(34, 593, "With nine reports, the analyst allowing a shared error withheld judgment in over 99% of these trials.", 17, ink, True)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    rows = read(ROOT/"recovery.csv")
    verify(rows)
    table = equivalence_table(json.loads((ROOT/"counts.json").read_text()))
    print(table)
    path = ROOT/"false-confidence.svg"
    chart = draw(rows)
    if parser.parse_args().check:
        if table not in (ROOT.parent/"models"/"i6.md").read_text():
            raise ValueError("I6 equivalence table differs from archived forced counts")
        if chart != path.read_text():
            raise ValueError("I6 chart changed")
    else:
        path.write_text(chart)
