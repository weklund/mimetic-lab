"""Rebuild C3l by voter ID, then independently check every saved artifact and decision."""

import argparse
import csv
import gzip
import hashlib
import json
from math import log, sqrt
from pathlib import Path

import numpy as np

from eval.c3i.audit import graph
from eval.c3j.audit import limits

ROOT = Path(__file__).parent
N = 2**16
RULES = "UWRVT"
SCHEDULES = ["0000", "1100", "0011"]


def check(ok, where):
    if not ok:
        raise ValueError(f"C3l audit failure at {where}")


def noise(rule, n=N):
    same = np.random.default_rng([87321, 0]).uniform(size=(n, 120)) < 2/3
    same[:, 1::2] = ~same[:, 1::2]
    index = (4+9*same.T).astype("i1", order="C")
    u = np.random.default_rng([87321, RULES.index(rule)+1]).uniform(size=(n, 120))
    return index, u.T.copy()


def rebuild(net, a, b, index, u, cut):
    n = len(u[0])
    roster = np.ones((12, n), dtype="i1")
    roster[-2], roster[-1] = a, b
    data = np.empty((120, n), dtype="i1")
    first = np.full((2, n), 61, dtype="i1")
    curve = []
    for tick in range(1, 61):
        i = 2*(tick-1)
        left = i % 12
        for col in (i, i+1):
            key = index[col].copy()
            for voter in net.predecessors(col % 12):
                key += roster[voter]
            data[col] = np.where(u[col] < cut[0, key], 1,
                                 np.where(u[col] < cut[1, key], -1, 0))
        roster[left:left+2] = data[i:i+2]
        current = roster.sum(axis=0, dtype="i1")
        agree, change = current == 12, current == -12
        first[0, agree & (first[0] == 61)] = tick
        first[1, change & (first[1] == 61)] = tick
        p, m = first
        curve.append([tick, int((p < m).sum()), int((m < p).sum()),
                      int((p <= tick).sum()), int((m <= tick).sum()),
                      int(agree.sum()), int(change.sum())])
    records = np.vstack((first, np.sign(current) * (abs(current) == 12))).T.astype("i1")
    return data.T.copy(), records, curve


def clocks(arm, records):
    p, m, terminal = records.T
    check(np.all((p >= (1 if arm == "KK" else 6)) & (p <= 61)), "original clock")
    check(np.all((m >= (5 if arm == "RR" else 6)) & (m <= 61)), "alternative clock")
    check(np.all((p == 61) | (m == 61) | (abs(p-m) >= 6)), "opposite hits")
    check(np.all(np.isin(terminal, (-1, 0, 1))), "terminal sign")


def check_effects(doc, route, data):
    observed = {}
    radius = sqrt(2*log(9000)/N)

    def verify(name, side, field, a, b):
        values = data[a][field].astype(int) - data[b][field].astype(int)
        d = int(values.sum())/N
        row = dict(metric=name, side=side, route=route, field=field, treatment=a, control=b,
                   estimate=d, lower=d-radius, upper=d+radius)
        check(row in doc["effects"], (name, route, side))
        observed.setdefault(name, []).append(d)
        return values

    for side in ("A", "B"):
        r, z = ("KR", "KZ") if side == "B" else ("RK", "ZK")
        verify("Early", side, "early", z, r)
        loss = verify("Loss", side, "original", z, r)
        switch = verify("Redirect", side, "alternative", r, z)
        missing = verify("Unsettled", side, "neither", r, z)
        check(np.array_equal(loss, switch+missing), "world partition")
        verify("Ever", side, "ever", r, "KK")
        verify("Second", side, "alternative", "RR", r)
        verify("Balance", side, "original", r, "ZZ")
    verify("Alignment", "B-A", "alternative", "KR", "RK")
    return observed


def check_claims(doc, rule, observed):
    width = sqrt(2*log(9000)/N)
    result = {}
    for start, key in zip(range(322, 362, 5),
                          ("Early", "Loss", "Redirect", "Unsettled", "Alignment",
                           "Second", "Ever", "Balance"), strict=True):
        values = observed["1100"][key] + observed["0011"][key]
        if key == "Balance":
            worst = max(map(abs, values))
            passed, failed = worst + width <= .05, worst - width > .05
        else:
            worst = min(values)
            passed, failed = worst - width >= .05, worst + width < .05
        claim = "L"+str(start+RULES.index(rule))
        result[claim] = "reproduced" if passed else "refuted" if failed else "stated"
    check(doc["claims"] == result, "verdicts")


def audit(rule, folder=ROOT):
    doc = json.loads((folder/f"{rule}.json").read_text())
    check((doc["rule"], doc["worlds"], doc["ticks"]) == (rule, N, 60), "metadata")
    check(len(doc["effects"]) == 45 and set(doc["cells"]) == set(SCHEDULES), "grid")
    raw = gzip.decompress((folder/f"{rule}.bin.gz").read_bytes())
    with (folder/f"{rule}.csv").open() as f:
        rows = iter(list(csv.reader(f)))
    check(next(rows) == "route arm tick original alternative ever_plus ever_minus now_plus now_minus".split(),
          "curve fields")
    cut = limits(rule)
    index, u = noise(rule)
    observed, offset = {}, 0
    for route in SCHEDULES:
        net = graph(int(route, 2))
        data = {}
        for j in range(9):
            x, y = divmod(j, 3)
            arm = "KZR"[x]+"KZR"[y]
            tape, record, curve = rebuild(net, 1-x, 1-y, index, u, cut)
            clocks(arm, record)
            payload = np.array([1-x, 1-y], dtype="i1").tobytes()+record.tobytes()
            check(raw[offset:offset+len(payload)] == payload, (route, arm, "events"))
            offset += len(payload)
            for row in curve:
                check(next(rows) == [route, arm, *map(str, row)], (route, arm, row[0]))
            p, m, end = record.T
            data[arm] = dict(original=m > p, alternative=p > m, early=(m > p) & (p < 13),
                             neither=p == m, ever=m < 61, end_plus=end > 0, end_minus=end < 0)
            counts = {k: int(np.count_nonzero(v)) for k, v in data[arm].items()}
            counts["sha256"] = hashlib.sha256(tape.tobytes()).hexdigest()
            check(counts == doc["cells"][route][arm], (route, arm, "summary or tape"))
        check(set(doc["cells"][route]) == set(data), "assignment grid")
        observed[route] = check_effects(doc, route, data)
    check(offset == len(raw) and next(rows, None) is None, "trailing records")
    check_claims(doc, rule, observed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    rule = parser.parse_args().rule
    audit(rule)
    print(rule, "verified 27 histories per world, 45 intervals and 8 decisions")
