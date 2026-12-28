"""Exploratory observed accuracy on the original clean, paired M6e trials."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .common import HOLDOUT, TRIALS, csv_bytes, require
from .forecast import CANDIDATES, DATA, MASK, read_controls
from .holdout import WIDTH, WORLDS, feasible, observations

ROOT = Path(__file__).parent
OUTPUT = ROOT/"observed-accuracy.csv"


def max_error(paired, counts):
    """Maximum absolute error across all seven cells in units of 1/n."""
    full = counts[:, :, 0].astype(np.int64)
    delta = full[:, 1::2]-full[:, ::2]
    return np.abs(paired-delta).max(axis=1)


def hits(errors, n):
    return 100*errors <= 2*n


def score(record, controls, j):
    rule, n = record["rule"], HOLDOUT[j]
    k = CANDIDATES.index(rule)
    draws = observations(WORLDS.index(rule), j)
    require(sha256(draws.astype("<u2").tobytes()).hexdigest() == record["digest"],
            f"holdout changed for {rule}, n={n}")
    original, = (a for a in record["analyses"] if a["regime"] == "clean" and a["mode"] == "paired")
    # The same generating candidate is scored in every trial, even on a tie.
    paired = controls[:, k, 2, None]*MASK[k]
    errors = max_error(paired, draws)
    require(int(errors.sum())*n == original["paired_error_sum"], "registered error sum changed")
    accurate = hits(errors, n)
    multiple = feasible(controls, draws, n, WIDTH[j], "paired").sum(axis=1) > 1
    require(int(multiple.sum()) == original["events"]["multiple"], "compatibility changed")
    rate = int(accurate.sum())/TRIALS
    return dict(rule=rule, n=n, trials=TRIALS, accurate=int(accurate.sum()), rate=rate,
                mcse=(rate*(1-rate)/TRIALS)**.5, accurate_and_multiple=int((accurate & multiple).sum()))


def analysis():
    raw = [json.loads(line) for line in (ROOT/"counts.jsonl").read_text().splitlines()]
    records = {(r["rule"], r["n"]): r for r in raw if r["stage"] == 3}
    clean = read_controls((ROOT/DATA).read_bytes())[0]
    return csv_bytes([score(records[rule, n], clean[j], j)
                      for rule in CANDIDATES for j, n in enumerate(HOLDOUT)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = analysis()
    if args.write:
        OUTPUT.write_bytes(payload)
    else:
        require(OUTPUT.read_bytes() == payload, "observed accuracy differs from archive")
    print(OUTPUT.name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
