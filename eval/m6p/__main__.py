"""Replay every artificial M6p table and verify the registration and report."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
import re

from .experiment import CLAIMS, ROOT, evaluate

DESIGN = ROOT.parent / "models" / "m6p-design.md"
DESIGN_HASH = "9ef981ab6c3b9a653b9529477b5692a4115f233344cb64464b5f5ef127d65bfb"
REPORT = ROOT.parent / "models" / "m6p.md"
MAP = ROOT.parents[1] / "claims" / "claims.yaml"
LEAN = ROOT.parents[1] / "lean"
AUDIT = LEAN / "SackTheorem" / "ExclusionSetsAxiomAudit.lean"
PROOFS = {
    "L984": ("decompose", "bounds", "attained_iff", "endpoints"),
    "L985": ("positive_iff", "negative_iff", "tie_iff"),
}


def encoded(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def check_map(verdicts, design, claims, audit, imports):
    statements = re.findall(r"^\* (L\d+)\. (.+)$", design, re.M)
    if tuple(c for c, _ in statements) != (*PROOFS, *CLAIMS):
        raise ValueError("registration coverage")
    if tuple(row["claim"] for row in verdicts) != CLAIMS:
        raise ValueError("verdict coverage")
    status = {c: "proved-in-lean" for c in PROOFS}
    status.update((row["claim"], row["status"]) for row in verdicts)
    if "public import SackTheorem.ExclusionSetsAxiomAudit" not in imports.splitlines():
        raise ValueError("missing audit import")
    for claim, statement in statements:
        parts = claims.split(f"  - id: {claim}\n")
        if len(parts) != 2:
            raise ValueError("claim count " + claim)
        block = parts[1].split("  - id: ")[0]
        if f"    statement: >\n      {statement}\n    source:" not in block:
            raise ValueError("statement " + claim)
        if (re.findall(r"^    status: (\S+)$", block, re.M) != [status[claim]]
                or "    milestone: M6p-exclusions\n" not in block):
            raise ValueError("claim decision " + claim)
        for theorem in PROOFS.get(claim, ()):
            expected = "#guard_msgs in\n#print axioms MimeticLab.ExclusionSets." + theorem
            if audit.count("\n" + expected + "\n") != 1:
                raise ValueError("missing or duplicate guard " + theorem)


def check_report(data, report):
    for name in ("histograms", "examples", "exit_summary", "verdicts"):
        body = "\n".join("| " + " | ".join(map(str, row.values())) + " |"
                         for row in data[name])
        if report.count("\n" + body + "\n") != 1:
            raise ValueError("report table " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if sha256(DESIGN.read_bytes()).hexdigest() != DESIGN_HASH:
        raise ValueError("changed M6p registration")
    data = evaluate()
    expected = set()
    for name, rows in data.items():
        path = ROOT / (name + ".csv")
        expected.add(path)
        result = encoded(rows)
        if args.write:
            path.write_bytes(result)
        elif path.read_bytes() != result:
            raise ValueError("archive mismatch " + name)
        print(name, len(rows), "written" if args.write else "verified")
    if args.check:
        if set(ROOT.glob("*.csv")) != expected:
            raise ValueError("unexpected archive")
        check_map(data["verdicts"], DESIGN.read_text(encoding="utf-8"),
                  MAP.read_text(encoding="utf-8"), AUDIT.read_text(encoding="utf-8"),
                  (LEAN / "SackTheorem.lean").read_text(encoding="utf-8"))
        check_report(data, REPORT.read_text(encoding="utf-8"))
        print("M6p registration, claims, guards and report tables verified")


if __name__ == "__main__":
    main()
