"""Registered C3n paired differences and simultaneous empirical Bernstein intervals."""

from math import log, sqrt

import numpy as np

from eval.feasibility import contrast_bounds
from .model import DEN, FIELDS, N, ROUTES, RULES, outcomes

COUNT = len(FIELDS)*2*len(ROUTES)*len(RULES)
H = log(4*COUNT/.05)
# The last two equivalences reuse existing X intervals.
TESTS = (("EA", "min"), ("EO", "min"), ("ED", "eq"),
         ("LA", "min"), ("LO", "min"), ("LD", "eq"),
         ("XA", "min"), ("XO", "min"), ("XD", "eq"),
         ("XA", "eq"), ("XO", "eq"), ("AA", "positive"), ("OO", "positive"))


def radius(variance, n):
    return sqrt(2*variance*H/n)+14*H/(3*(n-1))


def feasibility():
    bounds = contrast_bounds((0, 1), (0, 1), .01)
    if (COUNT != 330 or bounds["excluded"] or (bounds["lower"], bounds["upper"]) != (-1, 1)
            or radius(N/(N-1), N) >= .009):
        raise ValueError("Support or precision")


def order(field, voter):
    p, late = "P"+voter+"R", "L"+voter+"R"
    return (late, p) if field.endswith("O") else (p, late)


def differences(route, voter, records):
    data = {arm: outcomes(rows) for arm, rows in records.items()}
    for i, field in enumerate(FIELDS):
        a, b = order(field, voter)
        d = (data[a][:, i]-data[b][:, i]).astype("i8")
        n = len(d)
        s, q = int(d.sum()), int(d@d)
        mean = s/(n*DEN[i])
        variance = (n*q-s*s)/(n*(n-1)*DEN[i]**2)
        r = radius(variance, n)
        yield dict(route=route, voter=voter, field=field, treatment=a, control=b,
                   total=s, squares=q, estimate=mean, variance=variance,
                   lower=mean-r, upper=mean+r)


def decision(mode, lo, hi):
    if mode == "positive":
        return "reproduced" if lo > 0 else "refuted" if hi <= 0 else "stated"
    left, right = {"min": (.01, float("inf")), "eq": (-.01, .01)}[mode]
    if lo >= left and hi <= right:
        return "reproduced"
    return "refuted" if hi < left or lo > right else "stated"


def combine(labels):
    if not labels:
        raise ValueError("Empty conjunction")
    if "refuted" in labels:
        return "refuted"
    return "stated" if "stated" in labels else "reproduced"


def score(rule, effects):
    keys = sorted((r["route"], r["voter"], r["field"]) for r in effects)
    if keys != sorted((r, g, f) for r in ROUTES for g in "AB" for f in FIELDS):
        raise ValueError("Incomplete or duplicate comparison")
    claims = {}
    for j, (field, mode) in enumerate(TESTS):
        selected = [decision(mode, e["lower"], e["upper"]) for e in effects
                    if e["field"] == field and e["route"] != "0000"]
        claims["L"+str(417+5*j+RULES.index(rule))] = combine(selected)
    return claims
