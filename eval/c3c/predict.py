"""Isolated five-family classifier and simulation-calibrated absolute fit checks."""

import gzip
from pathlib import Path

import numpy as np

from .design import ARMS, BITS, BUDGETS, CAL, DOSES, LABELS, PATHS, SIDES, UNKNOWN

FLIP = np.array([sum((1 if x == 1 else 0 if x == -1 else 2)*3**(3-t)
                     for t, x in enumerate(p)) for p in PATHS])
FEATURES = np.stack((np.repeat(PATHS.sum(axis=1), 256),
                     np.tile(2*BITS[:, 1::2].astype(int).sum(axis=1)-4, 81)), axis=1)


def orient(data):
    """Positive side is always the imposed one. Low byte is the report string."""
    path = data[..., 0].astype(int)
    reports = data[..., 1]
    if np.any((path < 0) | (path >= 81)):
        raise ValueError("bad path")
    return np.where(SIDES == 1, 256*path+reports, 256*FLIP[path]+(255-reports))


def curve(label, d):
    # Closed forms for normalization, independent of the generating code.
    k = np.abs(d)
    return np.sign(d) * {
        "U": 2., "W": np.sqrt(1.6*k), "R": 4*k/np.sqrt(30.),
        "V": 4*k*k/np.sqrt(354.), "T": np.sqrt(8.)*(k >= 3),
    }[label]


def joint(label, rolling, dose):
    """81 ballot paths by 256 report strings. One shared latent side per group."""
    mass = np.ones((81, 256, 2))
    for t in range(4):
        lead = np.full(81, dose)
        if rolling:
            lead = np.minimum(lead, 4-t) + PATHS[:, :t].sum(axis=1)
        kernel = np.zeros((81, 4, 2))
        for s in (1, -1):
            y = s + curve(label, lead)
            a, b = .1 + .8/(1+2.**-s), .1 + .8/(1+2.**-y)
            reports = np.stack(((1-a)*(1-b), (1-a)*b, a*(1-b), a*b), axis=1)
            odds = 2.**(y/2)
            vote = np.where(PATHS[:, t] == 1, odds, np.where(PATHS[:, t] == -1, 1/odds, 2))
            vote /= odds + 1/odds + 2
            conditional = np.array([2, 1] if s == 1 else [1, 2])/3
            kernel += (reports * vote[:, None])[:, :, None] * conditional
        mass *= kernel[:, 2*BITS[:, 2*t]+BITS[:, 2*t+1]]
    law = mass.mean(axis=2)
    if np.any(law <= 0) or abs(law.sum()-1) > 1e-11:
        raise ValueError("invalid joint law")
    return law


def calibration(arm, candidate, laws):
    stream = np.random.SeedSequence([314159, arm, candidate])
    u = np.random.Generator(np.random.PCG64(stream)).random((CAL, 96))
    codes = np.empty(u.shape, dtype=np.int32)
    for i, law in enumerate(laws):
        cdf = np.cumsum(law.ravel())
        cdf[-1] = 1.
        ix = DOSES == i+1
        codes[:, ix] = np.searchsorted(cdf, u[:, ix], side="right")
    return codes


def totals(codes):
    # One four-by-two array of signed totals per case and budget.
    blocks = FEATURES[codes].reshape(len(codes), 4, 4, 6, 2).sum(axis=3)
    return blocks.cumsum(axis=1)[:, [0, 1, 3]]


def discrepancy(sums, laws):
    p = np.stack(laws).reshape(4, -1)
    mu = (p[:, :, None]*FEATURES).sum(axis=1)
    var = (p[:, :, None]*(FEATURES-mu[:, None])**2).sum(axis=1)
    n = np.asarray(BUDGETS)[None, :, None, None]//4
    residual = (sums - n*mu)**2/(n*var)
    return residual.sum(axis=2).cumsum(axis=-1).round(9)


def ranks(observed, reference):
    result = np.empty(observed.shape, dtype=np.uint16)
    for b in range(3):
        for v in range(2):
            bank = np.sort(reference[:, b, v])
            lt = np.searchsorted(bank, observed[:, b, v], side="left")
            result[:, b, v] = 1+len(bank)-lt
    return result


def choose(scores):
    best = scores.max(axis=-1)
    gap = best - np.partition(scores, -2, axis=-1)[..., -2]
    weight = 1 / np.exp(scores-best[..., None]).sum(axis=-1)
    return np.where((gap > 1e-10) & (weight >= .80), scores.argmax(axis=-1), UNKNOWN)


def predict(codes, arm):
    sums = totals(codes)
    scores = np.zeros((len(codes), 3, 2, len(LABELS)))
    out = np.empty((*scores.shape[:3], 1+len(LABELS)), dtype="<u2")
    for i, label in enumerate(LABELS):
        laws = [joint(label, arm, dose) for dose in range(1, 5)]
        bank = calibration(arm, i, laws)
        out[..., i+1] = ranks(discrepancy(sums, laws), discrepancy(totals(bank), laws))
        for j, law in enumerate(laws):
            ix = codes[:, DOSES == j+1]
            for v, values in enumerate((np.log(law.sum(axis=1))[ix//256],
                                        np.log(law.ravel())[ix])):
                partial = values.reshape(len(ix), 4, 6).sum(axis=2).cumsum(axis=1)
                scores[:, :, v, i] += partial[:, [0, 1, 3]]
    out[..., 0] = choose(scores)
    return out


def infer(root):
    with gzip.open(root / "observations.bin.gz", "rb") as f:
        raw = np.frombuffer(f.read(), dtype=np.uint8).reshape(-1, len(ARMS), 96, 2)
    codes = orient(raw)
    return np.stack([predict(codes[:, a], a) for a in range(len(ARMS))], axis=1).tobytes()


if __name__ == "__main__":
    root = Path(__file__).parent
    with gzip.GzipFile(str(root / "calls.bin.gz"), "xb", mtime=0) as f:
        f.write(infer(root))
