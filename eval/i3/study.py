"""Integrate each policy, verify endpoints and audit all registered checks."""

import csv
from pathlib import Path

import numpy as np

from eval.i2.exact import require
from eval.i2.study import dump, table

from .audit import Audit
from .decisions import decisions, thresholds
from .model import DELIVERY, GRID, POLICIES, allocation, outcomes, settings
from .power import checked


def rows_for(groups, weights, delivery):
    offer, yes, no = outcomes(groups, weights, delivery)
    natural = groups[4, 0]
    expected = (1-natural)*GRID/100
    require(np.max(abs(offer-expected)) < 1e-11, "unequal expected cost")
    eligible = natural+offer
    info = yes+no
    require(np.all((info > 0) & (info <= eligible+1e-12)), "information mass")
    agreement = yes/info
    power, sham = checked(512, info, agreement, [0, 10, 25, 50, 100])
    return [dict(percent=i, offer=offer[i], expected_offers=512*offer[i],
                 eligible=eligible[i], match=yes[i], miss=no[i], informative=info[i],
                 agreement=agreement[i], power=power[i], sham=sham[i])
            for i in range(len(GRID))]


def check_endpoints(curves, controls, setting):
    for (policy, delivery), rows in curves.items():
        for p in (0, 100):
            reference = curves["uniform", delivery][p]
            for name, value in rows[p].items():
                require(abs(value-reference[name]) < 1e-9, (setting, policy, p, name))
            if p == 0 or delivery == 100:
                i2 = controls[*setting, "natural" if p == 0 else "assigned"]
                for name in ("eligible", "informative", "agreement", "power", "sham"):
                    require(abs(rows[p][name]-float(i2[name])) < 1e-9, (setting, p, name))


def evidence():
    with Path(__file__).parents[1].joinpath("i2", "transfer.csv").open() as file:
        controls = {(r["rule"], r["route"], r["arm"], r["display"]): r
                    for r in csv.DictReader(file)}
    curves, doubled = {}, {}
    grid, allocations, strata = [], [], []
    audit = Audit()
    for setting, groups in settings():
        labels = dict(zip(("rule", "route", "arm"), setting, strict=True))
        for j, (mass, yes, no, fallback) in enumerate(groups):
            strata.append(dict(**labels, stratum=j if j < 4 else "opposed", mass=mass,
                               match=yes, miss=no, default_nonblank=fallback))
        weights = {policy: allocation(policy, groups[:4, 0]) for policy in POLICIES}
        cells = {}
        for policy, w in weights.items():
            for i, row in enumerate(w):
                allocations.append(dict(**labels, policy=policy, percent=i,
                                        **{f"abs{j}": x for j, x in enumerate(row)}))
            for delivery in DELIVERY:
                rows = rows_for(groups, w, delivery)
                cells[policy, delivery] = rows
                grid.extend(dict(**labels, policy=policy, delivery=delivery, **row)
                            for row in rows)
        check_endpoints(cells, controls, setting)
        curves[setting] = cells
        base = cells["uniform", 100][0]
        info, q = base["informative"], base["agreement"]
        power, sham = checked(1024, np.array([info]), np.array([q]), [0])
        doubled[setting] = dict(**labels, informative=info, agreement=q,
                                power=power[0], sham=sham[0])
        audit.run(setting, cells, weights, doubled[setting])
    require(len(curves) == 40 and len(grid) == 24240, "grid coverage")
    return {"strata.csv": table(strata), "allocation.csv.gz": table(allocations),
            "grid.csv.gz": table(grid), "natural.csv": table(list(doubled.values())),
            "crossings.csv": table(thresholds(curves)),
            "verdicts.csv": table(decisions(curves, doubled)),
            "audit.json": dump(audit.archive())}
