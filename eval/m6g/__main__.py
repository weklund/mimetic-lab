"""Offline replay of the M6g design audit. No candidate data reader."""

import argparse
import csv
from io import StringIO
import re

from .exact import evaluate
from .supplement import check as check_supplement
from .screen import GATES, ROOT, read, screen

REPORT = ROOT.parent/"models"/"m6g.md"
DESIGN = ROOT.parent/"models"/"m6g-design.md"
CLAIMS = ROOT.parents[1]/"claims"/"claims.yaml"


def csv_bytes(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def check_map(rows):
    claims = CLAIMS.read_text(encoding="utf-8")
    registered = dict(re.findall(r"^\* (L\d+)\. (.+)$", DESIGN.read_text(encoding="utf-8"), re.M))
    if set(registered) != {r["claim"] for r in rows}:
        raise ValueError("registration coverage")
    for key, expected in [("L774", "stated"), ("O14", "locator-incomplete"),
                          *((row["claim"], row["status"]) for row in rows)]:
        blocks = claims.split(f"  - id: {key}\n")
        if len(blocks) != 2:
            raise ValueError("claim count "+key)
        block = blocks[1].split("  - id: ")[0]
        if re.findall(r"^    status: (\S+)$", block, re.M) != [expected]:
            raise ValueError("unexpected status "+key)
        if key in registered and "    statement: >\n      "+registered[key]+"\n    source:" not in block:
            raise ValueError("changed statement "+key)


def check_report(outputs):
    body = REPORT.read_text(encoding="utf-8")
    ratings = read(ROOT/"ratings.csv")
    for row, result in zip(ratings, outputs["routes.csv"], strict=True):
        fields = [row["route"], *(row[g] for g in GATES), result["documentary"], result["effective"]]
        if "| "+" | ".join(fields)+" |" not in body:
            raise ValueError("documentary row "+row["route"])
    for r in read(ROOT/"requirements.csv"):
        if f'| {r["proposal"]} | {r["gate"]} | {r["rating"]} |' not in body:
            raise ValueError("proposal gate "+r["gate"])
    for row in outputs["frames.csv"]:
        keys = ("n", "frames", "distinct3", "unique3", "unique4", "identical_flags")
        if "| "+" | ".join(f"{row[k]:,}" for k in keys)+" |" not in body:
            raise ValueError("frame counts")
    for r in outputs["decision.csv"]:
        if f'| {r["screen"]} | {r["recommendation"]} |' not in body:
            raise ValueError("recommendation "+r["screen"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {**evaluate(), **screen()}
    for name, rows in outputs.items():
        payload = csv_bytes(rows)
        if args.write:
            (ROOT/name).write_bytes(payload)
            print(name, "written")
        elif (ROOT/name).read_bytes() != payload:
            raise ValueError("archive mismatch "+name)
        else:
            print(name, "verified")
    if args.check:
        check_map(outputs["verdicts.csv"])
        check_report(outputs)
        check_supplement()
        print("Registration, claim statuses and report tables verified")


if __name__ == "__main__":
    main()
