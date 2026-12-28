# M6i · The Connected Comparison Group

[Milestone 50](https://github.com/weklund/mimetic-lab/milestone/50) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [M6h](m6h.md) · [Base after #109](https://github.com/weklund/mimetic-lab/tree/848ab56cb252a1f20243f64e78393f97106b9023)

## Registration

Publish this plan and L919 through L929 as stated before formalizing the results or executing the enumeration. [L906](../m6g/completions.csv) and [L917](m6h.md#three-ways-the-design-matters) already supply the two-event quota example. We anticipate the formulas below. These are mathematical claims and exact artificial checks. No candidate outcomes, new source review, human tests, sampling, fitting or changes to the two M6g quarantines. M6 remains available.

## Model

In each observed event i, one selected person has a known pre-selection marker yᵢ in {0,1}. Among rᵢ ≥ 1 known flags, kᵢ are marked. Include the selected person, so yᵢ ≤ kᵢ ≤ rᵢ − 1 + yᵢ. Every event has a **fixed** eligible roster of size nᵢ = rᵢ + |Rᵢ|. Here Rᵢ is the set of people whose flags are hidden in event i. Use the fixed-size subcase of M6h. There is no target model or dynamic update.

There are m distinct hidden identities in a finite universe P. A person may be in several Rᵢ but appears at most once per event. Identity matches and the stability of the binary marker across appearances are assumptions. Propagate any known stable flag to all its appearances before forming these counts. The grid uses the union of the Rᵢ as P. The general algebra also permits explicitly included identities with no exposure. Do not count an unobserved person in a quota without specifying the population it describes.

Let S be the subset of P with the marker. Use fixed real event weights wᵢ ≥ 0. Normalization is optional. For every S compute

    D(S) = Σᵢ wᵢ [yᵢ − (kᵢ + |S ∩ Rᵢ|)/nᵢ]
    B    = Σᵢ wᵢ [yᵢ − kᵢ/nᵢ]
    c(p) = Σᵢ with p in Rᵢ of wᵢ/nᵢ.

B is the score with every hidden flag clear. A joint restriction is a family F of permitted S. An empty family is infeasible and gets no numerical interval. For nonempty F, sharp means every permitted score lies between the endpoints and some permitted assignment realizes each endpoint. The set of scores can have gaps. A quota q constrains |S|, counting **people once** across all events. A local count constrains |S ∩ Rᵢ| separately. Ranking by c is proposed only for a single quota on distinct people with no further constraints.

## Questions

1. When do linked records change the attainable scores while preserving the extreme values from M6h? What does resolving a shared flag buy without other restrictions?
2. Which restrictions remove an old endpoint? Under an exact quota, can we construct the two sharp extremes, characterize all optimal assignments and decide when every completion agrees?
3. Can additional information about other people make a flag informative even when its direct contribution is zero?

For any nonempty family with endpoints L and U, the strict sign tests mean every value is positive iff L > 0, every value is negative iff U < 0, and both signs occur iff L < 0 < U. Ranking for the lower endpoint means every marked person's coefficient is at least every clear person's coefficient. Reverse this inequality for the upper endpoint. An endpoint survives when it is still attainable. Equality of endpoints identifies the comparison even if the underlying assignment is ambiguous.

## Registered statements

* L919. For fixed rosters the weighted excess for a marked identity set S is B minus the sum of c over S. Each c is nonnegative and sums w/n over that person's appearances.
* L920. Every nonempty finite family of permitted assignments has attained sharp bounds. Restricting to a nonempty subfamily can only raise the lower bound and lower the upper bound. The endpoints decide strict positivity, strict negativity and the possibility of both signs.
* L921. Linking repeated unknown flags alone preserves both fixed-size M6h endpoints. Under additional restrictions the lower endpoint survives exactly when some permitted assignment marks every positive-coefficient person. The upper survives exactly when some permitted assignment marks none of them.
* L922. With linkage alone, revealing person p as clear raises the lower bound by c(p) and leaves the upper fixed. Revealing p as marked lowers the upper by c(p) and leaves the lower fixed. Either reveal reduces width by c(p).
* L923. For exactly q marked identities with 0 <= q <= m, the lower endpoint subtracts the q largest coefficients from B and the upper subtracts the q smallest. An assignment attains an endpoint exactly when it has the corresponding ranking, allowing ties.
* L924. The exact-quota bounds agree exactly when q is zero, q equals m or all person coefficients are equal. This includes empty rosters, ties and zero weights.
* L925. On every registered grid case, the direct and regrouped scores agree assignment by assignment. Linkage preserves both unrestricted endpoints, and each free reveal changes the endpoints and width as in L922.
* L926. At every registered quota, enumeration agrees with both ranked endpoints, the full sets of optimizers, the three strict sign tests and the point-identification criterion.
* L927. Every nonempty family in the registered overlap example satisfies the endpoint survival, sign and nesting tests. The empty family yields infeasibility. The two local quotas give exactly two assignments of score zero and are incompatible with a global quota of three.
* L928. The unlinked L906 pair reproduces the four archived values. Linking its two alternatives as one person removes zero and keeps both extremes. With distinct people the quota of one gives only zero.
* L929. In the registered distinct-person example with weights (1,0) and quota one, revealing the zero-coefficient person's flag removes 1/2 of width for either bit. Without the quota it removes zero.

## Exact enumeration

Use Python 3.12 with integers and rational arithmetic. Generate scores from explicit binary flags and direct roster counts separately from the coefficient formulas. Exact integer scaling is permitted. No tolerances, seeds or draws.

* **Grid.** Two labeled events. Take every m from 0 through 4 and each of the three membership choices for each labeled hidden person (first event alone, second alone or both). Independently in each event take r in {1,2}, y in {0,1} and every integer k from y through r−1+y. Use the five ordered weight pairs (1/2,1/2), (1/3,2/3), (1,0), (2,1) and (0,0).
* **Free and linked.** Enumerate all independent binary slot assignments before linkage and all 2ᵐ distinct-person assignments after linkage. Retain the set of attainable values in each case. Compare extrema, direct and regrouped scores, each free person reveal for both bits and all quotas q = 0 through m. For quotas compare ranked sums, all minimizing and maximizing sets including ties, signs and point identification. Count linked cases losing attainable values and quota cases where width is strictly smaller or where both signs were possible before the quota and are no longer both possible. These are descriptive summaries. We make no prevalence prediction.
* **Joint families.** Use (y,r,k) = (1,1,1) and (0,1,0), equal event weights and hidden sets {A,B} and {A,C}. Enumerate all 256 families of the eight possible marked sets. Check direct extrema against the subset sums of c, the two endpoint survival criteria, signs and every deletion of one assignment leaving a nonempty family. Also impose exactly one hidden marker in each event, first alone and then together with |S| = 3. Record incompatible constraints separately. In the overlap example also report the actual assignments and endpoints under each global quota by itself.
* **Earlier example.** Use the same observed triples with hidden sets {A} and {B} and equal weights. Compare against L906 by individual flags. Then use {A} and {A} for the linked case. Return to the distinct pair for quota one. With weights (1,0), pin B clear and marked in turn, with and without the quota. Record the before and after endpoints and widths.

## Decisions and limits

For L919 through L924 require a pinned Lean build with explicit axiom guards. A missing proof stays stated. For L925 through L929 require every registered check for a claim to pass exactly for reproduced. A counterexample refutes the conjunction. Leave an incomplete check stated. Archive summaries, explicit examples, any failures and individual decisions. Keep earlier claims and this design unchanged. The exact checks cannot establish the universal results.

Unknown roster sizes, uncertain identity matches, changing markers and completion-dependent weights are outside this model. The bounds describe selection relative to stipulated eligible alternatives. They cannot identify motive or determine whether a marker represents vulnerability in any population.
