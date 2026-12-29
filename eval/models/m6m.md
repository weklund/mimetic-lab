# M6m · The Separation Theorem

[Registration](m6m-design.md) · [Milestone 54](https://github.com/weklund/mimetic-lab/milestone/54) · [Proofs](../../lean/SackTheorem/Separation.lean) · [Axiom checks](../../lean/SackTheorem/SeparationAxiomAudit.lean) · [Exact replay](../m6m/README.md)

**When missing flags can vary freely, two rules that cannot agree always disagree in a predictable direction about someone.** We can name the person and the direction before filling a single gap. On a roster of seven the best guaranteed difference can be as small as 1/42. Knowing the number of people marked can change the answer completely.

[M6l predicted an exception](m6l.md#the-failed-forecast) on rosters of two through four. **L959 had to fail.** If two rules can never agree, one must require a mark for someone the other excludes. Otherwise both could mark exactly the people required by either rule. The rule excluding that person gives them zero unless it marks nobody. In that case it gives them 1/n, and the first rule must give them more. If the first rule could mark everyone, both rules could produce the same uniform distribution.

The [registration commit](https://github.com/weklund/mimetic-lab/commit/fd02011b53cc8e3feeaa2688147541c03cbd2e9b) disclosed the earlier checks through six, the proposed margin and a three-person quota example. It preceded this Lean implementation and checker. Seven is the new largest size. The proofs cover arbitrary finite nonempty rosters under the stated assumptions.

## A three-person example

Suppose exactly one of Ada, Ben and Cy will be selected. Each rule marks people using a different cue. It selects uniformly among those marked. An empty list means uniform choice from everyone. Here 1 means marked, 0 means clear and ? means either value is possible.

| Rule | Ada | Ben | Cy | Possible probabilities for Ada |
| --- | --- | --- | --- | --- |
| A | 1 | 0 | ? | 1 or 1/2 |
| B | 0 | ? | ? | 0 or 1/3 |

Ada’s probability under A exceeds her probability under B by at least **1/6** (16⅔ percentage points), whatever the missing flags are. That difference occurs when A marks Ada and Cy and B marks nobody. No other person can improve the guarantee. For Ben, compare A marking Ada alone with B marking Cy alone. For Cy, compare A marking Ada alone with B marking Ben alone. Each comparison gives the person in question zero probability on both sides.

The guarantee concerns a distribution over a single choice. If Ada is chosen, both rules can explain the observation.

## 1. When does separation give a direction?

**L962 · proved in Lean.** A completion is any marked set between the required and allowed sets, inclusive. Independence here means every such completion is feasible and the two columns can be completed separately. There is no probability model for the hidden bits.

Two columns are **separated** if no complete probability vector from one equals any vector from the other. A **direction** fixes a person and a side whose probability is strictly higher for every pair of completions. A direction rules out equality of the vectors.

For the converse, suppose the columns separate. There must be a person required by one column and forbidden by the other. Otherwise the union of both required sets would complete both columns. Call the person p, and put the column that requires p first.

* When the second set is nonempty, it gives p zero. The first gives p at least 1/n.
* When the second set is empty, p gets 1/n. The first cannot mark everyone because that would give exactly the same uniform distribution. It therefore gives p at least 1/(n−1).

Both cases favor the same person on the same side. On a singleton all laws coincide. Neither separation nor a strict direction is possible.

A conflict by itself is insufficient. For example, 1?? and 0?? permit 111 and 000, which give the same uniform law. Lean's `probability` verifies nonnegativity and normalization, `fallback` identifies the two uniform cases, and `separation_iff` gives the equivalence.

## 2. How small can the guarantee be?

**L963 · proved in Lean.** For n ≥ 2, the smaller guarantee from the two cases is

    1/(n−1) − 1/n = 1/[n(n−1)].

To see why no larger universal guarantee works, fix distinct p and q. Rule A requires p and excludes q. Rule B excludes p. Leave every other flag free. If B marks anyone the rules differ at p. If B marks nobody they differ at q. Thus this pair separates.

1. For p, complete A with everyone except q and B with nobody. The difference is exactly the bound.
2. For any other person i on a roster of at least three, let A mark only p and B only a third person distinct from p and i. Both give i zero.
3. For two people, let A mark p alone and B nobody. Each absolute difference is 1/2.

We used **one pair of partial columns** throughout. The completions can depend on the proposed person. These completions rule out a larger guarantee for every person in either orientation. Lean's `guaranteed_gap` gives the lower bound and `sharp` proves attainment even after optimizing the choice of person and side.

## 3. What breaks under a quota?

**L964 · proved in Lean.** Suppose B is known clear and A has exactly k marks, with all sets of that size allowed. For 0 < k < n, every completion of A excludes someone and thus differs from uniform. But for every person i we can include i and give them 1/k > 1/n, or exclude i and give them 0 < 1/n. The person witnessing disagreement can change with the completion. No person has a fixed direction. See `quota_reversals` and `quota_counterexample`.

For three people and one mark, A permits the three point masses. Each differs from (1/3, 1/3, 1/3). Averaging those three possibilities equally would recover uniform choice. That averaging would add a distribution over completions. The theorem compares the possible laws themselves.

This is one family of counterexamples. Other restrictions may preserve a direction. Both endpoint quotas, k = 0 and k = n, share the uniform law with B.

## Exact checks

The [checker](../m6m/exact.py) enumerates every completion of every column. It represents probabilities in units of 1/lcm(1,…,n), deduplicates whole vectors and tests intersection. Independently it computes the largest guaranteed signed gap, allowing zero when neither side has a strict advantage.

    g = max over people i of max(0, min A(i) − max B(i), min B(i) − max A(i))

Each minimum and maximum ranges over that column's completions. [Direct fraction tests](../m6m/test_m6m.py) also compare every pair of completions through size four and the fixed construction through seven.

### Separation and direction

**L965 · reproduced.** Across 5,380,839 ordered pairs, 4,382,910 separated and every one had a fixed direction. Every field in the [M6l counts](../m6l/pairs.csv) matched for sizes two through four.

There are nine ordered flag pairs per person. Seven avoid a forced conflict, giving 7ⁿ compatible pairs. For incompatible columns the only shared law can come from one permitting all marks and the other permitting none. For one orientation there are four local possibilities and three without a forced conflict. That adds 4ⁿ − 3ⁿ pairs. The reverse orientation adds the same number without overlap. This gives the predicted shared count **7ⁿ + 2(4ⁿ − 3ⁿ)**.

[Pair counts](../m6m/pairs.csv) include identical columns. Law errors compare intersection with the compatibility or shared-uniform criterion. Direction errors count either kind of disagreement between separation and a positive gap.

| n | Pairs | Shared | Separated | Directional | Separated without direction | Predicted shared | Law errors | Direction errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 9 | 9 | 0 | 0 | 0 | 9 | 0 | 0 |
| 2 | 81 | 63 | 18 | 18 | 0 | 63 | 0 | 0 |
| 3 | 729 | 417 | 312 | 312 | 0 | 417 | 0 | 0 |
| 4 | 6561 | 2751 | 3810 | 3810 | 0 | 2751 | 0 | 0 |
| 5 | 59049 | 18369 | 40680 | 40680 | 0 | 18369 | 0 | 0 |
| 6 | 531441 | 124383 | 407058 | 407058 | 0 | 124383 | 0 | 0 |
| 7 | 4782969 | 851937 | 3931032 | 3931032 | 0 | 851937 | 0 | 0 |

### Minimum margins

**L966 · reproduced.** The singleton has no separated pair and no positive minimum. Frequency counts ordered separated pairs at the minimum. The construction uses 10 followed by unknowns against 0 followed by unknowns. The last two columns show the first minimum found in enumeration order (0, 1, ?). See [witnesses](../m6m/margins.csv) and the [complete frequency distribution](../m6m/gaps.csv), including zero.

| n | Minimum | Frequency | Predicted | Construction | First A | First B |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 1/2 | 16 | 1/2 | 1/2 | 00 | 01 |
| 3 | 1/6 | 48 | 1/6 | 1/6 | 00? | 011 |
| 4 | 1/12 | 480 | 1/12 | 1/12 | 000? | 0111 |
| 5 | 1/20 | 3200 | 1/20 | 1/20 | 0000? | 01111 |
| 6 | 1/30 | 18000 | 1/30 | 1/30 | 00000? | 011111 |
| 7 | 1/42 | 92512 | 1/42 | 1/42 | 000000? | 0111111 |

### Quotas

**L967 · reproduced.** All 21 interior quotas gave separation and both signs for every person. All 12 endpoint cases shared the uniform law. In the [quota table](../m6m/quotas.csv), shared counts common laws with the all-clear rule. Both signs counts people whose probability can fall on either side of 1/n.

| n | k | Subsets | Shared | Both signs |
| --- | --- | --- | --- | --- |
| 2 | 0 | 1 | 1 | 0 |
| 2 | 1 | 2 | 0 | 2 |
| 2 | 2 | 1 | 1 | 0 |
| 3 | 0 | 1 | 1 | 0 |
| 3 | 1 | 3 | 0 | 3 |
| 3 | 2 | 3 | 0 | 3 |
| 3 | 3 | 1 | 1 | 0 |
| 4 | 0 | 1 | 1 | 0 |
| 4 | 1 | 4 | 0 | 4 |
| 4 | 2 | 6 | 0 | 4 |
| 4 | 3 | 4 | 0 | 4 |
| 4 | 4 | 1 | 1 | 0 |
| 5 | 0 | 1 | 1 | 0 |
| 5 | 1 | 5 | 0 | 5 |
| 5 | 2 | 10 | 0 | 5 |
| 5 | 3 | 10 | 0 | 5 |
| 5 | 4 | 5 | 0 | 5 |
| 5 | 5 | 1 | 1 | 0 |
| 6 | 0 | 1 | 1 | 0 |
| 6 | 1 | 6 | 0 | 6 |
| 6 | 2 | 15 | 0 | 6 |
| 6 | 3 | 20 | 0 | 6 |
| 6 | 4 | 15 | 0 | 6 |
| 6 | 5 | 6 | 0 | 6 |
| 6 | 6 | 1 | 1 | 0 |
| 7 | 0 | 1 | 1 | 0 |
| 7 | 1 | 7 | 0 | 7 |
| 7 | 2 | 21 | 0 | 7 |
| 7 | 3 | 35 | 0 | 7 |
| 7 | 4 | 35 | 0 | 7 |
| 7 | 5 | 21 | 0 | 7 |
| 7 | 6 | 7 | 0 | 7 |
| 7 | 7 | 1 | 1 | 0 |

### Decisions

[Finite verdicts](../m6m/verdicts.csv) are scored separately from the three Lean proofs. The [15 axiom guards](../../lean/SackTheorem/SeparationAxiomAudit.lean) check dependencies on the standard axioms of propositional extensionality, classical choice and quotient soundness. Python checks the tables and references. The Lean build checks the proofs.

| Claim | Status | First failure |
| --- | --- | --- |
| L965 | reproduced | - |
| L966 | reproduced | - |
| L967 | reproduced | - |

## What this changes for P1

Before predicting a higher chance for a particular person, record which missing flags can vary together. If the only information is independent known and unknown bits, checking for any common law suffices. If a register fixes a total, check each person's admissible range directly. Separation alone can then overstate what the records predict.

The gap can shrink quickly as the roster grows. It gives no assurance of adequate power, no unique explanation of a single choice and no evidence about real motives. No candidate data entered this analysis. **P1 remains suspended.** The two M6g and two M6l quarantines remain in force, G5 stays open for interpretation, L774 remains stated and the single M6 empirical test is unused.
