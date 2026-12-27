"""Integrate over future inputs for each sampled branch and over feasible marginals."""

import argparse
import gzip
import json

import numpy as np

from eval.c3k.benchmark import PAIRS, transition
from eval.c3l.benchmark import compare
from eval.c3m.benchmark import advance, after_thirty
from .model import ARMS, HERE, N, ROUTES, RULES

STATES = 9**5


def backward(kernel):
    """Columns are alternative and original rates in E and L, then ballots at 49."""
    value = np.zeros((STATES, 5))
    new = np.einsum("ij,j->i", kernel, (PAIRS == -1).sum(axis=1)/2)
    for t in range(120, 47, -1):
        value = np.einsum("ijk,jkl->ijl", kernel.reshape(9, -1, 9),
                          value.reshape(-1, 9, 5)).reshape(STATES, 5)
        if t == 49:
            value[:, 4] += new
        if 53 <= t <= 64 or t >= 109:
            j = 0 if t <= 64 else 2
            value[-1, j] += kernel[-1, -1]/12
            value[0, j+1] += kernel[0, 0]/12
    if value.min() < -1e-11 or value.max() > 1+1e-11:
        raise ValueError("Backward probabilities")
    return value


def encode(roster):
    """Independent base-nine coding. Discard the outgoing pair before encoding."""
    votes = roster[:, 2:].astype("i4").reshape(-1, 5, 2)
    digits = (1-votes[:, :, 0])*3+(1-votes[:, :, 1])
    return digits @ (9**np.arange(4, -1, -1))


def codes(p, l, arm):
    if arm in ("HA", "HO"):
        return l + (8*int(arm == "HA")-(l//81) % 9)*81
    base, other = (p, l) if arm[0] == "P" else (l, p)
    scale = 9**(int(arm[1]) if len(arm) == 2 else 0)
    return base - base % scale + other % scale


def rates(mass, value):
    if abs(mass.sum()-1) > 1e-11 or mass.min() < 0:
        raise ValueError("Cut mass")
    ea, eo, la, lo, b = map(float, np.einsum("i,ij->j", mass, value))
    return dict(EA=ea, EO=eo, LA=la, LO=lo, B=b, E=(ea-eo)/2, L=(la-lo)/2, D=1-la-lo)


def integrated(kernel, value, voter):
    out = {}
    for arm in "PL":
        mass, _ = after_thirty(kernel, arm+voter+"R")
        for _ in range(17):
            mass = advance(mass, kernel)
        out[arm] = rates(mass, value)
        if arm == "L":
            # In the five retained pairs, age three is the middle base-nine digit.
            for name, digit in (("HA", 8), ("HO", 0)):
                edited = np.zeros((81, 9, 81))
                edited[:, digit] = mass.reshape(81, 9, 81).sum(axis=1)
                out[name] = rates(edited.ravel(), value)
    out.update(P5=out["L"], L5=out["P"])
    return out


def predictions(doc, cuts, previous):
    results = {}
    for i, route in enumerate(ROUTES):
        kernel = transition(doc["rule"], route)
        value = backward(kernel)
        for j, voter in enumerate("AB"):
            name = route+"/"+voter
            p, l = map(encode, cuts[2*i+j])
            conditional = {}
            for arm in ARMS:
                states = codes(p, l, arm)
                dist = np.bincount(states, minlength=STATES)/len(states)
                conditional[arm] = rates(dist, value)
            full = integrated(kernel, value, voter)
            for arm in "PL":
                reference = previous[route]["cells"][arm+voter+"R"]
                for f in ("LA", "LO", "LD"):
                    np.testing.assert_allclose(full[arm]["D" if f == "LD" else f],
                                               reference[f], rtol=0, atol=1e-11)
            checks, outside = {}, []
            for e in doc["effects"]:
                if (e["route"], e["voter"]) != (route, voter):
                    continue
                a, b, f = e["treatment"], e["control"], e["field"]
                key = a+"-"+b+"-"+f
                checks[key] = {}
                for source, cells in (("conditional", conditional), ("integrated", full)):
                    if a not in cells or b not in cells:
                        continue
                    x = cells[a][f]-cells[b][f]
                    checks[key][source] = x
                    if not e["lower"] <= x <= e["upper"]:
                        outside.append(key+"/"+source)
            if len(checks) != 37:
                raise ValueError("Numerical grid")
            results[name] = dict(conditional=conditional, integrated=full, effects=checks, outside=outside)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices=RULES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rule = args.rule
    doc = json.loads((HERE/f"{rule}.json").read_text())
    with gzip.open(HERE/f"{rule}.bin.gz") as stream:
        stream.seek(4*N)
        cuts = np.frombuffer(stream.read(144*N), "i1").reshape(6, 2, N, 12)
    previous = json.loads((HERE.parent/"c3n"/f"{rule}-benchmark.json").read_text())
    data = predictions(doc, cuts, previous)
    path = HERE/f"{rule}-benchmark.json"
    if args.check:
        compare(json.loads(path.read_text()), data)
    else:
        path.write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")
    print(rule, "numerical differences outside intervals", sum(len(v["outside"]) for v in data.values()))


if __name__ == "__main__":
    main()
