"""Exploratory C3f diagnostics. No new trials or registered decisions."""

import argparse
import gzip
import hashlib
import json

import numpy as np

from eval.c3e.audit import unpack
from .audit import HERE, N, PANELS, RULES

OUTPUT = HERE / "followups.json"
HORIZONS = (12, 60, 120, 180, 240)


def passage(opening, votes):
    path = np.concatenate([opening, votes], axis=1)
    total = np.cumsum(path, dtype=np.int16, axis=1)
    now = np.abs(total[:, 12:] - total[:, :-12]) == 12
    return np.where(now.any(axis=1), 1 + now.argmax(axis=1), 241)


def recover(name, results):
    raw = gzip.decompress((HERE / f"{name}.bin.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != results["sha256"][name]:
        raise ValueError(f"Archive mismatch for {name}")
    start = np.frombuffer(raw, np.int8, N * 12).reshape(N, 12)
    offset = N * (12 + 1 + 2 * 240)
    first = {}
    for panel in ["O", *PANELS]:
        rows = []
        for rule in ("O" if panel == "O" else RULES):
            end = offset + N * 48
            if panel in ("F0", "F2", "D0", "D2"):
                times = passage(start, unpack(raw[offset:end], N))
                cell = results["cells"][f"{name}/{panel}/{rule}"]
                if times.sum() != cell["time"] or (times <= 240).sum() != cell["hit"]:
                    raise ValueError((name, panel, rule))
                rows.append(times)
            offset = end
        if rows:
            first[panel] = np.stack(rows)
    if offset != len(raw):
        raise ValueError("Unexpected archive length")
    return first


def switches(low, high):
    gained = int((~low & high).sum())
    lost = int((low & ~high).sum())
    return dict(pairs=low.size, gained=gained, lost=lost,
                changed_pct=100 * (gained + lost) / low.size,
                net_pp=100 * (gained - lost) / low.size)


def summarize(first):
    curve = {}
    for t in HORIZONS:
        f0, f2, d0, d2 = [first[p] <= t for p in ("F0", "F2", "D0", "D2")]
        speed = 50 * (f0.astype(float) + f2 - d0 - d2).mean(axis=1)
        curve[str(t)] = float(speed.mean())
    by_rule = dict(zip(RULES, speed.tolist()))
    return dict(
        speed_pp=curve, by_rule_pp=by_rule,
        without_V_pp=float(np.delete(speed, RULES.index("V")).mean()),
        RV_share_pct=(100 * (by_rule["R"] + by_rule["V"]) / float(speed.sum())
                      if speed.sum() else None),
        overlap=dict(fast=switches(f0, f2), delayed=switches(d0, d2),
                     pooled=switches(np.stack([f0, d0]), np.stack([f2, d2]))),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    results = json.loads((HERE / "results.json").read_text())
    out = {k: summarize(recover(k, results)) for k in ("primary", "split")}
    if args.check:
        if json.loads(OUTPUT.read_text()) != out:
            raise ValueError("C3f exploratory summaries differ")
        print("C3f follow-ups match both archives.")
    else:
        OUTPUT.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
