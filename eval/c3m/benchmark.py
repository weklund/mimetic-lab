"""C3m expectations without samples. Propagate free ballots, then override by voter.

A state is five successive pairs, oldest first, as in C3k. Before tick 31,
average over each independent timing window. After that, use backward values
shared by all arms. The only unanimous transitions are 0 -> 0 and -1 -> -1.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from eval.c3k.benchmark import PAIRS, ROUTES, transition
from eval.c3l.benchmark import compare

HERE = Path(__file__).parent
ARMS = "K AZ BZ AR BR LAZ LBZ LAR LBR PAZ PBZ PAR PBR SZ SR IZ IR".split()
STATES = 9**5


def advance(mass, kernel):
    # Group probabilities by the oldest digit, then marginalize that digit.
    return np.einsum("ij,ijk->jk", mass.reshape(9, -1),
                     kernel.reshape(9, -1, 9)).ravel()


def impose(mass, who, digit):
    """Overwrite the newest ballot after the simultaneous free pair is drawn."""
    if not who:
        return mass
    pairs = mass.reshape(-1, 3, 3)
    out = np.zeros_like(pairs)
    if who == "AB":
        out[:, digit, digit] = pairs.sum(axis=(1, 2))
    elif who == "A":
        out[:, digit, :] = pairs.sum(axis=1)
    elif who == "B":
        out[:, :, digit] = pairs.sum(axis=2)
    else:
        raise ValueError(who)
    return out.ravel()


def cycle(mass, kernel):
    for _ in range(6):
        mass = advance(mass, kernel)
    return mass


def window(mass, kernel, arm, digit):
    # At the first date, choose a subset. Its complement acts six ticks later.
    if arm[0] == "P":
        choices = [("", arm[1]), (arm[1], "")]
    else:
        choices = [("AB", ""), ("", "AB")]
        if arm[0] == "I":
            choices += [("A", "B"), ("B", "A")]
    prior = cycle(mass, kernel)
    result = np.zeros_like(prior)
    for first, second in choices:
        between = cycle(impose(prior, first, digit), kernel)
        result += impose(between, second, digit)
    return result/len(choices)


def after_thirty(kernel, arm):
    mass = np.zeros(STATES)
    mass[0] = 1.
    digit = 1 if arm[-1] == "Z" else 2
    who = "AB" if arm[0] in "SI" else arm[-2] if arm != "K" else ""
    if arm[0] != "L":
        mass = impose(mass, who, digit)
    early = 0.
    if arm[0] in "PSI":
        for _ in range(2):
            mass = window(mass, kernel, arm, digit)
        mass = impose(cycle(mass, kernel), who, digit)
    else:
        for t in range(1, 31):
            if 6 <= t <= 17:
                early += 1-mass[0]*kernel[0, 0]-mass[-1]*kernel[-1, -1]
            mass = advance(mass, kernel)
        if arm[0] == "L":
            mass = impose(mass, who, digit)
    if abs(mass.sum()-1.) > 1e-11 or mass.min() < 0:
        raise ValueError("Mass before release")
    return mass, early/12


def backward(kernel):
    # Expected divided ticks in P and L, O and M hit probabilities, mean new
    # alternative votes S. Only the hit columns stop at their own target.
    reward = np.ones(STATES)
    reward[0] -= kernel[0, 0]
    reward[-1] -= kernel[-1, -1]
    alternative = np.einsum("ij,j->i", kernel, (PAIRS == -1).sum(axis=1)/2)
    values = np.zeros((STATES, 5))
    for t in range(120, 30, -1):
        nxt = np.einsum("ijk,jkl->ijl", kernel.reshape(9, -1, 9),
                        values.reshape(-1, 9, 5)).reshape(-1, 5)
        if 36 <= t <= 47:
            nxt[:, 0] += reward/12
        if t >= 109:
            nxt[:, 1] += reward/12
        if 36 <= t <= 95:
            nxt[0, 2] += kernel[0, 0]*(1-values[0, 2])
            nxt[-1, 3] += kernel[-1, -1]*(1-values[-1, 3])
            nxt[:, 4] += alternative/60
        values = nxt
    return values


def calculate(rule, route, effects):
    kernel = transition(rule, route)
    values = backward(kernel)
    cells = {}
    for arm in ARMS:
        mass, early = after_thirty(kernel, arm)
        row = dict(zip("PLOMS", np.einsum("i,ij->j", mass, values), strict=True))
        if arm in ("K", "AZ", "BZ", "AR", "BR"):
            row["E"] = early
        if not all(-1e-11 <= v <= 1+1e-11 for v in row.values()):
            raise ValueError("Invalid probability")
        cells[arm] = row
    contrasts, outside = {}, []
    for r in effects:
        if r["route"] != route:
            continue
        a, b, field = r["treatment"], r["control"], r["field"]
        name = "-".join((r["metric"], a, b))
        d = cells[a][field]-cells[b][field]
        contrasts[name] = d
        if not r["lower"] <= d <= r["upper"]:
            outside.append(name)
    if len(contrasts) != 26:
        raise ValueError("Incomplete contrast grid")
    return dict(cells=cells, effects=contrasts, outside=outside)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices="UWRVT")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = json.loads((HERE/f"{args.rule}.json").read_text())
    data = {route: calculate(args.rule, route, doc["effects"]) for route in ROUTES}
    path = HERE/f"{args.rule}-benchmark.json"
    if args.check:
        compare(json.loads(path.read_text()), data)
    else:
        path.write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")
    print(args.rule, "numerical contrasts outside intervals", sum(len(v["outside"]) for v in data.values()))


if __name__ == "__main__":
    main()
