"""Predeclared paired contrasts, all permutation weights and simultaneous tests."""

from itertools import permutations
from math import log, sqrt

from eval.feasibility import contrast_bounds
from .model import KEYS, M, N, RULES, SCALE

DEN = dict(B48=2, B49=2, B50=2, E=24, DE=12, L=24, DL=12)
ORDERS = tuple("".join(x) for x in permutations("12345"))
SETS = {"original": ("12345", "54321"), "switch": ("12435", "53421"),
        "mean": ("mean",), "all": ORDERS}
TESTS = (("B48", "min"), ("B49", "min"), ("B50", "reverse"),
         *((k, "positive") for k in SETS),
         *((f, mode) for f in ("E", "L")
           for mode in ("positive", "min", "eq", "division")))
COUNT = len(KEYS)*len(RULES)*(2*len(DEN)+len(ORDERS)+1)
H = log(4*COUNT/.05)
PAD = 2/SCALE+1e-10


def weights(order):
    """Linear coefficients of the two incremental contributions, 4 minus 3."""
    w = [0]*32
    mask = 0
    for digit in order:
        after = mask | (1 << (int(digit)-1))
        sign = (digit == "4")-(digit == "3")
        w[after] += sign
        w[mask] -= sign
        mask = after
    return w


COEFS = {k: weights(k) for k in ORDERS}
COEFS["mean"] = list(map(sum, zip(*COEFS.values(), strict=True)))


def radius(variance, n, width):
    return sqrt(2*variance*H/n)+7*width*H/(3*(n-1))


def feasibility():
    for n, w, pad in ((M, 2, 0), (N, 4, PAD)):
        support = contrast_bounds((-w/4, w/4), (-w/4, w/4), .01)
        if (support["lower"], support["upper"]) != (-w/2, w/2) or support["excluded"]:
            raise ValueError("Contrast support")
        if radius(w*w*n/(4*(n-1)), n, w)+pad >= .01 or COUNT != 4050:
            raise ValueError("Precision or family size")


def interval(total, squares, den, n, width, pad=0):
    variance = (n*squares-total**2)/(n*(n-1)*den**2)
    estimate = total/(n*den)
    if not (0 <= variance <= width**2*n/(4*(n-1)) and abs(estimate) <= width/2):
        raise ValueError("Invalid moments")
    r = radius(variance, n, width)+pad
    return dict(estimate=estimate, variance=variance, lower=estimate-r, upper=estimate+r)


def direct(records):
    raw = records[0].astype("i2")-records[1]
    b, c, d, ea, eo, la, lo = raw.astype("i8").T
    result = {}
    for key, arr in zip(DEN, (b, c, d, ea-eo, -ea-eo, la-lo, -la-lo), strict=True):
        total, squares = int(arr.sum()), int(arr@arr)
        result[key] = dict(total=total, squares=squares,
                           **interval(total, squares, DEN[key], len(arr), 2))
    return result


def order_results(sums, gram, n=N):
    # Python integers also handle the summed coefficients for the uniform mean.
    out = {}
    for name, coeff in COEFS.items():
        terms = [(i, x) for i, x in enumerate(coeff) if x]
        total = sum(x*sums[i] for i, x in terms)
        squares = sum(x*y*gram[i][j] for i, x in terms for j, y in terms)
        den = SCALE*(120 if name == "mean" else 1)
        out[name] = interval(total, squares, den, n, 4, PAD)
    return out


def decision(mode, rows):
    def check(e):
        a, b = e["lower"], e["upper"]
        if mode == "positive":
            return a > 0, b <= 0
        if mode == "min":
            return a >= .01, b < .01
        if mode == "reverse":
            return b <= -.01, a > -.01
        if mode in ("eq", "division"):
            return a >= -.01 and b <= .01, b < -.01 or a > .01
        raise ValueError(mode)
    if not rows:
        raise ValueError("Missing evidence")
    inside, outside = zip(*(check(r) for r in rows), strict=True)
    return "reproduced" if all(inside) else "refuted" if any(outside) else "stated"


def claim(rule, index):
    return "L"+str(559+5*index+RULES.index(rule))


def selected(cell, name, mode):
    if name in SETS:
        return [cell["orders"][k] for k in SETS[name]]
    field = "D"+name if mode == "division" else name
    return [cell["direct"][b][field] for b in "PL"]


def score(rule, cells):
    if set(cells) != {r+"/"+v for r, v in KEYS}:
        raise ValueError("Missing conditions")
    scored = [cells[r+"/"+v] for r, v in KEYS if r != "0000"]
    return {claim(rule, j): decision(mode, [x for c in scored for x in selected(c, name, mode)])
            for j, (name, mode) in enumerate(TESTS)}
