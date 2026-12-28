# M6h · The Missing Comparison Group

[Milestone 49](https://github.com/weklund/mimetic-lab/milestone/49) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistration](m6h-design.md) · [Lean proofs](../../lean/SackTheorem/MissingComparison.lean) · [Exact replay](../m6h/README.md)

**How incomplete can a roster be before the comparison becomes uninformative?** Suppose 60% of selected people carry a marker. If the eligible share could be anywhere from 45% to 65%, the excess could be as low as −5 or as high as +15 percentage points. The first thing to find out is how far the missing records can move that eligible share.

The general result is simple. **At known event sizes, the width of the bounds is exactly the weighted share of missing flags.** If the sizes have upper limits, use the largest permitted size in each event. The observed flags determine where these bounds sit. A wide range can still settle direction, and a narrow one can still admit both signs.

All results concern a specified set of events and hypothetical completions. No candidate records were opened. Both [M6g quarantines](../m6g/evidence.md#reading-boundary) stand, L774 remains stated and M6 is unused.

## 1. Which conclusions survive every completion?

Take one event with a selected person and a binary marker defined before selection. Count that person among everyone eligible. Of the **r** people whose flags we know, **k** are marked. The selected person's flag is **y**. Among **d** additional people with missing flags, **x** are marked. Allow every integer size from **a** to **M**, and every x from zero to d. For known total size n, set a = M = n − r.

The event excess is the selected flag minus the fraction marked among all eligible people. Multiply both terms by the same fixed nonnegative event weight w, and sum over events. For a mean, take weights that sum to one. The original [P1 comparison](m6g.md) gives every event the same weight.

| Quantity | One event before weighting |
| --- | --- |
| Completed excess | y − (k + x)/(r + d) |
| Smallest possible excess | y − (k + M)/(r + M) |
| Largest possible excess | y − k/(r + M) |
| Width | M/(r + M) |

**Why both ends use M.** At a given size the maximum marked share has x = d. Adding another marked person can only increase that share or leave it unchanged. The minimum has x = 0, and adding another unmarked person can only decrease it or leave it unchanged. Taking the largest size therefore works at both ends. Changing the minimum size a may change which interior scores are possible.

Let L and U be the weighted sums of the lower and upper endpoints. With every combination of event completions allowed, the extreme choices are feasible simultaneously. This gives the smallest possible bounding interval. No random sampling or independence of probabilities enters the argument.

* **One value** is determined exactly when every event with positive weight has M = 0. The width is the sum of wM/(r + M).
* **Every completion is positive** exactly when L > 0. Every completion is negative exactly when U < 0. An endpoint of zero is reachable and defeats the corresponding strict conclusion.
* **Both signs occur** exactly when L < 0 < U. The possible values form a finite set. Zero can fall in a gap.

### Three ways the design matters

**Missing flags.** [L906](../m6g/completions.csv) observed one marked and one unmarked selection, each from a pair. The four possible excesses are +1/4, 0, 0 and −1/4. Now put the marked selection in a group of three with one of two observed people marked. Put the unmarked selection in a group of five with one of three observed people marked. The two missing counts are one and two. Equal event weights give (7 − 5x₁ − 3x₂)/30. The [six values](../m6h/completions.csv) in increasing order are −4, −1, 1, 2, 4 and 7 divided by 30. The bounds are **−2/15 and 7/30**. No integer completion yields zero.

**Shared constraints.** Return to L906 and require exactly one of the two unobserved people to be marked. Both remaining completions give zero. The unrestricted bounds still contain all permitted values, but neither endpoint is feasible. Linked records and known totals across events require checking which completions can coexist.

**Weight choice.** Even with every flag observed, take a marked selection in a group with one marked person out of two and an unmarked selection in a group with two out of five. The event excesses are +1/2 and −2/5.

| Equal events | Both terms weighted by group size | Equal selected mean minus pooled eligible share |
| ---: | ---: | ---: |
| 1/20 | -1/7 | 1/14 |

The [size-weighted comparison](../m6h/weights.csv) gives the larger event more influence on both sides. Pooling only the eligible people uses different weights on the two sides. If the sizes are unknown, weights proportional to the completed sizes would also vary with the completion. The fixed-weight theorem does not cover that rule.

## 2. What if no upper size is known?

Remove every cap, retaining finite completions and d ≥ a in each event. Let Y be the sum of wy and T the sum of w. Every completed excess lies between **Y − T and Y**. The first is the greatest lower bound, the second the least upper bound.

* Reaching Y − T requires every known person in every positive-weight event to be marked. This is sufficient by marking all hidden people.
* Reaching Y requires every such known person to be unmarked. This is sufficient by leaving all hidden people unmarked.
* With d = a + tr and either all or none of the hidden people marked, the distance to the corresponding limit is at most T/(1 + t). We can make it smaller than any positive tolerance with finite t.

For example, with one marked selection and one known unmarked alternative, the excess is strictly positive for every finite completion. It can approach zero arbitrarily closely. This is why the capped strict sign tests use **attained** endpoints. Applying those tests unchanged to limiting values would give the wrong answer here.

## 3. Which record should we recover?

At fixed size n and a nonnegative weight w, learning one more flag reduces the width by **w/n**. The Lean theorem `reveal` proves the algebraic identities for every real weight. Interpreting the two expressions as ordered lower and upper bounds uses w ≥ 0. An unmarked flag raises the lower endpoint by that amount. A marked flag lowers the upper endpoint by that amount. The other endpoint stays fixed.

In the unequal-size example, recovering the unknown flag in the group of three removes 1/6 of uncertainty. Recovering either missing flag in the group of five removes 1/10. At equal cost, start with the group of three to reduce width fastest. If that flag is clear, the lower endpoint rises from −2/15 to +1/30. If marked, the upper endpoint falls from 7/30 to +1/15 and both signs remain possible. Ranking by width reduction alone cannot promise a decision.

This calculation assumes the roster size and eligibility rule remain fixed. Discovering another person who might have been eligible poses a different question.

## Verification and decisions

[Registration commit](https://github.com/weklund/mimetic-lab/commit/83a6bfaaebd591aa681fb7ecd31a5d45e4c862b9) · [Proof](https://github.com/weklund/mimetic-lab/commit/d802c91535b71d88e7c40eaf2ca902269ce0e091) · [Checker](https://github.com/weklund/mimetic-lab/commit/2f03d3527fe20fddc09a0f5e625ef545952f224c) · [Archive](https://github.com/weklund/mimetic-lab/commit/04f46f9db0b6f6c41a143400bfb8a224b638e517)

The pinned Lean build and [axiom guards](../../lean/SackTheorem/MissingComparisonAxiomAudit.lean) verify the following [claim map](../../claims/claims.yaml) entries.

| Claim | Result | Lean declaration |
| --- | --- | --- |
| L909 | proved-in-lean | `sharp` |
| L910 | proved-in-lean | `width` |
| L911 | proved-in-lean | `signs` |
| L912 | proved-in-lean | `uncapped`, `approximate`, `limits` |
| L913 | proved-in-lean | `reveal` |

The [binary enumeration](../m6h/exact.py) constructs the attainable scores independently of the endpoint formulas for each of 120 events. Each row below crosses all ordered event pairs with one weight pair. Point counts can overlap with sign counts. Positive and negative each require unanimity across completions. Both excludes cases where the only other possibility is zero.

| w₁ | w₂ | Pairs | Point | Positive | Negative | Both | Both with no zero | Errors |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1/2 | 1/2 | 14400 | 144 | 3040 | 3040 | 5840 | 660 | 0 |
| 1/3 | 2/3 | 14400 | 144 | 3520 | 3520 | 4834 | 742 | 0 |
| 1 | 0 | 14400 | 1440 | 3600 | 3600 | 0 | 0 | 0 |
| 2 | 1 | 14400 | 144 | 3520 | 3520 | 4834 | 742 | 0 |

Of 57,600 [weighted pairs](../m6h/pairs.csv), 15,508 admit both signs. In 2,144 of those, zero is impossible. These counts describe the registered grid only. All 432 [reveals](../m6h/reveals.csv) agreed on both endpoint changes and the width reduction.

For [uncapped witnesses](../m6h/limits.csv), each row checks both errors for 120 events at six individual weights, retaining repeated entries when dropping M. The maximum absolute gap includes weight two. Each case is tested against its own w/(1 + t). The separate mixed example uses y = 1, r = 2, k = 1, a = 0 and w = 1.

| t | Grid cases | Max gap | Mixed lower gap | Mixed upper gap | Mixed tolerance | Errors |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 720 | 2 | 1/2 | 1/2 | 1 | 0 |
| 1 | 720 | 1 | 1/4 | 1/4 | 1/2 | 0 |
| 2 | 720 | 2/3 | 1/6 | 1/6 | 1/3 | 0 |
| 10 | 720 | 2/11 | 1/22 | 1/22 | 1/11 | 0 |
| 100 | 720 | 2/101 | 1/202 | 1/202 | 1/101 | 0 |

[Exact decisions](../m6h/verdicts.csv) cover the grid and reveals, earlier and unequal examples, weighting, the joint quota and approximation in order.

| Claim | Status |
| --- | --- |
| L914 | reproduced |
| L915 | reproduced |
| L916 | reproduced |
| L917 | reproduced |
| L918 | reproduced |

No registered check failed. The unequal-size example and L906 were already known from [M6g](m6g.md#supplementary-analyses-after-review). The fixed-size recovery example in section 3 illustrates the theorem after registration.

**Implication for P1.** Before looking at outcomes, document who could be selected, which flags were observable beforehand, how many alternatives could be missing and whether events impose joint constraints. Fix the weights. Even a direction that survives every completion would describe an association in these events. Distinguishing vulnerability from conduct, coercion or weak support still requires observations on which the rival accounts disagree.
