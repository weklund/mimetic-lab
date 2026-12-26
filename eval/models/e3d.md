# E3d · The Marks of the Victim

**In 58 of 1,380 eligible starts (4.20%), every choice led to the same first unanimous target** under squared copying with possession rivalry. The five survivors with the most potential rivals included that target in **54 of those 58 cases (93.10%)**. Across all eligible starts this gave 54 correct forecasts of an invariant target (3.91%). When we changed the future draws, only **10 of those 58** starts selected the same person again under every choice.

[Registration 6382622](https://github.com/weklund/mimetic-lab/blob/6382622131abb8a50db8538c087ddaabf290c457/eval/models/e3d-design.md) fixed all seven decisions before the [implementation](../e3d/model.py) and the 4,400 starts. [E3c](e3c.md#exploratory-four-branch-analysis) supplied the question. All E3d seeds are new. Squared copying with possession rivalry is the sole primary setting because it produced the most four-way matches in E3c. The other three settings are descriptive.

## What counts as the same target?

A group begins with 40 people. Stop the first time at least 38 people accuse one person, through round 600. Continue only when one other voter accuses a different survivor. After removing the person named by 38 others, one accuser h still names another survivor w. Repair the network once. Freeze five forecasts before changing h's vote or drawing any future ballots.

From this state, replay each of h's 38 legal nominations and abstention. The 39 paths use the same future random draws. Observe the first time all 38 other survivors name one person, up to 100 updates. The target's own vote is free. That person may be h. Different agreement times are allowed. **One missed path or one different first target rules out invariance.** The unit of analysis is a start. Counting the paths as independent observations would overstate the evidence.

## Seven primary decisions

| Claim | Successes | Rate | Required rate | One-sided p | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: |
| L30 · Invariance | 58/1380 | 4.20% | > 5% | 0.925278091 | Refuted |
| L31 · Most current rivals | 54/58 | 93.10% | ≥ 25% | 1.66282907e-43 | Reproduced |
| L32 · Most prior accusations | 27/58 | 46.55% | ≥ 25% | 3.64418902e-10 | Reproduced |
| L33 · Lowest degree | 19/58 (11 to 29 across ties) | 32.76% | ≥ 25% | 6.99955795e-05 | Reproduced |
| L34 · Highest prestige | 8/58 | 13.79% | ≥ 25% | 0.470280936 | Refuted |
| L35 · Lowest prestige | 0/58 | 0.00% | ≥ 25% | 1 | Refuted |
| L36 · Same target on a fresh sweep | 10/58 | 17.24% | > 50% | 0.999999955 | Refuted |

Every decision requires at least 40 starts in its denominator and a one-sided exact binomial upper tail at most 1/140 (about 0.00714), with the comparisons made before rounding. The null rates are 5% for L30, 5/39 for each forecast and 50% for L36. A refutation on this grid records a failed registered criterion. It cannot establish the opposite population claim.

The five-person forecasts based on current rivals, prior accusations and low degree each cleared the registered thresholds. High and low prestige did not. A list of five uniformly guessed names would include the target 12.82% of the time on average. Invariance itself fell short of the 5% threshold. The conditional results tell us who is likely to be selected **if** the choices converge. We did not test whether the lists can predict when convergence will occur.

## Entry and coverage

| Setting | Starts | Miss by 600 | Exact entry | Abstaining holdout | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Possession · linear | 400 | 95 | 54 | 34 | 217 |
| Possession · squared | 3200 | 8 | 983 | 829 | 1380 |
| Shared · linear | 400 | 40 | 103 | 123 | 134 |
| Shared · squared | 400 | 0 | 145 | 161 | 94 |

| Setting | Eligible | No hits | Partial | All hit, different IDs | Invariant | Share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Possession · linear | 217 | 40 | 176 | 1 | 0 | 0.00% |
| Possession · squared | 1380 | 3 | 670 | 649 | 58 | 4.20% |
| Shared · linear | 134 | 14 | 111 | 9 | 0 | 0.00% |
| Shared · squared | 94 | 0 | 32 | 58 | 4 | 4.26% |

Partial includes every start with 1 to 38 hits, even if those hits all name one person. Each row sums to eligible starts. The settings reuse some seed IDs and may select different starts for entry. No counts across settings enter a primary test.

## Who was selected?

| Setting | Invariant | Accuser h | Original recipient w | Other survivor |
| --- | ---: | ---: | ---: | ---: |
| Possession · linear | 0 | 0 | 0 | 0 |
| Possession · squared | 58 | 5 | 9 | 44 |
| Shared · linear | 0 | 0 | 0 | 0 |
| Shared · squared | 4 | 0 | 1 | 3 |

**Example · seed 7123.** In the first invariant primary start, the group removed person 32 at round 40. Person 37 had accused 21. Before redirection the current-rival list was 33, 21, 13, 18, 37. All 39 choices produced exact agreement on person 33, between updates +9 and +79. A second sweep with fresh draws also selected 33 every time, between +6 and +95. This is one of the ten repeat successes.

### Accuracy before seeing any future

Each rule ranks all 39 survivors. A separate random order, shared across rules in each start, breaks ties. **Conditional** counts correct shortlists among starts that turn out to have an invariant target. **All eligible** divides the same successes by every eligible start, scoring all other starts zero. The tie columns count equal scores at ranks five and six in those two populations. They remain in the analysis. A conditional rate is n/a when there are no invariant starts.

| Setting and first five | Conditional | All eligible | Ties, invariant | Ties, eligible |
| --- | ---: | ---: | ---: | ---: |
| Possession · linear · most current rivals | n/a | 0/217 (0.00%) | 0 | 212 |
| Possession · linear · most prior accusations | n/a | 0/217 (0.00%) | 0 | 3 |
| Possession · linear · lowest degree | n/a | 0/217 (0.00%) | 0 | 201 |
| Possession · linear · highest prestige | n/a | 0/217 (0.00%) | 0 | 181 |
| Possession · linear · lowest prestige | n/a | 0/217 (0.00%) | 0 | 216 |
| Possession · squared · most current rivals | 54/58 (93.10%) | 54/1380 (3.91%) | 47 | 1028 |
| Possession · squared · most prior accusations | 27/58 (46.55%) | 27/1380 (1.96%) | 13 | 284 |
| Possession · squared · lowest degree | 19/58 (32.76%) | 19/1380 (1.38%) | 54 | 1274 |
| Possession · squared · highest prestige | 8/58 (13.79%) | 8/1380 (0.58%) | 53 | 1206 |
| Possession · squared · lowest prestige | 0/58 (0.00%) | 0/1380 (0.00%) | 57 | 1364 |
| Shared · linear · most current rivals | n/a | 0/134 (0.00%) | 0 | 131 |
| Shared · linear · most prior accusations | n/a | 0/134 (0.00%) | 0 | 70 |
| Shared · linear · lowest degree | n/a | 0/134 (0.00%) | 0 | 126 |
| Shared · linear · highest prestige | n/a | 0/134 (0.00%) | 0 | 109 |
| Shared · linear · lowest prestige | n/a | 0/134 (0.00%) | 0 | 134 |
| Shared · squared · most current rivals | 3/4 (75.00%) | 3/94 (3.19%) | 4 | 89 |
| Shared · squared · most prior accusations | 1/4 (25.00%) | 1/94 (1.06%) | 4 | 89 |
| Shared · squared · lowest degree | 0/4 (0.00%) | 0/94 (0.00%) | 4 | 90 |
| Shared · squared · highest prestige | 0/4 (0.00%) | 0/94 (0.00%) | 3 | 82 |
| Shared · squared · lowest prestige | 0/4 (0.00%) | 0/94 (0.00%) | 4 | 92 |

Current rivals are distinct people eligible to exchange a proposal under the model's holding, desire and prestige conditions. The count includes each partner once in either direction. Prior accusations count incoming votes before the trigger round. Degree counts living neighbors. Prestige is the number of living followers plus a holding bonus. Lists can overlap. No test compares predictors head to head or varies a trait experimentally.

### Exploratory sensitivity to ties

The [post hoc tie audit](../e3d/ties.py) varies only the ordering of people with equal scores. For each of the 58 primary targets, count how many survivors score strictly ahead and how many share its score. The target is guaranteed a place if the entire tied group fits. It is possible if fewer than five people are strictly ahead. Unique first means nobody else ties or outranks the target. These are bounds, with no new significance tests.

| Forecast | Guaranteed top five | Registered top five | Possible top five | Unique first |
|---|---:|---:|---:|---:|
| Most current rivals | 53 | 54 | 57 | 41 |
| Most prior accusations | 23 | 27 | 28 | 3 |
| Lowest degree | 11 | 19 | 29 | 1 |
| Highest prestige | 2 | 8 | 11 | 0 |
| Lowest prestige | 0 | 0 | 1 | 0 |

Current rivals put the target first outright 41 times. Of its 54 registered hits, 53 were guaranteed regardless of tie order. Low degree is more sensitive. Its guaranteed 11 hits fall below the 25% mark, whereas the registered tie order yielded 19. The registered verdicts stand.

### How often would low degree pass under new tie orders?

The [exploratory recount](../e3d/followup.py) holds all 58 targets fixed and varies only the independent uniform tie order within each start. If b people have lower degree and t people tie with the target (including the target), the chance of making the list is (5 − b) / t clipped to [0, 1]. Convolving the 58 Bernoulli distributions gives the exact distribution of hits. The minimum clearing both registered tests is 15.

The mean is **16.27 hits**, and **83.70%** of the probability mass reaches 15 or more. The registered result remains 19, with 11 guaranteed and 29 possible. This is a tie sensitivity calculation on these same cases. It gives no replication probability for fresh starts.

### Does demand for an object predict the same people?

In 57 of the 58 invariant starts, the target owned an object. Before redirection, count how many *other* survivors want each person's holding. People without a holding receive zero. Rank everyone using the original tie order. Repeat with only desirers satisfying the model's prestige gap of at most one. Both comparisons use the same 58 primary starts.

| Forecast | Top five hits | Also hit by L31 | L31 alone | Demand alone | Neither |
|---|---:|---:|---:|---:|---:|
| Demand | 52/58 | 51 | 3 | 1 | 3 |
| Eligible demand | 54/58 | 54 | 0 | 0 | 4 |

The eligible-demand list predicts the same 54 targets as L31. Their lists need not be identical. Each person can desire only one object, so becoming a rival by wanting someone else's object adds at most one distinct partner to the eligible demand for one's own holding. The two scores overlap by construction. These comparisons motivate separating possession, active rivalry and network position in a fresh experiment. They change none of the seven decisions.

## Change the future draws

Repeat all 39 choices only for starts with an invariant target. Use the same repaired state and a new independent stream shared across those choices. Require the original ID again in every path. All five repeat categories are mutually exclusive.

| Setting | Repeated | No hits | Partial | All hit, different IDs | New invariant ID | Same invariant ID |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Possession · linear | 0 | 0 | 0 | 0 | 0 | 0 |
| Possession · squared | 58 | 0 | 22 | 24 | 2 | 10 |
| Shared · linear | 0 | 0 | 0 | 0 | 0 | 0 |
| Shared · squared | 4 | 0 | 2 | 2 | 0 | 0 |

Of the 58 primary cases, 22 had at least one miss on the repeat and 24 reached agreement on different people across choices. Another two selected one common person who differed from the first. The remaining ten kept the original ID (17.24% of 58, or 0.72% of 1,380). The 24 splits show that the effect of changing the ballot can itself depend on the future draws.

## Scope

A score predicts selection conditional on a common target. The count of rivals measures involvement in potential conflicts under the lab's proposal rule. It supplies neither the losing side of a visible dispute nor the imputation of guilt in Girard's account (Hoover interview, 2009). Both powerful and marginal people may stand out in that account (see G5). Failure of the two follower-based prestige forecasts bears only on these scores. Low degree counts neighbors. There is no mechanism of protection or retaliation here.

Every legal choice refers to **one accuser**, one initial ballot and a fixed follow-up horizon. Even two matching sweeps cannot imply agreement under every future. The experiment observes public votes after a removal. It contains no measurement of guilt, social protection, ritual substitution or a second sanction. A successful shortlist is a model prediction. [G5](../../claims/claims.yaml) remains open.

## Reproduction

The 1,825 eligible starts and 62 repeats produced **73,593 paths** and 2,964,472 path updates through the first hits or cutoff. Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e3d
python -m eval.e3d --replay
python -m eval.e3d.ties
python -m eval.e3d.followup
python -m eval.e3d --case 40 possession_2 7123
python -m unittest eval.e3d.test_e3d -v
```

The default command checks the [archive](../e3d/trials.jsonl.gz), digest, [ledger](../e3d/outcomes.csv) and [decisions](../e3d/results.json). Replay recomputes trajectories from seed. Only `--write` replaces the evidence after successful generation and replay. See the [scorer](../e3d/score.py) and [tests](../e3d/test_e3d.py).

IDs are zero based. For each sweep the ledger gives the number of paths with a hit, number of distinct targets and largest count for a single ID. The `targets` and `rounds` columns each have 39 slots in order of abstention then ascending legal recipient ID, omitting the removed person and the accuser. A hyphen denotes a miss. Empty fields denote inapplicable quantities. The `repeat_` columns use the same conventions. Each `_five` field lists the five forecast IDs. In archived ballots -1 marks an abstention or the vacant slot. Time zero is the intervention.
