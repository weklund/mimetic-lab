"""Render the C3k counts, decisions, benchmark comparison and two clocks."""

import argparse
import csv
from io import StringIO
import json

from .model import ENVIRONMENTS, HERE, OPENINGS, ROUTES, RULES
from .score import CELLS, METRICS

REPORT = HERE.parent/"models"/"c3k.md"
START = "<!-- C3k tables -->"
END = "<!-- End C3k tables -->"
NAMES = ["Sign", "Diminishing", "Linear", "Convex", "Threshold"]


def percent(v):
    return f"{100*v:.2f}" if v is not None else "—"


def files(data, benchmarks):
    cells, intervals = StringIO(), StringIO()
    w, x = [csv.writer(s, lineterminator="\n") for s in (cells, intervals)]
    fields = ("entered", "survived", "median", "broke", "solo", "conflict", "reversal",
              "conflict_reversal", "returned", "same")
    subtypes = ("abstain", "switch", "joint")
    cols = ("breaks", "returns", "same")
    w.writerow(["rule", "opening", "environment", "route", *fields, "mean_capped_at_60",
                *[f"{s}_{k}" for s in subtypes for k in cols]])
    x.writerow(["claim", "rule", "metric", "opening", "route", "k", "n", "estimate_pct",
                "lower_pct", "upper_pct", "benchmark_pct", "inside", "minimum_pct", "claim_status"])
    for rule, doc in data.items():
        for o in OPENINGS:
            for env in ENVIRONMENTS:
                for route in ROUTES:
                    c = doc["cells"][o][env][route]
                    mean = c["restricted_total"]/c["entered"] if c["entered"] else None
                    w.writerow([rule, o, env, route, *[c[k] for k in fields], mean,
                                *[c[s][k] for s in subtypes for k in cols]])
        for key, claim in doc["claims"].items():
            for label in CELLS:
                row = claim["cells"][label]
                metric = claim["metric"]
                o, route = label.split("/")
                p = benchmarks[rule][route][metric]
                x.writerow([key, rule, metric, o, route, row["k"], row["n"],
                            None if row["estimate"] is None else 100*row["estimate"],
                            100*row["lower"], 100*row["upper"], p*100,
                            row["lower"] <= p <= row["upper"], 100*claim["minimum"], claim["status"]])
    return {HERE/"cells.csv": cells.getvalue(), HERE/"intervals.csv": intervals.getvalue()}


def tables(data, benchmarks):
    out = [START, "", "### Convex response under opposing evidence", "",
           "Each entry gives successes / eligible worlds, then the percentage and simultaneous "
           "95% limits. The same 32,768 worlds per opening are reused across routes.", "",
           "| Test | Primary 1100 | Primary 0011 | Split 1100 | Split 0011 |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for key, claim in data["V"]["claims"].items():
        line = [key+" "+claim["metric"]]
        for label in CELLS:
            r = claim["cells"][label]
            line.append(f'{r["k"]:,}/{r["n"]:,}<br>{percent(r["estimate"])} '
                        f'[{percent(r["lower"])}, {percent(r["upper"])}]')
        out.append("| "+" | ".join(line)+" |")
    out += ["", "### Claim decisions", "",
            "Each row requires both routes in both openings. Stated means unresolved.", "",
            "| Test | U | W | R | V | T |", "| --- | --- | --- | --- | --- | --- |"]
    for j, (metric, (_, _, mark)) in enumerate(METRICS.items()):
        line = [f"{metric} ≥ {mark:.0%}"]
        for i, r in enumerate(RULES):
            key = f"L{296+5*j+i}"
            c = data[r]["claims"][key]
            if (c["metric"], c["minimum"]) != (metric, mark):
                raise ValueError(key)
            line.append(key+" "+c["status"])
        out.append("| "+" | ".join(line)+" |")
    out += ["", "### Probabilities calculated from the voting rules", "",
            "Percentages under opposing directions. The first three probabilities are route invariant. "
            "Return and Same show 1100 / 0011. The latter conditions on a return within 60 ticks.", "",
            "| Response | Survival | Departure | Reversal | Return | Same |",
            "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for r, name in zip(RULES, NAMES, strict=True):
        result = benchmarks[r]
        line = [name+" ("+r+")"]
        for k in METRICS:
            if k in ("Return", "Same"):
                line.append(" / ".join(percent(result[s][k]) for s in ROUTES[1:]))
            else:
                if len({result[s][k] for s in ROUTES}) != 1:
                    raise ValueError("Routing changed a unanimous panel")
                line.append(percent(result["1100"][k]))
        out.append("| "+" | ".join(line)+" |")
    return "\n".join(out+["", END])


def diagram(doc):
    with (HERE/"V.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if
                (r["opening"], r["environment"], r["route"]) == ("primary", "opposing", "1100")]
    cell = doc["cells"]["primary"]["opposing"]["1100"]
    navy, green, orange, muted = "#132f49", "#047568", "#ac461e", "#4d6575"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="518" '
             'viewBox="0 0 1040 518" role="img" aria-labelledby="title desc">',
             '<title id="title">First unanimous spell and first return</title>',
             '<desc id="desc">In the primary convex 1100 cell under opposing evidence, the first '
             'spell has a median of seven ticks. Most first returns select the original target.</desc>',
             '<rect width="1040" height="518" fill="white"/>',
             '<g font-family="Helvetica, Arial, sans-serif">']

    def text(x, y, s, size=16, color=navy, bold=False, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'fill="{color}" text-anchor="{anchor}">{s}</text>')

    def line(x, y, end, bottom, color="#d9e4e9", width=1):
        parts.append(f'<line x1="{x}" y1="{y}" x2="{end}" y2="{bottom}" '
                     f'stroke="{color}" stroke-width="{width}"/>')

    def plot(x, key, denominator, color):
        d = f"M{x} {407-240*int(rows[0][key])/denominator:.2f}"
        for t, row in enumerate(rows[1:], 1):
            d += f" H{x+t*7} V{407-240*int(row[key])/denominator:.2f}"
        parts.append(f'<path d="{d}" stroke="{color}" stroke-width="3" fill="none"/>')

    text(28, 42, "How long did agreement last, and did it return?", 29, bold=True)
    text(29, 73, "Convex response   /   Opposing evidence   /   Primary opening   /   Route 1100", 18, muted)
    for x, label, count, clock in [(77, "Still unanimous", "entered", "Ticks after first agreement"),
                                   (586, "Agreed again by this tick", "broke", "Ticks after first break")]:
        text(x, 116, label, 22, bold=True)
        text(x, 142, f'{cell[count]:,} worlds with '+("a first hit" if count=="entered" else "a first break"),
             16, muted)
        for y in range(0, 101, 25):
            top = 407-y*2.4
            line(x, top, x+420, top)
            text(x-10, top+5, f"{y}%", 14, muted, anchor="end")
        for t in range(0, 61, 10):
            text(x+7*t, 430, str(t), 14, muted, anchor="middle")
        text(x+210, 457, clock, 16, muted, anchor="middle")
    plot(77, "still_unanimous", cell["entered"], navy)
    plot(586, "returned_same", cell["broke"], green)
    plot(586, "returned_other", cell["broke"], orange)
    text(156, 275, f'Median of {cell["median"]} ticks', 17, navy, True)
    text(77, 494, "The two clocks use different denominators.", 16, muted)
    for x, key, title, color in [(586, "returned_same", "Same", green), (810, "returned_other", "Other", orange)]:
        line(x, 490, x+24, 490, color, 4)
        text(x+33, 496, f'{title} target  {int(rows[-1][key])/cell["broke"]:.1%}', 16, color, True)
    return "\n".join(parts+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    data = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    benchmarks = {r: json.loads((HERE/f"{r}-benchmark.json").read_text()) for r in RULES}
    outputs = files(data, benchmarks)
    outputs[HERE/"spells.svg"] = diagram(data["V"])
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    outputs[REPORT] = before+tables(data, benchmarks)+after
    for p, text in outputs.items():
        if check:
            if p.read_text() != text:
                raise ValueError(f"Stale {p.name}")
        else:
            p.write_text(text)


if __name__ == "__main__":
    main()
