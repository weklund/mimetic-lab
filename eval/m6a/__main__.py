"""Recompute M6a. Only an explicit --write replaces any evidence."""

import argparse
from difflib import unified_diff
from pathlib import Path

from .study import evidence


def preview(diff, limit=1800):
    """Cap each diagnostic without hiding that some text was omitted."""
    body = "\n".join(diff)
    if len(body) <= limit:
        return body
    return body[:limit] + f"\n[Diff truncated after {limit} of {len(body)} characters]"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    changed = []
    for name, text in evidence().items():
        path = Path(__file__).with_name(name)
        if args.write:
            path.write_text(text)
        elif path.read_bytes() != text.encode():
            changed.append(name)
            diff = unified_diff(path.read_text().splitlines(), text.splitlines(),
                                fromfile=name, tofile="replay", lineterm="")
            print(preview(diff))
            continue
        print(name, "written" if args.write else "verified")
    if changed:
        raise ValueError(f"M6a replay differs at {', '.join(changed)}")


if __name__ == "__main__":
    main()
