"""Generate, validate or replay E2b from the repository root."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import tempfile

from .model import ARMS, keys, run
from .score import summarize

ROOT = Path(__file__).parent
ARCHIVE = "trials.jsonl.gz"
RESULTS = "results.json"
LEDGER = "outcomes.csv"


def simulate():
    # Each worker initializes its own streams. map preserves registered order.
    with ProcessPoolExecutor(max_workers=4) as pool:
        yield from pool.map(run, keys(), chunksize=4)


def checked_records(base, replay, digest):
    simulated = simulate() if replay else None
    try:
        with gzip.open(base / ARCHIVE, "rb") as f:
            for line in f:
                digest.update(line)
                record = json.loads(line)
                if replay and record != next(simulated, None):
                    raise ValueError("trajectory differs from deterministic replay")
                yield record
    finally:
        if simulated is not None:
            simulated.close()


def render(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def score_archive(base, replay=False):
    digest = hashlib.sha256()
    result, rows = summarize(checked_records(base, replay, digest))
    result["jsonl_sha256"] = digest.hexdigest()
    return result, render(rows)


def verify(base=ROOT, replay=False):
    result, ledger = score_archive(base, replay)
    if (result != json.loads((base / RESULTS).read_text()) or
            ledger != (base / LEDGER).read_text()):
        raise ValueError("summary or ledger disagrees with archived histories")
    return result


def generate(base=ROOT):
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        stage = Path(tmp)
        with gzip.GzipFile(filename=str(stage / ARCHIVE), mode="wb",
                           compresslevel=5, mtime=0) as f:
            for record in simulate():
                f.write((json.dumps(record, separators=(",", ":")) + "\n").encode())
        result, ledger = score_archive(stage, replay=True)
        (stage / RESULTS).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        (stage / LEDGER).write_text(ledger)
        for name in (ARCHIVE, RESULTS, LEDGER):
            (stage / name).replace(base / name)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="regenerate and replay all trials")
    group.add_argument("--replay", action="store_true", help="recompute all target histories")
    group.add_argument("--case", nargs=3, metavar=("N", "ARM", "SEED"),
                       help="print one record for any of " + ", ".join(ARMS))
    args = parser.parse_args()
    if args.case:
        n, arm, seed = args.case
        print(json.dumps(run((int(n), int(seed), arm))))
        return
    result = generate() if args.write else verify(replay=args.replay)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
