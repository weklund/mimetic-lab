# C3h · The Spacing of Influence

[Milestone 26](https://github.com/weklund/mimetic-lab/milestone/26) · [Published preregistration](https://github.com/weklund/mimetic-lab/commit/53375ba4b53732e4ca63e86a1173410dc636ae09) · [Design](c3h-design.md) · [Claim map](../../claims/claims.yaml) · [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66)

**The average effect of moving the two middle displays closer together stayed within five percentage points for all five responses. The stronger claim that every pair stays within five points (L204) failed for convex response in both openings.** With the wider gap, the voting order divided the group into two halves that could never see each other's votes. With the narrower gap, each voter saw two votes from each half. The probability of reaching unanimity rose by 11.41 points with a single initial vote and 11.61 with a divided start.

![The four positions visible to voter 12 under both schedules, with convex unanimity rates and exploratory counts of opposing halves.](../c3h/spacing.svg)

## What was held fixed?

Each of twelve voters updates in turn for twenty rounds. The voter sees four current positions from four other people. A ballot names Alex, Casey or neither. The targets are external. A hit occurs when everyone names the same nonzero target at least once by update 240. Voting continues after a hit. The primary opening has one vote for Alex. The split opening has five votes per side and two blanks.

[C3g](c3g.md) matched mean age in one comparison but still moved the first and last displays. Here the motivating comparison takes a post shown at ages **1, 3, 8, 9** and moves the middle appearances to ages **1, 5, 6, 9**. The inner gap falls from five turns to one. The endpoints, mean age of 5.25, count of four displays, total panel weight of seven and one shared post on adjacent turns stay fixed. The comparison met the five-point equivalence criterion for every rule in both openings.

We enumerated [all 330 schedules](../c3h/schedules.csv) and grouped them by first age, last age, sum of ages and adjacent overlap. The [60 eligible pairs](../c3h/pairs.csv) cover 117 schedules. Each of 57 groups of two contributes one comparison. The one group of three contributes three comparisons, each weighted by one third in the overall mean. Narrow and wide refer to the gap between the two inner ages. A and B in schedule IDs denote ages ten and eleven.

## Why the convex exception matters

The pair **257A minus 248A** changes the inner gap from four updates to two. Each schedule starts at age two and ends at ten. Both have mean age six and zero adjacent overlap. Under V, pressure grows with the square of the visible lead. The intervals below are part of the original simultaneous family, including the search across individual schedules.

| Opening | Wide 2,4,8,10 | Narrow 2,5,7,10 | Gain in points [95% interval] | Paired gains | Paired losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Single vote | 11,287 (68.89%) | 13,157 (80.30%) | 11.41 [7.78, 15.05] | 3,786 | 1,916 |
| Split | 11,218 (68.47%) | 13,121 (80.08%) | 11.61 [7.98, 15.25] | 3,845 | 1,942 |

The wide panel has only even ages. In a cycle of twelve, an even-numbered voter sees only even-numbered voters and an odd-numbered voter sees only odd-numbered voters. This is the only tested schedule whose ages share a common factor greater than one with twelve. The halves still share a latent signal direction. Under the narrow panel, ages five and seven carry votes across the divide. The same comparison under linear response yielded 1.77 and 1.02 points.

The registered sensitivity check [excluded ten pairs](../c3h/excluded.csv) in which at least one panel draws all four positions from one residue class modulo two or three. This broader rule also excludes panels that send every vote across parity. The linked table gives every excluded contrast and interval by rule and opening in probability units. After filtering, the average V effect was 0.21 points in primary and 0.36 in split. Six of the 100 remaining V intervals crossed an equivalence boundary. L209 therefore stays open. The absence of a refuting interval in this subset cannot establish uniform equivalence.

### Exploratory recount of the two halves

After scoring we [reconstructed the four exceptional cells](../c3h/parity.py) and checked their ballot hashes. At each update we examined the six even and six odd positions separately. The [counts](../c3h/parity.json) below partition each set of 16,384 histories. A whole-group hit takes precedence over every other category.

| Opening and schedule | Whole group agreed | Halves opposed at once, whole group never agreed | Both agreed at separate times only | At least one half never agreed |
| --- | ---: | ---: | ---: | ---: |
| Primary wide | 11,287 | 4,137 | 739 | 221 |
| Primary narrow | 13,157 | 0 | 1,029 | 2,198 |
| Split wide | 11,218 | 4,274 | 693 | 199 |
| Split narrow | 13,121 | 0 | 1,073 | 2,190 |

The wide schedule frequently produced simultaneous internal agreement with the two halves on opposite sides. Under the narrow schedule, more histories failed even to get both halves internally unanimous at separate points. The zeros count only opposition without a whole-group hit. Three narrow histories reached both states, including one that reached whole-group unanimity first. These halves arise from the model’s schedule. They are not a claim about factions in Girard’s account. Timing and who can influence whom change together, so the experiment cannot assign the difference solely to connectivity or solely to spacing.

## Interpreting the verdicts

**20 reproduced, one refuted, four unresolved.** L204, the universal five-point bound for V, failed on one pair in both openings. Its average counterpart L199 reproduced. The uniform linear bounds L203 and L208, the filtered convex bound L209 and the diminishing switch ceiling L212 remain stated. All 229 older records, including G4, retain their previous status.

The sign, diminishing and threshold rules have relatively low hit rates on the motivating schedules. A fixed absolute margin is easier to satisfy when both probabilities are small. Even for linear and convex response, where hits are more common, the average gap across matched schedules was under one point in magnitude. This does not imply stability of individual simulated histories. On the primary opening, 17.16% of linear and 23.15% of convex paired histories changed hit status on average. Opposing changes cancel in the net effect.

Each pair shares signals and ballot draws within an index. A gain means the narrow schedule alone hit, a loss means the wide schedule alone hit. D subtracts losses from gains and Q adds them, each divided by the number of indices. Q depends on the choice to share random draws. It cannot estimate how many real people would change their minds. A post reaches four different viewers. The experiment includes neither learning from repeated viewing by one person nor reciprocal intensification of desire.

Each opening has 16,384 independent indices. The 1,240 simultaneous Hoeffding intervals use a Bonferroni correction across all 60 pairs and two summaries per opening, rule and metric. The half-widths are 3.633 points for D and 1.816 for Q. To reproduce an equivalence claim, every required interval must fit inside [−5, 5]. An interval wholly outside refutes it. For the switch thresholds the entire interval must meet the stated inequality. We used unrounded endpoints. Reusing the same groups across comparisons does not increase the sample size. Uncertainty is conditional on the simulation.

<!-- C3h tables -->

### Average across the 58 matched strata

D is the narrow minus wide difference in percentage points. Q is the percentage of paired histories that change hit status. Brackets give simultaneous 95% intervals. Intervals are shown untruncated, so a lower bound for Q can be negative.

| Rule | Primary D | Split D | Primary Q | Split Q |
| --- | ---: | ---: | ---: | ---: |
| U · Sign | −0.07 [−3.70, 3.56] | −0.06 [−3.69, 3.57] | 0.68 [−1.14, 2.49] | 0.56 [−1.25, 2.38] |
| W · Diminishing | −0.08 [−3.72, 3.55] | −0.13 [−3.76, 3.51] | 4.21 [2.39, 6.03] | 4.18 [2.36, 5.99] |
| R · Linear | −0.04 [−3.67, 3.60] | −0.09 [−3.72, 3.54] | 17.16 [15.34, 18.97] | 17.27 [15.46, 19.09] |
| V · Convex | 0.40 [−3.23, 4.04] | 0.52 [−3.12, 4.15] | 23.15 [21.34, 24.97] | 23.27 [21.45, 25.09] |
| T · Threshold | −0.10 [−3.73, 3.53] | −0.10 [−3.74, 3.53] | 2.12 [0.31, 3.94] | 2.11 [0.29, 3.92] |

### The motivating pair

The first two columns give hit percentages with the single-vote opening. The last two give D in points with its intervals for both openings.

| Rule | Wide 1389 | Narrow 1569 | Primary D | Split D |
| --- | ---: | ---: | ---: | ---: |
| U | 1.22% | 1.06% | −0.16 [−3.79, 3.47] | −0.12 [−3.75, 3.52] |
| W | 5.73% | 5.77% | 0.04 [−3.59, 3.68] | 0.21 [−3.43, 3.84] |
| R | 22.57% | 23.18% | 0.60 [−3.03, 4.24] | −0.25 [−3.88, 3.38] |
| V | 89.22% | 90.25% | 1.03 [−2.61, 4.66] | 0.39 [−3.24, 4.02] |
| T | 2.75% | 2.49% | −0.26 [−3.90, 3.37] | −0.37 [−4.01, 3.26] |

### Registered decisions

Counts are interval decisions across both openings. Every claim requires all of its components to pass. One failure refutes it. Stated means unresolved. The same pair can appear in several claims.

| Claim | Rule | Test | Pass | Fail | Open | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| L191 | U | 1569 vs 1389 | 2 | 0 | 0 | reproduced |
| L192 | W | 1569 vs 1389 | 2 | 0 | 0 | reproduced |
| L193 | R | 1569 vs 1389 | 2 | 0 | 0 | reproduced |
| L194 | V | 1569 vs 1389 | 2 | 0 | 0 | reproduced |
| L195 | T | 1569 vs 1389 | 2 | 0 | 0 | reproduced |
| L196 | U | Mean D | 2 | 0 | 0 | reproduced |
| L197 | W | Mean D | 2 | 0 | 0 | reproduced |
| L198 | R | Mean D | 2 | 0 | 0 | reproduced |
| L199 | V | Mean D | 2 | 0 | 0 | reproduced |
| L200 | T | Mean D | 2 | 0 | 0 | reproduced |
| L201 | U | All 60 pairs | 120 | 0 | 0 | reproduced |
| L202 | W | All 60 pairs | 120 | 0 | 0 | reproduced |
| L203 | R | All 60 pairs | 115 | 0 | 5 | stated |
| L204 | V | All 60 pairs | 109 | 2 | 9 | refuted |
| L205 | T | All 60 pairs | 120 | 0 | 0 | reproduced |
| L206 | U | Filtered 50 pairs | 100 | 0 | 0 | reproduced |
| L207 | W | Filtered 50 pairs | 100 | 0 | 0 | reproduced |
| L208 | R | Filtered 50 pairs | 96 | 0 | 4 | stated |
| L209 | V | Filtered 50 pairs | 94 | 0 | 6 | stated |
| L210 | T | Filtered 50 pairs | 100 | 0 | 0 | reproduced |
| L211 | U | Mean Q ≤ 5% | 2 | 0 | 0 | reproduced |
| L212 | W | Mean Q ≤ 5% | 0 | 0 | 2 | stated |
| L213 | R | Mean Q ≥ 10% | 2 | 0 | 0 | reproduced |
| L214 | V | Mean Q ≥ 10% | 2 | 0 | 0 | reproduced |
| L215 | T | Mean Q ≤ 5% | 2 | 0 | 0 | reproduced |

<!-- End C3h tables -->

## Three exploratory analyses after review

The [recount](../c3h/followups.py) uses the C3h trials and the same random draws. [Results by rule and opening](../c3h/followups.json) leave the 25 registered decisions unchanged.

### Removing just the disconnected schedule

Dropping the one comparison involving 248A leaves 57 intact strata and 59 pairs. This check differs from the registered filter, which drops ten pairs. Here are the convex estimates in percentage points.

| Opening | Full mean D | Mean D without 248A | Largest remaining absolute D |
| --- | ---: | ---: | ---: |
| Primary | 0.405 | 0.211 | 1.996 |
| Split | 0.515 | 0.320 | 2.490 |

No other observed gap reaches 2.5 points. This describes the point estimates. The simultaneous intervals still leave some individual comparisons open. We selected this omission after seeing the exception.

### Which paired histories account for the gains?

Of 3,786 primary gains under 257A, **3,190 (84.26%)** were paired with histories under 248A where the halves opposed one another and the whole group never agreed. In split, **3,279 of 3,845 (85.28%)** had this pattern. Each comparison holds the simulated inputs fixed. The percentages describe gains, excluding the losses, and depend on the shared draws. They cannot tell us what would have happened had a connection been added midway through a history.

Counting **any** simultaneous opposition gives a different picture. A history can also reach whole-group unanimity, in either order.

| Opening and schedule | Ever opposed | Opposition first, then a hit | Hit first, then opposition | Opposed without a hit |
| --- | ---: | ---: | ---: | ---: |
| Primary wide | 8,296 | 2,255 | 1,904 | 4,137 |
| Primary narrow | 1 | 1 | 0 | 0 |
| Split wide | 8,751 | 2,618 | 1,859 | 4,274 |
| Split narrow | 2 | 1 | 1 | 0 |

### How much do low hit rates explain?

The absolute gap cannot exceed the larger observed hit rate. When that rate plus the 3.633-point half-width is at most five, the equivalence interval fits inside the band on this information alone. This is a sufficient check conditional on the observed rates.

For sign response U, this accounts for 54 of 60 primary comparisons and all 60 split comparisons. It includes the motivating pair. The same check applies to 7 and 6 threshold comparisons respectively and none for W, R or V. For U the weighted sum of the two hit rates is 1.98% primary and 1.62% split. Even adding the 1.816-point switch half-width to those upper bounds on Q leaves both below 5%. Read L191, L196, L201, L206 and L211 in light of these low rates. Six primary U comparisons still need the actual difference to establish equivalence.

## Reproduction and data

[Implementation before sampling](https://github.com/weklund/mimetic-lab/commit/4aca8cf873702bc0c505b7b3c086b0d49d795970) · [Registered results](https://github.com/weklund/mimetic-lab/commit/bbc51c860c7abb2354af47aec98fa840af676155) · [Independent reconstruction](../c3h/audit.py)

Use Python 3.12 with [pinned packages](../e2/requirements.txt) at the repository root.

```sh
python -m unittest eval.c3h.test_c3h -v
python -m eval.c3h.schedule
for rule in U W R V T
do
  python -m eval.c3h --replay --rule "$rule"
  python -m eval.c3h.audit --rule "$rule"
done
python -m eval.c3h.parity --check
python -m eval.c3h.followups --check
python -m eval.c3h.illustrate --check
```

Each rule has a JSON file with cell counts, hashes, contrasts, switch rates, bounds and decisions. [Sign U](../c3h/U.json) includes the no-influence control O, which had one hit per opening. [Diminishing W](../c3h/W.json) · [Linear R](../c3h/R.json) · [Convex V](../c3h/V.json) · [Threshold T](../c3h/T.json). The control for remaining unanimous over twelve more turns conditions on the response, target and latent side. Every schedule sees four matching votes until a break.

The [data directory](../c3h/) also contains compressed curves and outcomes. For each rule, its CSV gives current and cumulative counts after every update. The binary file contains primary then split. Each opening starts with 16,384 rows of twelve signed opening bytes. The O cell comes first in U. Remaining cells follow schedule ID order, each with 16,384 two-byte rows. The first byte gives time of first hit, with 241 for misses. Bits zero through four of the second indicate first Alex, first Casey, alignment with the latent side, a hit sustained twelve more turns at least once, and unanimity at update 240.

Full ballot matrices can be regenerated from the registered streams. Each SHA-256 covers 16,384 rows of 240 signed bytes. The independent implementation enumerates age sets by bit masks, matches all pairs, recomputes ballots with scalar probability cutoffs and a voter roster, and checks every digest, event, curve, interval and verdict. This verifies 19,202,048 histories and 4,608,491,520 updates without storing the full ballot matrices. The parity recount is exploratory. No registered rule changed.
