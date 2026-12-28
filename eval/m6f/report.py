"""Check M6f tables, claim statements and statuses without new draws."""

import argparse
import csv
from fractions import Fraction as Q
import json
from math import ceil
from pathlib import Path
import re

from .laws import ROWS, SIZES, TRIALS, WORLDS, require
from .portability import changes, reference
from .study import archive

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
REPORT = ROOT.parent/"models"/"m6f.md"
NAMES = dict(I="Commitment", A="Initial attention", H="Rehearsal", G="Leaked prompt",
             D="Retrieval", P="Silent judgment", W="Weak transcription", N="Equal retention")
LABELS = dict(base="Reference", half="Half effect", zero="Null", mix="Mixture", outage="Display failures",
              source="Shared source", one="1% loss", three="3% loss", unequal="Unequal loss",
              joint="Combined stress")


def platform_table():
    # Reconstruct every output file on both sides from the two frozen sets
    # of counts. CI checks native generation separately via --check and audit.
    ledgers, streams = [], []
    for linux in (False, True):
        rows = [json.loads(r) for r in reference("counts.jsonl", linux).read_text().splitlines()]
        for name, data in archive(rows).items():
            require(reference(name, linux).read_bytes() == data, "stale "+name)
        with reference("verdicts.csv", linux).open() as f:
            ledgers.append(list(csv.DictReader(f)))
        streams.append(rows)
    changed = []
    rates = []
    for x, y in zip(*streams, strict=True):
        for field in ("stage", "label", "h", "total", "seed"):
            require(x[field] == y[field], "platform design drift "+field)
        require(x["events"].keys() == y["events"].keys(), "different events")
        if x["digest"] != y["digest"]:
            changed.append(x["seed"])
        else:
            require(x == y, "same draws, different summaries")
        rates.extend(abs(v-y["events"][k]) for k, v in x["events"].items() if v != y["events"][k])
    require((len(changed), len(rates), max(rates, default=0)) == (30, 46, 53), "platform counts")
    differences = changes(*ledgers)
    require(differences == [("L898", "one L_positive 102400 total", 1732, 1698),
                            ("L901", "unequal audience 25600 total", 4081, 4086)], "changed components")
    lines = ["| Component | Original macOS ARM64 | Linux x86-64 |",
             "| --- | ---: | ---: |"]
    for (key, _, a, b), name in zip(differences, ("Timing at 1% loss, 102,400 total",
                                                 "Audience at unequal loss, 25,600 total"), strict=True):
        lines.append(f"| {key} · {name} | {a:,} ({pct(a)}) | {b:,} ({pct(b)}) |")
    return lines


def verify():
    rows = [json.loads(line) for line in (ROOT/"counts.jsonl").read_text().splitlines()]
    with (ROOT/"verdicts.csv").open() as f:
        status = {r["claim"]: r["verdict"] for r in csv.DictReader(f)}
    design = (REPORT.parent/"m6f-design.md").read_text()
    claims = (REPO/"claims"/"claims.yaml").read_text()
    predictions = dict(re.findall(r"^\* (L\d+)\. (.+)$", design, re.M))
    require(status.keys() == predictions.keys(), "registered set changed")
    for key, expected in {"L774": "stated", **status}.items():
        blocks = claims.split(f"  - id: {key}\n")
        require(len(blocks) == 2, "missing or duplicate "+key)
        block = blocks[1].split("  - id: ")[0]
        require(re.findall(r"^    status: (\S+)$", block, re.M) == [expected], key+" status")
        if key != "L774":
            require("    statement: >\n      "+predictions[key]+"\n    source:" in block, key+" changed")
    # This is a wiring check only. Lean Build must check the proofs.
    imports = (REPO/"lean"/"SackTheorem.lean").read_text()
    guard = (REPO/"lean"/"SackTheorem"/"MissingResponseAxiomAudit.lean").read_text()
    require("public import SackTheorem.MissingResponseAxiomAudit" in imports, "missing audit import")
    for key in ("cutoff_bounds", "sharp", "zero_iff"):
        require("#guard_msgs in\n#print axioms MimeticLab.MissingResponse."+key in guard, key)
    series = {(r["stage"], r["label"], r["h"] if r["stage"] == 1 else r["total"]): r for r in rows}
    require(len(series) == 84, "grid")
    for (stage, rule, _), r in series.items():
        e = r["events"]
        require(all(0 <= n <= TRIALS for n in e.values()), "event range")
        if stage == 1:
            require(sum(e[k] for k in ("wrong","correct","multiple","empty")) == TRIALS, "partition")
            require(e["pair"] <= e["multiple"] and (rule not in "IH" or e["correct"] == 0), "alias")
    return status, series


def pct(count):
    return f"{count/TRIALS:.2%}"


def line(label, *counts):
    return "| "+label+" | "+" | ".join(pct(n) for n in counts)+" |"


def audience_margin(series):
    """Vary one count at fixed denominator. Locate both changes in the registered decision."""
    observed = series[3, "joint", 25600]["events"]["audience"]
    lines = ["| Combined stress at 25,600 | Positive trials | Change from observed | Rate |",
             "| --- | ---: | ---: | ---: |"]
    for label, count in (("Observed", observed),
                         ("First inconclusive count", ceil(TRIALS*Q(76, 100))),
                         ("First count meeting the requirement", ceil(TRIALS*Q(84, 100)))):
        change = f"{count-observed:+,}" if count != observed else "0"
        lines.append(f"| {label} | {count:,} | {change} | {pct(count)} |")
    return lines


def joint_stress(series):
    with (ROOT/"budgets.csv").open() as f:
        bounds = {r["design"]: (Q(r["minimum"]), Q(r["maximum"]))
                  for r in csv.DictReader(f) if r["row"] == "joint"}
    lines = ["| Design and units | Population range | Positive at 25,600 | Positive at 102,400 |",
             "| --- | ---: | ---: | ---: |"]
    for stage, name, event in ((2, "timing", "L_positive"), (3, "audience", "audience")):
        low, high = bounds[name]
        if name == "timing":
            label = "Timing, squared probability"
            interval = f"[{float(low):.8f}, {float(high):.8f}]"
        else:
            label = "Audience, percentage points"
            interval = f"[{float(low*100):.3f}, {float(high*100):.3f}]"
        counts = [series[stage, "joint", total]["events"][event] for total in (25600, 102400)]
        values = " | ".join(f"{n:,} ({pct(n)})" for n in counts)
        lines.append(f"| {label} | {interval} | {values} |")
    return lines


def tables(status, series):
    first = ["| Rule | Early | Late | Early minus late | Late gate failed | J minus read | T minus read |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    second = ["| Rule | Reopen minus late | Late minus load | Correct alone | Multiple | Only I and H | Empty |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for rule in WORLDS:
        events = series[1, rule, 6400]["events"]
        label = NAMES[rule]+f" ({rule})"
        first.append(line(label, *(events[k] for k in
                                   ("E_positive", "L_positive", "EL", "L_weak", "JR", "TR"))))
        second.append(line(label, *(events[k] for k in
                                    ("OL", "LF", "correct", "multiple", "pair", "empty"))))
    budgets = ["| Scenario | Timing 6,400 | Audience 6,400 | Timing 25,600 | Audience 25,600 | Timing 102,400 | Audience 102,400 |",
               "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for label in ROWS:
        budgets.append(line(LABELS[label], *(series[stage,label,16*n]["events"][key] for n in SIZES
                            for stage,key in ((2, "L_positive"), (3, "audience")))))
    decisions = ["| Status | Count | Claims |", "| --- | ---: | --- |"]
    for value in ("proved-in-lean", "reproduced", "refuted", "stated"):
        ids = [k for k in status if status[k] == value]
        decisions.append(f"| {value} | {len(ids)} | {', '.join(ids)} |")
    return dict(first=first, second=second, budgets=budgets, decisions=decisions,
                platforms=platform_table(), margin=audience_margin(series), stress=joint_stress(series))


def figure(series):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 464" role="img" aria-labelledby="t d">',
           '<title id="t">Detection at the 25,600 observer ceiling</title>',
           '<desc id="d">Timing falls short in every required positive scenario. '
           'Audience falls short under combined stress. Data follow in the table.</desc>',
           '<rect width="940" height="464" rx="12" fill="#f5f7fa"/>',
           '<g font-family="system-ui,sans-serif" fill="#162b40">',
           '<text x="24" y="38" font-size="23" font-weight="bold">How often did the study detect its assigned effect?</text>',
           '<text x="24" y="67" font-size="16">25,600 synthetic observers per design · 4,096 trials per condition</text>']
    for x, title, color, stage, event in ((221, "Delayed judgment", "#355e96", 2, "L_positive"),
                                         (580, "Audience interaction", "#00695b", 3, "audience")):
        svg.append(f'<text x="{x}" y="106" font-size="17" font-weight="bold">{title}</text>')
        for i, label in enumerate(("base", "outage", "source", "one", "unequal", "joint")):
            y = 127+46*i
            count = series[stage, label, 25600]["events"][event]
            if stage == 2:
                svg.append(f'<text x="24" y="{y+18}" font-size="16">{LABELS[label]}</text>')
            svg.extend([f'<rect x="{x}" y="{y}" width="240" height="24" fill="#dce5ed"/>',
                        f'<rect x="{x}" y="{y}" width="{240*count/TRIALS:.3f}" height="24" fill="{color}"/>',
                        f'<text x="{x+321}" y="{y+18}" text-anchor="end" font-size="16">{pct(count)}</text>'])
        svg.append(f'<path d="M{x+192} 119v270" stroke="#9e3d17" stroke-width="2" stroke-dasharray="5 4"/>')
    svg.extend(['<text x="24" y="419" font-size="15">Dashed line at 80% · Each scale runs from 0 to 100%. '
                'The registered decisions also allow for simulation uncertainty.</text>',
                '<text x="24" y="444" font-size="15">Each design tests its own assumed response. '
                'The targets are on different scales.</text>', '</g></svg>'])
    return "\n".join(svg)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    status, series = verify()
    body = REPORT.read_text()
    for k, lines in tables(status, series).items():
        start, end = f"<!-- {k} -->", f"<!-- /{k} -->"
        require(body.count(start) == body.count(end) == 1, k+" markers")
        before, tail = body.split(start)
        _, after = tail.split(end)
        body = before+start+"\n"+"\n".join(lines)+"\n"+end+after
    for path, payload in ((REPORT, body), (ROOT/"feasibility.svg", figure(series))):
        if args.write:
            path.write_text(payload)
        else:
            require(path.read_bytes() == payload.encode(), "stale "+path.name)
        print(path.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
