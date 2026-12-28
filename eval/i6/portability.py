"""Record an exact Linux x86-64 replay alongside the original macOS ARM draw."""

import csv
import hashlib
import json

from .laws import check
from .study import dump


def compare(original, linux):
    """No tolerance on any file. Also expose which integer estimates moved."""
    hashes = {}
    for name in ("counts.json", "recovery.csv", "verdicts.csv"):
        hashes[name] = {system: hashlib.sha256(files[name].encode()).hexdigest()
                        for system, files in (("macos_arm64", original), ("linux_x86_64", linux))}
    for name in original.keys() - hashes.keys():
        check(original[name] == linux[name], f"platform discrepancy in {name}")

    base, other = (json.loads(files["counts.json"]) for files in (original, linux))
    check(base["trials"] == other["trials"] and base["designs"] == other["designs"], "designs")
    changed = []
    for a, b in zip(base["outputs"], other["outputs"], strict=True):
        check(a["seed"] == b["seed"] and a["analyst"] == b["analyst"], "stream identity")
        if a != b:
            changed.append(b)

    primary, replay = (csv.DictReader(files["verdicts.csv"].splitlines())
                       for files in (original, linux))
    estimates = []
    for a, b in zip(primary, replay, strict=True):
        x, y = a.pop("value"), b.pop("value")
        check(a == b, ("claim or verdict changed", a, b))
        if x != y:
            estimates.append(dict(claim=a["claim"], macos_arm64=x, linux_x86_64=y))
    return dump(dict(sha256=hashes, changed_estimates=estimates, linux_outputs=changed))
