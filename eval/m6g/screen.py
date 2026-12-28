"""Documentary judgments are inputs. No candidate records are read."""

import csv
from fractions import Fraction as Q
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTES = ("pileons", "detox", "inventory", "oster", "scotland", "voting")
GATES = ("event", "roster", "prior", "V", "D", "W", "A", "exposure", "access", "separation")
COMMON = ("predictions", "locators", "human")
AUDIENCE = ("contrast", "delivery", "independent", "feasibility", "review")


def read(path):
    with path.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def classify(flags, quarantine=False):
    if not flags or set(flags) - {"Y", "N", "?"}:
        raise ValueError("missing or invalid gate")
    if quarantine:
        return "quarantined"
    if "N" in flags:
        return "excluded"
    return "unresolved" if "?" in flags else "eligible"


def recommend(routes, common, audience):
    if not routes:
        raise ValueError("missing routes")
    p1 = "eligible" in routes and classify(common) == "eligible"
    other = classify(audience) == "eligible"
    return {(False, False): "neither", (True, False): "P1", (False, True): "audience",
            (True, True): "both"}[p1, other]


def audience_gate(directory):
    """Recheck the seven L901 components from frozen synthetic counts on one host."""
    records = [json.loads(line) for line in (directory/"counts.jsonl").read_text(encoding="utf-8").splitlines()]
    tests = {r["label"]: r["events"]["audience"] for r in records
             if r["stage"] == 3 and r["total"] == 25600}
    checks = [r for r in read(directory/"verdicts.csv") if r["claim"] == "L901"]
    labels = {"zero", "base", "outage", "source", "one", "unequal", "joint"}
    if len(checks) != 7 or {r["test"] for r in checks} != {k+" audience 25600 total" for k in labels}:
        raise ValueError("incomplete M6f screen")
    components = set()
    for r in checks:
        label = r["test"].split()[0]
        n = tests[label]
        rate = Q(n, 4096)
        margin = Q(8, 100)-rate if label == "zero" else rate-Q(80, 100)
        status = "reproduced" if margin >= Q(4, 100) else "refuted" if margin < -Q(4, 100) else "stated"
        if int(r["count"]) != n or int(r["trials"]) != 4096 or r["result"] != status:
            raise ValueError("M6f component "+label)
        components.add(status)
    verdict = next(v for v in ("refuted", "stated", "reproduced") if v in components)
    if {r["verdict"] for r in checks} != {verdict}:
        raise ValueError("M6f verdict")
    return {"refuted": "N", "stated": "?", "reproduced": "Y"}[verdict]


def screen(path=ROOT):
    ratings = read(path/"ratings.csv")
    if tuple(r["route"] for r in ratings) != ROUTES:
        raise ValueError("incomplete or reordered shortlist")
    rows = []
    for r in ratings:
        if set(r) != {"route", "quarantine", *GATES} or r["quarantine"] not in ("yes", "no"):
            raise ValueError("bad shortlist fields")
        flags = [r[k] for k in GATES]
        rows.append(dict(route=r["route"], documentary=classify(flags),
                         effective=classify(flags, r["quarantine"] == "yes"),
                         blockers=" ".join(k for k in GATES if r[k] == "N"),
                         unknown=" ".join(k for k in GATES if r[k] == "?")))
    inputs = read(path/"requirements.csv")
    if [(r["proposal"], r["gate"]) for r in inputs] != (
            [("P1", k) for k in COMMON]+[("audience", k) for k in AUDIENCE]):
        raise ValueError("proposal requirements")
    common = [r["rating"] for r in inputs if r["proposal"] == "P1"]
    audience = [r["rating"] for r in inputs if r["proposal"] == "audience"]
    # Two platforms, same registered seeds. Do not pool their counts.
    for directory in (ROOT.parent/"m6f", ROOT.parent/"m6f"/"linux-x86_64"):
        if audience[AUDIENCE.index("feasibility")] != audience_gate(directory):
            raise ValueError("inconsistent M6f screen")
    outcomes = [dict(screen=k, common=classify(common), audience=classify(audience),
                     recommendation=recommend([r[k] for r in rows], common, audience))
                for k in ("effective", "documentary")]
    return {"routes.csv": rows, "decision.csv": outcomes}
