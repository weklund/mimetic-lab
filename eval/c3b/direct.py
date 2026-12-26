"""Finite complete-clique calculations, using the C2 archive reducer."""

from eval.c2.score import summarize
from eval.c3.design import Scene
from .design import HISTORY, SOCIAL
from .generate import TRUTHS, rows

SILENT = Scene("-", 0, 0, 0)
ONE = SOCIAL["A", 1, True]


def enumerate_group(rule, scene):
    nodes, paths = {}, {}

    def visit(prefix, masses):
        if len(prefix) == 4:
            paths[prefix] = masses
            return
        a, c = rows(rule, scene, 1., prefix)
        nodes[prefix] = [masses, a, c]
        for j, ballot in enumerate("AC-", 2):
            visit(prefix + ballot, [masses[0]*(2*a[j]+c[j])/3, masses[1]*(a[j]+2*c[j])/3])

    visit("", [1., 1.])
    return summarize(dict(nodes=nodes, paths=paths))


def worlds():
    yield "silent", SILENT
    for (name, dose, named), w in SOCIAL.items():
        yield f"{name}.{dose}.{'named' if named else 'secret'}", w
    for (lesson, guide, blocked, dose), w in HISTORY.items():
        yield f"{lesson}.{'A' if guide == 1 else 'C'}.{'blocked' if blocked else 'shared'}.{dose}", w


def source(table, lesson):
    def gap(access, dose):
        return (table[f"{lesson}.A.{access}.{dose}"]["A"]
                - table[f"{lesson}.C.{access}.{dose}"]["A"])
    return 50*sum(gap("blocked", d) - gap("shared", d) for d in (1, 4))


def exact(value, threshold):
    if abs(value-threshold) < 1e-8:
        raise ValueError("requires high precision audit")
    return dict(estimate=value, minimum=threshold,
                status="reproduced" if value >= threshold else "refuted")


def direct():
    table = {r: {name: enumerate_group(r, w)[0] for name, w in worlds()} for r in TRUTHS}
    opening = {r: t["A.1.named"] for r, t in table.items()}
    gains = {}
    for r in ("R", "U"):
        for outcome, minimum in (("A", 5), ("after", 10)):
            change = 100 * (opening[r][outcome] - table[r]["silent"][outcome])
            gains[r + "." + outcome] = exact(change, minimum)

    def advantage(outcome):
        return 100 * (opening["R"][outcome] - opening["U"][outcome])

    b = {r: {l: source(t, l) for l in ("goal", "unrelated")} for r, t in table.items()}
    zeros = [*b["R"].values(), *b["U"].values(), b["M"]["unrelated"]]
    if any(abs(x) > 1e-10 for x in zeros):
        raise ValueError("inspect structural zero before accepting results")
    tests = {
        "L109": gains,
        "L110": {"growth": exact(advantage("A4") - advantage("A1"), 5),
                 "unanimity": exact(advantage("all_A"), 2)},
        "L111": {"M": exact(b["M"]["goal"] - b["M"]["unrelated"], 10),
                 "F": exact(b["F"]["unrelated"], 10),
                 "maximum_absolute_control": dict(estimate=max(map(abs, zeros)),
                                                  maximum=1e-10, status="reproduced")},
    }
    return dict(worlds=table, interactions=b), tests
