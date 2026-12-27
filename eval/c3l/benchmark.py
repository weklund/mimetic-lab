"""Backward probabilities for eight dissent pairs and continued agreement.

The kernel integrates the private signals. No C3l simulation or scoring imports.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from eval.c3k.benchmark import ROUTES, transition, vote

HERE = Path(__file__).parent
ARMS = "KK KZ KR ZK ZZ ZR RK RZ RR".split()


def advance(kernel, value):
    # State = five pairs, oldest to newest. Drop one and append the new pair.
    # All six agree only on two edges. Replace the continuation on those edges.
    nxt = np.einsum("ijk,jkl->ijl", kernel.reshape(9, 9**4, 9),
                    value.reshape(9**4, 9, 3)).reshape(9**5, 3)
    # Original first, alternative first, ever alternative. The third endpoint
    # continues even on a visit to the original.
    nxt[0, :2] += kernel[0, 0]*(np.array([1., 0.])-value[0, :2])
    nxt[-1] += kernel[-1, -1]*(np.array([0., 1., 1.])-value[-1])
    return nxt


def benchmark(rule, route, reference):
    kernel = transition(rule, route)
    a, b = vote(rule, 4, 1), vote(rule, 4, -1)
    joint = np.outer(a, b).ravel()
    np.testing.assert_allclose(kernel[0], joint, atol=1e-14, rtol=0)
    weights = joint[1:]/(1-joint[0])
    np.testing.assert_allclose(weights.sum(), 1., atol=1e-12, rtol=0)
    value = np.zeros((9**5, 3))
    mixture = [[1., 0., 0.]]
    for t in range(1, 61):
        value = advance(kernel, value)
        # Four preceding retained pairs then one assigned digit. The sixth
        # oldest pair in the initial roster leaves before observation one.
        if t == 12:
            early = value[:9, 0].copy()
        if (t < 6 and (value[1:9, 0].any() or value[:8, 2].any())) or (
                t < 5 and value[8, 2] != 0):
            raise ValueError("Premature unanimity")
        mixture.append([joint[0]**t, *(weights @ value[1:9, :2])])
    np.testing.assert_allclose(mixture, reference["curve"], rtol=0, atol=1e-10)
    error = np.max(np.abs(np.asarray(mixture)-reference["curve"]))
    cells = {}
    for i, arm in enumerate(ARMS):
        p, m, ever = value[i]
        if not (0 <= early[i] <= p <= 1 and 0 <= m <= ever <= 1 and p+m <= 1+1e-12):
            raise ValueError("Invalid probability")
        cells[arm] = dict(early=early[i], original=p, alternative=m, neither=1-p-m, ever=ever)
    return dict(cells=cells, max_error=float(error), break_weights=dict(zip(ARMS[1:], weights)))


def produce(rule):
    c3k = json.loads((HERE.parent/"c3k"/f"{rule}-benchmark.json").read_text())
    runs = json.loads((HERE/f"{rule}.json").read_text())
    result = {r: benchmark(rule, r, c3k[r]) for r in ROUTES}
    for r, doc in result.items():
        doc["effects"] = {}
        doc["outside"] = []
        for row in runs["effects"]:
            if row["route"] != r:
                continue
            key = row["metric"]+"_"+row["side"]
            a, b, field = row["treatment"], row["control"], row["field"]
            delta = doc["cells"][a][field]-doc["cells"][b][field]
            doc["effects"][key] = delta
            if not row["lower"] <= delta <= row["upper"]:
                doc["outside"].append(key)
        if len(doc["effects"]) != 15:
            raise ValueError("Contrast grid")
    return result


def compare(saved, fresh):
    if isinstance(fresh, dict):
        if saved.keys() != fresh.keys():
            raise ValueError("Numerical fields")
        for k, v in fresh.items():
            compare(saved[k], v)
    elif isinstance(fresh, list):
        if fresh != saved:
            raise ValueError("Interval violations")
    else:
        np.testing.assert_allclose(saved, fresh, rtol=0, atol=1e-11)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rule", required=True, choices="UWRVT")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE/f"{args.rule}-benchmark.json"
    result = produce(args.rule)
    if args.check:
        compare(json.loads(path.read_text()), result)
    else:
        path.write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")
    print(args.rule, "recovered C3k curves, outside intervals",
          sum(len(doc["outside"]) for doc in result.values()))
