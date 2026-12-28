"""Publish control-only forecasts first. Evaluation always reads the frozen file."""

import argparse
from pathlib import Path

from .common import require
from .forecast import DATA, calibrate, forecast_files, read_controls

ROOT = Path(__file__).parent


def process(files, write):
    for name, payload in files.items():
        path = ROOT/name
        if write:
            path.write_bytes(payload)
        else:
            require(path.read_bytes() == payload, "replay differs in "+name)
        print(name, "written" if write else "verified", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for mode in ("calibrate", "write", "check"):
        group.add_argument("--"+mode, action="store_true")
    args = parser.parse_args()
    if args.calibrate:
        process(forecast_files(calibrate()), True)
        return
    process(forecast_files(calibrate()), False)
    controls = read_controls((ROOT/DATA).read_bytes())
    from .study import evidence
    process(evidence(controls), args.write)


if __name__ == "__main__":
    main()
