"""Regenerate artificial tables or verify the frozen decisions and documentation."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
import re

from .exact import CLAIMS, ROOT, evaluate

DESIGN = ROOT.parent / "models" / "m6o-design.md"
REPORT = ROOT.parent / "models" / "m6o.md"
MAP = ROOT.parents[1] / "claims" / "claims.yaml"
RATINGS = ROOT / "ratings.csv"
FROZEN = {
    DESIGN: "405c192c4a582ed3ed2638a262c8f42dcad06ae283cc2c828aadb3be8d62b862",
    RATINGS: "593a5f9979e0ed64f77754e144e82dcc7ecc168770a274b146a55f372f5d4c1b",
}
TABLES = ("protection", "scores", "minimum", "losses", "complete", "sensitivity", "verdicts")


def encode(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def check_map(verdicts, design, claims):
    statements = re.findall(r"^\* (L\d+)\. (.+)$", design, re.M)
    if tuple(c for c, _ in statements) != CLAIMS or tuple(v["claim"] for v in verdicts) != CLAIMS:
        raise ValueError("registration coverage")
    for (claim, wording), row in zip(statements, verdicts, strict=True):
        parts = claims.split(f"  - id: {claim}\n")
        if len(parts) != 2:
            raise ValueError("claim count " + claim)
        block = parts[1].split("  - id: ")[0]
        if f"    statement: >\n      {wording}\n    source:" not in block:
            raise ValueError("changed statement " + claim)
        if (re.findall(r"^    status: (\S+)$", block, re.M) != [row["status"]]
                or "    milestone: M6o-feasibility\n" not in block):
            raise ValueError("claim decision " + claim)


def check_report(data, report):
    for table in (*TABLES, "ratings"):
        entries = "\n".join("| " + " | ".join(map(str, row.values())) + " |"
                            for row in data[table])
        if report.count("\n" + entries + "\n") != 1:
            raise ValueError("report table " + table)
    if "**Stop on these routes. P1 remains suspended.**" not in report:
        raise ValueError("missing registered decision")


def check_ledger(rows):
    # Limited to this particular screen. The ledger supplies no independent attestation.
    if ([row["route"] for row in rows] != ["ostracism", "exclusion", "policy"]
            or [row["quarantine"] for row in rows] != ["no", "no", "yes"]
            or any(row["confirmed"] != "?" for row in rows)
            or any(row[c] != "?" for row in rows for c in "VDWA")):
        raise ValueError("revisit recorded stop decision")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, digest in FROZEN.items():
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("changed frozen input " + path.name)
    with RATINGS.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    check_ledger(rows)
    data = evaluate()
    for name, entries in data.items():
        path = ROOT / (name + ".csv")
        expected = encode(entries)
        if args.write:
            path.write_bytes(expected)
        elif path.read_bytes() != expected:
            raise ValueError("archive mismatch " + name)
        print(name, len(entries), "written" if args.write else "verified")
    if args.check:
        check_map(data["verdicts"], DESIGN.read_text(encoding="utf-8"),
                  MAP.read_text(encoding="utf-8"))
        check_report(dict(data, ratings=rows), REPORT.read_text(encoding="utf-8"))
        print("M6o registration, frozen ratings, claims and report tables verified")


if __name__ == "__main__":
    main()
