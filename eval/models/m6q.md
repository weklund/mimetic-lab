# M6q · Did Anyone Change Sides?

[Registration](m6q-design.md) · [Lean proof](../../lean/SackTheorem/VoteSwitches.lean) · [Replay](../m6q/README.md) · [Milestone 58](https://github.com/weklund/mimetic-lab/milestone/58)

**A vote to exclude someone can go from a tie to unanimity without a single person changing their vote.** It can also happen because every remaining voter switched. Consider the example proposed after [M6p](m6p.md). A, B, C and D vote about a fifth person. C and D leave. Both remaining voters support exclusion.

| First yes votes | Second yes votes | New supporters among A and B |
| --- | --- | ---: |
| A and B | A and B | 0 |
| A and C | A and B | 1 |
| C and D | A and B | 2 |

The two tallies, the identities of the people who left and the final votes are identical in all three histories. One extra number settles this case. **How many of A and B already supported exclusion?** Subtract that number from two.

We studied two complete binary ballots on one fixed target. The target cannot vote. The first ballot is advisory. A strict majority favors exclusion and ties retain. Unanimity means all eligible voters support that particular exclusion. We observed no human outcomes and opened no candidate sources. Every count below comes from a construction or an exhaustive grid. No probabilities of actual behavior follow.

## 1. Can departures alone produce agreement?

**L996 proved in Lean.** Suppose a of n voters initially support exclusion. After d departures and no arrivals, b of the remaining voters support it. A history with no vote changes exists exactly when

> **b ≤ a ≤ b + d.**

Exactly a − b of the original supporters could have left. The final tally must also be feasible on a positive remaining electorate. To reach a majority with the fewest departures, keep every supporter and remove dissenters. With at least one yes and at most half the votes initially yes, **n − 2a + 1** departures suffice and are necessary. Unanimity requires at least **n − a**. With no initial support, departures alone cannot create a majority. [Threshold checks](../m6q/thresholds.csv) include the zero case.

**L998 reproduced.** Among 170 distinct records that flipped from retention to exclusion with no entrants, 30 allowed an unchanged ballot for every continuing voter. Each of the 30 also allowed a gain. Of 90 flips ending in unanimity, 20 could occur with no vote changes. With a fixed electorate every flip required new support.

**L999 reproduced.** Excluding cases with just one final voter leaves 151 flips. In **133 of 151** at least one continuing voter must have joined. This exceeded half at each registered initial size from four through seven. The unit is one feasible combination of initial size, final size and both tallies. Each gets one count regardless of how many histories it represents.

The table includes unchanged rosters. *Unchanged* means zero switches are possible. *Forced* means at least one new yes is necessary. *Ambiguous* means several numbers of new yes votes are possible, even when some gain is forced. The last two columns apply the two-final-voter minimum.

| Initial voters | Flips | Unchanged | Forced | Ambiguous | End unanimous | Unanimous and unchanged possible | Eligible | Eligible forced |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| 2 | 4 | 1 | 3 | 1 | 4 | 1 | 2 | 2 |
| 3 | 8 | 1 | 7 | 3 | 6 | 1 | 6 | 6 |
| 4 | 18 | 4 | 14 | 10 | 12 | 3 | 15 | 13 |
| 5 | 27 | 4 | 23 | 16 | 15 | 3 | 24 | 22 |
| 6 | 48 | 10 | 38 | 33 | 24 | 6 | 44 | 37 |
| 7 | 64 | 10 | 54 | 45 | 28 | 6 | 60 | 53 |
| all | 170 | 30 | 140 | 108 | 90 | 20 | 151 | 133 |

## 2. How many votes changed?

Let c voters appear on both ballots. Another d leave and e arrive. The initial and final yes totals are a and b. Of the continuing voters, X supported exclusion first and Y supported it last. At most d initial and e final yes votes can come from outside this group. Consequently

| Support among continuing voters | Minimum | Maximum |
| --- | --- | --- |
| Before, X | L = max(0, a − d) | U = min(c, a) |
| After, Y | P = max(0, b − e) | Q = min(c, b) |

The [Lean development](../../lean/SackTheorem/VoteSwitches.lean) constructs nonnegative integer tables of votes. One cell counts people saying yes twice (K), one counts gains from no to yes (J), one counts losses from yes to no (R) and the last counts people saying no twice. Any such table can be assigned to named continuing voters by partitioning them into those four groups. The outside yes counts on each occasion can be assigned separately.

**L994 and L995 proved in Lean.** These endpoints are sharp for every feasible pair of tallies and roster overlap.

| Quantity | Minimum | Maximum |
| --- | --- | --- |
| New supporters J | max(0, P − U) | min(Q, c − L) |
| Lost supporters R | max(0, L − Q) | min(U, c − P) |
| All switches T = J + R | max(0, P − U, L − Q) | min(c, U + Q, 2c − L − P) |

For example, even if every initial yes voter remained and every entrant voted yes, a final tally **b > a + e** requires new support. The excess is exactly the guaranteed number of gains. Losses have the same interpretation with time reversed.

Every intermediate integer is possible for J considered alone and for R considered alone. For a proposed gain j choose Y = max(P, j), keep Y − j prior supporters and set X to the larger of L and the number kept. This fills the four cells for every j in the interval. The endpoints for different quantities need not come from the same history.

The least total change matches as many supporters as possible. The two support intervals overlap exactly when zero switches are feasible. For maximum change, use disjoint yes sets if their largest sizes sum to at most c. If their smallest sizes sum to at least c, let them cover the roster with the least possible overlap. Otherwise choose complementary sets so everybody changes.

**L997 reproduced.** We checked every pair of labeled binary ballots with one to seven voters per occasion and every possible overlap. A separate count using transition tables matched all multiplicities and bounds. The proof concerns integer tables. The finite checks separately compare those tables to labeled ballots. We have no machine-checked equivalence between the Lean and Python programs.

**L1000 reproduced.** At 91 roster records, some integer strictly between the total bounds was impossible. On this grid this happened precisely when both continuing margins were fixed and the bounds differed. For example, one yes out of two on both ballots with the same two voters allows zero or two changes. A single change is impossible. Holding X and Y fixed gives T = X + Y − 2K, so totals retain their parity. The complete gap classification is a finite result.

| Roster sizes and overlaps | Ballot pairs | Tables with tallies | Roster records | Gaps in T | Forced gains | Narrower J interval |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 189 | 415064 | 19663 | 5845 | 91 | 714 | 2099 |

## 3. What information resolves the ambiguity?

**L1001 refuted.** Without a cap on the identity pool, sizes and tallies alone allow completely separate electorates. They can never compel a gain among continuing voters. Revealing the overlap forced a gain for 714 records. However, it strictly narrowed the range of J in only **2,099 of 5,845** records (35.9%). The forecast required more than half. Some records already fixed J, for example when nobody voted yes at the end.

Each cell below counts observations that identify the indicated quantity exactly. The formats have different units. Tallies group all overlaps, rosters add c, anonymous tables include the transition cells, and linked records preserve individual votes. Relabeling a fixed pair of rosters cannot affect the attainable counts. Each overlap uses one canonical labeling. No rates across these rows should be interpreted as a gain in predictive accuracy.

| Format | Distinct observations | Gains J | Losses R | Total T | Both directions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tallies | 1225 | 441 | 441 | 98 | 98 |
| Rosters | 5845 | 2933 | 2933 | 2009 | 2009 |
| Anonymous | 19663 | 19663 | 19663 | 19663 | 19663 |
| Linked | 415064 | 415064 | 415064 | 415064 | 415064 |

**L1002 reproduced.** Anonymous transition counts recover the same number of gains and losses as linked ballots. Producing those counts requires correct linkage. Omitting names gives no guarantee against reidentification.

Even knowing X and Y can leave a majority flip ambiguous. A and B split the first vote. C joins and votes yes. The final count is two of three. The original pair might repeat their votes or exchange them. Either way X = Y = 1. The swap adds one gain and one loss. If the final vote is unanimously yes instead, Y = c, R = 0 and J = c − X.

**L1003 refuted.** We predicted two minimal combinations of extra counts. All **four** triples suffice on the full grid. The two overlooked combinations follow from X + Y = 2K + T. Given X, K and T we obtain R = X − K and J = T − R. Interchanging X and Y recovers the other direction. The relation explains why any three suffice. The [counterexamples](../m6q/witnesses.csv) show why fewer fields fail in general within this menu.

| Cases | All inclusion-minimal supplements to rosters and tallies |
| --- | --- |
| Entire grid or just strict majority flips | XYK, XYT, XKT, YKT |
| No entrants | XK, XT, KT |
| Unanimous final yes, with or without entrants | X, K, T individually |

[All 80 comparisons](../m6q/supplements.csv) cover five domains and 16 field subsets. Each of the 34 insufficient combinations has a witness with the same visible fields and different directional counts. An arbitrary alternative encoding or a direct report of J and R is outside this minimality claim.

## Decisions and limits

| Claim | Decision | First failed condition |
| --- | --- | --- |
| L997 | reproduced | - |
| L998 | reproduced | - |
| L999 | reproduced | - |
| L1000 | reproduced | - |
| L1001 | refuted | narrower=2099 of 5845 |
| L1002 | reproduced | - |
| L1003 | refuted | minimal XKT XYK XYT YKT |

**Before describing a crowd as gaining supporters, establish a strictly positive lower bound on J.** Preserve both eligible electorates, the same target and the two tallies. If exact changes matter, use verified transitions or a sufficient set of counts. When the last ballot is unanimously yes, the overlap and earlier support among continuers suffice.

[G4](https://github.com/weklund/mimetic-lab/blob/a8d40973a3a195fe9f749f28f0d7f27e35c1ec5b/claims/claims.yaml#L612) asks how hostility converges. The ballots can establish changing votes under the stated assumptions. They cannot tell us whether a change came from imitation, shared evidence, strategic coordination or a change in private belief. The fixed target leaves G5 selection untested. G4 and G5 remain open, L774 stays stated and L959 stays refuted. P1 remains suspended, the five quarantines stand and the single empirical test remains unused.

## Publication and verification

[GitHub activity](https://api.github.com/repos/weklund/mimetic-lab/activity?ref=refs%2Fheads%2Fcodex%2Fm6q-did-anyone-change-sides) records the sequence below on 30 December 2026. These events establish public order only. The opening example was known before registration.

| UTC | Event | Activity ID |
| --- | --- | --- |
| 13:47:19 | [Registration and stated claims](https://github.com/weklund/mimetic-lab/commit/a8d40973a3a195fe9f749f28f0d7f27e35c1ec5b) | 57563350765 |
| 13:48:39 | [Lean proofs and 13 axiom guards](https://github.com/weklund/mimetic-lab/commit/d5fabf10c9ed420c8c56fb49d3a87b73420c63d5) | 57563558029 |
| 13:50:42 | [Implementation](https://github.com/weklund/mimetic-lab/commit/c322c5ce99006c18d973090db1f4624f986fbb6b) | 57563878163 |
| 13:50:58 | [First archives](https://github.com/weklund/mimetic-lab/commit/598fde6545048fbe7a8b0dd98966e988c3d254a1) | 57563919178 |

The first archive wrote seven counts as True or False in the one-voter departure row. We converted those cells to 1 or 0. The other nine files were byte-identical, and no count or decision changed. The [independent archive check](../m6q/audit.py) reconstructs the possibilities from continuing support and intersection sizes. [Replay instructions](../m6q/README.md) include the test suite and pinned Lean build.
