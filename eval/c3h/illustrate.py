"""Generate C3h report tables and a diagram of the exceptional schedule pair."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).parent
REPORT = HERE.parent / "models" / "c3h.md"
FIGURE = HERE / "spacing.svg"
FAMILIES = {"U": "Sign", "W": "Diminishing", "R": "Linear", "V": "Convex", "T": "Threshold"}
NAMES = ("primary", "split")
START, END = "<!-- C3h tables -->", "<!-- End C3h tables -->"


def pct(x):
    return f"{x*100:.2f}".replace("-", "−")


def limits(row):
    return f"{pct(row['estimate'])} [{pct(row['lower'])}, {pct(row['upper'])}]"


def diagram(result, partitions):
    blue, red, ink, quiet = "#075c77", "#ac441d", "#122c41", "#43596c"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="648" '
        'viewBox="0 0 1080 648" role="img" aria-labelledby="title desc">',
        '<title id="title">What voter twelve sees</title>',
        '<desc id="desc">On the wide schedule every visible vote comes from another voter '
        'of the same parity. On the narrow schedule two come from the other parity. '
        'The probability of unanimity rises under the convex rule in both openings.</desc>',
        '<rect width="1080" height="648" fill="white"/>',
        '<g font-family="Helvetica, Arial, sans-serif">',
    ]

    def text(x, y, s, size=18, color=ink, bold=False, anchor="start"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'fill="{color}" text-anchor="{anchor}">{s}</text>')

    text(32, 43, "Same mean age, different lines of influence", 31, bold=True)
    text(32, 77, "Four votes visible to voter 12   ·   Ages measured in updates   ·   Mean age 6 in both panels", 20, quiet)
    for offset, panel, label in [(0, "248A", "Wide gap"), (520, "257A", "Narrow gap")]:
        lines.append(f'<rect x="{32+offset}" y="102" width="496" height="258" rx="14" fill="#f1f5f8"/>')
        center = 280+offset
        text(center, 140, label, 23, ink, True, "middle")
        for i, letter in enumerate(panel):
            lag = int(letter, 16)
            voter = 12-lag
            color = blue if voter % 2 == 0 else red
            x = 100 + 120*i + offset
            text(x, 177, f"Age {lag}", 17, quiet, False, "middle")
            lines.append(f'<path d="M{x} 222L{center} 296" stroke="{color}" stroke-width="2.5"/>')
            lines.append(f'<circle cx="{x}" cy="216" r="25" fill="{color}"/>')
            text(x, 223, voter, 20, "white", True, "middle")
        lines.append(f'<rect x="{center-70}" y="271" width="140" height="43" rx="21" fill="{ink}"/>')
        text(center, 299, "Voter 12", 19, "white", True, "middle")
        caption = "Four even positions" if panel == "248A" else "Two even and two odd positions"
        text(center, 343, caption, 18, quiet, False, "middle")
    text(32, 402, "Whole-group unanimity under convex response", 23, bold=True)
    text(32, 432, "At least one hit by update 240   ·   16,384 groups per schedule and opening", 18, quiet)
    for j, opening in enumerate(NAMES):
        y = 473+69*j
        text(32, y+5, opening.title(), 19, bold=True)
        for x, panel in ((280, "248A"), (800, "257A")):
            cell = result["cells"][opening][panel]
            text(x, y+6, pct(cell["hit"]/result["groups"])+"%", 26, ink, True, "middle")
            count = partitions[opening][panel]["opposed_only"]
            text(x, y+30, f"{count:,} opposing only", 16, quiet, False, "middle")
        d = result["effects"][opening]["257A-248A"]["D"]
        text(540, y+5, "+"+pct(d["estimate"])+" points", 20, blue, True, "middle")
    lines.append('<path d="M32 589h1016" stroke="#cbd6df"/>')
    text(32, 615, "Exploratory count   ·   Opposing only means both halves agreed internally at the same time", 17, quiet)
    text(32, 638, "on opposite targets and the whole group never agreed on one target.", 17, quiet)
    return "\n".join([*lines, "</g>", "</svg>", ""])


def tables(results):
    out = ["### Average across the 58 matched strata", "",
           "D is the narrow minus wide difference in percentage points. Q is the percentage of paired "
           "histories that change hit status. Brackets give simultaneous 95% intervals. "
           "Intervals are shown untruncated, so a lower bound for Q can be negative.", "",
           "| Rule | Primary D | Split D | Primary Q | Split Q |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for name, result in results.items():
        e = result["effects"]
        values = [limits(e[o]["mean"][m]) for m in "DQ" for o in NAMES]
        out.append(f"| {name} · {FAMILIES[name]} | " + " | ".join(values) + " |")
    out.extend(["", "### The motivating pair", "",
                "The first two columns give hit percentages with the single-vote opening. "
                "The last two give D in points with its intervals for both openings.", "",
                "| Rule | Wide 1389 | Narrow 1569 | Primary D | Split D |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name, result in results.items():
        cells = result["cells"]["primary"]
        rates = [pct(cells[p]["hit"]/result["groups"])+"%" for p in ("1389", "1569")]
        effects = [limits(result["effects"][o]["1569-1389"]["D"]) for o in NAMES]
        out.append(f"| {name} | " + " | ".join(rates+effects) + " |")
    out.extend(["", "### Registered decisions", "",
                "Counts are interval decisions across both openings. Every claim requires all of "
                "its components to pass. One failure refutes it. Stated means unresolved. "
                "The same pair can appear in several claims.", "",
                "| Claim | Rule | Test | Pass | Fail | Open | Verdict |",
                "| --- | --- | --- | ---: | ---: | ---: | --- |"])
    for i in range(191, 216):
        rule = list(FAMILIES)[(i-191) % 5]
        label = ["1569 vs 1389", "Mean D", "All 60 pairs", "Filtered 50 pairs",
                 "Mean Q ≥ 10%" if rule in "RV" else "Mean Q ≤ 5%"][(i-191)//5]
        row = results[rule]["claims"][f"L{i}"]
        out.append(f"| L{i} | {rule} | {label} | {row['passed']} | {row['failed']} | "
                   f"{row['unresolved']} | {row['status']} |")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    results = {r: json.loads((HERE/f"{r}.json").read_text()) for r in FAMILIES}
    counts = json.loads((HERE/"parity.json").read_text())
    before, rest = REPORT.read_text().split(START)
    _, after = rest.split(END)
    doc = before+START+"\n\n"+tables(results)+"\n\n"+END+after
    for path, data in ((REPORT, doc), (FIGURE, diagram(results["V"], counts))):
        if args.check:
            if path.read_text() != data:
                raise ValueError(f"Stale {path.name}")
        else:
            path.write_text(data)


if __name__ == "__main__":
    main()
