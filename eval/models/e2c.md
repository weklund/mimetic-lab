# E2c · The Search for a Victim

**Shared desire made the first unanimous target easier to predict. Agreement itself was short-lived.** Of 1,600 runs, 1,403 reached exact unanimity by round 600. Only 48 kept the same unanimous target through the next five rounds. None kept it through twenty. Yet after a break, 1,151 returned to exact unanimity for that person within 100 rounds.

| Claim | Registered comparisons passed | Verdict on this grid |
|---|---:|---|
| L15 · Shared desire improves an early forecast | 4 of 4 | Reproduced |
| L16 · Removing decay improves five-round continuity by at least 20 percentage points | 6 of 8 | Refuted |
| L17 · Squared copying reduces replacement by at least 10 percentage points | 2 of 4 | Refuted |

Each claim required every comparison to pass. The [preregistration](https://github.com/weklund/mimetic-lab/blob/d26e0b4c45da9495ae21d37bcddfac343b37652c/eval/models/e2c-design.md) preceded implementation and data collection. It fixes both the minimum differences and a one-sided exact paired sign test with p at most 1/320 across 16 comparisons. At least 40 pairs were required per comparison. The smallest had 67. Ties count in the differences and drop out of the sign test. The p-values test direction among discordant pairs, independently of the required effect size.

## One run, three different events

In a 20-person group with shared desire and linear copying (seed 2001), the early forecast missed, agreement returned after a break and a different person later became the unanimous target.

| Round | Observation |
|---:|---|
| 1 | Person 15 received the most votes. |
| 2 | Person 15 led at the first crossing of 20% support. |
| 36 | Every other person targeted person 8. This was the first exact hit. |
| 37 | Agreement broke. |
| 38 | Person 8 was again the unanimous target. |
| 95 | Person 3 became the unanimous target. |

The [E2b review](e2b.md#who-drew-the-votes-an-exploratory-follow-up) motivated the distinctions. Here everyone stays in the model. Every first hit receives the same follow-up. No observed target is treated as a permanent victim.

## Design

At each size we matched 200 fresh seeds (2000 through 2199) across four arms. Actors update synchronously. With possession rivalry, someone can target the holder of an object they want. With shared desire, the holder must also want it. Both rules require similar prestige. Shared desire can occur by chance. It need not come from imitating the holder. Linear and squared copying use exponents one and two on local vote counts including a provisional vote.

Each ordinary history lasts 700 rounds. The first round T through 600 when all non-victims target one person qualifies. The victim's own vote is free. A miss has no follow-up. For every hit we observe rounds T + 1 through T + 100. A matched branch turns off decay for the first five of those rounds. All other mechanisms continue with the same indexed random draws.

## L15 · Predicting the first unanimous target

Lock the most targeted person at the first crossing of one fifth of possible non-victim votes. Resolve ties by lowest ID. Compare each arm's forecast with its own first unanimous target. Require at least 15 percentage points more correct forecasts under shared desire. Each row includes only seeds with an earlier forecast and hit in both arms. The three paired counts are shared alone correct, both outcomes the same, and possession alone correct.

| People | Copying | Pairs | Correct, shared / possession | Gain in points | Paired counts | p |
|---:|---|---:|---:|---:|---:|---:|
| 20 | Linear | 192 | 141 / 56 | 44.27 | 102 / 73 / 17 | 2.93e-16 |
| 20 | Squared | 200 | 183 / 141 | 21.00 | 51 / 140 / 9 | 1.54e-8 |
| 40 | Linear | 67 | 43 / 6 | 55.22 | 41 / 22 / 4 | 4.67e-9 |
| 40 | Squared | 200 | 181 / 114 | 33.50 | 78 / 111 / 11 | 6.84e-14 |

The largest difference has the narrowest coverage. With 40 people and linear weights only 67 of 200 pairs hit in both arms. The comparison concerns the selected pairs. It does not isolate the effect of shared desire on an arbitrary start.

### Exploratory finding · How much warning did the forecast give?

The more accurate forecast usually came closer to unanimity. On the very same eligible pairs as L15, subtract each arm's own early forecast round from its first hit round. The two medians describe the two sets of lead times. The final column compares the arms within each seed.

| People | Copying | Pairs | Median rounds, shared / possession | Shared shorter / tied / longer |
|---:|---|---:|---:|---:|
| 20 | Linear | 192 | 4 / 110.5 | 153 / 7 / 32 |
| 20 | Squared | 200 | 3 / 11 | 156 / 16 / 28 |
| 40 | Linear | 67 | 51 / 367 | 54 / 2 / 11 |
| 40 | Squared | 200 | 7 / 39.5 | 176 / 0 / 24 |

Shared desire left fewer rounds for a lead to change hands in 539 of 659 comparisons. L15 tests accuracy at a fixed vote threshold. Whether the advantage would survive equal advance warning remains open. This [post hoc audit](../e2c/followup.py) changes no registered decision.

### Coverage and the earliest accusation

Each row below starts with 200 runs. The first forecast uses the leader at the first nonempty vote. The second uses the one-fifth crossing. There were no same-round exclusions. Both accuracies use hits as their denominator. Ties refer to the lead at the two forecast times. The last column includes misses in its denominator. The first nonempty forecast is descriptive.

| People | Rivalry | Copying | Hits / misses | First correct | Early correct | Tied leads, first / early | Early correct per 200 starts |
|---:|---|---|---:|---:|---:|---:|---:|
| 20 | Possession | Linear | 195 / 5 | 51/195 | 56/195 | 119 / 28 | 28% |
| 20 | Possession | Squared | 200 / 0 | 108/200 | 141/200 | 123 / 28 | 70.5% |
| 20 | Shared | Linear | 197 / 3 | 147/197 | 146/197 | 31 / 5 | 73% |
| 20 | Shared | Squared | 200 / 0 | 176/200 | 183/200 | 31 / 5 | 91.5% |
| 40 | Possession | Linear | 83 / 117 | 8/83 | 7/83 | 59 / 9 | 3.5% |
| 40 | Possession | Squared | 200 / 0 | 70/200 | 114/200 | 145 / 17 | 57% |
| 40 | Shared | Linear | 128 / 72 | 90/128 | 92/128 | 18 / 1 | 46% |
| 40 | Shared | Squared | 200 / 0 | 175/200 | 181/200 | 39 / 0 | 90.5% |

## L16 · Does agreement last without a break?

At T we copy the full state and replay five rounds without clearing votes through decay. Success requires exact agreement on the original person in all five rounds. The two continuation columns count successes. The gain must reach 20 percentage points. Paired counts show success only without decay, the same outcome, and success only with ordinary decay.

| People | Rivalry | Copying | Hits | No decay / ordinary | Gain in points | Paired counts | p | Pass |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 20 | Possession | Linear | 195 | 5 / 2 | 1.54 | 3 / 192 / 0 | 0.125 | No |
| 20 | Possession | Squared | 200 | 68 / 12 | 28.00 | 56 / 144 / 0 | 1.39e-17 | Yes |
| 20 | Shared | Linear | 197 | 68 / 9 | 29.95 | 59 / 138 / 0 | 1.73e-18 | Yes |
| 20 | Shared | Squared | 200 | 129 / 20 | 54.50 | 109 / 91 / 0 | 1.54e-33 | Yes |
| 40 | Possession | Linear | 83 | 4 / 0 | 4.82 | 4 / 79 / 0 | 0.0625 | No |
| 40 | Possession | Squared | 200 | 55 / 1 | 27.00 | 54 / 146 / 0 | 5.55e-17 | Yes |
| 40 | Shared | Linear | 128 | 44 / 0 | 34.38 | 44 / 84 / 0 | 5.68e-14 | Yes |
| 40 | Shared | Squared | 200 | 112 / 4 | 54.00 | 108 / 92 / 0 | 3.08e-33 | Yes |

Disabling decay preserved continuous agreement in 485 of 1,403 branches. Both failures involved linear copying with possession rivalry. In those cells, even without decay only 9 of 278 kept agreement for five rounds. Other rules can disrupt unanimity.

With ordinary decay a necessary condition for five-round survival is that all five rounds spare every non-victim's vote. The probability bound is `0.98^(5(N - 1))`, approximately 14.7% at 20 and 1.95% at 40. Other mechanisms may lower the probability. A finite sample proportion can exceed this population bound.

## L17 · Does someone else become the unanimous target?

For each matched seed, follow each arm for 100 rounds after its own first hit. Count a different unanimous target once per run. Require at least ten percentage points fewer replacements under squared copying. Paired counts show replacement only with linear copying, the same outcome, and replacement only with squared copying.

| People | Rivalry | Pairs | Replacements, linear / squared | Reduction in points | Paired counts | p | Pass |
|---:|---|---:|---:|---:|---:|---:|---|
| 20 | Possession | 195 | 42 / 5 | 18.97 | 40 / 152 / 3 | 1.51e-9 | Yes |
| 20 | Shared | 197 | 38 / 2 | 18.27 | 37 / 159 / 1 | 1.42e-10 | Yes |
| 40 | Possession | 83 | 3 / 0 | 3.61 | 3 / 80 / 0 | 0.125 | No |
| 40 | Shared | 128 | 2 / 0 | 1.56 | 2 / 126 / 0 | 0.25 | No |

At 40, replacements were already rare under linear copying. Even zero replacements under squared copying could not produce the required difference. This limits the claim about effect size. It leaves the underlying direction uncertain at that size.

### Continuity, return and replacement under ordinary decay

All 1,403 hits broke within twenty further rounds. Uninterrupted survival at both 20 and 100 was zero in every cell. A return requires a break first. Return and replacement can overlap. A run with no later exact vote has no replacement either. The last column counts agreement on the original target exactly 100 rounds after the hit, allowing interruptions.

| People | Rivalry | Copying | Hits | Unbroken at 1 / 5 | Returned | Replaced | No further hit | Original at 100 |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 20 | Possession | Linear | 195 | 53 / 2 | 101 | 42 | 50 | 2 |
| 20 | Possession | Squared | 200 | 108 / 12 | 200 | 5 | 0 | 79 |
| 20 | Shared | Linear | 197 | 100 / 9 | 140 | 38 | 23 | 1 |
| 20 | Shared | Squared | 200 | 130 / 20 | 200 | 2 | 0 | 96 |
| 40 | Possession | Linear | 83 | 14 / 0 | 27 | 3 | 44 | 0 |
| 40 | Possession | Squared | 200 | 63 / 1 | 200 | 0 | 0 | 56 |
| 40 | Shared | Linear | 128 | 28 / 0 | 83 | 2 | 36 | 3 |
| 40 | Shared | Squared | 200 | 75 / 4 | 200 | 0 | 0 | 63 |

**Every one of the 800 squared-copying runs returned to the original target after a break.** Under linear copying 351 of 603 hits returned. This is descriptive. Hit coverage differs between exponents.

Holding the exponent fixed, the descriptive matched replacement counts for shared desire versus possession were 37 versus 42 in 192 pairs at 20 with linear copying and 2 versus 5 in 200 pairs with squared copying. At 40 they were 1 versus 3 in 67 linear pairs and 0 versus 0 in 200 squared pairs. Better early prediction does not by itself imply longer continuous agreement.

These are finite observations of public targets in a model. They leave guilt, designation by a model, the consequences of expulsion and all Girard text claims open.

## What the comparison says about Girard

**Selection.** In the Hoover interviews Girard describes people joining a more convincing side and converging on an accusation. The stronger side is the one joined. An early vote lead could therefore be informative even when there is no basis in guilt for choosing the victim (G5). The false starts and shifting crowd in the Job discussion leave room for reversals. L15 measures neither guilt nor belief.

**Persistence.** The cited passages give no required duration for unanimity before removal. L16 prolongs that stage by design. The twenty-round result is specific to these 1,403 hits. A return to the same living person in this simulation differs from repeating a founding act with a substitute. In CBC *Ideas*, *The Scapegoat* (2001), David Cayley narrates the limited duration of the first peace in reporting Girard. Girard then describes the substitution.

**Replacement.** The [claim map](../../claims/claims.yaml) ends G4 at collective alignment. Driving out or killing the victim and the ensuing peace enter G6. L17 observes instability when everyone stays. It cannot tell us whether sparing a victim causes a switch or whether expulsion restores peace.

## Reproduction

Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e2c
python -m eval.e2c --replay
python -m eval.e2c.followup
python -m eval.e2c --case 20 shared_1 2001
python -m unittest eval.e2c.test_e2c -v
```

The [simulator](../e2c/model.py) records 700 ordinary target vectors per seed and arm. For a hit the separate `without_decay` array holds rounds T + 1 through T + 5 from the intervention. IDs start at zero, -1 denotes abstention and time starts at round one. The [ledger](../e2c/outcomes.csv) gives one row per run. Blank fields mean the endpoint is unavailable. `first_break` counts further rounds after T.

The default command verifies the decoded [archive](../e2c/trials.jsonl.gz), ledger and [results](../e2c/results.json). Replay also regenerates all ordinary and branched histories from their inputs. The explicit `--write` option generates and replays a new archive before replacing the local evidence. The [scorer](../e2c/score.py) lists paired counts in the order shown in each table. The [tests](../e2c/test_e2c.py) cover the observation boundaries, mismatches, recovery, paired denominators and the branch draws.
