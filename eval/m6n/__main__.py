"""Write or replay the exact M6n archives and check the report and claim map."""

import argparse
import csv
from io import StringIO
import re

from .exact import ROOT, evaluate

DESIGN = ROOT.parent / "models" / "m6n-design.md"
REPORT = ROOT.parent / "models" / "m6n.md"
CLAIMS = ROOT.parents[1] / "claims" / "claims.yaml"
PROOFS = {
    "L968": "person_group indicator group_iff reverse group_score group_only",
    "L969": "score_only",
    "L970": "linear_mean mixtures weights score_iff indistinguishable",
    "L971": "plan_iff budget_iff minimum_iff",
    "L972": "coordinate_total quota_mixture zero_fails one_works quota_minimum",
}


def encode(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def check_map(rows, design, claims, audit):
    entries = re.findall(r"^\* (L\d+)\. (.+)$", design, re.M)
    if [r["claim"] for r in rows] != ["L973", "L974", "L975", "L976"]:
        raise ValueError("finite verdict coverage")
    statuses = {k: "proved-in-lean" for k in PROOFS}
    statuses.update((r["claim"], r["status"]) for r in rows)
    if [k for k, _ in entries] != [f"L{i}" for i in range(968, 977)] or len(statuses) != 9:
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
            if f"#guard_msgs in\n#print axioms MimeticLab.ChoiceTest.{name}\n" not in audit:
                raise ValueError("missing axiom guard " + name)


def check_report(outputs, report):
    for name in ("families.csv", "examples.csv", "plans.csv", "budgets.csv", "quotas.csv",
                 "verdicts.csv"):
        table = "\n".join("| " + " | ".join(map(str, row.values())) + " |"
                          for row in outputs[name])
        if report.count("\n" + table + "\n") != 1:
            raise ValueError("report mismatch " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = evaluate()
    for name, rows in outputs.items():
        expected = encode(rows)
        if args.write:
            (ROOT / name).write_bytes(expected)
        elif (ROOT / name).read_bytes() != expected:
            raise ValueError("archive mismatch " + name)
        print(name, "written" if args.write else "verified")
    if args.check:
        audit = ROOT.parents[1] / "lean" / "SackTheorem" / "ChoiceTestAxiomAudit.lean"
        check_map(outputs["verdicts.csv"], DESIGN.read_text(encoding="utf-8"),
                  CLAIMS.read_text(encoding="utf-8"), audit.read_text(encoding="utf-8"))
        check_report(outputs, REPORT.read_text(encoding="utf-8"))
        print("M6n registration, claim statuses, audit coverage and report tables verified")


if __name__ == "__main__":
    main()
