"""Mask, freeze, reveal or verify C3b in separate stages."""

import argparse
import gzip
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def isolated(root):
    with TemporaryDirectory() as tmp:
        package = Path(tmp) / "eval"
        package.mkdir()
        (package / "__init__.py").touch()
        for module, names in [("c3", ["design.py", "likelihood.py"]),
                              ("c3b", ["design.py", "predict.py", "observations.bin.gz"])]:
            directory = package / module
            directory.mkdir()
            (directory / "__init__.py").touch()
            for name in names:
                copyfile(root.parent / module / name, directory / name)
        subprocess.run([sys.executable, "-E", "-s", "-m", "eval.c3b.predict"],
                       cwd=tmp, check=True)
        return (package / "c3b" / "calls.bin.gz").read_bytes()


def matches(a, b, numeric=False):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(matches(a[k], b[k], numeric or k in (
            "interval", "L109", "L110", "L111"))
            for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(matches(x, y, numeric) for x, y in zip(a, b))
    if numeric and isinstance(a, float) and isinstance(b, float):
        return abs(a-b) <= 1e-12
    return a == b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--freeze", action="store_true")
    modes.add_argument("--reveal", type=Path)
    modes.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    key = ROOT / "key.json"
    calls = ROOT / "calls.bin.gz"
    if args.freeze:
        if key.exists() or calls.exists():
            raise FileExistsError("already frozen or revealed")
        payload = isolated(ROOT)
        with calls.open("xb") as f:
            f.write(payload)
        print("Blinded predictions ready")
        return

    from .score import open_key, score
    seed = open_key(ROOT, args.reveal or key)
    if args.replay:
        from .generate import observations
        if observations(seed) != gzip.decompress((ROOT / "observations.bin.gz").read_bytes()):
            raise ValueError("observation stream mismatch")
        if gzip.decompress(isolated(ROOT)) != gzip.decompress(calls.read_bytes()):
            raise ValueError("prediction stream mismatch")
    outputs = score(ROOT, seed)
    if args.reveal:
        if any((ROOT / name).exists() for name in outputs):
            raise FileExistsError("existing results")
        with key.open("xb") as f:
            f.write(args.reveal.read_bytes())
        for name, text in outputs.items():
            with (ROOT / name).open("x") as f:
                f.write(text)
    for name, text in outputs.items():
        stored = (ROOT / name).read_text()
        if name.endswith(".json"):
            if matches(json.loads(stored), json.loads(text), name == "direct.json"):
                continue
        if text != stored:
            raise ValueError(f"score mismatch in {name}")
    print("Full replay verified" if args.replay else "Scores verified")


if __name__ == "__main__":
    main()
