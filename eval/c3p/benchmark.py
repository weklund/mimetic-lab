"""Integrate from the initial state through the intervention and all future draws."""

import argparse
import json

import numpy as np

from eval.c3k.benchmark import PAIRS, transition
from eval.c3l.benchmark import compare
from eval.c3m.benchmark import advance, after_thirty
from .model import HERE, ROUTES, RULES


def edited(mass, order):
    # Oldest first. Keep the joint distribution of ages 5, 2 and 1.
    m = mass.reshape(9, 9, 9, 81)
    out = np.zeros_like(m)
    fourth, third = {"F": (8, 0), "S": (0, 8)}[order]
    out[:, fourth, third, :] = m.sum(axis=(1, 2))
    return out.ravel()


def forward(mass, kernel):
    row = dict(EA=0., EO=0., LA=0., LO=0.)
    for t in range(48, 121):
        if 53 <= t <= 64 or t >= 109:
            window = "E" if t <= 64 else "L"
            row[window+"A"] += mass[-1]*kernel[-1, -1]/12
            row[window+"O"] += mass[0]*kernel[0, 0]/12
        mass = advance(mass, kernel)
        if t <= 50:
            row["B"+str(t)] = float(mass.reshape(-1, 9).sum(axis=0) @
                                    (PAIRS == -1).sum(axis=1)/2)
    if mass.min() < 0 or abs(mass.sum()-1) > 1e-11:
        raise ValueError("Probability mass")
    for name in "EL":
        a, o = row[name+"A"], row[name+"O"]
        row[name] = (a-o)/2
        row["D"+name] = 1-a-o
    return {k: float(v) for k, v in row.items()}


def predictions(rule):
    previous = json.loads((HERE.parent/"c3o"/f"{rule}-benchmark.json").read_text())
    study = json.loads((HERE/f"{rule}.json").read_text())
    output = {}
    for route in ROUTES:
        kernel = transition(rule, route)
        for voter in "AB":
            key = route+"/"+voter
            results, effects, outside = {}, {}, []
            for bg in "PL":
                mass, _ = after_thirty(kernel, bg+voter+"R")
                for _ in range(17):
                    mass = advance(mass, kernel)
                results[bg] = forward(mass, kernel)
                for f in ("L", "LA", "LO", "DL"):
                    ref = previous[key]["integrated"][bg]["D" if f == "DL" else f]
                    if abs(results[bg][f]-ref) > 1e-11:
                        raise ValueError("Unedited C3o endpoint")
                for arm in "FS":
                    results[bg+arm] = forward(edited(mass, arm), kernel)
                effects[bg] = {}
                for f, e in study["cells"][key]["direct"][bg].items():
                    prediction = results[bg+"F"][f]-results[bg+"S"][f]
                    effects[bg][f] = prediction
                    if not e["lower"] <= prediction <= e["upper"]:
                        outside.append(bg+"/"+f)
            output[key] = dict(cells=results, effects=effects, outside=outside)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = predictions(args.rule)
    path = HERE/f"{args.rule}-benchmark.json"
    if args.check:
        compare(json.loads(path.read_text()), doc)
    else:
        path.write_text(json.dumps(doc, indent=2, sort_keys=True)+"\n")
    print(args.rule, "out of bounds", sum(len(v["outside"]) for v in doc.values()))


if __name__ == "__main__":
    main()
