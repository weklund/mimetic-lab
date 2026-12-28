"""Shared stream protocol and event accounting."""

from itertools import product

import numpy as np

from eval.m6a.design import require

SEED = 106620
TRIALS = 16384
BATCH = 128
W = (1, -1, -1, 1)
SIGNS = tuple(product((-1, 1), repeat=4))


def stream(question, index):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([SEED, question, index])))


def count(events, **flags):
    for key, flag in flags.items():
        events[key] = events.get(key, 0) + int(np.count_nonzero(flag))


def effect(values):
    return sum(w*x for w, x in zip(W, values, strict=True))
