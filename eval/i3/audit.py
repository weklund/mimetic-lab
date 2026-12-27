"""Fresh histories for selection and voting, separate bundles for aggregation."""

from functools import cache

import numpy as np

from eval.c3o.model import lookup
from eval.i2.audit import history
from eval.i2.exact import cutoff, require
from eval.i2.transfer import ARMS, RESPONSES, ROUTES

from .model import POLICIES

WORLDS, BUNDLES = 32768, 16384


def stream(stage, setting, *suffix):
    rule, route, arm = setting
    indices = [97379, stage, RESPONSES.index(rule), ROUTES.index(route), ARMS.index(arm)]
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(indices+list(suffix))))


@cache
def cutoffs(n):
    return np.array([cutoff(m) for m in range(n+1)])


def rejections(rng, n, info, q):
    k, misses, _ = rng.multinomial(n, [info*q, info*(1-q), 1-info], BUNDLES).T
    return int((k >= cutoffs(n)[k+misses]).sum())


def draw_ballots(setting, past, weights, delivery, rng):
    rule, route, _ = setting
    pair, older = past
    opposed = pair[0]*pair[1] == -1
    offered = ~opposed & (rng.random(WORLDS) < weights[abs(older)])
    eligible = opposed | offered
    arrives = opposed | (offered & (rng.random(WORLDS) < delivery/100))
    fallback = pair[1-int(route[0])]
    plus, nonblank = lookup(rule)

    def target():
        coin = rng.random(WORLDS) < .5
        natural = np.where(coin, pair[0], pair[1])
        return np.where(opposed, natural, np.where(coin, 1, -1))

    scored = target()
    counts = [offered.sum()]
    for sign in (scored, target()):
        display = np.where(arrives, sign, fallback)
        idx = older+display+4+9*(rng.random(WORLDS) >= 2/3)
        roll = rng.random(WORLDS)
        ballot = np.where(roll < plus[idx], 1, np.where(roll < nonblank[idx], -1, 0))
        counts.extend([(eligible & (ballot == scored)).sum(),
                       (eligible & (ballot == -scored)).sum()])
    return counts


class Audit:
    def __init__(self):
        self.counts = {}
        self.gaps = []

    def record(self, key, counts, expected, total):
        name = "/".join(map(str, key))
        require(name not in self.counts, name)
        self.counts[name] = list(map(int, counts))
        for count, prob in zip(counts, expected, strict=True):
            gap = abs(int(count)/total-float(prob))
            require(gap <= .025, (name, count, total, prob, gap))
            self.gaps.append(gap)

    def run(self, setting, curves, weights, doubled):
        past = history(*setting, stream(0, setting))
        require(past[1].shape == (WORLDS,), "history count")
        for (policy, delivery), rows in curves.items():
            for p in (10, 25):
                key = (*setting, policy, delivery, p)
                ids = (POLICIES.index(policy), delivery, p)
                row = rows[p]
                info, q = row["informative"], row["agreement"]
                obs = draw_ballots(setting, past, weights[policy][p], delivery,
                                   stream(1, setting, *ids))
                expected = [row["offer"], row["match"], row["miss"], info/2, info/2]
                self.record((*key, "worlds"), obs, expected, WORLDS)
                trials = [rejections(stream(2, setting, *ids, j), 512, info, rate)
                          for j, rate in enumerate((q, .5))]
                self.record((*key, "trials"), trials, [row["power"], row["sham"]], BUNDLES)
        reject = rejections(stream(3, setting), 1024, doubled["informative"],
                            doubled["agreement"])
        self.record((*setting, "natural1024"), [reject], [doubled["power"]], BUNDLES)

    def archive(self):
        require(len(self.gaps) == 3400, "audit coverage")
        return dict(comparisons=len(self.gaps), max_gap=round(max(self.gaps), 10),
                    counts=self.counts)
