"""Exploratory C3o time profiles, exact agreement and ordered age increments."""

import argparse
import csv
import gzip
import json
from itertools import accumulate

import numpy as np

from .convergence import CONTRASTS, TICKS
from .model import CUT, END, HERE, N, ROUTES, RULES
from .report import REPORT, encode

START, FINISH = "<!-- C3o followups -->", "<!-- End C3o followups -->"
WINDOWS = {"early": 53, "middle": 81, "late": 109}


def summarize(hist):
    """First full match at 47..120, then a final right-censored bin."""
    if len(hist) != len(TICKS)+1 or min(hist) < 0 or sum(hist) != N:
        raise ValueError("Invalid meeting distribution")
    different = N-hist[0]
    remaining = [N-c for c in accumulate(hist[:-1])]
    median = next((t for t, n in zip(TICKS, remaining, strict=True)
                   if different and 2*n <= different), None)
    return dict(equal_at_cut=hist[0], different_at_cut=different,
                distinct_at_120=hist[-1], distinct_share=hist[-1]/N,
                distinct_given_different=hist[-1]/different if different else None,
                median_tick_given_different=median), remaining


def differences(path_a, path_b):
    # Each observation is +1 at alternative unanimity, -1 at original, else zero.
    curve = [x-y for x, y in zip(path_a, path_b, strict=True)]
    if len(curve) != END-CUT:
        raise ValueError("Invalid time profile")
    means = {}
    for label, start in WINDOWS.items():
        offset = start-CUT-1
        means[label] = sum(curve[offset:offset+12])/(24*N)
    return means, curve


def increments(series, changed):
    """Signed change in the contrast after adding one pair, newest first."""
    result = []
    for k in range(1, 6):
        n = changed[k-1]
        row = dict(age=k, tick_cast=48-k, changed_worlds=n, changed_share=n/N)
        for label in WINDOWS:
            drop = series[k-1][label]-series[k][label]
            if abs(drop) > n/N+1e-14:
                raise ValueError("Effect without a changed pair")
            row[label+"_drop"] = drop
            row[label+"_drop_given_change"] = drop*N/n if n else None
        result.append(row)
    for label in WINDOWS:
        if series[5][label] or abs(sum(r[label+"_drop"] for r in result)-series[0][label]) > 1e-14:
            raise ValueError("Age increments do not recover the unedited contrast")
    return result


def collect(rule):
    with (HERE/f"{rule}.csv").open() as f:
        curves = {(x["route"], x["voter"], x["arm"], int(x["tick"])):
                  int(x["alternative"])-int(x["original"]) for x in csv.DictReader(f)}
    with (HERE/f"{rule}-meetings.csv").open() as f:
        times = {(x["route"], x["voter"], x["treatment"], x["control"]):
                 [int(x[f"first_{t}"]) for t in TICKS]+[int(x["distinct_at_120"])]
                 for x in csv.DictReader(f)}
    with gzip.open(HERE/f"{rule}.bin.gz") as stream:
        stream.seek(4*N)
        cuts = np.frombuffer(stream.read(144*N), "i1").reshape(6, 2, N, 6, 2)
    effects = json.loads((HERE/f"{rule}.json").read_text())["effects"]
    reference = {(e["route"], e["voter"], e["treatment"], e["control"], e["field"]):
                 e["estimate"] for e in effects}
    summary, profiles, ages = [], [], []
    for i, (route, voter) in enumerate((r, v) for r in ROUTES for v in "AB"):
        cell = dict(rule=rule, route=route, voter=voter)
        # Oldest first in the archive. Omit the outgoing pair at age six.
        changed = np.any(cuts[i, 0] != cuts[i, 1], axis=2)
        counts = [int(col.sum()) for col in changed.T[:0:-1]]
        means = {}
        for k, a, b in CONTRASTS:
            arms = dict(depth=k, treatment=a, control=b)
            key = route, voter, a, b
            match, remaining = summarize(times.pop(key))
            if k == "H":
                if remaining[0] != N:
                    raise ValueError("Hidden swaps must differ at the cut")
            elif remaining[0] != int(changed[:, :6-int(k)].any(axis=1).sum()):
                raise ValueError("Initial disagreement mismatch")
            series = [[curves[route, voter, arm, t] for t in TICKS[1:]] for arm in (a, b)]
            window, curve = differences(*series)
            for field, label in (("E", "early"), ("L", "late")):
                if window[label] != reference[(*key, field)]:
                    raise ValueError("Window disagrees with registered estimate")
            means[a, b] = window
            summary.append(dict(**cell, **arms, worlds=N, **window, **match))
            for t, diff, n in zip(TICKS[1:], curve, remaining[1:], strict=True):
                if abs(diff) > 2*n:
                    raise ValueError("Difference exceeds remaining distinct rosters")
                profiles.append(dict(**cell, **arms, tick=t, balance=diff/(2*N), distinct=n))
        for direction in ("L", "P"):
            seq = [means["P", "L"]]+[means[("P"+str(k), "L") if direction == "L"
                                           else ("P", "L"+str(k))] for k in range(1, 6)]
            for row in increments(seq, counts):
                ages.append(dict(**cell, held_at=direction, **row))
    if times:
        raise ValueError("Unexpected meetings")
    return summary, profiles, ages

def span(rows, field, style="points"):
    values = [x[field] for x in rows]
    if any(v is None for v in values):
        raise ValueError(f"Missing {field} in report")
    if style == "tick":
        lo, hi = str(min(values)), str(max(values))
    else:
        lo, hi = (f"{100*v:.3f}".replace("-", "−") for v in (min(values), max(values)))
    return lo if lo == hi else lo+" to "+hi


def tables(summaries, ages):
    v = [x for x in summaries if x["rule"] == "V" and x["route"] != "0000"]
    labels = dict(zip("012345H", ("Unedited", "Match 1", "Match 2", "Match 3", "Match 4",
                                   "Match 5", "Hidden swap"), strict=True))
    groups = {name: [x for x in v if x["depth"] == k] for k, name in labels.items()}
    lines = [START, "", "### 1. How quickly did the target difference shrink?", "",
             "Mean target balance difference in percentage points. The middle window "
             "has the same length and sits halfway between the registered windows.", "",
             "| Comparison | 53–64 | 81–92 | 109–120 |",
             "| --- | ---: | ---: | ---: |"]
    for name, group in groups.items():
        lines.append("| "+name+" | "+" | ".join(span(group, f) for f in WINDOWS)+" |")
    lines += ["", "### 2. When did the complete rosters first match?", "",
              "We compare all twelve named votes, including blanks. Once they match, shared "
              "future inputs keep them equal. The first two columns use **all** worlds. The "
              "last two use only worlds with different rosters immediately after the edits at "
              "tick 47. The median is the first tick when at least half of that subset had "
              "matched. Worlds still different at 120 stay in the denominator.", "",
              "| Comparison | Different at 47 (%) | Different at 120 (%) | "
              "Median tick among initially different | Still different at 120 among initially different (%) |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for name, group in groups.items():
        first = span([dict(rate=x["different_at_cut"]/N) for x in group], "rate")
        lines.append(f"| {name} | {first} | "+span(group, "distinct_share")+" | "+
                     span(group, "median_tick_given_different", "tick")+" | "+
                     span(group, "distinct_given_different")+" |")
    lines += ["", "### 3. Which additional pair reduced the gap most?", "",
              "For each age we subtract the balance gap after matching that pair from "
              "the gap just before matching it. A positive value means the gap shrank. "
              "The five changes sum to the unedited gap within each comparison. "
              "The last column divides the late change by the fraction of worlds whose "
              "pair actually differed. Unchanged pairs contribute exactly zero.", "",
              "| Age added | Pair differed (%) | Early drop (points) | Middle drop (points) | "
              "Late drop (points) | Late drop when pair differed (points) |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for age in range(1, 6):
        group = [x for x in ages if x["rule"] == "V" and x["route"] != "0000" and x["age"] == age]
        fields = ("changed_share", "early_drop", "middle_drop", "late_drop", "late_drop_given_change")
        lines.append(f"| {age} | "+" | ".join(span(group, f) for f in fields)+" |")
    return "\n".join(lines+["", FINISH])

def figure(profiles):
    """Illustrate one cell without pooling correlated comparisons."""
    ink, slate, grid, teal, rust = "#15354A", "#465F70", "#CCDADF", "#00766A", "#AE4925"
    series = [("P", "Unedited", ink, "none"), ("P2", "Two pairs matched", teal, "10 4"),
              ("P4", "Four pairs matched", rust, "3 5")]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="550" '
           'viewBox="0 0 1160 550" role="img" aria-labelledby="title desc">',
           '<title id="title">How the two histories approach each other</title>',
           '<desc id="desc">Convex response on route 1100 for voter A. Matching two pairs '
           'brings the late average gap within one point, yet 10,454 of 262,144 paired '
           'rosters still differ at tick 120. All lines describe one simulated comparison.</desc>',
           '<rect width="1160" height="550" fill="#F9FBFB"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def label(x, y, value, size=16, color=slate, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    def line(points, color=grid, width=1, dash="none"):
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-linejoin="round" stroke-dasharray="{dash}"/>')

    label(38, 36, "C3o   /   EXPLORATORY REPLAY", 15, teal, 700)
    label(38, 80, "Similar averages can hide different votes", 32, ink, 700)
    for x, (_, name, color, dash) in zip((40, 245, 520), series, strict=True):
        line([(x, 115), (x+46, 115)], color, 3.5, dash)
        label(x+58, 121, name, 17, color, 700)
    for left, field, name, maximum in [(80, "balance", "Target balance gap (points)", 6),
                                        (660, "distinct", "Different rosters (% of all worlds)", 48)]:
        label(left-12, 173, name, 20, ink, 700)
        for j in range(7):
            y = 432-38*j
            line([(left, y), (left+440, y)])
            label(left-12, y+5, maximum*j//6, anchor="end")
        for t in range(48, 121, 12):
            label(left+440*(t-48)/72, 459, t, anchor="middle")
        for arm, _, color, dash in series:
            curve = [(p["tick"], p[field]) for p in profiles if p["route"] == "1100"
                     and p["voter"] == "A" and p["rule"] == "V"
                     and p["treatment"] == arm and p["control"] == "L"]
            if [t for t, _ in curve] != list(TICKS[1:]):
                raise ValueError("Incomplete example")
            scale = 100/N if field == "distinct" else 100
            line([(left+440*(t-48)/72, 432-228*scale*v/maximum) for t, v in curve], color, 3, dash)
    label(38, 503, "Ticks 48–120  ·  Convex response, route 1100, voter A. Each line compares 262,144 paired worlds.", 17, ink, 600)
    label(38, 530, "The edited four-reversal history copies the newest pairs from the one-reversal history. Each point uses one tick.", 16)
    return "\n".join(svg+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    summaries, profiles, ages = [], [], []
    for rule in RULES:
        rows, curves, increments_by_age = collect(rule)
        summaries.extend(rows)
        profiles.extend(curves)
        ages.extend(increments_by_age)
    before, tail = REPORT.read_text().split(START)
    _, after = tail.split(FINISH)
    files = {HERE/"windows.csv": encode(summaries), HERE/"profiles.csv": encode(profiles),
             HERE/"ages.csv": encode(ages), HERE/"replay.svg": figure(profiles),
             REPORT: before+tables(summaries, ages)+after}
    for path, contents in files.items():
        if args.check:
            if path.read_text() != contents:
                raise ValueError(f"Stale {path.name}")
        else:
            path.write_text(contents)


if __name__ == "__main__":
    main()
