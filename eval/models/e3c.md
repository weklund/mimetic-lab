# E3c · Who Becomes the Next Target?

**Changing just the recipient of a single accusation changed who drew unanimous votes.** Across four settings, naming a candidate increased their chance of becoming the first exact target by **41.43 to 91.24 percentage points** compared with naming the alternative. This estimate includes paths that never reached agreement. The effect cleared the registered threshold for both lower and higher prestige and degree. The prior-hostility comparison remains inconclusive.

| Claim | Required effect | Decisions | Verdict on this grid |
|---|---|---:|---|
| L25 · Naming advantage | At least 20 points across all eligible starts in each setting | 4 passed | Reproduced |
| L26 · Both nominations followed | Strict majority among pairs with two exact hits, plus the direction test | 3 passed, 1 failed | Refuted |
| L27 · Prestige | At least 10 points for each rank | 8 passed | Reproduced |
| L28 · Degree | At least 10 points for each rank | 8 passed | Reproduced |
| L29 · Prior hostility | At least 10 points for each rank | 6 passed, 2 below minimum | Inconclusive, stays stated |

[Registration 83501d5](https://github.com/weklund/mimetic-lab/blob/83501d5cd246f111d8faa178a5f4704b7a857051/eval/models/e3c-design.md) preceded implementation and all 4,800 starts. The [claim map](../../claims/claims.yaml) records the decisions. Each claim required every registered comparison to pass. G5 remains open.

## One start, four possible outcomes

Consider seed 5000 under linear copying with shared desire. At round 98, 38 people named person 26. The remaining voter, person 1, accused person 31. After removing 26, give voter 1 a different ballot and replay the same future draws.

| Voter 1 names | First concentration | First exact target |
|---|---|---|
| Candidate a, person 21 | 21 at +4 | 21 at +8 |
| Candidate b, person 3 | 3 at +4 | 3 at +8 |
| Original recipient, person 31 | 31 at +4 | 31 at +8 |
| Nobody | 22 at +51 | None by +100 |

This example illustrates the measurement. It does not determine the pass criteria. In another start, seed 5000 with squared possession rivalry, all four paths first agreed on person 23 despite different initial ballots.

## How the comparison works

[E3b's exploratory analysis](e3b.md#exploratory-target-identity-analysis) compared keeping a naturally occurring vote with erasing it. Here the same accuser h names two alternative survivors in separate copies of the same state. This avoids selecting either candidate because of the original accusation.

Each group starts with 40 people. Stop at the first adaptive trigger by round 600. Remove v once in eligible starts. The remaining vote was h against w. From the 37 people other than v, h and w, draw a and b uniformly without replacement on an independent stream. Fork the common repaired state four ways. Name a, name b, retain w or abstain. Only the initial recipient differs. Keep the same holdings, desires, model links, network and subsequent draws indexed by original ID. No later expulsion occurs.

Measure the first concentration (31 of 38 possible votes) and first exact agreement (38 of 38) **separately**, over updates +1 to +100. The target's own vote is free. An exact hit describes the other survivors' public targets. A first concentration on one person may be followed by exact agreement on somebody else.

### Eligibility

Possession rivalry allows a contest when a person wants an object held by someone else. Shared desire also requires the holder to want that object. Linear or squared H3 weights a recipient by its supporting count or that count squared. The four rules reuse seed IDs 5000 through 6199.

Only a competing accusation qualifies for follow-up. The first trigger determines eligibility. There is no search for another round. The same seed may qualify under one rule alone. Compare recipients within starts. Differences between settings can reflect differences in entry.

| Rivalry · copying | Starts | Misses | Exact entry | Abstaining holdout | Competing vote |
|---|---:|---:|---:|---:|---:|
| Possession · linear | 1200 | 315 | 162 | 116 | 607 |
| Possession · squared | 1200 | 4 | 369 | 312 | 515 |
| Shared · linear | 1200 | 100 | 310 | 330 | 460 |
| Shared · squared | 1200 | 1 | 447 | 438 | 314 |

The 1,896 eligible starts generated 7,584 paths. The 420 misses, 1,288 exact entries and 1,196 abstentions contribute to coverage only.

## L25 · How much does naming a person matter?

For each candidate, score one if they become the first exact target and zero otherwise. Subtract their score when the other person is named from their score when they are named. A miss gives zero for both candidates in that branch. Average the two gains within a start. The rates below count two candidate opportunities per start, while inference uses **one paired difference per start**.

| Rivalry · copying | Opportunities | Named | Other named | Gain in points |
|---|---:|---:|---:|---:|
| Possession · linear | 1214 | 503 (41.43%) | 0 (0.00%) | 41.43 |
| Possession · squared | 1030 | 608 (59.03%) | 4 (0.39%) | 58.64 |
| Shared · linear | 920 | 561 (60.98%) | 0 (0.00%) | 60.98 |
| Shared · squared | 628 | 575 (91.56%) | 2 (0.32%) | 91.24 |

The advantage measures how often a particular person was selected. It does not imply the group always reached agreement. For example, with linear possession rivalry neither redirected branch reached agreement in 307 of 607 eligible starts.

## L26 · When both branches agree, do both follow the vote?

The first four outcome columns partition the paired hits. **Follow** means the first exact targets are a in the a branch and b in the b branch. **Reversed** means b then a across those branches. **Same** means both select the same person. **Other switch** includes every remaining change of identity. Only A or only B means just that branch reached an exact hit, regardless of who it selected.

| Rivalry · copying | Both hit | Follow | Reversed | Same | Other switch | Only A | Only B | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Possession · linear | 253 | 238 | 0 | 15 | 0 | 26 | 21 | 307 |
| Possession · squared | 428 | 232 | 0 | 86 | 110 | 38 | 28 | 21 |
| Shared · linear | 266 | 257 | 0 | 8 | 1 | 29 | 33 | 132 |
| Shared · squared | 301 | 278 | 0 | 11 | 12 | 7 | 2 | 4 |

With squared possession rivalry, **232 of 428 pairs (54.21%)** followed both nominations. That cleared the strict majority margin. Its one-sided tail of 0.0453 exceeded the preregistered cutoff of 0.0015625. The claim therefore failed the all-setting requirement. A strong average naming advantage can arise when just one redirected path follows its nomination. L26 requires both. The absence of a fully reversed pair here gives no guarantee for other starts.

## L27 to L29 · Does the advantage hold at both ranks?

Prestige counts followers plus a holding bonus after removal and model repair. Degree counts living neighbors. Prior hostility counts incoming accusations in the entry history strictly before the trigger, including repeated votes. Drop only ties in the attribute being compared. Each unequal pair contributes once to the lower and once to the higher comparison. Both include missed hits. A gain in both ranks does not establish equal gains or a causal effect of the attribute itself.

| Rivalry · copying | Eligible | Prestige ties | Degree ties | Prior vote ties |
|---|---:|---:|---:|---:|
| Possession · linear | 607 | 132 | 183 | 99 |
| Possession · squared | 515 | 122 | 172 | 335 |
| Shared · linear | 460 | 99 | 148 | 270 |
| Shared · squared | 314 | 61 | 103 | 300 |

Under squared copying with shared desire, 300 of 314 pairs had equal prior counts. Only 14 informative pairs remained per rank. The observed gain was 85.71 points at each rank, but the two decisions stay inconclusive under the 40-observation minimum. No extra starts were drawn.

## All 32 decisions

The tables use W / T / L for wins, ties and losses. Each comparison requires its effect criterion, at least 40 observations before removing sign ties, and a one-sided exact tail of at most **1/640** (0.05 across 32 tests). Means include ties. Sign tails drop ties. L26 treats every paired hit outside the follow category as a loss, so the share is tested against one half. Other effects are percentage point gains. Decisions use integer comparisons before rounding.

### L25 · Naming advantage

| Rivalry · copying | Rank | Starts | Gain (points) | W / T / L | p | Decision |
|---|---|---:|---:|---:|---:|---:|
| Possession · linear | Both | 607 | 41.43 | 265 / 342 / 0 | 1.687e-80 | Pass |
| Possession · squared | Both | 515 | 58.64 | 373 / 141 / 1 | 9.746e-111 | Pass |
| Shared · linear | Both | 460 | 60.98 | 304 / 156 / 0 | 3.068e-92 | Pass |
| Shared · squared | Both | 314 | 91.24 | 295 / 19 / 0 | 1.571e-89 | Pass |

### L26 · Both nominations followed

| Rivalry · copying | Rank | Starts | Follow % | W / T / L | p | Decision |
|---|---|---:|---:|---:|---:|---:|
| Possession · linear | Both | 253 | 94.07 | 238 / 0 / 15 | 4.111e-53 | Pass |
| Possession · squared | Both | 428 | 54.21 | 232 / 0 / 196 | 0.04528 | Fail |
| Shared · linear | Both | 266 | 96.62 | 257 / 0 / 9 | 1.4e-64 | Pass |
| Shared · squared | Both | 301 | 92.36 | 278 / 0 / 23 | 4.438e-57 | Pass |

### L27 · Prestige

| Rivalry · copying | Rank | Starts | Gain (points) | W / T / L | p | Decision |
|---|---|---:|---:|---:|---:|---:|
| Possession · linear | lower | 475 | 40.21 | 191 / 284 / 0 | 3.186e-58 | Pass |
| Possession · linear | higher | 475 | 39.16 | 186 / 289 / 0 | 1.02e-56 | Pass |
| Possession · squared | lower | 393 | 60.56 | 238 / 155 / 0 | 2.264e-72 | Pass |
| Possession · squared | higher | 393 | 57.51 | 226 / 167 / 0 | 9.273e-69 | Pass |
| Shared · linear | lower | 361 | 61.22 | 221 / 140 / 0 | 2.967e-67 | Pass |
| Shared · linear | higher | 361 | 61.22 | 221 / 140 / 0 | 2.967e-67 | Pass |
| Shared · squared | lower | 253 | 93.28 | 236 / 17 / 0 | 9.056e-72 | Pass |
| Shared · squared | higher | 253 | 88.93 | 225 / 28 / 0 | 1.855e-68 | Pass |

### L28 · Degree

| Rivalry · copying | Rank | Starts | Gain (points) | W / T / L | p | Decision |
|---|---|---:|---:|---:|---:|---:|
| Possession · linear | lower | 424 | 42.92 | 182 / 242 / 0 | 1.631e-55 | Pass |
| Possession · linear | higher | 424 | 41.04 | 174 / 250 / 0 | 4.176e-53 | Pass |
| Possession · squared | lower | 343 | 57.43 | 198 / 144 / 1 | 2.489e-58 | Pass |
| Possession · squared | higher | 343 | 56.56 | 194 / 149 / 0 | 3.983e-59 | Pass |
| Shared · linear | lower | 312 | 64.10 | 200 / 112 / 0 | 6.223e-61 | Pass |
| Shared · linear | higher | 312 | 59.29 | 185 / 127 / 0 | 2.039e-56 | Pass |
| Shared · squared | lower | 211 | 94.31 | 199 / 12 / 0 | 1.245e-60 | Pass |
| Shared · squared | higher | 211 | 94.79 | 200 / 11 / 0 | 6.223e-61 | Pass |

### L29 · Prior hostility

| Rivalry · copying | Rank | Starts | Gain (points) | W / T / L | p | Decision |
|---|---|---:|---:|---:|---:|---:|
| Possession · linear | lower | 508 | 45.87 | 233 / 275 / 0 | 7.245e-71 | Pass |
| Possession · linear | higher | 508 | 45.08 | 229 / 279 / 0 | 1.159e-69 | Pass |
| Possession · squared | lower | 180 | 56.11 | 102 / 77 / 1 | 1.026e-29 | Pass |
| Possession · squared | higher | 180 | 60.00 | 108 / 72 / 0 | 3.081e-33 | Pass |
| Shared · linear | lower | 190 | 59.47 | 113 / 77 / 0 | 9.63e-35 | Pass |
| Shared · linear | higher | 190 | 60.53 | 115 / 75 / 0 | 2.407e-35 | Pass |
| Shared · squared | lower | 14 | 85.71 | 12 / 2 / 0 | 0.0002441 | Inconclusive |
| Shared · squared | higher | 14 | 85.71 | 12 / 2 / 0 | 0.0002441 | Inconclusive |

## First targets in all four branches

Both event tables are descriptive counts over all eligible starts. The labels a and b refer to the two drawn candidates. The original recipient is w and the accuser is h. Another means any other survivor. None means no such event by +100. The original and erase branches serve as controls.

### First concentration

| Rivalry · copying | Initial vote | a | b | w | h | Another | None |
|---|---|---:|---:|---:|---:|---:|---:|
| Possession · linear | name_a | 393 | 2 | 56 | 7 | 95 | 54 |
| Possession · linear | name_b | 2 | 397 | 53 | 4 | 84 | 67 |
| Possession · linear | original | 4 | 2 | 457 | 6 | 94 | 44 |
| Possession · linear | erase | 11 | 3 | 100 | 10 | 231 | 252 |
| Possession · squared | name_a | 330 | 4 | 10 | 11 | 136 | 24 |
| Possession · squared | name_b | 1 | 310 | 12 | 12 | 148 | 32 |
| Possession · squared | original | 3 | 8 | 326 | 8 | 147 | 23 |
| Possession · squared | erase | 8 | 10 | 31 | 16 | 426 | 24 |
| Shared · linear | name_a | 382 | 0 | 17 | 3 | 47 | 11 |
| Shared · linear | name_b | 0 | 375 | 18 | 2 | 51 | 14 |
| Shared · linear | original | 0 | 1 | 395 | 4 | 51 | 9 |
| Shared · linear | erase | 3 | 6 | 59 | 16 | 238 | 138 |
| Shared · squared | name_a | 293 | 0 | 3 | 1 | 13 | 4 |
| Shared · squared | name_b | 2 | 286 | 2 | 1 | 16 | 7 |
| Shared · squared | original | 2 | 0 | 292 | 0 | 17 | 3 |
| Shared · squared | erase | 11 | 4 | 34 | 11 | 227 | 27 |

### First exact agreement

| Rivalry · copying | Initial vote | a | b | w | h | Another | None |
|---|---|---:|---:|---:|---:|---:|---:|
| Possession · linear | name_a | 254 | 0 | 6 | 0 | 19 | 328 |
| Possession · linear | name_b | 0 | 249 | 4 | 0 | 21 | 333 |
| Possession · linear | original | 0 | 1 | 273 | 0 | 14 | 319 |
| Possession · linear | erase | 0 | 2 | 21 | 0 | 55 | 529 |
| Possession · squared | name_a | 318 | 3 | 9 | 10 | 126 | 49 |
| Possession · squared | name_b | 1 | 290 | 12 | 12 | 141 | 59 |
| Possession · squared | original | 3 | 6 | 318 | 7 | 131 | 50 |
| Possession · squared | erase | 8 | 7 | 30 | 16 | 410 | 44 |
| Shared · linear | name_a | 277 | 0 | 3 | 2 | 13 | 165 |
| Shared · linear | name_b | 0 | 284 | 1 | 1 | 13 | 161 |
| Shared · linear | original | 0 | 0 | 286 | 0 | 10 | 164 |
| Shared · linear | erase | 0 | 5 | 14 | 2 | 59 | 380 |
| Shared · squared | name_a | 292 | 0 | 3 | 1 | 12 | 6 |
| Shared · squared | name_b | 2 | 283 | 2 | 1 | 15 | 11 |
| Shared · squared | original | 2 | 0 | 292 | 0 | 14 | 6 |
| Shared · squared | erase | 11 | 4 | 34 | 11 | 218 | 36 |

## Exploratory four-branch analysis

Both alternatives are named, each in a separate copy of one start. The question is how many of the two nominations succeed when **both** copies reach exact agreement. These are alternative futures, never two consecutive victims. The first three outcome columns below partition the paired hits. The last three columns are nested counts of identical first targets, irrespective of nomination success. Missing outcomes never count as matches.

| Rivalry · copying | Eligible | Paired hits | Both follow | One follows | Neither follows | Same in A and B | Also in erase | All four |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Possession · linear | 607 | 253 | 238 | 0 | 15 | 15 | 13 | 7 |
| Possession · squared | 515 | 428 | 232 | 104 | 92 | 86 | 74 | 57 |
| Shared · linear | 460 | 266 | 257 | 1 | 8 | 8 | 6 | 4 |
| Shared · squared | 314 | 301 | 278 | 13 | 10 | 11 | 9 | 7 |

In squared possession rivalry, L26 required **246 of 428** paired hits for its exact test. Of the 196 pairs outside the 232 successes, one nomination prevailed in 104 and neither in 92. The failed test leaves open whether a majority would follow both choices on other draws.

Of the 86 pairs selecting the same person after either redirection, 74 (86.0%) selected that person even with the ballot erased. In 57 (66.3%) the original ballot also led to that person. That is **57 of 515 eligible starts (11.1%)**. The [post hoc recount](../e3c/followup.py) tests no new registered claim. Two sampled alternatives and two controls cannot establish invariance to every possible nomination. The shared future draws could also contribute to agreement.

## Interpretation and sources

The experimental draw gives every eligible alternative the same chance to be named. It says nothing about how a crowd chooses whom to accuse. Girard distinguishes the possibility of chance selection from selection by vulnerability or conspicuous characteristics, even when an alleged act really occurred (*The Scapegoat*, trans. Yvonne Freccero, Johns Hopkins, 1986, ch. 2, pp. 17 to 19). He also describes the arbitrariness of the surrogate victim in explaining the reconciliation attributed to that victim (*Violence and the Sacred*, trans. Patrick Gregory, Johns Hopkins, 1977, p. 257). G5 asks whether guilt explains selection. Here we can vary an accusation, but nobody has a guilt variable.

The next target is the first public agreement after one removal. In Girard's CBC conversation with David Cayley (*The Scapegoat*, 2001), ritual substitution involves deliberately repeating an earlier resolution as peace fades. This experiment begins immediately and has no repeated sanction, intervening peace requirement or ritual.

Prestige here is living followers plus a holding bonus. Both high and low positions can be conspicuous. A relative rank cannot identify the signs Girard describes. The candidates had **3 to 10** living neighbors. The model has no protective alliance or retaliation rule. Prior incoming votes measure exposure. The claim about how exposure relates to a later accusation is the lab's own hypothesis.

## Scope

The experiment changes the recipient of an accusation in a specific model state after one removal. It cannot tell us why the accuser originally chose w, whether anyone believed a charge, whether the person assented, or whether a later sanction or reconciliation occurred. Neither high exposure nor low prestige measures guilt. The distinction in G5 between selection without a basis in guilt and statistical randomness remains important. No result here settles the textual claim.

## Reproduction

Use Python 3.12 at the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e3c
python -m eval.e3c --replay
python -m eval.e3c.followup
python -m eval.e3c --case 40 shared_1 5000
python -m unittest eval.e3c.test_e3c -v
```

The default command verifies the [archive](../e3c/trials.jsonl.gz), digest, [per-start ledger](../e3c/outcomes.csv) and [results](../e3c/results.json). Replay regenerates entry, assignment and every branch from seed. The explicit `--write` option generates and replays a new archive before replacing evidence. See the [simulation](../e3c/model.py), [scoring](../e3c/score.py) and [tests](../e3c/test_e3c.py).

IDs are zero based. In the archive, -1 means a vacant slot or abstention. The ledger uses blank fields for missing events and unavailable outcomes. `other` is w. For each branch, `crossing` and `focus` record first concentration round and ID, while `hit` and `exact` record the first exact round and ID. Rounds are relative to intervention. `gain_a` and `gain_b` are signed indicator differences. The pair category records joint exact outcomes.
