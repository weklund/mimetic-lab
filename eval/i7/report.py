"""Build the I7 chart. Verify the report tables, decisions and claim map."""

import argparse
import json
import re
from pathlib import Path

from .laws import BUDGETS, HIGH, LOW, R, SHARE, T, Design, check
from .recovery import ANALYSTS
from .study import accuracy, index_counts, matched, paired, tables, verdicts

ROOT = Path(__file__).parent
LABELS = ("0%", "25%", "47.30%", "75%", "100%")


def percent(x):
    return f"{float(x):.2%}"


def line(*items):
    return "| "+" | ".join(map(str, items))+" |"


def report_tables(data):
    overlap = []
    for z, a in BUDGETS:
        for arm in "BC":
            for kind in ("Common", "Matched"):
                values = []
                for p in (0, a//4, a//2, a):
                    if kind == "Common":
                        rows = data[arm, Design(z, a, p, HIGH, LOW), "independent"]
                    else:
                        rows = matched(data, arm, z, a, p, "independent")
                    values.append(percent(accuracy(rows)))
                overlap.append(line(arm, f"{z:,} / {a}", kind, *values))

    coverage = []
    for arm in "BC":
        for n in (0, 32, 128, 512, 1024, 2048):
            rows = data[arm, Design(2048, n, n, HIGH, LOW), "independent"]
            coverage.append(line(arm, f"{n:,}", percent(accuracy(rows)),
                                 *[percent(r["coverage"]) for r in rows],
                                 *[percent(r["among_calls"]) for r in rows]))

    dependence = []
    for label, r in zip(LABELS, R, strict=True):
        forced = data["C", paired(r=r), "independent"]
        cautious = data["C", paired(r=r), "flexible"]
        dependence.append(line(label, percent(accuracy(forced)), percent(forced[0]["call_copier"]),
                               percent(forced[0]["abstain"]), percent(accuracy(cautious)),
                               percent(cautious[0]["call_copier"]), percent(cautious[0]["abstain"])))

    witness = []
    for label, r in zip(LABELS, R, strict=True):
        pairs = [matched(data, "C", 2048, 2048, 2048, name, r) for name in ANALYSTS]
        witness.append(line(label, *[percent(accuracy(pair)) for pair in pairs]))
    return ["\n".join(block) for block in (overlap, coverage, dependence, witness)]


def chart(data):
    """Each stacked bar exhausts all trials under coordination."""
    ink, muted, paper = "#16293b", "#465971", "#faf9f5"
    colors = ("#087b72", "#cfd9e3", "#b74626")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 630" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Confident decisions on coordination trials</title>',
           '<desc id="desc">When measurements share mistakes, an analyst assuming independence '
           'often calls copying. An analyst allowing shared errors usually withholds judgment.</desc>',
           f'<rect width="1120" height="630" fill="{paper}"/>',
           '<g font-family="Helvetica, Arial, sans-serif">']

    def text(x, y, content, size=16, fill=ink, bold=False, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{content}</text>')

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x:.3f}" y="{y}" width="{w:.3f}" height="{h}" fill="{color}"/>')

    text(32, 48, "When two checks share a mistake", 32, bold=True)
    text(32, 80, "The voter coordinates in every trial. Each measurement is wrong 21.85% of the time.", 20, muted)
    for x, color, label in zip((32, 338, 604), colors,
                               ("Correctly calls coordination", "Withholds judgment", "Falsely calls copying"),
                               strict=True):
        rect(x, 104, 18, 18, color)
        text(x+26, 119, label, 17)
    text(32, 176, "Sharing", 16, muted, True)
    text(32, 196, "probability", 16, muted)
    for i, label in enumerate(LABELS):
        text(32, 243+63*i, label, 18, bold=True)
    for offset, name, heading in ((148, "independent", "Assumes independence"),
                                  (636, "flexible", "Allows shared errors")):
        text(offset, 176, heading, 21, bold=True)
        text(offset+438, 198, "False calls", 15, colors[-1], True, "end")
        for i, r in enumerate(R):
            row = data["C", paired(r=r), name][0]
            y = 218+63*i
            x = offset
            for k, color in zip(("call_primary", "abstain", "call_copier"), colors, strict=True):
                width = 349*float(row[k])
                rect(x, y, width, 37, color)
                x += width
            text(offset+438, y+25, percent(row["call_copier"]), 17, colors[-1], True, "end")
    rect(32, 536, 1056, 1, "#bac7cf")
    text(32, 570, "The bars include all 32,768 trials per row. Each trial has 2,048 groups with two measurements each.", 17)
    text(32, 598, "A confident call requires odds of at least 19 to 1. Sharing changes dependence while both error rates stay fixed.", 16, muted)
    return "\n".join([*svg, "</g>", "</svg>", ""])


def verify(counts, report, claim_map):
    data = index_counts(counts)
    for name, expected in tables(counts).items():
        check((ROOT/name).read_bytes() == expected.encode(), name)
    for block in report_tables(data):
        check(block in report, ("report", block.splitlines()[0]))
    for name in ANALYSTS:
        s, gs = matched(data, "C", 2048, 2048, 2048, name, SHARE)
        check(f"{percent(s['call_copier'])} under S and {percent(gs['call_copier'])} under GS" in report,
              ("confident labels", name))
    cautious = data["C", paired(r=SHARE), "flexible"][0]
    check(f"{percent(cautious['among_calls'])} of those calls" in report, "conditional error")
    expected = {f"L{i}": "proved-in-lean" for i in range(752, 755)}
    expected.update({r["claim"]: r["status"] for r in verdicts(data)})
    found = {}
    for block in claim_map.split("\n  - id: ")[1:]:
        claim = block.splitlines()[0]
        if claim in expected:
            status = re.search(r"^    status: (\S+)$", block, re.M)
            check(status and claim not in found and "    milestone: I7-verification\n" in block, claim)
            found[claim] = status.group(1)
    check(found == expected, "claim statuses")
    print(f"Verified {len(data)*2} rows, four report tables and {len(found)} claim statuses")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    counts = json.loads((ROOT/"counts.json").read_text())
    data = index_counts(counts)
    svg = chart(data)
    path = ROOT/"sharing.svg"
    if parser.parse_args().check:
        verify(counts, (ROOT.parent/"models"/"i7.md").read_text(),
               (ROOT.parents[1]/"claims"/"claims.yaml").read_text())
        check(svg == path.read_text(), "chart")
    else:
        path.write_text(svg)
        print("\n\n".join(report_tables(data)))


if __name__ == "__main__":
    main()
