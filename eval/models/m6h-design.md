# M6h · The Missing Comparison Group

[Milestone 49](https://github.com/weklund/mimetic-lab/milestone/49) · [P1](minimal-model-v0.md#8-differential-predictions) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after #108](https://github.com/weklund/mimetic-lab/tree/bce7c00fae1268080d455c25ac042c1eddefff97)

## Registration

Publish this design and L909 through L918 before implementing proofs or running checks. [L906 and the supplementary calculations in M6g](m6g.md#supplementary-analyses-after-review) already motivated the known-size formula and two small examples. The algebra and fixtures here record predictions based on those examples. This is a static mathematical milestone with no candidate data access, human subjects, random draws, parameter fitting or change to the two M6g quarantines. M6 remains unused.

## Quantity and conditions

In each of finitely many events one person was selected. All events under consideration and their selected people are observed. We study the excess of a binary marker among those selected relative to **everyone eligible, including the selected person**. No model of who selects whom is required. The marker must be defined before selection. This descriptive contrast conditions on the event and cannot establish a causal effect of the marker.

Within an event, use the following integer counts.

* y is the selected person's known flag, either 0 or 1.
* r ≥ 1 counts people with observed flags, including that person. k is their marked count. Require y ≤ k and k − y ≤ r − 1.
* Between a and M additional eligible people have unknown flags, with 0 ≤ a ≤ M. Permit every integer hidden size d in that range and every marked count x from 0 through d. Every such count can be filled by marking x slots. Known total n is the special case a = M = n − r.
* The event score is y − (k+x)/(r+d). Sum these scores with fixed nonnegative real weights w. A mean uses weights summing to one. The theorems also cover zero weights and unnormalized sums. Weights cannot change with a completion.
* Completions are unrestricted across events. This is a joint feasibility condition. It needs no probabilistic independence. Linked identities, common quotas or logical constraints can make some joint choices impossible.

## Questions and proposed results

1. **How far could the comparison move?** For finite caps, define L as the sum of w[y − (k+M)/(r+M)] and U as the sum of w[y − k/(r+M)]. Seek a universal bound and simultaneous witnesses at each end, the exact width, the point-identification criterion and the three strict sign tests. Do not infer that every intermediate real number or even zero can occur.
2. **What if we cannot bound the number eligible?** Remove the upper cap entirely in every event, retain d ≥ a and permit only finite completions. Set Y = Σ wy and T = Σ w. Establish the greatest lower and least upper bounds by universal inequalities and feasible values within every positive tolerance. Distinguish limiting values from attainable ones. Events with zero weight must impose no restriction on attainment.
3. **What is one recovered record worth?** When n is fixed, compare an event with at least one missing flag to the same event after revealing one flag b. The count r increases by one, k increases by b and M decreases by one. Compute both endpoint changes and the exact gain in width. A smaller width need not settle the sign. Test weight choice, nonattainability of zero and a constraint that prevents simultaneous extremes.

## Registered statements

* L909. For any finite collection of events under the registered capped completion model, every weighted excess lies between L and U and both endpoints are attained, including when the hidden group size varies within its bounds.
* L910. The width U minus L is the sum of w times M/(r+M). It vanishes exactly when every event with positive weight has M equal to zero.
* L911. All feasible excesses are strictly positive exactly when L is positive, and all are strictly negative exactly when U is negative. Both strict signs occur exactly when L < 0 < U.
* L912. Without finite upper caps the infimum is Y minus T and the supremum is Y. The first is attained exactly when every positive-weight event has k = r, the second exactly when each has k = 0.
* L913. At fixed eligible total n, revealing one previously missing binary marker b raises the event's weighted lower endpoint by w(1-b)/n and lowers its weighted upper endpoint by wb/n. The width drops by w/n.
* L914. For all registered ordered pairs of small events and weights, enumeration matches the capped bounds, width, point identification and all three sign tests. Every registered fixed-size one-marker reveal matches both endpoint changes.
* L915. The L906 completions reproduce the original four excesses. The unequal-size example admits both signs with bounds -2/15 and 7/30 but has no exact zero completion.
* L916. In the complete unequal-roster fixture, equal event weights give 1/20, roster-size weights give -1/7 and the unweighted selected share minus the pooled eligible share gives 1/14.
* L917. When exactly one of the two hidden alternatives in L906 must be marked, every admissible excess is zero, strictly inside both unrestricted extrema.
* L918. For every registered common multiplier t, the constructed lower and upper witnesses lie within T/(1+t) of the uncapped limits on the small-event grid. In the mixed observed fixture both endpoints remain strictly out of reach.

## Exact checks

Use Python 3.12, integer counts and rational arithmetic. Generate every r from 1 through 3, y in {0,1}, k from y through r−1+y, and 0 ≤ a ≤ M ≤ 3. Cross every ordered pair of events, allowing repeats, with weights (1/2,1/2), (1/3,2/3), (1,0) and (2,1). Derive possible scores directly from binary assignments to hidden slots at each allowed size. Equal scores may be collapsed. Compare the minima and maxima to the formulas and check width, zero width and each sign prediction against the attainable values. For every single event with a = M > 0, test both revealed bits with every distinct individual weight on that list.

Use (y,r,k,a,M) order below. Unless specified, paired fixtures use equal weights.

* L906 uses (1,1,1,1,1) and (0,1,0,1,1). Match the earlier CSV by hidden flags. The restricted case permits only x₁ + x₂ = 1.
* The unequal-size example uses (1,2,1,1,1) and (0,3,1,2,2). Check all six marked-count pairs including the presence or absence of zero.
* The complete example uses (1,2,1,0,0) and (0,5,2,0,0). Also weight both event terms by n divided by the sum of sizes, then separately compute the selected mean minus the pooled eligible proportion.
* For each small event ignore M, set d = a + tr, and test all-marked and unmarked hidden groups at t in {0,1,2,10,100}. Check both approximation errors with each distinct individual weight. Include the mixed fixture y = 1, r = 2, k = 1, a = 0 and weight one.

## Evidence and decisions

Only a successful pinned Lean build of the universal results with explicit axiom guards earns proved-in-lean for L909 through L913. A finite check cannot establish a universal theorem. Leave unfinished proofs stated. For L914 through L918 require every registered equality and condition exactly. Reproduce on full agreement, refute a failed conjunction and leave an incomplete check stated. Archive the grid summaries, fixtures, margins to the limits and decisions. No selection on success. Log any discrepancy. Keep the registration and earlier results unchanged.

This work cannot determine who was actually eligible or how many were omitted. It does not certify an operational marker, a historical account or a mechanism behind a choice.
