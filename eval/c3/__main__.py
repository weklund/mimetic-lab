"""Run isolated prediction, verify frozen evidence or reproduce C3 from the key."""

import argparse
import gzip
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).parent
FORECASTS = ("fit.json", "predictions.txt")


def isolated(root):
    with TemporaryDirectory() as temp:
        clean = Path(temp) / "observer"
        clean.mkdir()
        for name in ("__init__.py", "design.py", "predict.py", "likelihood.py",
                     "observations.txt.gz", "calibration.txt"):
            copyfile(root / name, clean / name)
        subprocess.run([sys.executable, "-E", "-s", "-m", "observer.predict"],
                       cwd=temp, check=True)
        return {name: (clean / name).read_text() for name in FORECASTS}


def replay(root, master, keys):
    from .generate import calibration, observations
    if (root / "calibration.txt").read_text() != "".join(calibration(master)):
        raise ValueError("calibration mismatch")
    with gzip.open(root / "observations.txt.gz", "rt") as f:
        for i, (actual, expected) in enumerate(zip(f, observations(master, keys), strict=True)):
            if actual != expected:
                raise ValueError(f"bundle mismatch at {i}")
    for name, text in isolated(root).items():
        if (root / name).read_text() != text:
            raise ValueError(f"prediction mismatch in {name}")


def verify_result(name, stored, computed):
    """Permit last-place libm variation only in interval endpoints."""
    if stored == computed:
        return
    if name != "results.json":
        raise ValueError(f"score mismatch in {name}")
    expected, actual = json.loads(stored), json.loads(computed)
    deltas = []
    for claim, decision in expected.items():
        for label, cell in decision["components"].items():
            a = cell.pop("interval")
            b = actual[claim]["components"][label].pop("interval")
            if a is None or b is None:
                if a != b:
                    raise ValueError("missing interval")
                continue
            if len(a) != 2 or len(b) != 2:
                raise ValueError("invalid interval")
            deltas.extend(abs(x-y) for x, y in zip(a, b))
    if expected != actual or not all(d <= 1e-12 for d in deltas):
        raise ValueError(f"score mismatch in {name}")
    print("Maximum interval endpoint difference", max(deltas, default=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--freeze", action="store_true")
    modes.add_argument("--reveal", type=Path)
    modes.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        if any((ROOT / name).exists() for name in (*FORECASTS, "key.json")):
            raise ValueError("freeze requires a fresh forecast directory")
        for name, text in isolated(ROOT).items():
            (ROOT / name).write_text(text)
        print("Predictions frozen without key access")
        return

    from .score import open_key, score
    key = ROOT / "key.json"
    master, keys = open_key(ROOT, args.reveal or key)
    if args.replay:
        replay(ROOT, master, keys)
    outputs = score(ROOT, keys)
    if args.reveal:
        if key.exists():
            raise ValueError("key already published")
        copyfile(args.reveal, key)
        for name, text in outputs.items():
            (ROOT / name).write_text(text)
    for name, text in outputs.items():
        verify_result(name, (ROOT / name).read_text(), text)
    print("Replayed" if args.replay else "Verified", len(keys), "bundles")


if __name__ == "__main__":
    main()
