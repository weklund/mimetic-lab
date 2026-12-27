"""Recompute the I3 study. Only --write replaces archived evidence."""

import argparse
import csv
import gzip
import io
from pathlib import Path

from .study import evidence

RATES = {"mass", "match", "miss", "default_nonblank", "offer", "expected_offers",
         "eligible", "informative", "agreement", "power", "sham", "worst",
         "abs0", "abs1", "abs2", "abs3"}


def compare(name, saved, fresh):
    if saved == fresh:
        return
    if not name.endswith((".csv", ".csv.gz")):
        raise ValueError(f"{name} differs")
    # Last printed decimal can vary across libm implementations. Identifiers,
    # thresholds, verdicts, crossing locations and all audit counts are exact.
    a, b = (csv.reader(io.StringIO(text)) for text in (saved, fresh))
    fields = next(a)
    if fields != next(b):
        raise ValueError(name)
    for i, (x, y) in enumerate(zip(a, b, strict=True), 2):
        for field, left, right in zip(fields, x, y, strict=True):
            if left == right:
                continue
            if field in RATES and abs(float(left)-float(right)) <= 1.1e-10:
                continue
            raise ValueError((name, i, field, left, right))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, text in evidence().items():
        path = Path(__file__).with_name(name)
        compressed = name.endswith(".gz")
        if args.write:
            if compressed:
                path.write_bytes(gzip.compress(text.encode(), mtime=0))
            else:
                path.write_text(text)
        else:
            saved = gzip.decompress(path.read_bytes()).decode() if compressed else path.read_text()
            compare(name, saved, text)
        print(name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
