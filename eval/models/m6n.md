# M6n · From Separation to a Test

[Registration](m6n-design.md) · [Milestone 55](https://github.com/weklund/mimetic-lab/milestone/55) · [Proofs](../../lean/SackTheorem/ChoiceTest.lean) · [Axiom checks](../../lean/SackTheorem/ChoiceTestAxiomAudit.lean) · [Replay and screening tool](../m6n/README.md)

**Two rules can disagree in every fully specified case and still produce the same observed frequencies.** Suppose one rule always picks the only marked person and the other chooses uniformly among three people. In each complete case the first rule assigns probability one to someone. Across cases, if each person is the marked one a third of the time, both rules give exactly the same observed distribution.

This example from [M6m](m6m.md#3-what-breaks-under-a-quota) is a reason to check which predictions survive missing information **before opening outcomes**. In this model, one accurate check of any named person's mark suffices to distinguish the quota rule from uniform choice. In other designs even all available checks can fail.

## What the observer knows

Condition on one choice, a fixed, equally visible roster and the same recorded information. Each rule gives a finite set of possible distributions over names. Call each such distribution a law. A marked set means uniform choice among its members. With no marks the full roster is eligible for uniform choice. The general score result allows any finite sets of laws.

M6m asked whether two rules share a law under any pair of completions. We now allow the unknown records behind similar cases to vary in frequency. Each explanation may use its own weights. All nonnegative weights summing to one are possible. This is a new assumption. Known common frequencies, a stable hidden state across several choices, repeated observations and unequal visibility would require separate analysis.

For a score fixed in advance, ask whether even the lowest expected score under A exceeds the highest under B. Negate the score if the other orientation works. A strict difference is a directional prediction across comparable cases. One observed name need not reveal the rule. Study power, statistical error rates and a person's motive are separate questions.

## 1. Can a group succeed where every person fails?

**L968 and L969 · proved in Lean.** Give a named person one point and everyone else zero. The expected score is that person's probability. Extend one point to a whole group and the expectation is its selection probability. Numerical scores allow other weights. Both extensions make a strict difference.

### A group suffices

A can be certain of person 0 or certain of person 1. B can be certain of 2 or certain of 3. For any individual, both rules have a completion giving that person zero. Yet the group {0,1} receives probability one under A and zero under B. The group is fixed without seeing a choice.

### Only a numerical score works

| Rule | First possible support | Second possible support | Expected score in either case |
| --- | --- | --- | --- |
| A | {2} | {1,3} | 2 |
| B | {1} | {0,2} | 1 |

Give people 0, 1, 2 and 3 those respective numbers as scores. The average of 1 and 3 is 2. The average of 0 and 2 is 1. Every allowed mixture keeps that difference.

A group favoring A must include 2 and exclude 1 because of the two singleton supports. It then receives at most half under A's second support and at least half under B's. Strict ordering fails. A group favoring B would give a complementary group favoring A. Thus no group works. These numbers illustrate the mathematics. An application would need independently justified weights.

## 2. When does every score fail?

**L970 · proved in Lean.** The convex hull of a family is the set of all its weighted averages. A strict numerical score exists **exactly when the two convex hulls are disjoint**.

* If every pure pair has strictly ordered expected scores, averaging preserves that ordering. A shared mixture would have to score strictly above itself.
* If the hulls are disjoint, the standard separation theorem for compact convex sets supplies a linear functional with a gap between them. Evaluating it on each unit vector gives one score per person. Its value on a law is the expected score. This turns a geometric criterion into a prediction about observations.

The Lean proof uses Mathlib's [convex hull compactness](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/Mathlib/Analysis/Convex/Topology.lean) and [geometric Hahn–Banach separation](https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/Mathlib/Analysis/LocallyConvex/Separation.lean). The contribution here is the formal link to this observation model and its verification decisions. An overlap means that **some** allowed mixtures agree. Other mixtures may be distinguishable.

### Exact comparison of law families

**L973 and L974 · reproduced.** On each roster enumerate all one- and two-law families built from distinct nonempty supports. Include self-pairs and both orders. In 15,221 comparisons, 11,604 pairs shared no pure law. Of those, **940 still admitted the same mixture**. These are counts on a constructed grid and carry no population weights.

[Counts](../m6n/families.csv) classify each pair once. Person includes any successful individual. Group requires a group and no individual. Score requires a numerical score and no group. Mixed means a common mixture with no common pure law. Shared means a common pure law. Certified counts verified results agreeing with the independent intersection check.

| People | Laws | Families | Pairs | Person | Group | Score | Mixed | Shared | Certified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 1 |
| 2 | 3 | 6 | 36 | 10 | 0 | 0 | 2 | 24 | 36 |
| 3 | 7 | 28 | 784 | 360 | 0 | 24 | 78 | 322 | 784 |
| 4 | 15 | 120 | 14400 | 7966 | 1056 | 1248 | 860 | 3270 | 14400 |

In these [examples](../m6n/examples.csv), braces enclose a support, spaces separate alternatives and mixture weights follow that order. A dash means the field is unused. In the first row, mixing the two deterministic laws equally gives exactly the uniform law on two people.

| Kind | A | B | Score | Weights A | Weights B |
| --- | --- | --- | --- | --- | --- |
| mixed | {0,1} | {0} {1} | - | 1 | 1/2 1/2 |
| group | {0} {1} | {2} {3} | 1 1 0 0 | - | - |
| score | {2} {1,3} | {1} {0,2} | 0 1 2 3 | - | - |

The [archive](../m6n/certificates.csv) contains one exact witness per pair. For a positive result check the score against every pair of laws. For a negative result check that both weight vectors are probabilities and produce identical averages. The stored score may differ from the simplest working indicator. The checker also solves for intersections of the two segments in the square of mixing weights. The two calculations agreed throughout.

## 3. Which facts restore a distinction?

**L971 · proved in Lean.** A possible record specifies both rules' predictions and the answers to all available checks. Select a fixed set of checks before learning the answers. For each attainable answer pattern, keep the records consistent with that pattern. We may choose different scores for different patterns, always before observing the selection.

A set of records is ambiguous if the two families on it have a common mixture. A plan works exactly when **every ambiguous set contains at least two records that the plan distinguishes**. If an ambiguous set stays together, its matching mixtures remain possible. Conversely, a failed answer pattern is itself an ambiguous set on which all selected answers are constant. This equivalence applies to every budget and therefore to the minimum, including cases where no budget works.

### Two binary checks

**L975 · reproduced.** There are four possible records, in order 00, 01, 10, 11. For each record each rule gives the first of two people probability 0, 1/2 or 1. Across the 6,561 ordered pairs of assignments we examined all 26,244 plans, counting each assignment pair separately. Direct comparison of probability ranges, the certificate solver and the test of all 15 nonempty record subsets agreed.

[Plans](../m6n/plans.csv) name the zero-based bit positions checked. The empty plan is shown as a dash.

| Checked bits | Cases | Working |
| --- | --- | --- |
| - | 6561 | 62 |
| 0 | 6561 | 196 |
| 1 | 6561 | 196 |
| 0 1 | 6561 | 1296 |

[Minimum budgets](../m6n/budgets.csv) include the first assignment pair at each cost. Each digit gives **twice** the first person's probability at the corresponding record.

| Minimum | Cases | Example A | Example B |
| --- | --- | --- | --- |
| 0 | 62 | 0 0 0 0 | 1 1 1 1 |
| 1 | 260 | 0 0 0 1 | 1 1 2 2 |
| 2 | 974 | 0 0 0 1 | 1 1 1 0 |
| impossible | 5265 | 0 0 0 0 | 0 0 0 0 |

The 5,265 impossible cases have a simple explanation. If even one fully revealed record gives identical laws, that answer defeats any plan. At each record six of nine ordered pairs differ. Hence exactly 6⁴ = 1,296 cases can succeed upon full disclosure. The 974 cases needing both facts also show why a check with little value alone can matter in combination.

### A known number of marks

**L972 · proved in Lean.** Suppose exactly k people are marked and any such subset is possible, with 0 < k < n. Every person belongs to the same number of subsets. The equal mixture therefore assigns everyone 1/n, matching the all-clear rule. With no check the predictions overlap.

Before selection, verify any one person's status independently. If marked, that person's probability under the quota rule is 1/k, above 1/n. If clear, it is zero, below 1/n. In the second case reverse the orientation. **Exactly one truthful check is necessary and sufficient.** Keeping the same direction after either answer would be a different requirement.

**L976 · reproduced.** The [quota grid](../m6n/quotas.csv) includes all 1,788 plans and 10,383 attainable answers across sizes and quotas. Answers count cells separately for each plan. Working counts plans passing every answer. Singletons counts successful one-person checks. For all 21 interior quotas every nonempty plan worked. At the 12 endpoints both rules are uniform even after full disclosure.

| n | k | Records | Plans | Answers | Working | Singletons | Minimum |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 0 | 1 | 4 | 4 | 0 | 0 | impossible |
| 2 | 1 | 2 | 4 | 7 | 3 | 2 | 1 |
| 2 | 2 | 1 | 4 | 4 | 0 | 0 | impossible |
| 3 | 0 | 1 | 8 | 8 | 0 | 0 | impossible |
| 3 | 1 | 3 | 8 | 19 | 7 | 3 | 1 |
| 3 | 2 | 3 | 8 | 19 | 7 | 3 | 1 |
| 3 | 3 | 1 | 8 | 8 | 0 | 0 | impossible |
| 4 | 0 | 1 | 16 | 16 | 0 | 0 | impossible |
| 4 | 1 | 4 | 16 | 47 | 15 | 4 | 1 |
| 4 | 2 | 6 | 16 | 63 | 15 | 4 | 1 |
| 4 | 3 | 4 | 16 | 47 | 15 | 4 | 1 |
| 4 | 4 | 1 | 16 | 16 | 0 | 0 | impossible |
| 5 | 0 | 1 | 32 | 32 | 0 | 0 | impossible |
| 5 | 1 | 5 | 32 | 111 | 31 | 5 | 1 |
| 5 | 2 | 10 | 32 | 181 | 31 | 5 | 1 |
| 5 | 3 | 10 | 32 | 181 | 31 | 5 | 1 |
| 5 | 4 | 5 | 32 | 111 | 31 | 5 | 1 |
| 5 | 5 | 1 | 32 | 32 | 0 | 0 | impossible |
| 6 | 0 | 1 | 64 | 64 | 0 | 0 | impossible |
| 6 | 1 | 6 | 64 | 255 | 63 | 6 | 1 |
| 6 | 2 | 15 | 64 | 483 | 63 | 6 | 1 |
| 6 | 3 | 20 | 64 | 583 | 63 | 6 | 1 |
| 6 | 4 | 15 | 64 | 483 | 63 | 6 | 1 |
| 6 | 5 | 6 | 64 | 255 | 63 | 6 | 1 |
| 6 | 6 | 1 | 64 | 64 | 0 | 0 | impossible |
| 7 | 0 | 1 | 128 | 128 | 0 | 0 | impossible |
| 7 | 1 | 7 | 128 | 575 | 127 | 7 | 1 |
| 7 | 2 | 21 | 128 | 1233 | 127 | 7 | 1 |
| 7 | 3 | 35 | 128 | 1709 | 127 | 7 | 1 |
| 7 | 4 | 35 | 128 | 1709 | 127 | 7 | 1 |
| 7 | 5 | 21 | 128 | 1233 | 127 | 7 | 1 |
| 7 | 6 | 7 | 128 | 575 | 127 | 7 | 1 |
| 7 | 7 | 1 | 128 | 128 | 0 | 0 | impossible |

## Before opening outcomes

1. Fix the eligible roster, observation time, comparison, allowed completions and meaning of each flag. State whether the two rules can use different hidden-record frequencies.
2. List available independently verified facts. State which records each possible answer would leave. Check the roster and evidence source separately. A duplicate file does not supply independent verification.
3. Run the [screening procedure](../m6n/README.md#screen-an-artificial-design). For each answer, retain a strict score or two matching mixtures. A failed answer blocks a universal guarantee even if it seems unlikely.
4. For a working plan, specify each score and its direction before selection. For comparison across answers, center each score halfway between the highest expectation under B and lowest under A. That places the two expectations on opposite sides of zero for each answer. Review whether the scores have meaning and whether the smallest difference is measurable.
5. If checks can be wrong, exposure changes, or eligibility is incomplete, revisit the record universe and measurement model. This analysis assumes truthful answers at equal cost. Its minimum is conditional on that menu.

**P1 remains suspended.** This screen can reject an uninformative design. A passing screen cannot establish that suitable records exist or authorize an experiment. The [M6l decision](m6l.md#decisions) and the M6g and M6l quarantines stand. No candidate data or outcomes entered this work. G5 remains provisional, L959 refuted and L774 stated. The single M6 empirical test remains unused.

## Verification record

The [public registration](https://github.com/weklund/mimetic-lab/commit/f7c4aa265b8a6acb1380b429a93eed03cd647997) preceded the [proof and checker commit](https://github.com/weklund/mimetic-lab/commit/187e4c4d7ae5240a396d6cc7fff8af4345b03f2b) and [exact archives](https://github.com/weklund/mimetic-lab/commit/9a00f1531af39d11f4938f8f0220419b0439d7d6). Five Lean claims have [20 axiom guards](../../lean/SackTheorem/ChoiceTestAxiomAudit.lean). The independent Python implementation checks finite cases with rational arithmetic. There is no formal equivalence proof between implementations. The [four finite verdicts](../m6n/verdicts.csv) are separate from the proof decisions.

| Claim | Status | First failure |
| --- | --- | --- |
| L973 | reproduced | - |
| L974 | reproduced | - |
| L975 | reproduced | - |
| L976 | reproduced | - |
