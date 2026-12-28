"""Verify the published draws, decision ledger, claim map and research report."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

from .common import HOLDOUT, TRIALS, require
from .forecast import CANDIDATES, DATA, forecast_files, read_controls
from .study import archive

ROOT = Path(__file__).resolve().parent
REPORT = ROOT.parent/"models"/"m6e.md"
# Digests from the original publication (52156a6, d601b69).
ORIGINAL = {
    DATA: "0ed8af15f6e3ad41708245d3c5ac97cc80a3a5fb69a7b59f0d77fb65654c5d58",
    "as-run-verdicts.csv": "8095a3824b952a33e12d56d1c5a15bfd00c08f0e674dffac73c8b65b1342f6d7",
    "as-run-forecasts.csv": "26367e66792fd63915e14948cca2ea121e92442c4447715522ae7ae873fe2677",
}
DRAW_HASH = "d51f2e9c0efb42bf8a96d82e7678b74b265f0a9edb31926fe9c3d8555a6848c9"


def csv_rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def verify():
    for name, digest in ORIGINAL.items():
        require(sha256((ROOT/name).read_bytes()).hexdigest() == digest, "original archive "+name)
    raw = [json.loads(line) for line in (ROOT/"counts.jsonl").read_text().splitlines()]
    draws = [{k: v for k, v in row.items() if k != "analyses"} for row in raw]
    require(sha256(json.dumps(draws, sort_keys=True).encode()).hexdigest() == DRAW_HASH,
            "the seeds, totals, Q1/Q2 events or holdout digests have changed since the first run")
    controls = read_controls((ROOT/DATA).read_bytes())
    for name, data in (forecast_files(controls) | archive(raw)).items():
        require((ROOT/name).read_bytes() == data, "stale "+name)
    for a, b in zip(csv_rows("as-run-forecasts.csv"), csv_rows("forecasts.csv"), strict=True):
        if a["rule"] == "R" and a["cell"] == "6":
            a.update(active="0", paired="0.0000000000", product="0.0000000000")
        require(a == b, "unexpected forecast correction")
    ledger = csv_rows("verdicts.csv")
    status = {r["claim"]: r["verdict"] for r in ledger}
    prior = {r["claim"]: r["verdict"] for r in csv_rows("as-run-verdicts.csv")}
    require({k for k in prior if prior[k] != status[k]} == {"L867", "L869", "L873"},
            "unexpected change to verdicts")
    claims = (ROOT.parents[1]/"claims"/"claims.yaml").read_text()
    design = (REPORT.parent/"m6e-design.md").read_text()
    prereg = dict(re.findall(r"^\* (L\d+)\. (.+)$", design, re.M))
    require(set(status) == set(prereg), "preregistered set changed")
    for key, result in {"L774": "stated", **status}.items():
        parts = claims.split(f"  - id: {key}\n")
        require(len(parts) == 2, "missing or duplicate "+key)
        block = parts[1].split("  - id: ")[0]
        require(re.findall(r"^    status: (\S+)$", block, re.M) == [result], key+" disagrees")
        if key in prereg:
            require("    statement: >\n      "+prereg[key]+"\n    source:" in block, key+" changed")
    rates = {}
    for row in raw:
        key = row["stage"], row["rule"], row["n"]
        if row["stage"] < 3:
            rates[key] = row["events"]
        else:
            for a in row["analyses"]:
                e = a["events"]
                require(sum(e[k] for k in ("correct", "wrong", "multiple", "empty")) == TRIALS,
                        "nonexclusive categories")
                rates[*key, a["regime"], a["mode"]] = e
    require(len(rates) == 402, "series count")
    return status, rates


def pct(number):
    return f"{number/TRIALS:.2%}"


def row(label, *values):
    return "| "+label+" | "+" | ".join(pct(v) for v in values)+" |"


def observed_table(rates):
    records = csv_rows("observed-accuracy.csv")
    lookup = {(r["rule"], int(r["n"])): r for r in records}
    expected = {(r, n) for r in CANDIDATES for n in HOLDOUT}
    require(len(records) == len(expected) and set(lookup) == expected, "observed accuracy series")
    for (rule, n), r in lookup.items():
        hits, ties = int(r["accurate"]), int(r["accurate_and_multiple"])
        multiple = rates[3, rule, n, "clean", "paired"]["multiple"]
        require(int(r["trials"]) == TRIALS and 0 <= hits <= TRIALS
                and max(0, hits+multiple-TRIALS) <= ties <= min(hits, multiple)
                and r["rate"] == f"{hits/TRIALS:.10f}", "inconsistent observed accuracy")
    lines = ["| Generating rule | Population hit | Observed hit | Correct alone | Multiple fits among observed hits |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for rule, label in (("I", "Own classification (I)"), ("J", "Attention (J)")):
        e = rates[3, rule, 3200, "clean", "paired"]
        r = lookup[rule, 3200]
        hits, ties = int(r["accurate"]), int(r["accurate_and_multiple"])
        conditional = f"{ties:,} of {hits:,} ({ties/hits:.2%})" if hits else "No hits"
        lines.append(row(label, e["paired_accurate"], hits, e["correct"])+" "+conditional+" |")
    return lines


def tables(status, rates):
    first = ["| Initial response rule | Low leverage | Raw gap | Adjusted, gated | Transcribe vs read | Highlight |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for r, label in zip("FMIPSWA", ("Label rehearsal", "Exposure only", "Own answer", "Partial silent judgment",
                                    "Full silent judgment", "Weak transcription", "Extra attention"), strict=True):
        e = rates[1, r, 6400]
        first.append(row(label, *(e[k] for k in ("no_leverage", "raw", "gated", "rehearsal", "highlight"))))
    audience = ["| Audience rule | Earlier | Current | Joint | Link | Link and difference | Endpoints |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r, label in zip("NEVKHBX", ("Constant", "Earlier", "Current", "Linkage", "Blame linkage",
                                    "Both audiences", "Effort"), strict=True):
        e = rates[2, r, 1600]
        audience.append(row(label, *(e[k] for k in ("booking_past", "booking_current", "booking_joint",
                                                  "booking_link", "link_both", "endpoints"))))
    transfer = ["| Calibration and evaluation | Correct alone | Wrong alone | Multiple | Empty |",
                "| --- | ---: | ---: | ---: | ---: |"]
    for regime, mode, label in SCENARIOS:
        e = rates[3, "I", 12800, regime, mode]
        transfer.append(row(label, *(e[k] for k in ("correct", "wrong", "multiple", "empty"))))
    accuracy = ["| Generating rule | Accurate at 3,200 | Unique at 800 | Unique at 3,200 | Unique at 12,800 |",
                "| --- | ---: | ---: | ---: | ---: |"]
    for r, label in zip("FLIJVKRM", ("Label", "Learning", "Own classification", "Attention", "Visibility",
                                     "Linked record", "Repair", "Person tracking"), strict=True):
        runs = [rates[3, r, n, "clean", "paired"] for n in (800, 3200, 12800)]
        accuracy.append(row(label+" ("+r+")", runs[1]["paired_accurate"], *(e["correct"] for e in runs)))
    decisions = ["| Verdict | Count | Claims |", "| --- | ---: | --- |"]
    for v in ("reproduced", "refuted", "stated"):
        ids = [k for k in status if status[k] == v]
        decisions.append(f"| {v.capitalize()} | {len(ids)} | {', '.join(ids)} |")
    return dict(first=first, audience=audience, accuracy=accuracy, observed=observed_table(rates),
                transfer=transfer, decisions=decisions)


SCENARIOS = (("clean", "paired", "Paired responses"), ("clean", "marginal", "Marginals alone"),
             ("clean", "drift2", "2 points of drift"), ("clean", "drift5", "5 points of drift"),
             ("clean", "loss3", "3% missing actions"), ("shared", "paired", "Shared error"))


def figure(rates):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 864 398" role="img" aria-labelledby="t d">',
             '<title id="t">Which explanations survive the same booking outcomes?</title>',
             '<desc id="d">At 12,800 per arm, clean paired controls always select the correct rule. '
             'Marginals leave ties. Shared error always selects the wrong rule. Counts are in the table.</desc>',
             '<rect width="864" height="398" rx="12" fill="#f6f8fb"/>',
             '<g font-family="system-ui,sans-serif" fill="#172a3e">',
             '<text x="24" y="36" font-size="22" font-weight="bold">What changes when the control responses change?</text>',
             '<text x="24" y="64" font-size="15">Own classification · 12,800 per arm · 4,096 synthetic trials per row</text>']
    colors = (("correct", "Correct alone", "#006d67"), ("multiple", "Multiple", "#536797"),
              ("wrong", "Wrong alone", "#ac462e"))
    for i, (_, label, color) in enumerate(colors):
        x = 223+183*i
        lines += [f'<rect x="{x}" y="89" width="14" height="14" fill="{color}"/>',
                  f'<text x="{x+21}" y="101" font-size="15">{label}</text>']
    for i, (regime, mode, label) in enumerate(SCENARIOS):
        x, y = 223, 124+43*i
        e = rates[3, "I", 12800, regime, mode]
        require(e["empty"] == 0, "empty set missing from plot")
        lines.append(f'<text x="24" y="{y+19}" font-size="16">{label}</text>')
        for k, _, color in colors:
            width = 610*e[k]/TRIALS
            if width > 0:
                lines += [f'<rect x="{x:.3f}" y="{y}" width="{width:.3f}" height="27" fill="{color}"/>',
                          f'<text x="{x+width/2:.3f}" y="{y+19}" text-anchor="middle" '
                          f'font-size="15" fill="white">{pct(e[k])}</text>']
            x += width
    return "\n".join(lines+["</g></svg>"])+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    status, rates = verify()
    body = REPORT.read_text()
    for key, lines in tables(status, rates).items():
        start, end = f"<!-- {key} -->", f"<!-- /{key} -->"
        require(body.count(start) == body.count(end) == 1, "report markers "+key)
        before, tail = body.split(start)
        _, after = tail.split(end)
        body = before+start+"\n"+"\n".join(lines)+"\n"+end+after
    for path, content in ((REPORT, body), (ROOT/"transfer.svg", figure(rates))):
        if args.write:
            path.write_text(content)
        else:
            require(path.read_bytes() == content.encode(), f"stale file {path.name}")
        print(path.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
