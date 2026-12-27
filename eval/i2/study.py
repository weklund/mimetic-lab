"""Evidence and preregistered decisions. All cutoffs use unrounded values."""

import csv
import io
import json
from fractions import Fraction as Q

from .audit import audit
from .exact import (BUDGETS, N, RULES, balanced, probes, recovery, require,
                    selective, trial_probabilities)
from .transfer import ARMS, RESPONSES, ROUTES, transfer

EPS = 1e-8


def calls(curves, power, cells):
    verdicts = []

    def add(test, metric, threshold, sense="min", tolerance=0):
        margin = metric-threshold if sense == "min" else threshold-metric
        status = ("reproduced" if margin >= tolerance else
                  "refuted" if margin < -tolerance else "stated")
        verdicts.append(dict(claim=f"L{640+len(verdicts)}", test=test, bound=sense,
                             threshold=float(threshold), worst=float(metric), status=status))

    add("forced balanced at 64", balanced(curves, 64), Q(4, 5))
    c, j, w = (curves[r][256] for r in "CJW")
    add("smallest selective margin at 256", min(c.call_c-Q(4, 5), j.call_j-Q(4, 5),
        Q(1, 20)-c.call_j, Q(1, 20)-j.call_c), 0)
    add("W called C at 256", w.call_c, Q(4, 5))
    add("W called J at 256", w.call_j, Q(1, 20), "max")
    add("C probe at 256", power["C"][256], Q(4, 5))
    add("W probe at 512", power["W"][512], Q(4, 5))
    add("largest null rate", max(power[r][n] for r in "JHSD" for n in BUDGETS),
        Q(1, 20), "max")
    for design in ("natural", "assigned", "gain"):
        for rule in RESPONSES:
            values = []
            for route in ROUTES:
                for arm in ARMS:
                    key = rule, route, arm
                    natural = cells[*key, "natural"]["power"]
                    assigned = cells[*key, "assigned"]["power"]
                    values.append({"natural": natural, "assigned": assigned,
                                   "gain": assigned-natural}[design])
            gain = design == "gain"
            add(design+" "+rule, min(values), .1 if gain else .8,
                tolerance=2*EPS if gain else EPS)
    require(len(verdicts) == 22, "claim coverage")
    return verdicts


def table(rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(rows[0].keys())
    for row in rows:
        require(list(row) == list(rows[0]), "table columns")
        writer.writerow(f"{float(v):.10f}" if isinstance(v, (float, Q)) else v
                        for v in row.values())
    return out.getvalue()


def dump(obj):
    return json.dumps(obj, sort_keys=True, indent=2, default=str)+"\n"


def evidence():
    curves, powers, cells = recovery(), probes(), transfer()
    grid = range(1, N+1)
    crossings = {str(t): next((n for n in grid if balanced(curves, n) >= Q(t, 100)), None)
                 for t in (80, 90)}
    crossings["selective"] = next((n for n in grid if selective(curves, n)), None)
    rows = []
    for n in grid:
        for r in RULES:
            case = curves[r][n]
            rows.append(dict(groups=n, truth=r, **case._asdict(), coverage=case.coverage,
                             forced_j=1-case.forced_c))
    triple_rows = []
    for rule in RULES:
        zero, yes, _ = trial_probabilities(rule)
        for n in BUDGETS:
            triple_rows.append(dict(truth=rule, groups=n, informative=1-zero,
                                    agreement=yes/(1-zero), rejection=powers[rule][n]))
    repeated = [dict(rule=r, route=t, arm=a, display=d, **v)
                for (r, t, a, d), v in cells.items()]
    summary = dict(first=crossings, powers=powers,
                   curves={n: {r: curves[r][n]._asdict() for r in RULES}
                           for n in (1, *BUDGETS)},
                   max_discrepancy_bound=1e-9)
    return {"recovery.csv": table(rows), "probes.csv": table(triple_rows),
            "transfer.csv": table(repeated), "verdicts.csv": table(calls(curves, powers, cells)),
            "summary.json": dump(summary), "audit.json": dump(audit(curves, powers, cells))}
