"""M6n registration. Exact enumeration of families, records and quota plans."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path

from .certificates import Certificate, certify, dot, law, segment_meets
from .screen import Record, plans

ROOT = Path(__file__).resolve().parent


def require(failures, key, condition, detail):
    if not condition:
        failures.setdefault(key, str(detail))


def vector(xs):
    return " ".join(map(str, xs)) or "-"


def names(masks, n):
    return " ".join("{" + ",".join(str(i) for i in range(n) if m >> i & 1) + "}"
                    for m in masks)


def oriented(a, b, scores):
    """Return the first indicator that works, negated if B is higher."""
    for w in scores:
        x, y = [dot(p, w) for p in a], [dot(q, w) for q in b]
        if min(x) > max(y):
            return w
        if max(x) < min(y):
            return tuple(-v for v in w)
    return ()


def classify(left, right, person, group, cert):
    if set(left) & set(right):
        return "shared"
    if not cert.score:
        return "mixed"
    if person:
        return "person"
    if group:
        return "group"
    return "score"


def indicators(n):
    groups = list(product((0, 1), repeat=n))
    return [g for g in groups if sum(g) == 1], groups


def families(outputs, failures):
    examples = outputs["examples.csv"]
    for n in range(1, 5):
        laws = {m: law(n, m) for m in range(1, 2**n)}
        space = [(m,) for m in laws] + list(combinations(laws, 2))
        people, groups = indicators(n)
        counts = Counter()
        for left, right in product(space, repeat=2):
            a, b = [tuple(laws[m] for m in family) for family in (left, right)]
            person, group = oriented(a, b, people), oriented(a, b, groups)
            cert = certify(a, b)
            valid = cert.valid(a, b)
            crosses = segment_meets(a, b)
            label = classify(left, right, person, group, cert)
            counts[label] += 1
            detail = (n, left, right)
            require(failures, "L973", (not person or group) and (not group or cert.score),
                    detail)
            require(failures, "L974", valid and crosses == (not cert.score), detail)
            counts["checked"] += int(valid and crosses == (not cert.score))
            outputs["certificates.csv"].append(dict(
                n=n, a=vector(left), b=vector(right), kind=label,
                score=vector(cert.score), mix_a=vector(cert.left), mix_b=vector(cert.right)))
            if label == "mixed" and not any(r["kind"] == "mixed" for r in examples):
                examples.append(dict(kind=label, a=names(left, n), b=names(right, n),
                                     score="-", mix_a=vector(cert.left), mix_b=vector(cert.right)))
        expected = (len(laws) + comb(len(laws), 2))**2
        outputs["families.csv"].append(dict(
            n=n, laws=len(laws), families=len(space), pairs=len(space)**2,
            person=counts["person"], group=counts["group"], score=counts["score"],
            mixed=counts["mixed"], shared=counts["shared"], certified=counts["checked"]))
        if len(space)**2 != expected:
            raise ValueError("incomplete family grid")
    people, groups = indicators(4)
    for label, left, right, w in (("group", (1, 2), (4, 8), (1, 1, 0, 0)),
                                  ("score", (4, 10), (2, 5), (0, 1, 2, 3))):
        a, b = [tuple(law(4, m) for m in family) for family in (left, right)]
        cert = Certificate(score=w)
        result = classify(left, right, oriented(a, b, people), oriented(a, b, groups), cert)
        require(failures, "L973", result == label and cert.valid(a, b), label)
        examples.append(dict(kind=label, a=names(left, 4), b=names(right, 4),
                             score=vector(w), mix_a="-", mix_b="-"))
    require(failures, "L973", any(r["kind"] == "mixed" for r in examples),
            "no mixture-only intersection")


def ambiguous_masks():
    """Precompute possible doubled probabilities on all 15 nonempty subsets.

    Each two-person hull is an interval with endpoints in {0,1,2} in half
    units. Two such intervals meet iff they share a half-unit point.
    """
    subsets = [s for size in range(1, 5) for s in combinations(range(4), size)]
    targets = {}
    for code in product(range(3), repeat=4):
        values = []
        for subset in subsets:
            x = {code[i] for i in subset}
            if 0 in x and 2 in x:
                x.add(1)
            values.append(x)
        targets[code] = values
    return subsets, targets


def budgets(outputs, failures):
    bits = list(product((0, 1), repeat=2))
    subsets, targets = ambiguous_masks()
    splits = {p: {i for i, s in enumerate(subsets)
                  if any(len({bits[t][j] for t in s}) > 1 for j in p)}
              for p in ((), (0,), (1,), (0, 1))}
    options = (law(2, 2), law(2, 3), law(2, 1))
    count, first, success, tested = Counter(), {}, Counter(), Counter()
    for a, b in product(targets, repeat=2):
        records = [Record(options[x], options[y], z) for x, y, z in zip(a, b, bits, strict=True)]
        bad = {i for i in range(len(subsets)) if targets[a][i] & targets[b][i]}
        direct, cover = [], []
        for plan, cells in plans(records):
            tested[plan] += 1
            ok = True
            for cell in cells:
                x = [a[j] for j in cell.indices]
                y = [b[j] for j in cell.indices]
                works = min(x) > max(y) or min(y) > max(x)
                require(failures, "L975", works == bool(cell.certificate.score),
                        (a, b, plan, cell.answer))
                ok &= works
            covers = bad <= splits[plan]
            require(failures, "L975", ok == covers, (a, b, plan))
            if ok:
                direct.append(len(plan))
                success[plan] += 1
            if covers:
                cover.append(len(plan))
        cost = min(direct, default="impossible")
        require(failures, "L975", cost == min(cover, default="impossible"), (a, b))
        count[cost] += 1
        first.setdefault(cost, (vector(a), vector(b)))
    for plan in splits:
        if tested[plan] != 3**8:
            raise ValueError("incomplete plan grid")
        outputs["plans.csv"].append(dict(plan=vector(plan), tested=tested[plan],
                                          working=success[plan]))
    for cost in (0, 1, 2, "impossible"):
        require(failures, "L975", count[cost] > 0, ("missing cost", cost))
        a, b = first.get(cost, ("-", "-"))
        outputs["budgets.csv"].append(dict(minimum=cost, cases=count[cost], a=a, b=b))


def uniform_average(rows, uniform):
    return all(sum(x) == len(rows) * p for x, p in zip(zip(*rows, strict=True), uniform,
                                                      strict=True))


def quotas(outputs, failures):
    for n in range(2, 8):
        uniform = law(n, 0)
        for k in range(n + 1):
            records = {m: law(n, m) for m in range(2**n) if m.bit_count() == k}
            if len(records) != comb(n, k):
                raise ValueError("incomplete quota records")
            require(failures, "L976", uniform_average(list(records.values()), uniform), (n, k))
            working = []
            answers = singletons = 0
            for plan in range(2**n):
                cells = {}
                for mask, p in records.items():
                    cells.setdefault(mask & plan, []).append(p)
                answers += len(cells)
                ok = True
                for answer, rows in cells.items():
                    direction = any(min(values) > uniform[i] or max(values) < uniform[i]
                                    for i, values in enumerate(zip(*rows, strict=True)))
                    if not direction and not uniform_average(rows, uniform):
                        raise ArithmeticError(("uncertified quota cell", n, k, plan, answer))
                    require(failures, "L976", direction == (0 < k < n and plan != 0),
                            (n, k, plan, answer))
                    ok &= direction
                if ok:
                    working.append(plan.bit_count())
                    singletons += int(plan.bit_count() == 1)
            cost = min(working, default="impossible")
            expected = (1, n) if 0 < k < n else ("impossible", 0)
            require(failures, "L976", (cost, singletons) == expected, (n, k, cost))
            outputs["quotas.csv"].append(dict(n=n, k=k, records=len(records), plans=2**n,
                                               answers=answers, working=len(working),
                                               singletons=singletons, minimum=cost))


def evaluate():
    outputs = {name + ".csv": [] for name in
               ("families", "examples", "certificates", "plans", "budgets", "quotas")}
    failures = {}
    families(outputs, failures)
    budgets(outputs, failures)
    quotas(outputs, failures)
    outputs["verdicts.csv"] = [
        dict(claim=k, status="refuted" if k in failures else "reproduced",
             first_failure=failures.get(k, "-")) for k in ("L973", "L974", "L975", "L976")
    ]
    return outputs
