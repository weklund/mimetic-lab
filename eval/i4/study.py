"""I4 evidence and the 23 prespecified decisions."""

import csv
import io
import json
from fractions import Fraction as Q
from itertools import combinations

from .audit import audit
from .exact import classify, pair_accuracy
from .laws import (ARMS, BUDGETS, DESIGNS, PAIRS, PRIMARY, RULES, VIEWS, agreement,
                   aliases, designs, gap, joint, primary_aliases, require)


def verdicts(curves, paired):
    rows = []

    def add(test, value, bound, witness=""):
        rows.append(dict(claim=f"L{687+len(rows)}", test=test, witness=witness,
                         value=Q(value), minimum=Q(bound),
                         status="reproduced" if value >= bound else "refuted"))

    def check(name, condition):
        add(name, int(condition), 1)

    check("matched revelation", len(primary_aliases("A")) == 3 and
          all(gap(a, b, "A", visible=False) == 0 for a, b in combinations(PRIMARY, 2)) and
          all(agreement(r, "A") > agreement(r, "A", False) for r in PRIMARY))
    check("pay only", primary_aliases("AB") == [("I", "L")])
    check("reliability only", not primary_aliases("AC") and 0 < gap("I", "S", "C") < Q(1, 100))
    check("joint switch", primary_aliases("AD") == [("L", "S")])
    check("separate switches", not primary_aliases("BC") and not primary_aliases("ABCD"))

    def margin(row, r):
        _, yes, no = row.rates(r)
        return min((yes-Q(4, 5), r+" correct"), (Q(1, 20)-no, r+" wrong"))

    for design, n in (("AC", 512), ("BC", 128), ("ABCD", 128)):
        value, witness = min((curves[design, n][r].rates(r)[0], r) for r in PRIMARY)
        add(f"forced {design} {n}", value, Q(4, 5), witness)
    for design, n in (("AC", 512), ("BC", 256), ("ABCD", 256)):
        value, witness = min(margin(curves[design, n][r], r) for r in PRIMARY)
        add(f"selective margin {design} {n}", value, 0, witness)
    for r in PRIMARY:
        bc, full = (curves[d, 128][r].rates(r)[1] for d in ("BC", "ABCD"))
        add("BC minus ABCD 128 "+r, bc-full, Q(1, 20))
    for r in PRIMARY:
        value, witness = margin(curves["ABCD", 256]["half-"+r], r)
        add("half strength margin "+r, value, 0, witness)
    for a, b, arm in PAIRS:
        check(f"{a} versus {b}", all(gap(a, b, d, visible=v) == 0
                                     for d in ARMS for v in (False, True)) and
              all(gap(a, b, arm, view) > 0 for view in ("state", "cue")))
    for a, b, arm in PAIRS:
        for view in ("state", "cue"):
            add(f"{a} versus {b} {arm} plus {view}", paired[a, view, 256], Q(4, 5))
    require(len(rows) == 23, "claim count")
    return rows


def table(rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(rows[0].keys())
    for row in rows:
        require(row.keys() == rows[0].keys(), "columns")
        w.writerow(f"{float(row[k]):.10f}" if isinstance(row[k], Q) else row[k]
                   for k in rows[0])
    return out.getvalue()


def dump(obj):
    return json.dumps(obj, default=str, indent=2, sort_keys=True)+"\n"


def evidence():
    laws, effects = {}, []
    for rule in RULES:
        for arm in ARMS:
            for shown in (0, 1):
                cells = joint(rule, arm, bool(shown))
                laws[f"{rule}/{arm}/{shown}"] = {
                    "".join(map(str, record)): p for record, p in cells.items()}
            hidden, visible = agreement(rule, arm, False), agreement(rule, arm)
            effects.append(dict(rule=rule, arm=arm, hidden=hidden, shown=visible,
                                difference=visible-hidden))
    distances = [dict(arm=d, shown=v, view=view, left=a, right=b, tv=gap(a, b, d, view, v))
                 for d in ARMS for v in (0, 1) for view in VIEWS for a, b in combinations(RULES, 2)]
    same = {d: aliases(d) for d in designs()}

    curves, public, means = {}, [], []
    for design in DESIGNS:
        for n in BUDGETS:
            rows = classify(design, n, weak=(design == "ABCD" and n == 256))
            curves[design, n] = rows
            means.append(dict(design=design, n=n,
                              balanced=sum(rows[r].rates(r)[0] for r in PRIMARY)/3))
            for label, row in rows.items():
                _, correct, wrong = row.rates(label[-1])
                public.append(dict(design=design, n=n, truth=label,
                                   force_I=row.forced[0], force_L=row.forced[1], force_S=row.forced[2],
                                   call_I=row.selective[0], call_L=row.selective[1],
                                   call_S=row.selective[2], unresolved=row.selective[3],
                                   correct=correct, wrong=wrong))
    paired, extra = {}, []
    for a, b, arm in PAIRS:
        for view in VIEWS:
            for n in BUDGETS:
                acc = pair_accuracy(a, b, arm, view, n)
                require(Q(1, 2) <= acc <= 1, "paired accuracy")
                paired[a, view, n] = acc
                extra.append(dict(left=a, right=b, arm=arm, view=view, n=n, balanced=acc))
    decisions = verdicts(curves, paired)
    exact = dict(joint=laws, aliases=same, verdicts=decisions, public=public, augmented=extra)
    return {"exact.json": dump(exact), "alignment.csv": table(effects),
            "distances.csv": table(distances), "public.csv": table(public),
            "balanced.csv": table(means), "augmented.csv": table(extra),
            "verdicts.csv": table(decisions), "audit.json": dump(audit(curves, paired))}
