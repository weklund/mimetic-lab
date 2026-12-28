"""Exact reference selection and cross-platform invariants after the first CI run."""

from pathlib import Path
import platform

ROOT = Path(__file__).resolve().parent
LINUX = ROOT/"linux-x86_64"
SEPARATE = {"counts.jsonl", "rates.csv", "estimates.csv", "verdicts.csv"}


def reference(name, linux=None):
    if linux is None:
        linux = platform.system() == "Linux" and platform.machine() in ("x86_64", "AMD64")
    return (LINUX if linux and name in SEPARATE else ROOT)/name


def changes(primary, replay):
    """All metadata, thresholds and decisions must agree, even for changed counts."""
    differences = []
    for x, y in zip(primary, replay, strict=True):
        if x == y:
            continue
        if x.keys() != y.keys() or any(x[k] != y[k] for k in x if k != "count") or x["trials"] != "4096":
            raise ValueError(f"platform changed a decision or specification for {x['claim']}")
        differences.append((x["claim"], x["test"], int(x["count"]), int(y["count"])))
    return differences
