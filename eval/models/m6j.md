# M6j · The Uncertain Identity

[Milestone 51](https://github.com/weklund/mimetic-lab/milestone/51) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistration](m6j-design.md) · [Exact replay](../m6j/README.md) · [Witnesses](../m6j/witnesses.json)

**An accurate count can make a mistaken match look conclusive.** In one artificial case, the actual excess of a marker among selected people is −1/9. An analyst who links two different people and learns the correct total gets a single possible answer of +1/9. The records look consistent. Every completion under that link has the wrong sign.

Across the registered grid, a missed link had a different consequence. It could erase a strict conclusion while preserving the true score. A mistaken link and a genuine change in a person's marker could produce exactly the same observed flags. In those cases the flags alone could not tell us which assumption failed.

## 1. What can go wrong with a false match?

Consider two incidents. In the first, a marked person was selected from three people. Call the alternatives A and B. In the second, an unmarked person was selected from two people. Call the alternative C. The events receive weights 1/3 and 2/3. We compare the selected person's flag with the marked share of **everyone eligible**, including that person, and sum the two weighted differences.

The analyst has no individual alternative flags. The report says A and C are the same person and assumes the marker is stable. A separate reliable count says exactly one of the three alternative appearances was marked.

| Assignment | A | B | C | Weighted excess |
| --- | ---: | ---: | ---: | ---: |
| Actual flags | 0 | 0 | 1 | −1/9 |
| Only assignment consistent with the reported match and total | 0 | 1 | 0 | +1/9 |

If A and C must agree, marking either would require two marked appearances when only one is allowed. This forces both clear and B marked. Under the actual flags the first incident contributes +2/9 and the second −1/3. Under the forced assignment the contributions are +1/9 and zero. Allowing one link to be wrong restores both signs. See [L940 Q1 induced](../m6j/witnesses.json).

### What changed when the total was disclosed?

Each row compares the **same cases** before and after disclosing the true total. A reversal requires every score permitted by the report to have the strict opposite sign from the actual score. A contradiction means no assignment fits. It has no numerical estimate.

| Question | Paired cases | Reversals before | Became contradictions | New reversals | Reversals after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 21696 | 158 | 154 | 4 | 8 |
| Q3 | 10848 | 158 | 154 | 4 | 8 |

In Q1, 154 of 158 reversals turned into detectable inconsistencies. Four persisted and four arose in previously feasible cases that had allowed other directions. Adding an accurate constraint can only remove possibilities. Once all remaining scores are strictly wrong, an additional constraint can expose the conflict by removing every remaining assignment. It cannot bring back the discarded truth. The [paired counts](../m6j/totals.csv) illustrate why a drop in wrong answers must be read alongside the number of contradictory records.

[Q3 below](#3-what-if-the-marker-changes) repeats the discordant Q1 observations under a different explanation. The two rows are paired evidence about the same ambiguity and should never be added as independent replications.

## 2. What if a genuine connection is missed?

Removing an equality between flags leaves every previously allowed assignment available. In all 10,848 Q2 cases per mode the actual score remained possible. With individual observations alone, 4,520 intervals widened and 1,034 lost a strict direction. With the total supplied, 896 widened and 312 lost a strict direction.

For example, consider two events of equal weight with one alternative each. The first selection is clear and the second marked. We observe that the second alternative is clear. If the alternatives are the same person with a stable marker, the first must also be clear. The excess is +1/4. Miss the link and the first flag may be marked, admitting zero as well as +1/4.

**Knowing a link might be missing** changes nothing if the unaltered matching is still permitted. Adding a link only eliminates assignments, so the union includes nothing new. **Knowing one is missing** lets us discard the unaltered matching. Even without learning which link it is, requiring one legal addition narrowed 2,120 intervals without totals and 640 with totals. All actual scores remained possible under this correction because the generator guarantees one omission in Q2.

## 3. What if the marker changes?

A person can be linked correctly and have different flags in the two incidents. We generated exactly one such change in Q3. The stability analysis rejects the true flag vector in every case. Another vector can still yield the same score.

Consider two explanations for disagreement across a single reported pair.

* The two appearances belong to different people. Remove that link and enforce stability on the remaining links.
* The two appearances belong to the same person whose marker changed. Keep the link and allow that pair to disagree.

### Why the two corrections agree

**L938 follows from the definitions for any reported matching.** Let R be the reported links and E the set of flag vectors consistent with the observed evidence. For a vector x, let C(x) be the links in R whose endpoints disagree. A deletion set D restores stability exactly when it contains every link in C(x). Therefore

    {x in E with at most one disagreement}
      = union over D ⊆ R with |D| ≤ 1 of {x in E stable on R minus D}.

If a deletion works, there was at most one disagreement. Conversely, delete precisely the disagreeing links if their count is zero or one. This argument only needs the same evidence set on both sides. Applying the same score function preserves equality. The identity would need a fresh argument if a correction changed how evidence or the score was defined.

**The pairing also follows by construction.** Drop the unique changed edge from a Q3 truth to obtain a stable Q1 truth. Reporting that edge as a false match recreates the same record. In reverse, interpret the one discordant false edge as a genuine link with a changed marker. These operations undo each other while preserving the observed flags, totals and score. The finite checks verify that the two implementations respect the identity and the pairing. The counts supply no independent evidence for either explanation.

| Discordant Q1 cases | Q3 cases | Only in Q1 | Only in Q3 |
| ---: | ---: | ---: | ---: |
| 10848 | 10848 | 0 | 0 |

Each [counterpart](../m6j/counterparts.csv) includes both disclosure modes. Q1 has twice as many cases because it also includes false matches whose actual flags agree. Those extra cases retain the actual vector and score. The paired discordant cases account for the equal score-loss and reversal counts. Width changes can differ because Q1 compares with the **correct matching** and Q3 compares with a family allowing **any one change**. This is equivalence of feasible records under these assumptions. The study assigns no probabilities to the rival explanations.

## Exact results

[Design commit](https://github.com/weklund/mimetic-lab/commit/ff81bce4030264b35bd1755a15bbd57914974d9f) · [Checker](https://github.com/weklund/mimetic-lab/commit/e331e0a725fc8aaf3c3b8b025b262f366fbc46d7) · [Archive](https://github.com/weklund/mimetic-lab/commit/dac0531c18e613477332a06a4a34188a6a40b332)

Each of two fixed events has one observed selection and one or two alternatives. We enumerated every partial one-to-one matching across events, every allowed single error or change, every consistent actual flag vector, every mask of observed alternative positions, all four selection pairs and three weight pairs. The two modes give **43,392 paired cases and 86,784 evaluations**. They are labeled stress cases. Their frequencies depend on the grid and cannot estimate real error rates.

The [model](../m6j/model.py) generates stable assignments from one flag per person and checks them against direct filtering of binary appearance vectors. The analyst sees the reported links and evidence. The true matching and error location enter the evaluation only. Each appearance enters its own event's eligible denominator. The total counts marked alternative appearances, so it remains a fixed measurement even if we revise a link. A count of distinct people would require different assumptions.

### Reported stability versus the reference

**Flags** uses only the flags visible under each mask. **Total** adds the accurate appearance count. Flag loss counts every excluded actual vector, including contradictions. Narrower and wider compare the width under reported stability with the reference width for that question. Score loss partitions into three disjoint outcomes. Empty means contradictory. Outside means a feasible interval misses the score. Gap means the score lies strictly inside the interval but no permitted assignment yields it. Reversals are a subset of outside. Width and strict direction comparisons require nonempty reports.

| Question | Mode | Cases | Empty | Flag loss | Outside | Gap | Narrower | Wider | Reversals | Lost direction |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q1 | flags | 21696 | 2712 | 10848 | 3336 | 1312 | 9040 | 0 | 158 | 0 |
| Q1 | total | 21696 | 7968 | 10848 | 896 | 0 | 2336 | 0 | 8 | 0 |
| Q2 | flags | 10848 | 0 | 0 | 0 | 0 | 0 | 4520 | 0 | 1034 |
| Q2 | total | 10848 | 0 | 0 | 0 | 0 | 0 | 896 | 0 | 312 |
| Q3 | flags | 10848 | 2712 | 10848 | 3336 | 1312 | 4904 | 0 | 158 | 0 |
| Q3 | total | 10848 | 7968 | 10848 | 896 | 0 | 1440 | 0 | 8 | 0 |

[Full counts](../m6j/outcomes.csv). Q1 and Q3 both exclude 10,848 true flag vectors per mode. With flags alone, 2,712 + 3,336 + 1,312 = 7,360 of these also lose the actual score. In the other 3,488 cases a different vector yields that same score. Agreement on a number alone cannot verify an identity match.

### Corrections available without seeing the true error

[Repairs](../m6j/repairs.csv) take the union of assignments over the indicated possibilities before scoring them. Optional means at most one. Covered counts actual scores in that union. Recovered counts previously contradictory reports that now have a feasible assignment. Width changes compare with the nonempty reported interval. Strict means all corrected scores have the same strict sign.

| Question | Mode | Correction | Cases | Covered | Recovered | Wider | Narrower | Strict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q1 | flags | optional deletion | 21696 | 21696 | 2712 | 10128 | 0 | 9626 |
| Q1 | total | optional deletion | 21696 | 21696 | 7968 | 2336 | 0 | 16374 |
| Q2 | flags | optional addition | 10848 | 10848 | 0 | 0 | 0 | 4934 |
| Q2 | flags | required addition | 10848 | 10848 | 0 | 0 | 2120 | 5452 |
| Q2 | total | optional addition | 10848 | 10848 | 0 | 0 | 0 | 8168 |
| Q2 | total | required addition | 10848 | 10848 | 0 | 0 | 640 | 8432 |
| Q3 | flags | optional change | 10848 | 10848 | 2712 | 4904 | 0 | 4868 |
| Q3 | total | optional change | 10848 | 10848 | 7968 | 1440 | 0 | 8206 |

Coverage follows from including the generating explanation in each correction. This is a check on the implementation and assumptions. The cost of protecting against a false link or switch is visible in the wider intervals.

### Boundary checks

With no flags or total, all clear and all marked remain available. Endpoints survive even when an interior value disappears. In [L906](../m6g/completions.csv), opposite hidden flags make zero possible. A false equality removes zero and retains −1/4 and +1/4. Missing a genuine equality admits zero again. Both cases match the [M6i examples](../m6i/examples.csv).

Full means every alternative flag is visible. An incorrect stability constraint on unequal flags is then detectable. In this table changed endpoints counts disagreement with the reference, including an empty report in place of the reference singleton.

| Question | Evidence | Cases | Empty | Actual score retained | Changed endpoints | Reversals |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | full flags | 1584 | 792 | 792 | 792 | 0 |
| Q1 | full total | 1584 | 792 | 792 | 792 | 0 |
| Q1 | none | 1584 | 0 | 1376 | 0 | 0 |
| Q2 | full flags | 792 | 0 | 792 | 0 | 0 |
| Q2 | full total | 792 | 0 | 792 | 0 | 0 |
| Q2 | none | 792 | 0 | 792 | 0 | 0 |
| Q3 | full flags | 792 | 792 | 0 | 792 | 0 |
| Q3 | full total | 792 | 792 | 0 | 792 | 0 |
| Q3 | none | 792 | 0 | 584 | 0 | 0 |

### Registered decisions

All twelve [finite predictions](../m6j/verdicts.csv) reproduced. L930 through L932 concern false matches, L933 through L935 missed links and L936 through L938 changes and their ambiguity. L939 through L941 cover the controls, paired totals and earlier example. The [witness archive](../m6j/witnesses.json) records the first example for each of 21 required conditions. The results are exact over the [specified grid](m6j-design.md), with no new universal Lean claim.

| Claim | Status | Errors |
| --- | --- | ---: |
| L930 | reproduced | 0 |
| L931 | reproduced | 0 |
| L932 | reproduced | 0 |
| L933 | reproduced | 0 |
| L934 | reproduced | 0 |
| L935 | reproduced | 0 |
| L936 | reproduced | 0 |
| L937 | reproduced | 0 |
| L938 | reproduced | 0 |
| L939 | reproduced | 0 |
| L940 | reproduced | 0 |
| L941 | reproduced | 0 |

## Consequence for a behavioral study

Verify links independently and record when each marker was observed. Preserve individual appearances so a reviewer can distinguish a matching assumption from an observed flag. Report contradictions, attainable scores and sensitivity to a disputed link or change before interpreting a direction. If different people and a changing marker both explain the records, a verified identifier or a dated independent observation could separate them.

The link to Girard’s G5 is provisional motivation. Identity errors and marker changes are measurement assumptions introduced by the lab. These results assume correct observed flags, accurate totals, fixed rosters and one isolated problem. They say nothing about which mechanism drives selection. Candidate outcomes stayed closed. Both [M6g quarantines](../m6g/evidence.md#reading-boundary) stand. G5, L774 and the single M6 empirical test are unchanged.
