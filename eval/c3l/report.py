"""Rebuild C3l rates, intervals, tables and the main figure from archived counts."""

import argparse
import csv
from io import StringIO
import json

from .model import ARMS, FIELDS, HERE, N, ROUTES, RULES
from .score import METRICS

REPORT = HERE.parent/"models"/"c3l.md"
START = "<!-- C3l tables -->"
END = "<!-- End C3l tables -->"


def pct(v):
    return f"{100*v:.2f}"


def files(data, benchmarks):
    cells, intervals = StringIO(), StringIO()
    w, x = [csv.writer(s, lineterminator="\n") for s in (cells, intervals)]
    w.writerow(["rule", "route", "arm", "n", *FIELDS, *[k+"_rate" for k in FIELDS],
                *[k+"_benchmark" for k in FIELDS[:5]]])
    x.writerow(["claim", "rule", "metric", "route", "side", "scored", "field", "treatment",
                "control", "estimate", "lower", "upper", "benchmark", "outside", "claim_status"])
    for r in RULES:
        for route in ROUTES:
            for arm in ARMS:
                c = data[r]["cells"][route][arm]
                ref = benchmarks[r][route]["cells"][arm]
                w.writerow([r, route, arm, N, *[c[k] for k in FIELDS], *[c[k]/N for k in FIELDS],
                            *[ref[k] for k in FIELDS[:5]]])
        for row in data[r]["effects"]:
            metric, route, side = row["metric"], row["route"], row["side"]
            claim = f"L{322+5*METRICS.index(metric)+RULES.index(r)}"
            key = metric+"_"+side
            ref = benchmarks[r][route]
            x.writerow([claim, r, metric, route, side, int(route != "0000"),
                        *[row[k] for k in ("field", "treatment", "control", "estimate",
                                          "lower", "upper")], ref["effects"][key],
                        int(key in ref["outside"]), data[r]["claims"][claim]])
    return {HERE/"cells.csv": cells.getvalue(), HERE/"intervals.csv": intervals.getvalue()}


def tables(data, benchmarks):
    rows = [START, "", "### Which predictions held?", "",
            "| Question | Sign U | Diminishing W | Linear R | Convex V | Threshold T |",
            "| --- | --- | --- | --- | --- | --- |"]
    for i, metric in enumerate(METRICS):
        line = [metric]
        for j, r in enumerate(RULES):
            key = f"L{322+5*i+j}"
            line.append(f"{key} {data[r]['claims'][key]}")
        rows.append("| "+" | ".join(line)+" |")
    rows.extend(["", "### How large were the effects under convex response?", "",
                 "Each entry gives the estimate and simultaneous 95% interval in percentage points. "
                 "A favors the original and B favors the alternative. Alignment compares B with A once per route.",
                 "", "| Metric | 1100 A | 1100 B | 0011 A | 0011 B |",
                 "| --- | ---: | ---: | ---: | ---: |"])
    def display(e):
        return f"{pct(e['estimate'])} [{pct(e['lower'])}, {pct(e['upper'])}]"
    for metric in METRICS:
        line = [metric]
        for route in ROUTES[1:]:
            if metric == "Alignment":
                line.append("—")
            line.extend(display(e) for e in data["V"]["effects"]
                        if e["metric"] == metric and e["route"] == route)
        rows.append("| "+" | ".join(line)+" |")
    rows.extend(["", "### What happened after each assigned pair?", "",
                 "Convex response. Percent of all worlds. First original, first alternative and neither "
                 "sum to 100% before rounding. Ever includes later switches. End refers only to tick 60. "
                 "KK includes continued agreement from tick one.", "",
                 "| Route | Pair | Original first by 12 | Original first | Alternative first | Neither | "
                 "Ever alternative | End original | End alternative |",
                 "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for route in (*ROUTES[1:], ROUTES[0]):
        for arm in ("KK", "ZK", "RK", "KZ", "KR", "ZZ", "RZ", "ZR", "RR"):
            counts = data["V"]["cells"][route][arm]
            line = [route, arm, *[pct(counts[k]/N) for k in FIELDS]]
            rows.append("| "+" | ".join(line)+" |")
    rows.extend(["", "### What did the numerical check say about the open predictions?", "",
                 "Ranges across the four required comparisons, in points. The model calculation "
                 "uses the same mechanism with the private signals integrated out.", "",
                 "| Claim | Metric | Sample range | Calculated range |",
                 "| --- | --- | ---: | ---: |"])
    for k, verdict in data["V"]["claims"].items():
        if verdict != "stated":
            continue
        name = METRICS[(int(k[1:])-322)//5]
        values = [e["estimate"] for e in data["V"]["effects"]
                  if e["metric"] == name and e["route"] != "0000"]
        refs = [benchmarks["V"][route]["effects"][name+"_"+side]
                for route in ROUTES[1:] for side in "AB"]
        rows.append(f"| {k} | {name} | {pct(min(values))} to {pct(max(values))} "
                    f"| {pct(min(refs))} to {pct(max(refs))} |")
    return "\n".join(rows+["", END])


def diagram(doc):
    deck = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="638" '
            'viewBox="0 0 1140 638" role="img" aria-labelledby="title desc">',
            '<title id="title">What replaced agreement on the original target?</title>',
            '<desc id="desc">Under convex response, reversing instead of abstaining adds '
            'about 16 to 17 points to no return by tick 60 and four to the alternative.</desc>',
            '<rect width="1140" height="638" fill="#faf9f5"/>',
            '<g font-family="Arial, Helvetica, sans-serif" fill="#152f39">']

    def label(x, y, value, size=17, weight=400, anchor="start", color="#152f39"):
        deck.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                    f'text-anchor="{anchor}" fill="{color}">{value}</text>')

    def rect(x, y, w, h, fill):
        deck.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    label(36, 39, "C3l    /    CONVEX RESPONSE     •     FIRST UNANIMOUS TARGET BY TICK 60", 15, 700)
    label(36, 85, "Fewer worlds regain unanimity after a reversal", 36, 700)
    label(36, 119, "Compared with one blank, a reversal adds about 16–17 points to no return and 4 to the alternative.", 20)
    palette = ("#14675e", "#b04a29", "#dce3e5")
    for x, color, key in zip((245, 535, 841), palette,
                             ("Original first", "Alternative first", "No unanimity by 60"), strict=True):
        rect(x, 149, 16, 16, color)
        label(x+25, 163, key, 17, 700)
    for i, route in enumerate(ROUTES[1:]):
        y = 194+211*i
        rect(36, y-10, 1068, 1, "#c5cecc")
        label(36, y+17, "Route "+route, 17, 700)
        for j, arm in enumerate(("ZK", "RK", "KZ", "KR")):
            top = y+28+39*j+8*(j//2)
            who = ("A", "A", "B", "B")[j]
            act = "reverses" if j % 2 else "abstains"
            label(37, top+22, f"{who} {act}", 17)
            label(213, top+22, arm, 15, 700, "end", "#49606d")
            left = 245
            for k, field in enumerate(("original", "alternative", "neither")):
                rate = doc["cells"][route][arm][field]/N
                width = 859*rate
                rect(left, top, width, 32, palette[k])
                label(left+width/2, top+22, f"{100*rate:.1f}", 16, 700, "middle",
                      "#ffffff" if k < 2 else "#152f39")
                left += width
    label(36, 620, "Percent of 65,536 paired worlds per row. A’s evidence favors the original target. B’s favors the alternative.", 16)
    return "\n".join(deck+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    data = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    benchmarks = {r: json.loads((HERE/f"{r}-benchmark.json").read_text()) for r in RULES}
    outputs = files(data, benchmarks)
    outputs[HERE/"dissent.svg"] = diagram(data["V"])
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
