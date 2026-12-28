# M6i · The Connected Comparison Group

[Milestone 50](https://github.com/weklund/mimetic-lab/milestone/50) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistration](m6i-design.md) · [Lean](../../lean/SackTheorem/ConnectedComparison.lean) · [Replay](../m6i/README.md)

**Recognizing the same person twice can rule out a tie without narrowing the bounds at all.** Learning a total across people can do the opposite and leave only the tie. The difference matters when a study records the people selected in a dispute more reliably than the people who could have been selected.

Consider two incidents with two eligible people in each. One selected person has a visible marker, the other does not. We know neither alternative's flag. Compare the selected share with the eligible share, weighting the two events equally.

| What is known about the two alternatives? | Possible excesses in percentage points |
| --- | --- |
| Different people, no other information | −25, 0, +25 |
| The same person, whose marker is stable | −25, +25 |
| Different people and exactly one has the marker | 0 |

In the middle row, both appearances must agree. They can still both be marked or both be clear. In the last row, each extreme violates the known total. The first and last rows revisit [L906](../m6g/completions.csv) and [L917](m6h.md#three-ways-the-design-matters).

## From rosters to people

Use the fixed-size comparison from [M6h](m6h.md). In event i, one selected person with known flag yᵢ belongs to the eligible group of nᵢ people. Of the people with known flags, kᵢ are marked. Rᵢ contains the people with hidden flags. Every flag is binary, defined before selection and stable across appearances. Weights wᵢ are fixed and nonnegative. Take their sum to be one for a mean.

Start with **B**, the excess if all missing flags are clear. For each person p with a missing flag, add up **wᵢ/nᵢ** over the events in which p appears. Call that person's contribution **c(p)**. If S is the set of people with the marker, then

    B    = Σᵢ wᵢ (yᵢ − kᵢ/nᵢ)
    D(S) = B − Σ over p in S of c(p).

Each person counts once in S. Each appearance contributes to the sum defining c. The [regrouping proof](../../lean/SackTheorem/ConnectedComparison.lean) starts with the event score and exchanges the two finite sums. It requires no probability model for the missing flags.

**Linkage alone.** All marked and all clear are consistent assignments, so the sharp interval is [B − Σ c, B]. Both ends agree with M6h. Learning one stable flag reduces width by exactly c(p) if the other people remain unrestricted. A clear flag raises the lower endpoint, and a marked flag lowers the upper endpoint.

**Further restrictions.** Let F be the family of allowed marked sets. If there are none, report inconsistent constraints and give no interval. Otherwise take the smallest and largest D(S) over F. Each has a witness. Adding a compatible constraint can only move the bounds inward or leave them fixed. For arbitrary F this statement gives no shortcut for finding the witnesses.

* The old lower endpoint survives exactly when some allowed S includes everyone whose coefficient is positive.
* The old upper endpoint survives exactly when some allowed S excludes everyone whose coefficient is positive.
* A positive lower endpoint makes every permitted score positive. A negative upper endpoint makes every score negative. Both strict signs occur exactly when the lower endpoint is negative and the upper endpoint is positive. A zero endpoint is attained. An interior zero can be missing.

## A single total gives a direct calculation

Suppose we know that exactly q of the m distinct people carry the marker, with 0 ≤ q ≤ m. Assume no other restriction beyond linkage.

| Sharp endpoint | Calculation | All assignments attaining it |
| --- | --- | --- |
| Lower | Subtract the q largest contributions from B | Every marked person contributes at least as much as every clear person |
| Upper | Subtract the q smallest contributions from B | Every marked person contributes at most as much as every clear person |

**Why ranking works.** If a lower-bound candidate leaves a larger contributor clear and marks a smaller one, exchanging them lowers the score. Conversely, compare a ranked set with any other set of the same size. After removing their common members, the two remainders have equal size. Every contribution in the ranked remainder is at least as large as every contribution in the other. Reversing the ranking proves the upper bound. A tie at the cutoff lets more than one assignment attain an endpoint.

**When the answer is unique.** If q is zero or m, only one set qualifies. For an interior quota, 0 < q < m, the comparison has a single value exactly when all contributions are equal. A set attaining both ends must satisfy both rankings. Every marked contribution then equals every clear one. Since both groups exist, all contributions coincide. In that case the common score is B minus q times that contribution.

### A person in two incidents

The first incident has an observed marked selection and two alternatives A and B. The second has an observed unmarked selection and alternatives A and C. Both events have weight 1/2. The starting excess is 1/3. A contributes 1/3 across two appearances, while B and C each contribute 1/6.

* With one marked person the excess is **0 or +1/6**. Marking A gives zero. Marking B or C gives +1/6.
* With two marked people it is **−1/6 or 0**. Marking B and C gives zero.
* With exactly one marked alternative **in each incident**, the allowed sets are A alone or B and C together. Both yield zero, although even the number of distinct marked people is uncertain.
* Requiring all three to be marked as well leaves no assignment. A false zero here would confuse contradictory records with an identified tie.

### A record with no direct weight can settle the comparison

Return to the distinct alternatives in the opening example. Give the first event all the weight. The second alternative B now has coefficient zero. With no constraints, finding B's flag leaves the full range from 0 to 1/2. If exactly one of the two alternatives is marked, B's flag determines A's. Either answer removes **1/2 of width**. The formula c(p) for the value of a reveal requires the remaining flags to be free.

## What the proofs and enumeration establish

The [registration](https://github.com/weklund/mimetic-lab/commit/857fdb44870ac1de42869ed0540b3de7f84c1a47) preceded the [proof](https://github.com/weklund/mimetic-lab/commit/46d3839f77630fff5b41dccb46b29827d1023fa5), [checker](https://github.com/weklund/mimetic-lab/commit/72bb6e5d6ba10bb76cf2c421bbabaf34031394bd) and [archive](https://github.com/weklund/mimetic-lab/commit/03d23dbb29667940d1c36d041bcaeabac00231ac). All six theorem claims passed the pinned build and [13 axiom checks](../../lean/SackTheorem/ConnectedComparisonAxiomAudit.lean).

| Claim | Result | Lean declarations |
| --- | --- | --- |
| L919 | proved-in-lean | `regroup` |
| L920 | proved-in-lean | `feasible_iff`, `nested`, `directions` |
| L921 | proved-in-lean | `old_endpoints`, `free`, `survival`, `linked_bounds` |
| L922 | proved-in-lean | `reveal` |
| L923 | proved-in-lean | `optimizers`, `quota_bounds`, `linked_quota` |
| L924 | proved-in-lean | `point` |

For the [exact checks](../m6i/verdicts.csv) we compared direct counts of flags in each roster with the coefficients calculated from memberships. Each linked assignment uses one bit per person. The unlinked benchmark uses one bit per appearance. We compared all optimizers, including ties.

| Claim | Status | Errors | Details |
| --- | --- | ---: | --- |
| L925 | reproduced | 0 | - |
| L926 | reproduced | 0 | - |
| L927 | reproduced | 0 | - |
| L928 | reproduced | 0 | - |
| L929 | reproduced | 0 | - |

### Linkage

The [grid](../m6i/linkage.csv) covers 21,780 artificial cases, 279,900 linked assignments and 153,360 single-flag reveals. Each case fixes the labeled memberships, known event counts and weights. **Linkage removed at least one possible score in 7,328 cases. None lost an endpoint.**

| People | Cases | Assignments | Reveals | Cases losing values | Errors |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 180 | 180 | 0 | 0 | 0 |
| 1 | 540 | 1080 | 1080 | 108 | 0 |
| 2 | 1620 | 6480 | 6480 | 476 | 0 |
| 3 | 4860 | 38880 | 29160 | 1596 | 0 |
| 4 | 14580 | 233280 | 116640 | 5148 | 0 |

### Quotas

For each case, add every quota from zero through m. Among [98,460 combinations](../m6i/quotas.csv), 75,816 had strictly narrower bounds. In 23,216 the unrestricted scores allowed both signs and the quota removed at least one sign. This includes cases retaining zero. Point counts cases with exactly one score.

| m | q | Cases | Narrower | Point | Lost ability to take both signs | Errors |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 180 | 0 | 180 | 0 | 0 |
| 1 | 0 | 540 | 396 | 540 | 50 | 0 |
| 1 | 1 | 540 | 396 | 540 | 50 | 0 |
| 2 | 0 | 1620 | 1260 | 1620 | 326 | 0 |
| 2 | 1 | 1620 | 1116 | 868 | 230 | 0 |
| 2 | 2 | 1620 | 1260 | 1620 | 326 | 0 |
| 3 | 0 | 4860 | 3852 | 4860 | 1278 | 0 |
| 3 | 1 | 4860 | 3636 | 1716 | 942 | 0 |
| 3 | 2 | 4860 | 3636 | 1716 | 942 | 0 |
| 3 | 3 | 4860 | 3852 | 4860 | 1278 | 0 |
| 4 | 0 | 14580 | 11628 | 14580 | 4202 | 0 |
| 4 | 1 | 14580 | 11340 | 4004 | 3426 | 0 |
| 4 | 2 | 14580 | 10476 | 4004 | 2538 | 0 |
| 4 | 3 | 14580 | 11340 | 4004 | 3426 | 0 |
| 4 | 4 | 14580 | 11628 | 14580 | 4202 | 0 |

**Descriptive breakdown after registration.** The 59,692 single-score cases include 43,380 endpoint quotas, counting m = 0 once. Among 55,080 interior cases, 16,312 had a single score. Of those, 11,232 already had zero width before the quota. That leaves **5,080** in which an interior quota turned an uncertain score into a unique one. To recover the already fixed count, subtract the number narrowed at q = 0 from the case count for each m and multiply by its number of interior quotas. These frequencies depend on the artificial grid, which deliberately includes zero weights.

### Arbitrary restrictions

For the three-person example we considered [every family](../m6i/families.csv) of the eight marked sets. Of the 256 families, only the empty one is infeasible. Each original endpoint survived in 128 families. We checked 1,016 deletions of a single assignment that left at least one assignment.

| Assignments permitted | Families | Infeasible | Lower survives | Upper survives | Deletions | Errors |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| 1 | 8 | 0 | 1 | 1 | 0 | 0 |
| 2 | 28 | 0 | 7 | 7 | 56 | 0 |
| 3 | 56 | 0 | 21 | 21 | 168 | 0 |
| 4 | 70 | 0 | 35 | 35 | 280 | 0 |
| 5 | 56 | 0 | 35 | 35 | 280 | 0 |
| 6 | 28 | 0 | 21 | 21 | 168 | 0 |
| 7 | 8 | 0 | 7 | 7 | 56 | 0 |
| 8 | 1 | 0 | 1 | 1 | 8 | 0 |

### All example witnesses

In the [archive](../m6i/examples.csv), each space-separated entry is one assignment. AB means A and B are marked together. A dash denotes the empty marked set, a valid assignment. Blank numerical cells indicate incompatible restrictions. The last six rows use weights (1,0).

| Case | Permitted marked sets | Lower | Upper | Width |
| --- | --- | ---: | ---: | ---: |
| overlap free | - A B C AB AC BC ABC | -1/3 | 1/3 | 2/3 |
| overlap q=0 | - | 1/3 | 1/3 | 0 |
| overlap q=1 | A B C | 0 | 1/6 | 1/6 |
| overlap q=2 | AB AC BC | -1/6 | 0 | 1/6 |
| overlap q=3 | ABC | -1/3 | -1/3 | 0 |
| one per event | A BC | 0 | 0 | 0 |
| one per event and q=3 | infeasible |  |  |  |
| L906 | - A B AB | -1/4 | 1/4 | 1/2 |
| L906 linked | - A | -1/4 | 1/4 | 1/2 |
| L906 distinct q=1 | A B | 0 | 0 | 0 |
| zero weight free | - A B AB | 0 | 1/2 | 1/2 |
| zero weight free B=0 | - A | 0 | 1/2 | 1/2 |
| zero weight free B=1 | B AB | 0 | 1/2 | 1/2 |
| zero weight q=1 | A B | 0 | 1/2 | 1/2 |
| zero weight q=1 B=0 | A | 0 | 0 | 0 |
| zero weight q=1 B=1 | B | 1/2 | 1/2 | 0 |

## Implication for the behavioral research

A repeated name is useful only to the extent that the identity and the pre-selection marker really are stable. Before inspecting outcomes, document roster sizes, which people can be linked, how already observed flags propagate, and whether totals count people or appearances. Check whether those facts can coexist. A global quota, a count in each incident and a known individual flag have different consequences.

The result concerns a descriptive comparison. It does not distinguish vulnerability, misconduct, coercion or weak support as causes. Uncertain matches, changing markers and unknown sizes need separate treatment. No candidate outcomes were opened. Both [M6g quarantines](../m6g/evidence.md#reading-boundary) remain in force. G5 and L774 are unchanged, and the single M6 empirical test remains available.

## Supplementary analyses after review

[Grok's suggestion](https://github.com/weklund/mimetic-lab/pull/110#pullrequestreview-6537880339) prompted two checks outside the registration. We repeated the overlap example with weights (1,0) and (0,0). The original equal-weight row is the baseline. The [replay](../m6i/supplement.py) checks each of the 255 nonempty families against L921. The empty family remains infeasible. The last column counts families in which requiring all people marked for the lower bound or all clear for the upper bound gets at least one decision wrong.

| w₁ | w₂ | Feasible | Lower survives | Upper survives | Both survive | Errors from requiring everyone |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1/2 | 1/2 | 255 | 128 | 128 | 64 | 0 |
| 1 | 0 | 255 | 192 | 192 | 144 | 112 |
| 0 | 0 | 255 | 255 | 255 | 255 | 191 |

**Only the first event counts.** A and B each contribute 1/3. C contributes zero. Allow only AB marked together or C marked alone. Neither the all-marked nor the all-clear assignment is available, yet the first gives 0 and the second gives 2/3. Both original endpoints survive.

**Both weights are zero.** Every feasible assignment has score zero. The two endpoints coincide, so both survive in every nonempty family. This boundary case checks the implementation of positive coefficients. It has no behavioral interpretation.

All [supplementary counts](../m6i/zero-weights.csv) agreed with the theorem. The five registered archives and all decisions remain unchanged.
