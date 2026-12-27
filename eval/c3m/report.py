"""C3m tables, exposure windows and figure from the checked archives."""

import argparse
import csv
from io import StringIO
import json

from .model import ARMS, DEN, FIELDS, HERE, N, ROUTES, RULES
from .score import METRICS

REPORT = HERE.parent/"models"/"c3m.md"
START = "<!-- C3m tables -->"
END = "<!-- End C3m tables -->"


def pct(x):
    return f"{x*100:.2f}"


def claim(rule, metric):
    return "L"+str(362+RULES.index(rule)+5*METRICS.index(metric))


def rolling(rule):
    # Current division = one minus current unanimity for either target.
    sums = {(r, a): [0] for r in ROUTES for a in ("K", "AZ", "BZ", "AR", "BR")}
    with (HERE/f"{rule}.csv").open() as f:
        for row in csv.DictReader(f):
            key = row["route"], row["arm"]
            if key in sums:
                s = sums[key]
                if len(s) != int(row["tick"]):
                    raise ValueError("Curve order")
                s.append(s[-1]+N-int(row["original"])-int(row["alternative"]))
    paths = {}
    for r in ROUTES:
        for g in "AB":
            path = []
            for t in range(6, 110):
                def rate(arm):
                    s = sums[r, arm]
                    return (s[t+11]-s[t-1])/(12*N)
                k, z, rev = rate("K"), rate(g+"Z"), rate(g+"R")
                path.append((t, t+11, k, z, rev, z-k, rev-k, rev-z))
            paths[r, g] = path
    return paths


def settling(path):
    last = max((row[0] for row in path if abs(row[-1]) > .05), default=5)
    return last+1 if last < 109 else "none"


def export(data, refs, paths):
    buffers = [StringIO() for _ in range(3)]
    w, x, y = [csv.writer(s, lineterminator="\n") for s in buffers]
    w.writerow(["rule", "route", "arm", "worlds", *[k+"_count" for k in FIELDS],
                *FIELDS, *[k+"_numerical" for k in FIELDS[:-1]]])
    x.writerow(["claim", "rule", "metric", "route", "scored", "field", "treatment",
                "control", "estimate", "lower", "upper", "numerical", "outside", "claim_status"])
    y.writerow(["rule", "route", "voter", "first_start_staying_within_5pp", "start", "end",
                "K", "blank", "reverse", "blank_minus_K", "reverse_minus_K", "reverse_minus_blank"])
    for rule, doc in data.items():
        for route in ROUTES:
            for arm in ARMS:
                c = doc["cells"][route][arm]
                b = refs[rule][route]["cells"][arm]
                w.writerow([rule, route, arm, N, *[c[k] for k in FIELDS],
                            *[c[k]/(N*DEN[k]) for k in FIELDS], *[b.get(k, "") for k in FIELDS[:-1]]])
            for g in "AB":
                values = paths[rule][route, g]
                start = settling(values)
                for row in values:
                    y.writerow([rule, route, g, start, *row])
        for e in doc["effects"]:
            metric, route = e["metric"], e["route"]
            key = "-".join((metric, e["treatment"], e["control"]))
            ref = refs[rule][route]
            label = claim(rule, metric)
            x.writerow([label, rule, metric, route, int(route != "0000"),
                        *[e[k] for k in ("field", "treatment", "control", "estimate", "lower", "upper")],
                        ref["effects"][key], int(key in ref["outside"]), doc["claims"][label]])
    return {HERE/(k+".csv"): s.getvalue()
            for k, s in zip(("cells", "intervals", "duration"), buffers, strict=True)}


def tables(data, paths):
    out = [START, "", "### All registered decisions", "",
           "| Test | Sign U | Diminishing W | Linear R | Convex V | Threshold T |",
           "| --- | --- | --- | --- | --- | --- |"]
    for metric in METRICS:
        row = [metric]
        for rule in RULES:
            name = claim(rule, metric)
            row.append(name+" "+data[rule]["claims"][name])
        out.append("| "+" | ".join(row)+" |")
    out += ["", "### How long did the early difference last?", "",
            "First window start from which all remaining 12-tick division gaps between one "
            "reversal and one blank stayed within ±5 points. A value of 6 means every observed "
            "window qualified. This is a descriptive summary through tick 120.", "",
            "| Rule | 1100 A | 1100 B | 0011 A | 0011 B | 0000 A | 0000 B |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in RULES:
        row = [r]+[str(settling(paths[r][route, g])) for route in ("1100", "0011", "0000") for g in "AB"]
        out.append("| "+" | ".join(row)+" |")
    out += ["", "### Paired differences under convex response", "",
            "Percentage points with simultaneous 95% intervals. Each contrast subtracts the "
            "second arm from the first. Both connected routes enter every verdict.", "",
            "| Test | Arms | 1100 | 0011 |", "| --- | --- | ---: | ---: |"]
    for key in METRICS:
        entries = {}
        for e in data["V"]["effects"]:
            if e["metric"] == key and e["route"] != "0000":
                label = e["treatment"]+" − "+e["control"]
                entries.setdefault(label, {})[e["route"]] = (
                    f"{pct(e['estimate'])} [{pct(e['lower'])}, {pct(e['upper'])}]")
        for label, d in entries.items():
            out.append(f"| {key} | {label} | {d['1100']} | {d['0011']} |")
    out += ["", "### Absolute rates under convex response", "",
            "Percentages. E covers ticks 6–17 for opening comparisons only. P and L measure "
            "division at 36–47 and 109–120. O and M count any unanimity for the original "
            "or alternative at 36–95 and can overlap. S measures new alternative ballots "
            "at 36–95. The last column shows division at 6–29 for the paired arms while "
            "interventions were ongoing.", "",
            "| Route | Arm | E | P | L | O | M | S | During |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for route in ROUTES[1:]:
        for arm in ARMS:
            c = data["V"]["cells"][route][arm]
            row = [route, arm]
            for field in FIELDS:
                show = ((field != "E" or arm in ARMS[:5]) and
                        (field != "during" or arm in ARMS[-4:]))
                row.append(pct(c[field]/(N*DEN[field])) if show else "—")
            out.append("| "+" | ".join(row)+" |")
    return "\n".join(out+["", END])


def diagram(paths, doc):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="710" '
           'viewBox="0 0 1160 710" role="img" aria-labelledby="title desc">',
           '<title id="title">How long does one reversal matter?</title>',
           '<desc id="desc">Under convex response, the estimated division gap between one '
           'reversal and one blank falls from 14.50–14.94 percentage points early to '
           '0.03–0.13 points late. Four reversals raise division relative to one early '
           'reversal. Against one late reversal, all four estimates are negative, but '
           'two simultaneous intervals include zero.</desc>',
           '<rect width="1160" height="710" fill="#fafaf6"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    ink, muted, teal, orange, grid = "#173345", "#455d6b", "#006c67", "#ad462c", "#ced8d7"

    def label(x, y, value, size=17, color=ink, bold=False, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                   f'fill="{color}" text-anchor="{anchor}">{value}</text>')

    def line(x1, y1, x2, y2, color=grid, width=1, dash=""):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')

    label(40, 38, "C3m    /    CONVEX RESPONSE    •    TWO CONNECTED ROUTES", 15, teal, True)
    label(40, 84, "The effect of a single reversal fades", 37, ink, True)
    label(40, 117, "Extra time without unanimity after one reversal versus one blank, in percentage points", 21)
    x = lambda t: 94+(t-6)*990/103
    y = lambda gap: 380-15*gap
    for i in (0, 5, 10, 15):
        line(94, y(i), 1084, y(i), muted if i == 5 else grid, 1.4, "5 5" if i == 5 else "")
        label(79, y(i)+6, i, 16, muted, anchor="end")
    for t in (6, 18, 30, 42, 54, 66, 78, 90, 102, 109):
        label(x(t), 405, t, 16, muted, anchor="middle")
    for route, color in (("1100", teal), ("0011", orange)):
        for g in "AB":
            points = " ".join(f"{x(v[0]):.2f},{y(100*v[-1]):.2f}" for v in paths[route, g])
            svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.6"/>')
        line(650 if route == "1100" else 890, 138, 680 if route == "1100" else 920, 138, color, 4)
        label(690 if route == "1100" else 930, 144, "Route "+route+" · A and B", 16, color, True)
    label(390, 237, "All four gaps stay within five points", 17, ink, True)
    label(390, 261, "from windows starting at tick 27 onward.", 17, ink)
    line(380, 266, x(27), y(5)-4, muted, 1.4)
    label(1084, 291, "5-point threshold", 16, muted, anchor="end")
    label(590, 434, "First tick of each 12-tick window", 17, muted, anchor="middle")
    line(40, 453, 1120, 453)
    label(40, 491, "Does repeating the vote add to its effect?", 26, ink, True)
    label(40, 521, "Four assignments minus one, measured at ticks 36–47 after every assigned ballot has left the roster", 18)
    label(40, 558, "Action", 16, muted, True)
    label(455, 558, "Compared with one at tick 0", 16, muted, True, "middle")
    label(902, 558, "Compared with one at tick 30", 16, muted, True, "middle")
    for j, (metric, name) in enumerate((("RepeatZ", "Abstain"), ("RepeatR", "Reverse"))):
        baseline = 593+j*43
        label(40, baseline+5, name, 19, ink, True)
        for i, prefix in enumerate(("", "L")):
            values = [100*e["estimate"] for e in doc["effects"]
                      if e["route"] != "0000" and e["metric"] == metric
                      and e["control"].startswith("L") == bool(prefix)]
            color = teal if min(values) > 0 else orange
            center = (455, 902)[i]
            label(center, baseline+6, f"{min(values):+.2f} to {max(values):+.2f} points".replace("-", "−"),
                  20, color, True, "middle")
    line(40, 659, 1120, 659)
    label(40, 689, "Ranges span voters and routes. Each comparison uses 65,536 paired worlds. Intervals appear in the table below.", 16, muted)
    return "\n".join(svg+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    data = {r: json.loads((HERE/f"{r}.json").read_text()) for r in RULES}
    refs = {r: json.loads((HERE/f"{r}-benchmark.json").read_text()) for r in RULES}
    paths = {r: rolling(r) for r in RULES}
    outputs = export(data, refs, paths)
    outputs[HERE/"persistence.svg"] = diagram(paths["V"], data["V"])
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(END)
    outputs[REPORT] = before+tables(data, paths)+after
    for p, text in outputs.items():
        if check:
            if p.read_text() != text:
                raise ValueError(f"Stale {p.name}")
        else:
            p.write_text(text)


if __name__ == "__main__":
    main()
