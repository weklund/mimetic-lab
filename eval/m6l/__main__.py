"""Regenerate M6l or verify the offline archives, claim map and report."""

import argparse
import csv
from io import StringIO
import json
import re

from .exact import evaluate
from .screen import ROOT, audit

DESIGN = ROOT.parent / "models/m6l-design.md"
REPORT = ROOT.parent / "models/m6l.md"
CLAIMS = ROOT.parents[1] / "claims/claims.yaml"


def encode(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def check_map(rows, design, claims):
    entries = re.findall(r"^\* (L\d+)\. (.+)$", design, re.M)
    expected = [f"L{i}" for i in range(954, 962)]
    if [k for k, _ in entries] != expected or [r["claim"] for r in rows] != expected:
        raise ValueError("registration coverage")
    for (key, statement), row in zip(entries, rows, strict=True):
        parts = claims.split(f"  - id: {key}\n")
        if len(parts) != 2:
            raise ValueError("claim count " + key)
        block = parts[1].split("  - id: ")[0]
        if f"    statement: >\n      {statement}\n    source:" not in block:
            raise ValueError("changed statement " + key)
        if re.findall(r"^    status: (\S+)$", block, re.M) != [row["status"]]:
            raise ValueError("unexpected status " + key)


def check_report(outputs, report):
    for name, rows in outputs.items():
        table = "\n".join("| " + " | ".join(map(str, row.values())) + " |" for row in rows)
        if report.count(table + "\n") != 1:
            raise ValueError(f"report mismatch {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs, examples = evaluate()
    outputs.update(audit(outputs["frames.csv"]))
    # The ratings come from reading documents. Never overwrite this input.
    payloads = {name: encode(rows) for name, rows in outputs.items() if name != "ratings.csv"}
    payloads["witnesses.json"] = (json.dumps(examples, indent=2, sort_keys=True) + "\n").encode()
    for name, data in payloads.items():
        if args.write:
            (ROOT / name).write_bytes(data)
        elif data != (ROOT / name).read_bytes():
            raise ValueError("archive mismatch " + name)
        print(name, "written" if args.write else "verified")
    if args.check:
        check_map(outputs["verdicts.csv"], DESIGN.read_text(encoding="utf-8"),
                  CLAIMS.read_text(encoding="utf-8"))
        check_report(outputs, REPORT.read_text(encoding="utf-8"))
        print("M6l registration, claim statuses and report tables verified")


if __name__ == "__main__":
    main()
