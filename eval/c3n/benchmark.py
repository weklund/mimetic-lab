"""C3n finite-state check. Tag paths by first target, retaining the last five pairs."""

import argparse
import json

import numpy as np

from eval.c3k.benchmark import transition
from eval.c3l.benchmark import compare
from eval.c3m.benchmark import advance, after_thirty
from .model import ARMS, FIELDS, HERE, ROUTES, RULES


def hits(mass, kernel):
    # The outgoing sixth pair does not vote. Only two transitions yield unanimity.
    return mass[-1]*kernel[-1, -1], mass[0]*kernel[0, 0]


def tagged(mass, kernel, ticks=12):
    """Advance an unnormalized distribution and label only the first unanimous roster."""
    result = np.zeros((3, len(mass)))
    result[2] = mass
    for _ in range(ticks):
        a, o = hits(result[2], kernel)
        for i in range(3):
            result[i] = advance(result[i], kernel)
        # Newly tagged paths end in the homogeneous five-pair state.
        result[2, -1] -= a
        result[2, 0] -= o
        result[0, -1] += a
        result[1, 0] += o
    return result


def propagate(mass, kernel):
    mass = mass.copy()
    rates = {}
    for t in range(31, 241):
        if t == 36:
            early = tagged(mass, kernel)
        if 48 <= t <= 108:
            for i in range(3):
                early[i] = advance(early[i], kernel)
        if t == 109:
            np.testing.assert_allclose(early.sum(axis=0), mass, atol=1e-11, rtol=0)
            joint = np.stack([tagged(row, kernel).sum(axis=1) for row in early])
            np.testing.assert_allclose(joint.sum(axis=1), early.sum(axis=1), atol=1e-11, rtol=0)
            np.testing.assert_allclose(joint.sum(axis=0), tagged(mass, kernel).sum(axis=1),
                                       atol=1e-11, rtol=0)
            if joint.min() < -1e-11 or abs(joint.sum()-1) > 1e-11:
                raise ValueError("First-target probabilities")
        for w, start in zip("ELX", (36, 109, 229), strict=True):
            if start <= t < start+12:
                a, o = hits(mass, kernel)
                for s, value in zip("AOD", (a, o, 1-a-o), strict=True):
                    rates[w+s] = rates.get(w+s, 0.) + float(value)/12
        mass = advance(mass, kernel)
    if abs(mass.sum()-1) > 1e-11 or mass.min() < 0:
        raise ValueError("Transition mass")
    # N is no first target. D denotes a currently divided roster.
    rates.update({a+b: float(joint[i, j]) for i, a in enumerate("AON")
                  for j, b in enumerate("AON")})
    return rates


def calculate(rule, route, effects, reference):
    kernel = transition(rule, route)
    cells = {}
    for arm in ARMS:
        mass, _ = after_thirty(kernel, arm)
        row = propagate(mass, kernel)
        old = reference[route]["cells"][arm]
        np.testing.assert_allclose([row["ED"], row["LD"]], [old["P"], old["L"]],
                                   atol=1e-11, rtol=0)
        cells[arm] = row
    predictions, outside = {}, []
    for e in effects:
        if e["route"] != route:
            continue
        key = e["voter"]+"-"+e["field"]
        a, b = e["treatment"], e["control"]
        value = cells[a][e["field"]]-cells[b][e["field"]]
        predictions[key] = value
        if not e["lower"] <= value <= e["upper"]:
            outside.append(key)
    if len(predictions) != 2*len(FIELDS):
        raise ValueError("Incomplete grid")
    return dict(cells=cells, effects=predictions, outside=outside)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rule = args.rule
    doc = json.loads((HERE/f"{rule}.json").read_text())
    reference = json.loads((HERE.parent/"c3m"/f"{rule}-benchmark.json").read_text())
    data = {r: calculate(rule, r, doc["effects"], reference) for r in ROUTES}
    path = HERE/f"{rule}-benchmark.json"
    if args.check:
        compare(json.loads(path.read_text()), data)
    else:
        path.write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")
    print(rule, "numerical contrasts outside intervals", sum(len(v["outside"]) for v in data.values()))


if __name__ == "__main__":
    main()
