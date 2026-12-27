# C3p · The Timing of Influence · Preregistration

[Milestone 34](https://github.com/weklund/mimetic-lab/milestone/34) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [C3o exploratory result](https://github.com/weklund/mimetic-lab/blob/ddfc3632bf82a306e580e69e39ee0a17540458db/eval/models/c3o.md#exploratory-analyses-of-public-history)

In C3o, matching age 4 reduced the late target balance gap more than matching age 3 in all eight connected convex comparisons. This was exploratory. The two pairs had different contents and we matched newest first. Publish this design and L558–L633 before implementing C3p. Publish implementation before full trials. Use fresh draws. No result below tests a claim about human motives or Girard. G4 and #66 remain open.

## Four questions

1. **Timing.** Does earlier exposure to the alternative increase its share of new ballots when each side gets two appearances? Can that lead reach the next voters when direct contributions cancel? Does the advantage reverse on the last display?
2. **Order.** In the original histories, is the incremental contribution of age 4 greater than age 3 under the original matching paths, with those two positions interchanged, on average over orders, and under every order?
3. **Amplification.** Which response rules turn an initial ballot advantage into more unanimous time for the alternative relative to the original after both pairs are gone? Measure early target balance and division separately. This definition tests transmission into a collective outcome. It does not compare magnitudes on different scales.
4. **Persistence.** Which effects survive in the late window, and which are within one percentage point? Distinguish a detectable direction from a shift of at least one point.

## Process and shared histories

Use the [C3o process and clock](c3o-design.md#process-and-clock) through tick 120. Twelve named votes form six pairs, one vote per group A and B. Each tick replaces the oldest pair simultaneously. The original is +1, the alternative −1 and a blank 0. Each voter reads one vote from each pair of ages 1, 2, 4 and 5. Route bits select the other group (1) or one's own (0). The connected routes 1100 and 0011 score separately. Include 0000 as a diagnostic in the correction.

Start with originals. Use both named voters separately. P assigns that voter reversals at 0, one of 6 or 12, one of 18 or 24, and 30. L assigns only the reversal at 30. Each window is uniform and independent. Use both ballots before overriding on positive ticks. Groups A and B have independent private signs matching +1 and −1 respectively with probability 2/3. Use sign U, diminishing W, linear R, convex V and threshold T as calibrated in C3m. Multiply the visible sum by 7/4 before the response, then add the private sign to give y. Draw +1, −1 or blank with weights 2^(y/2), 2^(−y/2), 2, using the first cumulative probability strictly above the draw.

At the end of tick 47 keep **every** world, including pairs of histories already identical. Use one clock and shared draws across branches. The direct swap and the matching experiment answer different questions.

## Direct swap and negative control

For each background P and L edit two whole pairs. In F put two alternative votes at age 4 (cast at 44) and two originals at age 3 (45). In S exchange the two pairs. Keep all four other pairs and the named positions. The two edited rosters have equal counts by group. Their totals may differ from the unedited history. Both probes impose uniform pairs, so their effects need not match the size of a natural difference.

| Update | F contributes directly | S contributes directly | Other sources |
| --- | --- | --- | --- |
| 48 | Alternative | Original | Same |
| 49 | Both, summing to zero | Both, summing to zero | The new pair from 48 may differ |
| 50 | Original | Alternative | The new pairs from 48 and 49 may differ |
| 51 onward | Neither | Neither | Differences can travel through intervening ballots |

Both sides appear twice across the updates. The audience turns over. Holding counts fixed leaves a difference in when and to whom the ballots appear. Do not interpret 50 as an isolated direct effect.

**L558.** In Lean, show that for any two pairs exchanged at ages 3 and 4, forcing identical published pairs across branches at 48 and 50 makes the entire roster identical at 51 and every subsequent step. The two forced pairs can differ from each other. Use a shared time-dependent response to the four visible pairs with no other state. Prove the symmetry required at 49 for additive input when the two older visible slots have the same routing. At 49 the exchanged pairs occupy ages 4 and 5. At 50 the only remaining difference after the override can be the outgoing sixth pair, so [L482](../../lean/SackTheorem/CrowdMemory.lean) applies. Require Lean build and axiom guards. The theorem covers a transition structure, not a verification of Python.

Replay both swaps separately with both new votes set to blanks at 48 and 50, continuing through 51. Require identical free pairs at 49 and identical complete rosters at 51 in every world. Verify the swap, totals and routed exposure counts. One failure invalidates the run. Controls do not enter the prediction count.

**Measurements.** Take F minus S. B48, B49 and B50 are the alternative share of the two new votes at each tick. E and L are target balance over 53–64 and 109–120 respectively, inclusive. Target balance equals half the difference between fractions of ticks with all twelve for the alternative and all twelve for the original. DE and DL are the corresponding divided fractions including any blank. Publish both unanimous rates, division, and per-tick counts through 120. The L field and L background are separate columns.

## All matching orders

Use the unedited P and L cut states. For a subset J of ages 1–5 let f(J) be expected late target balance given those pairs from P and the other pairs from L in the **same world**. Age 6 drops before contributing. Compute all 32 f values by integrating future inputs with the [five-pair transition law](../c3k/benchmark.py). Starting from L, add pairs from P in each of 120 orders. At the step adding age i let its contribution be f(J ∪ {i}) − f(J). Define **G** as contribution 4 minus contribution 3. Each order telescopes to f(all) − f(empty). Signed contributions can be negative.

Orders 12345 and 54321 recover the two C3o newest-first comparisons, with the P-to-L path read backward to preserve the sign. Interchanging 3 and 4 gives 12435 and 53421. Check those two sets, each order and the uniform average of G within each world (difference of Shapley values). Average the contributions over permutations, never the confidence limits. The same worlds underlie all orders. A positive mean does not imply uniform dominance. These comparisons hold the histories fixed and change how a difference is allocated. They do not isolate exposure timing or remove dependence on coupling.

## Predictions and decision rules

Each row assigns consecutive IDs in U, W, R, V, T order. V is the primary response because of C3o. Each prediction requires **both** connected routes and **both** voters. Each direct test also requires **both** backgrounds. Order sets require every listed order. A point is a percentage point. Positive means strictly greater than zero. Minimum and equivalence boundaries are inclusive.

| Claims | Field | Required region in points |
| --- | --- | --- |
| L559–563 | B48 | ≥ 1 |
| L564–568 | B49 | ≥ 1 |
| L569–573 | B50 | ≤ −1 |
| L574–578 | G, original orders | Positive |
| L579–583 | G, interchanged orders | Positive |
| L584–588 | G, uniform mean | Positive |
| L589–593 | G, all 120 orders | Positive |
| L594–598 | E | Positive |
| L599–603 | E | ≥ 1 |
| L604–608 | E | Within ±1 |
| L609–613 | DE | Within ±1 |
| L614–618 | L | Positive |
| L619–623 | L | ≥ 1 |
| L624–628 | L | Within ±1 |
| L629–633 | DL | Within ±1 |

Reproduce if every required interval lies inside the region. Refute if any required interval is disjoint. Otherwise keep stated. Use unrounded limits. A directional test can reproduce alongside equivalence. Failure to reproduce a minimum alone never establishes equivalence. For timing report all three ballots separately, using B48 as initial advantage and B49 as transmission. For amplification require B48 and the E minimum. For persistence of that effect require both and the L minimum. Report the two division tests separately and require both for similar division across windows. A conjunction is refuted by any refuted part, reproduced if every part reproduces and otherwise stated. Score no new claim from the diagnostics.

## Sample, precision and checks

Use Python 3.12 and the [pinned dependencies](../e2/requirements.txt). Use 64 blocks of 16,384 independent paired worlds (1,048,576 for order). Direct trials and controls use the first 32 blocks (524,288). PCG64 with SeedSequence([91340, b, s]) for zero-based block b and stream s. Use C3o's row-major float64 layout. Stream 0 gives 240 private draws per world, A then B by tick, below 2/3 matching the group. Streams 1 through 5 in UWRVT order give 240 ballot draws. Stream 6 gives four date draws in A then B and early then late window order, below 1/2 choosing the earlier date. Share dates and private signals between rules. No ballot draws at zero. No sample extension, clock change or discretionary exclusions.

Use [C3n's simultaneous empirical Bernstein bounds](c3n-design.md#sampling-and-uncertainty) over 5 × 3 × 2 × (2 × 7 + 120 + 1) = **4,050 interval slots**, conservatively counting all permutations even where contributions coincide. For sample variance s², range width w and h = log(4 × 4050 / 0.05), radius is

    sqrt(2 s² h / n) + 7 w h / (3 (n−1)).

Direct contrasts lie in [−1,1]. G and its within-world mean lie in [−2,2]. For order calculations round each conditional balance to the nearest millionth before taking differences, with ties to even. Use paired moments including covariance and widen both limits by 0.000002 plus 10⁻¹⁰ in fraction units to cover four rounding errors and numerical tolerance. This allowance is a numerical safeguard, not interval arithmetic. Check support and worst-case radius using s² ≤ w² n/(4(n−1)) before trials. The design targets sub-one-point worst-case precision, with no promise of resolving small order effects.

Archive cut states, seeds and clock, per-world direct outcomes, per-tick counts, path hashes, control evidence, all conditional moments needed to reconstruct order comparisons, all intervals and decisions. Replay each rule. Independently rebuild histories and controls by named voter, check the age assignments, per-world counts and hashes, and recompute both families of intervals and decisions. Validate the conditional law with a separate implementation. Also propagate from the initial roster over dates, prefixes, edits and future inputs for all 420 direct comparisons. Compare the unedited order endpoints integrated from the start with C3o. Check numerical results to 10⁻¹¹ absolute tolerance before rounding and replay discrete values exactly. Report discrepancies and any numerical predictions outside intervals without rescoring. Add corruption and boundary fixtures and run the full CI suite.
