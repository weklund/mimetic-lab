"""Contact at fixed ages in a pair of six-person voting cycles."""

import argparse
from collections import defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
AGES = (1, 2, 4, 5)
TICKS = 120
ROUTES = tuple("".join(bits) for bits in product("01", repeat=4))
LOCAL = "0000"
TWIST = "1001"
MATCHED = ("1100", "0011")
REACH = ("1010", "0101", "0110")


def panel(route, group, tick):
    return {(group ^ int(bit), tick-age) for bit, age in zip(route, AGES, strict=True)}


def components(route):
    """Build directed edges from a visible voter to each recipient."""
    edges = defaultdict(set)
    for group in range(2):
        for slot in range(6):
            for chamber, date in panel(route, group, slot):
                edges[chamber, date % 6].add((group, slot))
    if len(edges) != 12 or any(len(v) != 4 for v in edges.values()):
        raise ValueError("Invalid degree")
    seen = set()
    parts = set()
    for node in edges:
        reached = {node}
        todo = [node]
        while todo:
            new = edges[todo.pop()] - reached
            reached.update(new)
            todo.extend(new)
        parts.add(frozenset(reached))
        seen.update(reached)
    if seen != set(edges) or sum(map(len, parts)) != 12:
        raise ValueError("Reachability sets do not partition the voters")
    return parts


def verify(route):
    parts = components(route)
    if route in (LOCAL, TWIST):
        if len(parts) != 2 or any(len(c) != 6 for c in parts):
            raise ValueError("Expected two halves")
        for c in parts:
            if len({g ^ (s % 2 if route == TWIST else 0) for g, s in c}) != 1:
                raise ValueError("Wrong partition")
    elif len(parts) != 1:
        raise ValueError("Expected one component")
    overlap = (route[0] == route[1]) + (route[2] == route[3])
    viewers = defaultdict(list)
    for t in range(1, TICKS+1):
        union = set()
        for g in (0, 1):
            posts = panel(route, g, t)
            if t > 1 and len(posts & panel(route, g, t-1)) != overlap:
                raise ValueError("Overlap mismatch")
            if len({(v, j % 6) for v, j in posts} | {(g, t % 6)}) != 5:
                raise ValueError("Duplicate voter or self")
            union.update(posts)
            for post in posts:
                viewers[post].append((g, t))
        if union != {(g, t-age) for g in (0, 1) for age in AGES}:
            raise ValueError("Post missing or displayed twice")
    for g in (0, 1):
        for t in range(1, TICKS-max(AGES)+1):
            recipients = viewers[g, t]
            if tuple(j-t for _, j in recipients) != AGES:
                raise ValueError("Exposure timing changed")
            if len({(v, j % 6) for v, j in recipients}) != 4:
                raise ValueError("Repeated recipient")
    return len(parts), overlap


def census():
    lines = ["route,cross,components,shared_per_group,age1,age2,age4,age5"]
    for route in ROUTES:
        count, overlap = verify(route)
        sources = ["other" if b == "1" else "own" for b in route]
        lines.append(f"{route},{route.count('1')},{count},{overlap}," + ",".join(sources))
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = HERE/"routes.csv"
    if parser.parse_args().write:
        path.write_text(census())
    elif path.read_text() != census():
        raise ValueError("Stale route census")
    print("Verified all 16 graphs and 3,840 panels")
