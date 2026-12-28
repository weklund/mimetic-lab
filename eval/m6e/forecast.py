"""Stage 0. This module has no access to held-out outcome laws or observations."""

from itertools import product
import numpy as np

from .common import BATCH, HOLDOUT, TRIALS, csv_bytes, require, stream

CANDIDATES = "FLIJVKRM"
CELLS = ("F", "LM", "FIJRM", "LIJVKRM", "FVM", "FLIJVRM", "LVRM")
MASK = np.array([[r in cell for cell in CELLS] for r in CANDIDATES])
REGIMES = ("clean", "shared")
SHAPE = (2, 3, TRIALS, 8, 3)
DATA = "control-counts.bin"


def probe_thresholds(shared):
    both = np.array([1600, 1200, 1600, 600, 1200, 1600, 1200, 1600])
    # Cumulative endpoints for both, both or A-only, and anything but neither.
    cuts = np.column_stack((both, np.full(8, 3000), 7000-both))
    return (1000+9*cuts//10 if shared else cuts).astype(np.uint16)


def calibrate():
    out = np.empty(SHAPE, dtype="<u2")
    for i, j in product(range(2), range(3)):
        rng, n = stream(0, i, j), HOLDOUT[j]
        both, a, either = probe_thresholds(i).T
        for start in range(0, TRIALS, BATCH):
            draws = rng.integers(10000, size=(BATCH, 8, n), dtype=np.uint16)
            counts = [(draws < limit[:, None]).sum(2) for limit in (both, a, either)]
            ab, yes, union = counts
            out[i, j, start:start+BATCH] = np.stack((yes, union-yes+ab, ab), axis=2)
    return out


def read_controls(raw):
    counts = np.frombuffer(raw, dtype="<u2").reshape(SHAPE).astype(np.int64)
    a, b, ab = np.moveaxis(counts, -1, 0)
    require(np.all((ab <= a) & (ab <= b) & (a+b-ab <= np.array(HOLDOUT)[None, :, None, None])),
            "inconsistent control counts")
    return counts


def predict(controls, n):
    """Forecast numerators, in units of 1/n². No fitting after this step."""
    a, b, ab = np.moveaxis(controls.astype(np.int64), -1, 0)
    return (ab*n)[:, :, None]*MASK, (a*b)[:, :, None]*MASK


def forecast_files(controls):
    rows = []
    for i, regime in enumerate(REGIMES):
        for j, n in enumerate(HOLDOUT):
            paired, independent = predict(controls[i, j], n)
            for k, rule in enumerate(CANDIDATES):
                for cell in range(7):
                    rows.append(dict(regime=regime, n=n, rule=rule, cell=cell+1,
                                     active=int(MASK[k, cell]),
                                     paired=float(paired[:, k, cell].sum())/(TRIALS*n*n),
                                     product=float(independent[:, k, cell].sum())/(TRIALS*n*n)))
    return {DATA: controls.astype("<u2").tobytes(), "forecasts.csv": csv_bytes(rows)}
