"""C3l post-review descriptions from the paired first times and final ballots."""

import argparse
import csv
import gzip
import json

import numpy as np

from .model import ARMS, HERE, N, ROUTES, RULES, VOTES

TIMES = (6, 12, 24, 36, 48, 60)
REPORT = HERE.parent/"models"/"c3l.md"
START, END = "<!-- C3l followups -->", "<!-- End C3l followups -->"


def first(record, t):
    p, m, _ = record.T
    return np.where(np.minimum(p, m) > t, 2, (m < p).astype(int))


def summarize(blank, reverse):
    result = {}
    for t in TIMES:
        old, new = first(blank, t), first(reverse, t)
        flows = np.bincount(3*old+new, minlength=9).reshape(3, 3)
        gain = flows.sum(axis=0) - flows.sum(axis=1)
        if gain.sum() or flows.sum() != len(blank):
            raise ValueError("Partition")
        result[t] = dict(loss=int(-gain[0]), redirect=int(gain[1]), unsettled=int(gain[2]))
    result[60]["change_in_current_division"] = int(
        (reverse[:, 2] == 0).sum() - (blank[:, 2] == 0).sum())
    result[60]["flows"] = flows.tolist()
    return result


def count(rule):
    raw = gzip.decompress((HERE/f"{rule}.bin.gz").read_bytes())
    cells = np.frombuffer(raw, "i1").reshape(len(ROUTES), len(ARMS), 2+3*N)
    with (HERE/f"{rule}.csv").open() as file:
        curves = {(x["route"], x["arm"], int(x["tick"])): x for x in csv.DictReader(file)}
    result = {}
    for route, rows in zip(ROUTES, cells, strict=True):
        records = {}
        for arm, segment in zip(ARMS, rows, strict=True):
            if segment[:2].tolist() != [VOTES[c] for c in arm]:
                raise ValueError("Force order")
            records[arm] = segment[2:].reshape(N, 3)
        for z, r in (("ZK", "RK"), ("KZ", "KR")):
            out = summarize(records[z], records[r])
            for t in TIMES:
                def diff(k):
                    return int(curves[route, r, t][k])-int(curves[route, z, t][k])
                if out[t]["loss"] != -diff("original") or out[t]["redirect"] != diff("alternative"):
                    raise ValueError("First targets")
            if out[60]["change_in_current_division"] != -diff("now_plus")-diff("now_minus"):
                raise ValueError("Terminal outcome")
            result[route+"/"+r] = out
    return result


def tables(data):
    cells = [(k, v) for k, v in data["V"].items() if not k.startswith("0000")]
    def span(vals, digits=2):
        v = list(vals)
        return f"{min(v):.{digits}f}–{max(v):.{digits}f}"
    def change(t, k):
        return span(100*v[t][k]/N for _, v in cells)
    lines = [START, "", "### When did the difference emerge?", "",
             "Ranges in percentage points across both voters and both connected routes under convex "
             "response. Each comparison replaces a blank with a reversal.", "",
             "| Tick | Drop in original first | Gain in alternative first | Gain in no return |",
             "| ---: | ---: | ---: | ---: |"]
    for t in TIMES:
        lines.append(f"| {t} | {change(t, 'loss')} | {change(t, 'redirect')} | "
                     f"{change(t, 'unsettled')} |")
    lines += ["", "The gap in returns was already large at tick six. The alternative gained "
              "most of its ground later. These windows do not establish what happens after tick 60.",
              "", "### Had the crowd ever agreed again, and did it agree at the end?", "",
              f"A reversal raised the probability of **no return through tick 60** by {change(60, 'unsettled')} "
              f"points. It raised the probability of **no unanimity at tick 60** by only "
              f"{change(60, 'change_in_current_division')} points. A world can regain unanimity and "
              "lose it again by tick 60. The history of agreement retains a larger effect than the final snapshot.",
              "", "### Where did the lost original returns go?", "",
              "Restrict attention to paired worlds where the original came first under a blank "
              "and did not come first under reversal. The last column counts the reverse flow, "
              "where the original came first only under reversal.", "",
              "| Route | Reversal | Lost original | To alternative | To neither | Neither share | Gained original |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    ratios = []
    for k, v in cells:
        f = v[60]["flows"]
        alt, neither = f[0][1:]
        lost = alt+neither
        ratios.append(100*neither/lost)
        route, arm = k.split("/")
        lines.append(f"| {route} | {arm} | {lost:,} | {alt:,} | {neither:,} | "
                     f"{ratios[-1]:.2f}% | {f[1][0]+f[2][0]:,} |")
    lines += ["", f"Among these losses, **{span(ratios)}%** went to neither and "
              f"**{span(100-x for x in ratios)}%** went to the alternative. The earlier "
              "79.4–80.3% divides two net changes. This table tracks individual transitions "
              "under the chosen shared draws. Other ways of pairing the same marginal laws "
              "could give different transitions.", "", END]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = {r: count(r) for r in RULES}
    front, rest = REPORT.read_text().split(START)
    _, back = rest.split(END)
    for p, content in [(HERE/"followups.json", json.dumps(data, indent=2, sort_keys=True)+"\n"),
                       (REPORT, front+tables(data)+back)]:
        if args.check:
            if p.read_text() != content:
                raise ValueError(f"Stale {p.name}")
        else:
            p.write_text(content)


if __name__ == "__main__":
    main()
