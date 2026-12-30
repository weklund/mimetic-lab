# M6p · One, Many, or None

[Registration](m6p-design.md) · [Lean proof](../../lean/SackTheorem/ExclusionSets.lean) · [Replay](../m6p/README.md) · [Milestone 57](https://github.com/weklund/mimetic-lab/milestone/57)

**Counting only groups that exclude one person can reverse the ranking of who gets excluded most often.** Consider the ten artificial groups proposed before registration.

| Whom the group excludes | Groups |
| --- | ---: |
| Person 0 alone | 3 |
| Person 1 alone | 1 |
| People 1 and 2 together | 4 |
| Nobody | 2 |

Person 0 accounts for three of the four single exclusions. Across all ten opportunities, person 1 is excluded five times and person 0 three times. Both answers are correct. They answer different questions.

This matters for [M6o](m6o.md). A procedure that permits several exclusions requires decisions about what to count. In this model, merely counting how many people were excluded cannot tell three rival rules apart. Voluntary departures can also change the ranking, even after dividing by each person's opportunities to face a vote.

**Scope.** All examples, probabilities and counts below are mathematical inputs or consequences of specified rules. No new source was sought or opened. No human observations were used. We do not know whether an exclusion expresses blame, whether these rules describe people or how frequently any setting occurs.

## 1. When is the direction guaranteed?

Use the same three eligible positions 0, 1 and 2. Let **d** be single exclusions of 0 minus single exclusions of 1, **m** the number of two-person exclusions whose identities are unknown and **D** the difference in all their exclusion counts. The letter D here denotes a count difference. Later, the rule D denotes a coercive actor.

**L984 · proved in Lean.** The possible values of D are exactly the integers in

> **d − m ≤ D ≤ d + m.**

A pair {0,2} adds one, {1,2} subtracts one and {0,1} contributes zero. Excluding everyone or nobody also contributes zero. To reach any desired upward shift, put that many pairs in {0,2} and the rest in {0,1}. Use {1,2} for a downward shift. This construction attains both endpoints and fills every integer in between. It assumes each pair identity is feasible on each missing occasion. A known pair should be counted directly.

**L985 · proved in Lean.** Person 0 must lead exactly when d > m. Person 1 must lead exactly when d < −m. A tie is possible exactly when the absolute value of d is at most m. At equality the leader can be tied but cannot be overtaken. A strict reversal requires a nonzero singleton margin smaller in magnitude than m. These results hold at every sample size, including zero. The proof concerns counts, with no assumption about independent behavior.

### Exact check

**L986 reproduced.** We enumerated 125,970 complete histograms through twelve opportunities. The 18,564 distinct retained records all matched the interval, direction and tie criteria. A strict reversal first appears at three opportunities. Across this grid, 13,080 histograms reversed and 9,384 lost a nonzero lead to a tie. Each histogram is counted once. These proportions are not behavioral frequencies.

The eight entries in each witness are counts for ∅, {0}, {1}, {0,1}, {2}, {0,2}, {1,2}, {0,1,2} in that order.

| case | n | histogram | d | total |
| --- | --- | --- | --- | --- |
| first | 3 | 0 0 1 0 0 2 0 0 | -1 | 1 |
| announced | 10 | 2 3 1 0 0 0 4 0 | 2 | -2 |

Positive, negative and tied describe d. Reversals and lost leads count complete histograms. The last two columns count retained records, first all and then those with a guaranteed strict direction.

| n | complete | positive | negative | tied | reversals | lost_to_tie | retained | guaranteed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 0 |
| 1 | 8 | 1 | 1 | 6 | 0 | 0 | 6 | 2 |
| 2 | 36 | 7 | 7 | 22 | 0 | 2 | 21 | 8 |
| 3 | 120 | 29 | 29 | 62 | 2 | 8 | 56 | 24 |
| 4 | 330 | 91 | 91 | 148 | 10 | 26 | 126 | 56 |
| 5 | 792 | 239 | 239 | 314 | 36 | 64 | 252 | 116 |
| 6 | 1716 | 553 | 553 | 610 | 100 | 142 | 462 | 216 |
| 7 | 3432 | 1163 | 1163 | 1106 | 242 | 280 | 792 | 376 |
| 8 | 6435 | 2269 | 2269 | 1897 | 522 | 518 | 1287 | 616 |
| 9 | 11440 | 4166 | 4166 | 3108 | 1040 | 896 | 2002 | 966 |
| 10 | 19448 | 7274 | 7274 | 4900 | 1936 | 1484 | 3003 | 1456 |
| 11 | 31824 | 12174 | 12174 | 7476 | 3420 | 2352 | 4368 | 2128 |
| 12 | 50388 | 19650 | 19650 | 11088 | 5772 | 3612 | 6188 | 3024 |

The independent multiset check reconstructs these rows a second way. The Lean proof and the Python checks are separate implementations. We have no proof of equivalence between them.

## 2. Can a group reveal which rule it followed?

### A vote with no required number of targets

Under V, position 0 is conspicuously vulnerable. Under D, position 1 previously coerced others. Under W, position 2 broke a shared rule. Under A nobody has weak backing. These are the earlier artificial cues. A rule gives all its weight to its marked stayer, or equal weight to all stayers if none is marked. A voter casts an exclusion vote against another person i with probability **b + s rᵢ**, where b is the baseline, s the signal and rᵢ that person's weight. A person cannot vote on themselves.

The group excludes anyone receiving a strict majority of the other stayers' votes. Ties retain. With three stayers the two other voters must both favor exclusion. With two stayers a single vote suffices. Each voter can oppose several people. In independent mode a voter uses separate random thresholds for different people. In shared mode each voter uses a single threshold across all their votes. Voters remain independent of one another within either mode. The group chooses shared mode with probability h.

### What the observer can infer

**L987 reproduced.** At each of 27 positive-signal settings with no exits, all four distributions over the eight named sets differed. Person 0's probability of inclusion under V exceeded the largest of the three rival probabilities, so even a mixture of those rivals could not match it at those parameters. V, D and W simply relabel the favored person. Recording only the number excluded loses the distinction among them. At all nine zero-signal settings every rule agreed.

For example, with independent votes and b = s = 1/4, person 0 has inclusion probability 1/4 under V. The other two each have probability 1/16. Under A each has probability 1/9. The largest rival probability for person 0 is thus 1/9, a gap of 5/36. This comparison assumes equal knowledge of the roster, cues and parameters. It cannot identify a person's motive from one observed vote.

### The same risks can produce different concentrations

**L988 was refuted.** Sharing a threshold left every person's marginal risk and the mean number excluded unchanged. The two required votes about a particular person still come from independent voters. However, the chance of a single exclusion fell in 32 and **rose in four** of 36 comparisons of the two pure modes at positive signal.

For V with b = s = 1/2, person 0 is always excluded and the other two each face risk 1/4. The probability that both others are excluded is 1/16 with independent votes. With shared thresholds it is 1/8 because all three voters must draw below one half. This moves mass to both extremes.

| Mode | Exclude 0 alone | Exclude exactly two | Exclude all three | Mean number |
| --- | ---: | ---: | ---: | ---: |
| Independent | 9/16 | 3/8 | 1/16 | 3/2 |
| Shared within voter | 5/8 | 1/4 | 1/8 | 3/2 |

The probability of singling out person 0 rises by 1/16 without changing anyone's overall risk. Recording the whole set exposes a difference that marginal rates miss.

### When does the full set improve prediction?

**L989 was refuted.** Give each rule prior probability 1/4 and let the observer know the setting. For each observable result, guess the rule that gives it the largest probability. This gives exact expected accuracy for one opportunity. Retaining singleton names with a common symbol for every other outcome beat counts alone at all 27 positive-signal settings. The full set strictly improved on that compressed record at 26 and tied it at one.

At b = 1/8, s = 1/2 and h = 0, rule A was a best guess for every residual outcome, including the empty set and every multi-person set. Merging those outcomes therefore leaves the best guess unchanged. Both accuracies were 3825853/7962624, about 48.05%. This tie in accuracy does not mean equal distributions. [Pairwise distances](../m6p/distances.csv) and [accuracy by setting](../m6p/accuracy.csv) are separate diagnostics. We retained the residual symbol throughout. Dropping those groups altogether would change the denominator.

### Exploratory comparison of pairs of rules

Compared with retaining singleton names and a common residual symbol, keeping the full set increased the distance between rules in **159 of 162** comparisons and tied in three. These are six pairs at each of the 27 positive-signal settings with all three people present. We registered the [pairwise distances](../m6p/distances.csv) and counted the gains during review. Each comparison receives equal weight on this artificial grid.

Distance here means total variation, the largest difference in probability the two rules assign to any event. Combining empty and multiple exclusions into one symbol can hide differences that point in opposite directions. For example, at b = s = 1/2 and h = 1, the distance between V and A rose from 103/216 to 157/216 with the full set. That gain of 1/4 was the largest on the grid.

The three ties were V against A, D against A and W against A at the same setting where L989 failed. Even there, keeping the full set helped distinguish V, D and W from one another. A remained a best guess for every residual outcome when all four rules competed. The pairwise gains therefore leave **L989 refuted**.

## 3. Who was still eligible?

Each person independently leaves before voting with a probability chosen from 0, 1/4, 1/2, 3/4 and 1. Rates can differ by position. The surviving roster determines the weights and voting threshold. Fewer than two stayers means no ballot. A held ballot may still exclude nobody. Departures never count as exclusions except in the deliberate miscoding check.

### Two different comparisons

**L990 reproduced.** Hold the exit profile fixed across explanations. In 2,592 of 3,375 positive-signal settings, person 0 could face a vote with positive probability. V gave person 0 strictly greater unconditional exclusion risk than any mixture of the rivals in all 2,592. In the other 783, V and A had identical joint distributions of stayers and exclusions. When 0 is missing, the V rule falls back to uniform weights. When 0 is alone, nobody votes.

**L991 was refuted.** Now stay within V and compare people 0 and 1. Restrict attention to the 1,728 positive-signal settings where nobody leaves with certainty. Person 1 had greater overall exclusion risk in 357. Dividing each person's risk by the probability of facing a vote restored the expected lead in 306 of those cases. **All 51 remaining cases still favored person 1.** The two comparisons can coexist. V can raise person 0's risk relative to another rule while person 1 still faces greater risk within V.

### Why dividing by opportunity can fail

Take b = s = 1/8. Person 0 leaves half the time. People 1 and 2 always stay.

* When all three stay, person 0 needs two votes, each with probability 1/4. Their conditional risk is 1/16. Person 1 has risk 1/64.
* When person 0 leaves, V has no marked stayer. Person 1 needs just one vote, with probability 1/8 + (1/8)/2 = 3/16.
* Person 0's raw risk is 1/32. Dividing by their one-half probability of facing a vote gives 1/16. Person 1 always faces a vote and has risk (1/64 + 3/16)/2 = 13/128, larger than 1/16.

The two people face different mixes of two-person and three-person ballots. A count of opportunities alone loses that information. This example is a consequence of both the threshold change and the fallback rule.

### What a record of departures adds

**L992 reproduced.** Counting departures as exclusions turned a strict 0 lead into a strict 1 lead in 522 of the 1,728 settings with all exit rates below one. Recording both the stayer set and exclusion set never reduced the optimal four-rule accuracy. It strictly improved accuracy in 1,638 of 3,375 positive-signal settings. More detailed records permit an observer to ignore the extra information if it is unhelpful.

In this table, opportunity and positive gap concern person 0 across rules. Joint gain compares the two observation formats. The last four columns use only cases where all exit rates are below one. Their rankings compare people 0 and 1 within V.

| s | cases | opportunity | gap_positive | joint_gain | below_one | raw_negative | adjusted_nonpositive | mistaken_flip |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1/8 | 1125 | 864 | 864 | 567 | 576 | 168 | 45 | 213 |
| 1/4 | 1125 | 864 | 864 | 567 | 576 | 120 | 6 | 195 |
| 1/2 | 1125 | 864 | 864 | 504 | 576 | 69 | 0 | 114 |

**L993 was refuted.** Now let the exit profile vary separately under each explanation, limiting every rate to at most 1/2. We expected both successes and failures for the person 0 contrast. In **all 27** positive-signal settings the lowest V inclusion probability was below the highest rival probability. The gaps ranged from −67/288 to −5/144. [Exit profiles at the extrema](../m6p/uncertain.csv) are recorded separately. The failure concerns one directional statistic. Other observations, especially the stayer set, may still distinguish the rules. We have not shown equality of the full laws.

## Verdicts and decision

[Seven axiom guards](../../lean/SackTheorem/ExclusionSetsAxiomAudit.lean) cover L984 and L985. The eight finite decisions below require every registered clause. After the first run we clarified the failure label for L993 to identify the missing positive case. No calculated value or decision changed. A successful subclaim cannot rescue a failed conjunction.

| claim | status | first_failure |
| --- | --- | --- |
| L986 | reproduced | - |
| L987 | reproduced | - |
| L988 | refuted | b=1/2 s=1/2 V change=1/16 |
| L989 | refuted | b=1/8 s=1/2 h=0 sets=3825853/7962624 names=3825853/7962624 count=2356189/7962624 |
| L990 | reproduced | - |
| L991 | refuted | b=1/8 s=1/8 h=0 exits=1/2 0 0 |
| L992 | reproduced | - |
| L993 | refuted | no positive gap |

**Preserve the original roster, voluntary exits, who was eligible at the vote and the full set of exclusions.** Distinguish a group that never voted from one that voted to retain everyone. Decide before any observation whether the question concerns a sole target, inclusion in any target set, or the concentration of sanctions. If only the number of pairs survives, report the sharp interval. A future study needs a defensible interpretation of the ballot and a separate review of selection into eligibility.

### What one exclusion tells us about Girard

[G4](https://github.com/weklund/mimetic-lab/blob/f61a8d1fcaf781319d3be6ca86ecb0428b11afeb/claims/claims.yaml#L604) asks how hostility spreads and converges on one person. [G5](https://github.com/weklund/mimetic-lab/blob/f61a8d1fcaf781319d3be6ca86ecb0428b11afeb/claims/claims.yaml#L651) asks why that person is selected. In a three-person vote, excluding 0 alone means both other voters opposed 0. They could also have voted against each other. A single simultaneous ballot cannot establish imitation, agreement about blame or the path to a common target.

Keep ballots excluding nobody or several people in the denominator when measuring risk across ballots. They tell us about inclusion and concentration without identifying a sole victim. Whether a completed Girardian episode requires convergence on one victim remains a question for textual review. The ballot rule cannot settle it.

[M6l completed the Second Brain consultation](../m6l/evidence.md#g5-and-the-second-brain) and revisited the primary passages and interviews. A real offense can coexist with selective persecution. Independent human review of the passages and G5's wording about guilt remains open.

P1 remains suspended. All five quarantines stand. G5 is provisional, L774 stays stated and L959 stays refuted. The single empirical M6 test remains unused. No future source review or data collection is authorized by these results.

## Publication record

[GitHub repository activity](https://api.github.com/repos/weklund/mimetic-lab/activity?ref=refs%2Fheads%2Fcodex%2Fm6p-one-many-or-none) records separate public events on 29 December 2026. The times establish publication order. They cannot establish when private work began. The registered design remained byte-identical throughout.

| Time (UTC) | Public event | GitHub activity ID |
| --- | --- | --- |
| 23:31:55 | Branch created with the [preregistration](https://github.com/weklund/mimetic-lab/commit/595e482c4da46bebf93556527743655f44dda6dd) | 57447217535 |
| 23:32:50 | [Lean proof](https://github.com/weklund/mimetic-lab/commit/fef2f6febef10b3e2ec80fc64dac4c5301b0400c) pushed | 57447341485 |
| 23:34:41 | [Implementation](https://github.com/weklund/mimetic-lab/commit/3b74a942213cb392af47b86ce0ed1b94f0463cf6) pushed | 57447586168 |
| 23:35:20 | [First archives](https://github.com/weklund/mimetic-lab/commit/6d79525e5da4372077795a6638f8d5a75c88cc01) pushed | 57447671552 |
| 23:39:17 | [Report and L993 label clarification](https://github.com/weklund/mimetic-lab/commit/6df21544166ead2452b00c4573be96b4266d453d) pushed | 57448189078 |
