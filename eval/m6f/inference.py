"""Integer decisions on response counts. Floating point is for display only."""

from typing import NamedTuple

import numpy as np

from .laws import PANELS, UNIT, WORLDS, profile, require


class Band(NamedTuple):
    # Linear effects have denominator h, variance h³. Products use h² and h⁵.
    low: np.ndarray
    high: np.ndarray
    variance: np.ndarray

    def __sub__(self, other):
        return Band(self.low-other.high, self.high-other.low, self.variance+other.variance)

    def __mul__(self, other):
        ends = np.stack([p*q for p in self[:2] for q in other[:2]])
        x = np.maximum(abs(self.low), abs(self.high))
        y = np.maximum(abs(other.low), abs(other.high))
        v = x*x*other.variance+y*y*self.variance
        return Band(ends.min(0), ends.max(0), v)

    def positive(self, h):
        # Python integers for the final square and multiplication.
        require((self.variance >= 0).all(), "variance")
        return np.fromiter((x > 0 and v > 0 and 625*h*int(x)**2 > 2401*int(v)
                            for x, v in zip(self.low, self.variance, strict=True)),
                           bool, count=len(self.low))

    def precise(self, h):
        return ((50*self.low > h) & (self.variance > 0) & (2401*self.variance <= h**3))

    def describe(self, h, power):
        return dict(lower=float(self.low.mean()/h**power), upper=float(self.high.mean()/h**power),
                    half_width=float(1.96*np.sqrt(self.variance/h**(2*power+1)).mean()))


def proportion(count, missing, h, shared=False):
    low, high = count, count+missing
    nearest = np.clip(h//2, low, high)
    extra = (15*9*h*h//10000) if shared else 0
    return Band(low, high, nearest*(h-nearest)+extra)


def timing_scores(effects, h, full):
    events, measures, gates = {}, {}, {}
    panels = PANELS if full else "EL"
    length = 6 if full else 4
    for k, name in enumerate(panels):
        nt, st, nj, sj = effects[(k+1)*length-4:(k+1)*length]
        contrast = sj*nt-st*nj
        gate = nt.precise(h) & nj.precise(h)
        gates[name] = gate
        call = contrast.positive(h)
        events[name+"_weak"] = ~gate
        events[name+"_raw"] = call
        events[name+"_positive"] = call & gate
        measures[name] = contrast
    for x, y in (("EL", "OL", "LF") if full else ("EL",)):
        diff = measures[x]-measures[y]
        events[x+y] = gates[x] & gates[y] & diff.positive(h)
        measures[x+y] = diff
    stats = {name: b.describe(h, 2) for name, b in measures.items()}
    if full:
        for key, idx in (("JR", 11), ("TR", 9)):
            diff = effects[idx]-effects[7]
            events[key] = diff.positive(h)
            stats[key] = diff.describe(h, 1)
    return events, stats


def possible(obs, h, width):
    checks = []
    scaled = obs*UNIT
    for rule in WORLDS:
        checks.append((abs(scaled-h*profile(rule)) <= width*UNIT).all(1))
    return np.stack(checks, 1)


def evaluate(counts, guesses, stage, label, h, j, shared):
    arms = [proportion(arm[:, 0], arm[:, 3], h, shared) for arm in counts.transpose(1, 0, 2)]
    effects = [shown-hidden for hidden, shown in zip(arms[::2], arms[1::2], strict=True)]
    if stage == 3:
        audience = effects[1]-effects[0]
        return {"audience": audience.positive(h)}, {"audience": audience.describe(h, 1)}
    events, stats = timing_scores(effects, h, stage == 1)
    if stage == 1:
        guess, plain, loaded = [proportion(x, 0, h) for x in guesses.T]
        guess = Band(guess.low-h//2, guess.high-h//2, guess.variance)
        for key, value in (("leak", guess), ("recall", plain-loaded)):
            events[key] = value.positive(h)
            stats[key] = value.describe(h, 1)
        fits = possible(np.column_stack((counts[:, :, 0], guesses)), h, (40, 80, 160)[j])
        size = fits.sum(1)
        actual = fits[:, WORLDS.index(label)]
        events.update(empty=size == 0, multiple=size > 1, correct=(size == 1) & actual,
                      wrong=(size == 1) & ~actual,
                      pair=(size == 2) & fits[:, WORLDS.index("I")] & fits[:, WORLDS.index("H")])
    return events, stats
