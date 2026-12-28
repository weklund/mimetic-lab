"""Write or replay the exact M6i archives and check the report and claim map."""

import argparse
import csv
from io import StringIO
import re

from .exact import ROOT, evaluate
from .supplement import zero_weights

DESIGN = ROOT.parent / "models" / "m6i-design.md"
REPORT = ROOT.parent / "models" / "m6i.md"
CLAIMS = ROOT.parents[1] / "claims" / "claims.yaml"
PROOFS = {
    "L919": "regroup",
    "L920": "feasible_iff nested directions",
    "L921": "old_endpoints free survival linked_bounds",
    "L922": "reveal",
    "L923": "optimizers quota_bounds linked_quota",
    "L924": "point",
}


def encode(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def check_map(rows, design, claims, audit):
    entries = re.findall(r"^\* (L\d+)\. (.+)$", design, re.M)
    statuses = {k: "proved-in-lean" for k in PROOFS}
    statuses.update((r["claim"], r["status"]) for r in rows)
    if [k for k, _ in entries] != [f"L{i}" for i in range(919, 930)] or len(statuses) != 11:
        raise ValueError("registration coverage")
    for k, statement in entries:
        parts = claims.split(f"  - id: {k}\n")
        if len(parts) != 2:
            raise ValueError("claim count " + k)
        block = parts[1].split("  - id: ")[0]
        if f"    statement: >\n      {statement}\n    source:" not in block:
            raise ValueError("changed statement " + k)
        if re.findall(r"^    status: (\S+)$", block, re.M) != [statuses[k]]:
            raise ValueError("unexpected status " + k)
        for name in PROOFS.get(k, "").split():
            if f"#guard_msgs in\n#print axioms MimeticLab.ConnectedComparison.{name}\n" not in audit:
                raise ValueError("missing axiom guard " + name)


def check_report(outputs, report):
    for name in ("linkage.csv", "quotas.csv", "families.csv", "examples.csv", "verdicts.csv",
                 "zero-weights.csv"):
        for row in outputs[name]:
            line = "| " + " | ".join(map(str, row.values())) + " |"
            if line not in report.splitlines():
                raise ValueError("report mismatch " + line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = evaluate()
    outputs["zero-weights.csv"] = zero_weights()
    for name, rows in outputs.items():
        expected = encode(rows)
        if args.write:
            (ROOT / name).write_bytes(expected)
        elif (ROOT / name).read_bytes() != expected:
            raise ValueError("archive mismatch " + name)
        print(name, "written" if args.write else "verified")
    if args.check:
        audit = ROOT.parents[1] / "lean" / "SackTheorem" / "ConnectedComparisonAxiomAudit.lean"
        check_map(outputs["verdicts.csv"], DESIGN.read_text(encoding="utf-8"),
                  CLAIMS.read_text(encoding="utf-8"), audit.read_text(encoding="utf-8"))
        check_report(outputs, REPORT.read_text(encoding="utf-8"))
        print("M6i registration, claim statuses, audit coverage and report tables verified")


if __name__ == "__main__":
    main()
