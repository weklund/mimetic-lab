"""I1. Integer path weights, an independent pair recurrence and exact witnesses.

Bit i of a path is the ballot at chronological position i (earliest bit first).
Bit i of schedule[j] means that j sees i. All paths of a fixed schedule have
the same denominator. Only the numerator depends on the ballots.
"""

from fractions import Fraction as Q
from itertools import permutations, product
from math import comb, factorial, prod


def check(ok, context):
    if not ok:
        raise ValueError(f"I1 mismatch at {context}")


def weights(schedule):
    """Branch on each possible next target. Count matching tickets directly."""
    numerators = [1]
    denominator = 1
    for j, mask in enumerate(schedule):
        if not 0 <= mask < 1 << j:
            raise ValueError("A voter can see only earlier positions")
        size = mask.bit_count()
        positive = [(mask & path).bit_count() for path in range(1 << j)]
        numerators = [
            mass * (1 + (k if vote else size-k))
            for vote in (0, 1)
            for mass, k in zip(numerators, positive, strict=True)
        ]
        denominator *= size+2
    check(sum(numerators) == denominator and min(numerators) > 0, schedule)
    return numerators, denominator


def law(schedule):
    nums, den = weights(schedule)
    return {path: Q(num, den) for path, num in enumerate(nums)}


def integrated(n, k):
    """Integrate x^k (1-x)^(n-k) term by term without factorials."""
    return sum(Q((-1)**j * comb(n-k, j), k+j+1) for j in range(n-k+1))


def endpoints():
    count = 0
    for n in range(1, 13):
        full = law(tuple((1 << j)-1 for j in range(n)))
        hidden = law((0,)*n)
        for path, prob in full.items():
            k = path.bit_count()
            urn = Q(factorial(k)*factorial(n-k), factorial(n+1))
            check(prob == integrated(n, k) == urn, ("full", n, path))
            check(hidden[path] == Q(1, 2**n), ("hidden", n, path))
            count += 1
    check(count == 8190, "endpoint coverage")
    return {"max_voters": 12, "histories_per_endpoint": count}


def pair_recurrence(schedule):
    """Use only earlier agreements. This calculation never generates a ballot."""
    pairs = {}
    for j, mask in enumerate(schedule):
        seen = [i for i in range(j) if mask >> i & 1]
        for i in range(j):
            matches = 1  # Exactly one of the two target tickets agrees with i.
            for k in seen:
                matches += 1 if k == i else pairs[min(i, k), max(i, k)]
            pairs[i, j] = Q(matches, 2+len(seen))
    return pairs


def schedules():
    rows = []
    for n in range(2, 7):
        matching = {(i, j): [x for x in range(1 << n) if ((x >> i) ^ (x >> j)) & 1 == 0]
                    for j in range(n) for i in range(j)}
        total = symmetric = 0
        for masks in product(*(range(1 << j) for j in range(n))):
            nums, den = weights(masks)
            pairs = pair_recurrence(masks)
            for key, paths in matching.items():
                observed = sum(nums[x] for x in paths)
                check(observed == den*pairs[key], (masks, key))
            constant = len(set(pairs.values())) == 1
            # Compare individual path masses within each tally, not tally totals.
            exchangeable = len({(x.bit_count(), w) for x, w in enumerate(nums)}) == n+1
            edges = sum(m.bit_count() for m in masks)
            check(constant == exchangeable == (edges in (0, comb(n, 2))), masks)
            symmetric += exchangeable
            total += 1
        check(total == 2**comb(n, 2) and symmetric == 2, ("coverage", n))
        rows.append(dict(voters=n, schedules=total, endpoints=symmetric,
                         mixed=total-symmetric, path_checks=total*2**n,
                         pair_checks=total*comb(n, 2)))
    return rows


def shuffle(private, n):
    """Enumerate all assignments of people to positions, retaining each path."""
    out = {x: Q(0) for x in range(1 << n)}
    for order in permutations(range(n)):
        for path, mass in private.items():
            record = sum(((path >> person) & 1) << j for j, person in enumerate(order))
            out[record] += mass / factorial(n)
    return out


def tally(dist, n):
    return [sum(w for x, w in dist.items() if x.bit_count() == k) for k in range(n+1)]


def three():
    chain = law((0, 1, 2))
    expert, shared = {}, {}
    for x in chain:
        a, b, c = (x >> i & 1 for i in range(3))
        expert[x] = sum(Q(1, 2) * (signal == b) *
                        prod(Q(1+(vote == signal), 3) for vote in (a, c))
                        for signal in (0, 1))
        shared[x] = Q(7, 9)*integrated(3, a+b+c) + Q(2, 9)*Q(1, 8)
    shuffled = shuffle(expert, 3)
    check(chain == expert and chain != shuffled, "heterogeneity")
    check(shared == shuffled and chain != shared, "permutation average")
    counts = tally(chain, 3)
    check(counts == tally(shared, 3) == [Q(2, 9), Q(5, 18), Q(5, 18), Q(2, 9)], "tally")
    # Render path strings in chronological order for readers.
    paths = {f"{x:03b}"[::-1]: dict(copy=chain[x], fixed=expert[x],
                                    shuffled=shuffled[x], shared=shared[x]) for x in chain}
    return dict(paths=paths, tally=counts)


def disclosure():
    def read(dist):
        return dict(agreement=dist[0]+dist[3], second_positive=dist[2]+dist[3])

    # The latent distribution stays uniform regardless of the disclosure arm.
    rival = read({x: integrated(2, x.bit_count()) for x in range(4)})
    shown, hidden = read(law((0, 1))), read(law((0, 0)))
    check(shown == rival and shown["agreement"]-hidden["agreement"] == Q(1, 6),
          "disclosure contrast")
    check(shown["second_positive"] == hidden["second_positive"] == Q(1, 2),
          "second marginal")
    return dict(shown=shown, hidden=hidden, shared_both_arms=rival)


def separation():
    """Post-review check of the TV certificate and every deterministic decision rule."""
    paths = three()["paths"]
    score = {x: (Q(0) if x[0] == x[1] == x[2] else
                 Q(-2, 3) if x[0] == x[2] else Q(1, 3)) for x in paths}
    # Within each tally an exchangeable law assigns equal probability to every path.
    for k in range(4):
        check(sum(s for x, s in score.items() if x.count("1") == k) == 0, ("score", k))
    check(max(score.values())-min(score.values()) == 1, "unit range")
    lower = sum(row["copy"]*score[x] for x, row in paths.items())
    distance = sum(abs(row["copy"]-row["shared"]) for row in paths.values())/2
    check(lower == distance == Q(2, 27), "sharp TV bound")

    def best(keys):
        # Each bit chooses copying or shared judgment for one distinct observation.
        return max(sum(paths[x]["copy" if mask >> key & 1 else "shared"]
                       for x, key in keys.items())/2
                   for mask in range(1 << len(set(keys.values()))))

    ordered = best({x: i for i, x in enumerate(paths)})
    counts = best({x: x.count("1") for x in paths})
    check(ordered == (1+distance)/2 == Q(29, 54) and counts == Q(1, 2), "best accuracy")
    return dict(tv_lower_bound=lower, attained_tv=distance,
                ordered_accuracy=ordered, tally_accuracy=counts)


def report():
    return dict(endpoints=endpoints(), schedules=schedules(), chain=three(),
                disclosure=disclosure(), post_review=separation())
