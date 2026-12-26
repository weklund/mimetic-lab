"""Deterministic experiment archives shared by E2b through E3d."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import tempfile

ARCHIVE = "trials.jsonl.gz"
RESULTS = "results.json"
LEDGER = "outcomes.csv"


def render(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


class TrialArchive:
    def __init__(self, root, model, summarize):
        self.root = root
        self.model = model
        self.summarize = summarize

    def simulate(self):
        # Each worker initializes its own streams. map preserves registered order.
        with ProcessPoolExecutor(max_workers=4) as pool:
            yield from pool.map(self.model.run, self.model.keys(), chunksize=4)

    def checked_records(self, base, replay, digest):
        simulated = self.simulate() if replay else None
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

    def score_archive(self, base, replay=False):
        digest = hashlib.sha256()
        result, rows = self.summarize(self.checked_records(base, replay, digest))
        result["jsonl_sha256"] = digest.hexdigest()
        return result, render(rows)

    def verify(self, base=None, replay=False):
        base = self.root if base is None else base
        result, ledger = self.score_archive(base, replay)
        if (result != json.loads((base / RESULTS).read_text()) or
                ledger != (base / LEDGER).read_text()):
            raise ValueError("summary or ledger disagrees with archived histories")
        return result

    def generate(self, base=None):
        base = self.root if base is None else base
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            stage = Path(tmp)
            with gzip.GzipFile(filename=str(stage / ARCHIVE), mode="wb",
                               compresslevel=5, mtime=0) as f:
                for record in self.simulate():
                    f.write((json.dumps(record, separators=(",", ":")) + "\n").encode())
            result, ledger = self.score_archive(stage, replay=True)
            (stage / RESULTS).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
            (stage / LEDGER).write_text(ledger)
            for name in (ARCHIVE, RESULTS, LEDGER):
                (stage / name).replace(base / name)
        return result

    def main(self, description):
        parser = argparse.ArgumentParser(description=description)
        group = parser.add_mutually_exclusive_group()
        group.add_argument("--write", action="store_true", help="regenerate and replay all trials")
        group.add_argument("--replay", action="store_true", help="recompute all target histories")
        group.add_argument("--case", nargs=3, metavar=("N", "ARM", "SEED"),
                           help="print one record for any of " + ", ".join(self.model.ARMS))
        args = parser.parse_args()
        if args.case:
            n, arm, seed = args.case
            print(json.dumps(self.model.run((int(n), int(seed), arm))))
            return
        result = self.generate() if args.write else self.verify(replay=args.replay)
        print(json.dumps(result, indent=2))
