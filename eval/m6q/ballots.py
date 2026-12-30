"""Binary ballots for one fixed target. Only the low c bits overlap."""

from collections import Counter, defaultdict
from itertools import product
from math import comb
from typing import NamedTuple

LIMIT = 7


class Record(NamedTuple):
    n: int
    m: int
    c: int
    a: int
    b: int

    @property
    def flip(self):
        return 2*self.a <= self.n and 2*self.b > self.m

    @property
    def exits_only(self):
        return self.c == self.m

    def windows(self):
        n, m, c, a, b = self
        if not (n > 0 and m > 0 and 0 <= c <= min(n, m) and 0 <= a <= n and 0 <= b <= m):
            raise ValueError(self)
        return max(0, a-(n-c)), min(c, a), max(0, b-(m-c)), min(c, b)

    def bounds(self):
        lo, hi, p, q = self.windows()
        c = self.c
        return dict(jmin=max(0, p-hi), jmax=min(q, c-lo),
                    rmin=max(0, lo-q), rmax=min(hi, c-p),
                    tmin=max(0, p-hi, lo-q), tmax=min(c, hi+q, 2*c-lo-p))


class Cells(NamedTuple):
    k: int  # yes, yes
    j: int  # no, yes
    r: int  # yes, no
    h: int  # no, no

    def fields(self):
        return self.k+self.r, self.k+self.j, self.k, self.j+self.r


def rosters():
    for n, m in product(range(1, LIMIT+1), repeat=2):
        for c in range(min(n, m)+1):
            yield n, m, c


def transition(first, last, c):
    shared = (1 << c) - 1
    return Cells((first & last & shared).bit_count(),
                 (~first & last & shared).bit_count(),
                 (first & ~last & shared).bit_count(),
                 (~first & ~last & shared).bit_count())


def labeled():
    records = defaultdict(Counter)
    for n, m, c in rosters():
        for first, last in product(range(1 << n), range(1 << m)):
            key = Record(n, m, c, first.bit_count(), last.bit_count())
            cells = transition(first, last, c)
            # Link each continuing pair of votes directly, without table arithmetic.
            steps = [((last >> i) & 1) - ((first >> i) & 1) for i in range(c)]
            if (cells.j, cells.r, cells.j+cells.r) != (
                    steps.count(1), steps.count(-1), sum(map(abs, steps))):
                raise ArithmeticError(("link mismatch", key, first, last))
            records[key][cells] += 1
    return dict(sorted(records.items()))


def tables():
    """Count assignments to four disjoint cells and then to outside voters."""
    records = defaultdict(Counter)
    for n, m, c in rosters():
        for k in range(c+1):
            for j in range(c-k+1):
                for r in range(c-k-j+1):
                    t = Cells(k, j, r, c-k-j-r)
                    ways = comb(c, k)*comb(c-k, j)*comb(c-k-j, r)
                    for left, new in product(range(n-c+1), range(m-c+1)):
                        key = Record(n, m, c, k+r+left, k+j+new)
                        records[key][t] += ways*comb(n-c, left)*comb(m-c, new)
    return records


def verify_counts(records):
    other = tables()
    if records != other:
        raise ArithmeticError("labeled ballots disagree with table enumeration")
    totals = Counter()
    for (n, m, c, a, b), counts in records.items():
        if counts.total() != comb(n, a)*comb(m, b):
            raise ArithmeticError(("record multiplicity", n, m, c, a, b))
        totals[n, m, c] += counts.total()
    if totals != {(n, m, c): 2**(n+m) for n, m, c in rosters()}:
        raise ArithmeticError("roster coverage")
