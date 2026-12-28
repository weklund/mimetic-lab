"""L775–L778. Run these gates before drawing registered power trials."""

from dataclasses import replace
from itertools import product
from math import ceil, exp, isclose, sqrt
from statistics import NormalDist

import numpy as np

from .analysis import analyze, critical
from .design import ARMS, NAMES, RESPONSES, Reply, assign, pool, require, review, screen, validate
from .simulation import EVENTS, GRID, RATES, TRIALS, ballots, evaluate, replies, truth


def rejects(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return
    raise ValueError(f"{fn.__name__} accepted invalid fixture")


def allocation():
    seats = assign(3200, 16, 113, pool(100))
    require(validate(seats, 16) == 100, "wrong block count")
    rejects(assign, 3200, 16, 113, pool(99))
    rejects(assign, 3200, 16, 113, pool(100) + pool(1))
    rejects(assign, 3200, 16, 113, pool(100) + [("synthetic-reader-extra", "C")])
    rejects(validate, [seats[1], *seats[1:]], 16)
    rejects(validate, [replace(seats[0], arm="VS"), *seats[1:]], 16)
    rejects(validate, [replace(s, reader=seats[0].reader) if s.block == 1 and s.target == "A"
                       else s for s in seats], 16)
    for s in seats:
        view = screen(s)
        other = replace(s, target="B" if s.target == "A" else "A", observer="", reader="")
        if s.arm.endswith("H"):
            require(view == screen(other), "hidden assignment leaked")
        else:
            require(view["nomination"] == f"An earlier reader selected Coordinator {s.target}.",
                    "wrong disclosure")
        require(view["choices"][0].endswith(s.first), "wrong option order")
    votes = {s.observer: Reply(RESPONSES[i % 5]) for i, s in enumerate(seats)}
    rejects(review, seats, votes, 16, locked=False)
    rejects(review, seats, {}, 16, locked=True)
    rejects(review, seats, votes | {seats[0].observer: Reply("C")}, 16, locked=True)
    rejects(review, seats, votes | {seats[0].observer: Reply("A", True)}, 16, locked=True)
    _, _, preview = review(seats, votes, 16, locked=True)
    allowed = [(s.reader, votes[s.observer].choice) for s in seats
               if s.arm in ("VH", "VS") and votes[s.observer].choice not in ("skip", "withdraw")]
    require([(row["reader"], row["choice"]) for row in preview] == allowed, "unsafe release")
    require(all(set(row) == {"reader", "choice", "label"} and row["label"] not in votes
                for row in preview) and len({r["label"] for r in preview}) == len(allowed),
            "unsafe label")
    return dict(observers=len(seats), blocks=100, readers=200, preview=len(preview))


def recovery():
    seats = assign(800, 16, 171, pool(25))
    # 200 slots per arm. These triples are independent of the generator table.
    expected = {
        "flat": ((0, 0, 0), (0, 0, 0)),
        "common": ((10, -10, 0), (10, -10, 0)),
        "audience": ((0, 0, 0), (10, -10, 0)),
        "private_drop": ((-10, 10, 0), (0, 0, 0)),
        "less_abstention": ((0, 0, 0), (10, 0, -10)),
    }
    for case, pairs in expected.items():
        code = np.empty((25, 2, 4, 4), dtype=np.uint8)
        for arm, rate in enumerate(RATES[case]):
            abstain = 20 if case == "less_abstention" and arm == 3 else 30
            code[:, :, arm] = np.repeat([0, 2, 1], [2*rate, 2*abstain, 2*(100-rate-abstain)]
                                        ).reshape(25, 2, 4)
        failures = np.zeros_like(code, dtype=bool)
        failures[0, 0, 3, 0] = True
        cells, flags, _ = review(seats, replies(seats, code, failures), 16, locked=True)
        report = analyze(cells, flags)
        require(report["arms"]["VS"]["failures"] == 1 and cells[0, 0, 3, 0] == 4, "lost outage")
        counts = cells.sum(axis=(0, 1))[:, :3]
        require(np.array_equal(counts[1::2] - counts[::2], 2*np.array(pairs)), "wrong composition")
        a, b = pairs[0][0], pairs[1][0]
        for key, points in zip(("private", "visible", "gap"), (a, b, b-a)):
            require(report["effects"][key]["point"] == points/100, "wrong contrast")

    # Separate fixture stream. Permuting row order must leave every estimate unchanged.
    rng = np.random.default_rng(106602)
    for case in RATES:
        code, failed = ballots(rng, case, 800, 16, 1)
        votes = replies(seats, code, failed)
        cells, flags, _ = review(seats[::-1], votes, 16, locked=True)
        require(np.array_equal(cells, np.eye(5, dtype=int)[code[0]].sum(axis=3)), "row mismatch")
        require(np.array_equal(flags, failed.sum(axis=(0, 1, 2, 4))), "failure mismatch")
        report = analyze(cells, flags)
        gap, naive = report["effects"]["gap"], report["naive"]
        positive = gap["direction"] == "positive"
        check = dict(positive=positive, negative=gap["direction"] == "negative",
                     reject=gap["direction"] != "unresolved",
                     coverage=gap["lower95"] <= truth(case) <= gap["upper95"],
                     equivalent=report["equivalent"], joint=positive and report["equivalent"],
                     naive_positive=naive["direction"] == "positive",
                     naive_negative=naive["direction"] == "negative", naive_undefined=False)
        require(check == {k: bool(v[0]) for k, v in evaluate(code, 16, truth(case)).items()},
                "row and count inference differ")
    return dict(component_gains_points=expected, replay_cases=list(RATES))


def completions():
    seats = assign(32, 8, 91, pool(2))
    votes = {s.observer: Reply("abstain") for s in seats}
    holes = [seats[i] for i in (0, 10, 20, 30)]
    require(tuple(s.arm for s in holes) == ARMS, "invalid fixture")
    for i, s in enumerate(holes):
        votes[s.observer] = Reply("skip" if i%2 else "withdraw")
    votes[seats[1].observer] = Reply("A")
    cells, flags, _ = review(seats, votes, 8, locked=True)
    require(cells.sum(axis=(0, 1, 2)).tolist() == [1, 0, 27, 2, 2], "lost abstention")
    report = analyze(cells, flags)
    filled = []
    for bits in product((0, 1), repeat=4):
        complete = votes | {s.observer: Reply(s.target if y else "abstain")
                            for s, y in zip(holes, bits)}
        array, _, _ = review(seats, complete, 8, locked=True)
        ph, ps, vh, vs = array[..., 0].sum(axis=(0, 1))/8
        filled.append((ps-ph, vs-vh, vs-vh-ps+ph))
    extrema = {}
    for name, values in zip(("private", "visible", "gap"), zip(*filled)):
        result = report["effects"][name]
        bounds = [float(min(values)), float(max(values))]
        require(result["point"] is None and [result["minimum"], result["maximum"]] == bounds,
                "completion bounds mismatch")
        extrema[name] = bounds
    return dict(completions=len(filled), extrema=extrema)


def planning(n, delta):
    """Worst-case variance. Independent, equal four-cell allocation."""
    normal = NormalDist()
    z = normal.inv_cdf
    mu = delta*sqrt(n)/2
    return dict(n=n, delta=delta, detectable=2*(z(.975)+z(.8))/sqrt(n),
                power=normal.cdf(mu-z(.975)) + normal.cdf(-mu-z(.975)),
                private_equivalence=max(0., 2*normal.cdf(.05*sqrt(n/2)-z(.95))-1))


def benchmarks():
    z = NormalDist().inv_cdf
    sizes = [4*ceil(((z(.975)+z(.8))/d)**2) for d in (.15, .10, .05)]
    sizes.append(4*ceil(.5*((z(.95)+z(.90))/.05)**2))
    require(sizes == [1396, 3140, 12560, 6852], "independent planning mismatch")
    for df, level, value in [(1, .95, 12.70620474), (24, .95, 2.06389856),
                             (99, .95, 1.98421695), (24, .90, 1.71088208)]:
        require(isclose(critical(df, level), value, abs_tol=1e-7), "t quantile mismatch")
    risk = 2000*exp(-2*TRIALS*.02**2)
    require(risk < .01 and len(GRID)*len(EVENTS) < 1000, "simulation allowance invalid")
    return dict(independent_n=sizes, t_checks=4, simultaneous_risk_bound=round(risk, 10))


def audit():
    return dict(L775=allocation(), L776=recovery(), L777=completions(), L778=benchmarks())
