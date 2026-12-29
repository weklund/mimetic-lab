"""Validate a documentary ledger and apply the frozen decision rule offline."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTES = ("expulsion", "punishment", "suspension", "nominations")
GATES = ("event", "roster", "exposure", "meaning", "link", "timing", "independence",
         "access", "V", "D", "W", "A", "separation")
HEADER = ("route", "quarantine", *GATES)


def validate(rows):
    if tuple(r["route"] for r in rows) != ROUTES:
        raise ValueError("expected exactly the four registered routes in order")
    for r in rows:
        if set(r) != set(HEADER) or r["quarantine"] not in ("yes", "no"):
            raise ValueError("bad schema or missing disposition")
        if any(r[k] not in ("Y", "N", "?") for k in GATES):
            raise ValueError("invalid documentary rating")


def read():
    with (ROOT / "ratings.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != HEADER:
            raise ValueError("documentary columns changed")
        rows = list(reader)
    validate(rows)
    return rows


def decide(rows, robust_four):
    validate(rows)
    available = [r for r in rows if r["quarantine"] == "no"]
    if any(all(r[k] == "Y" for k in GATES) for r in available):
        return "planning review"
    if robust_four and any(r["event"] == r["roster"] == "Y" for r in available):
        return "prospective design"
    return "suspend P1"


def audit(frames):
    rows = read()
    four, = (r for r in frames if r["n"] == 4)
    robust = four["row"] > 0
    routing = []
    for r in rows:
        fields = [r[k] for k in GATES]
        rating = "excluded" if "N" in fields else "unresolved" if "?" in fields else "eligible"
        effective = "quarantined" if r["quarantine"] == "yes" else rating
        routing.append(dict(route=r["route"], yes=fields.count("Y"), no=fields.count("N"),
                            unknown=fields.count("?"), disposition=effective))
    summary = [dict(scope="registered", routes=len(rows), robust_four=robust,
                    decision=decide(rows, robust))]
    return {"ratings.csv": rows, "routes.csv": routing, "decision.csv": summary}
