# E3f · The Model Becomes the Obstacle

**Requiring a direct model link reduced the effect of holding the sought object in both contexts.** Under shared desire, receiving X increased the chance of becoming the first unanimous target by 6.62 percentage points with the surviving accusation kept and 30.25 with it erased. When the holder also had to be the desirer's model, those increases were **0.14 and 19.92 points**. The paired reductions of 6.48 and 10.33 points both cleared the registered two-point threshold and direction test.

Shared desire alone had a different pattern. Requiring it reduced the holding effect by 4.32 points with the vote kept. With the vote erased, the holding effect increased by 0.64 points. The data do not support a uniform decline across all three rules. The difference between contexts is descriptive.

[Registration 29a3c66](https://github.com/weklund/mimetic-lab/blob/29a3c660ec3993765661faa5194188da50bc4378/eval/models/e3f-design.md) preceded implementation and all trials. The [E3e follow-up](e3e.md#did-either-holder-want-x) motivated the question. We used fresh seeds and kept every usable start, including misses and starts with no eligible rivalry over X.

## Eight paired comparisons

| Claim | Comparison in percentage points | Vote kept | Vote erased | Minimum | Grid verdict |
| --- | --- | ---: | ---: | ---: | --- |
| L43 | Holding X rather than Y under possession | +10.93 | +29.62 | 10 | Reproduced |
| L44 | Holding X rather than Y under shared desire | +6.62 | +30.25 | 10 | Refuted |
| L45 | Holding X rather than Y under mimetic rivalry | +0.14 | +19.92 | 10 | Refuted |
| L46 | Allowing early X rivalry under possession | +10.86 | +26.11 | 5 | Reproduced |
| L47 | Allowing early X rivalry under shared desire | +6.69 | +6.30 | 5 | Reproduced |
| L48 | Allowing early X rivalry under mimetic rivalry | +0.14 | +1.56 | 5 | Refuted |
| L49 | Drop in the holding effect from possession to shared desire | +4.32 | -0.64 | 2 | Refuted |
| L50 | Drop in the holding effect from shared desire to mimetic rivalry | +6.48 | +10.33 | 2 | Reproduced |

L44 missed the ten-point margin with the vote kept despite a clear direction. L45 and L48 had only four positive seeds and no negative seeds in that context. Their direction tests fell short. With the vote erased, L45 cleared ten points but L48 still missed five. The holding effect over the whole follow-up can be large even when pausing the first five rounds of rivalry makes little difference. L49 failed with the vote erased. L50 compares the rules directly on each paired seed.

## Who entered the comparison?

We ran 3,200 starts of 40 people under possession and squared copying, seeds 15000 through 18199. Nine had no trigger by 600. At the first trigger, 979 had exact agreement, 784 had an abstaining holdout and 1,428 had a competing accusation. We removed the leading target once in the last group. Fifteen lacked an eligible X. No further starts were lost to a missing Y or nonholder. The same **1,413 seeds** supply every test.

After repair we kept or erased the one remaining vote. We assigned a sought object X and an unwanted object Y both ways between two holders a and b, excluding the accuser and the person already accused. A leaves X with a, B gives X to b. Swapping preserves holding bonuses, though the number of external desirers may change by one. Call the current X holder i and the Y holder j.

Each rule governs every object from +1 onward. All require a distinct living desirer and holder within one prestige point. P allows proposals on possession alone. S requires the holder to want the same object. M adds a current model link **from the desirer to that holder**. Both directions use the same eligibility and separate proposal draws. Each rule has a base path and a pause path that suppresses rivalry over X only at +1 through +5. All 24 paths share future draws within the seed.

Score the first person named by all 38 other survivors by +100. Misses score zero for every individual. We record at least five rounds even if agreement comes earlier. The holding contrast averages the base indicator for i minus that for j across A and B. The early contrast averages the indicator for i on base minus that on pause. This preserves one observation per seed per context.

## How often could rivalry operate?

Count a pair once per update when the rule permits proposals, before the two independent .10 draws and before any pause. A given pair can qualify on multiple updates. An exposed assignment has at least one eligible X pair in the first five updates. A proposal is counted before resolution, mediation and decay. These counts are identical in both contexts because the ballot never feeds into model choice, desire or prestige.

| Assignment · rule | Pair-updates across all objects | Pair-updates for X | Exposed assignments | Assignments with an X proposal |
| --- | ---: | ---: | ---: | ---: |
| A · P | 144,692 | 62,496 | 1,398 | 1,354 |
| A · S | 46,473 | 30,627 | 634 | 613 |
| A · M | 2,387 | 1,184 | 305 | 155 |
| B · P | 143,368 | 61,172 | 1,403 | 1,360 |
| B · S | 44,602 | 28,756 | 627 | 602 |
| B · M | 2,310 | 1,107 | 304 | 150 |

The next table combines A and B for 2,826 assignments per row. Changed means at least one ballot differed between base and pause by +5. The last column compares selection of i on base only among exposed assignments. Those groups differ across rules. They are descriptive and their rates do not enter the tests.

| Vote · rule | Exposed | X proposed | Ballots changed | i selected among exposed |
| --- | ---: | ---: | ---: | ---: |
| keep · P | 2,801 | 2,714 | 2,409 | 314/2,801 (11.21%) |
| keep · S | 1,261 | 1,215 | 1,042 | 190/1,261 (15.07%) |
| keep · M | 609 | 305 | 140 | 4/609 (0.66%) |
| erase · P | 2,801 | 2,714 | 2,535 | 861/2,801 (30.74%) |
| erase · S | 1,261 | 1,215 | 1,189 | 676/1,261 (53.61%) |
| erase · M | 609 | 305 | 298 | 254/609 (41.71%) |

Under M, 609 assignments had an early X opportunity and 305 generated an X proposal. With the accusation erased the holder became the first exact target in 598 base assignments, of which 254 had an early opportunity. The other **344** show why early exposure cannot stand in for the whole holding effect. Later proposals and other routes to selection remain possible. These counts cannot distinguish those routes.

## First exact targets

Each row counts assignments. The four outcomes in each path partition all 2,826 assignments. A miss means no exact agreement through +100.

| Vote · rule | Base i | Base j | Other | Miss | Pause i | Pause j | Other | Miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| keep · P | 314 | 5 | 2,245 | 262 | 7 | 5 | 2,629 | 185 |
| keep · S | 190 | 3 | 2,543 | 90 | 1 | 1 | 2,805 | 19 |
| keep · M | 4 | 0 | 2,816 | 6 | 0 | 0 | 2,824 | 2 |
| erase · P | 861 | 24 | 1,658 | 283 | 123 | 30 | 2,432 | 241 |
| erase · S | 892 | 37 | 1,682 | 215 | 714 | 38 | 1,867 | 207 |
| erase · M | 598 | 35 | 1,789 | 404 | 554 | 35 | 1,822 | 415 |

For example, under M with the vote erased, (598 − 35) / 2,826 gives the 19.92-point holding effect. Comparing 598 to 554 gives the 1.56-point early effect. Tests use paired seed differences, so the assignment counts alone cannot give their sign tails.

**Worked example, seed 15006.** At update 40 person 5 was removed. The surviving accusation went from 39 to 17. In assignment A person 11 held object 15, desired by 15 survivors. Under M, the two eligible early X pair-updates produced two proposals. With the accusation kept, both paths selected 17 at +6. With it erased, base selected 11 at +36 and pause selected 13 at +14. This example illustrates the comparison and has no special weight.

## All sixteen decisions

| Claim | Vote | Positive | Tie | Negative | Mean in points | One-sided p | Pass |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| L43 | keep | 243 | 1168 | 2 | +10.9342 | 5.33012e-70 | Yes |
| L43 | erase | 603 | 799 | 11 | +29.6178 | 1.60369e-162 | Yes |
| L44 | keep | 161 | 1250 | 2 | +6.6171 | 1.14326e-45 | No |
| L44 | erase | 649 | 757 | 7 | +30.2548 | 3.39598e-182 | Yes |
| L45 | keep | 4 | 1409 | 0 | +0.1415 | 0.0625 | No |
| L45 | erase | 475 | 929 | 9 | +19.9222 | 7.60511e-128 | Yes |
| L46 | keep | 241 | 1171 | 1 | +10.8634 | 3.43833e-71 | Yes |
| L46 | erase | 551 | 840 | 22 | +26.1146 | 9.52274e-134 | Yes |
| L47 | keep | 161 | 1252 | 0 | +6.6879 | 3.42114e-49 | Yes |
| L47 | erase | 293 | 986 | 134 | +6.2987 | 5.11126e-15 | Yes |
| L48 | keep | 4 | 1409 | 0 | +0.1415 | 0.0625 | No |
| L48 | erase | 91 | 1278 | 44 | +1.5570 | 3.21419e-05 | No |
| L49 | keep | 152 | 1216 | 45 | +4.3171 | 4.47819e-15 | Yes |
| L49 | erase | 309 | 781 | 323 | -0.6369 | 0.724618 | No |
| L50 | keep | 157 | 1254 | 2 | +6.4756 | 1.74081e-44 | Yes |
| L50 | erase | 440 | 774 | 199 | +10.3326 | 3.604e-22 | Yes |

All tests have 1,413 starts, above the minimum of 40. The mean includes ties. Exclude ties for the inclusive one-sided sign tail under a fair binomial. Require both the observed mean margin and p at most 1/320, using exact integer comparisons before rounding. Each claim needs both contexts. Refuted means the registered requirement failed on this grid.

## Who transmitted the current desire?

This exploratory replay follows each person's desire from initialization. When the desired object changes, record the model copied on that update. A later copy of the same object leaves that source intact. Reacquisition starts a new spell. The source is the immediate transmitter at adoption, even if that person has since left. We do not infer a chain back to the first person ever to want X.

Count eligible M pairs over X before each of the first five updates, once per assignment across both contexts. Repeated observations of a pair can contribute more than once.

| Source of the current desire | Pair-updates | Share |
| --- | ---: | ---: |
| Current X holder | 997 | 43.5% |
| Someone else | 1,196 | 52.2% |
| Unchanged from initialization | 98 | 4.3% |
| Total | 2,291 | 100% |

In 731 of the 2,291 pair-updates the holder also named the desirer as a model. This overlaps the three rows. Mutual links can occur under ordinary model choice. M checks the desirer-to-holder link and allows proposals both ways. It gives no extra weight to a reverse link or previous transmitter.

## Where did the first accusation come from?

For the erased-vote M base paths where the X holder became the first exact target, replay until the first ballot naming the holder. With no prior ballot against that person, copying alone cannot introduce the name. Trace the directed proposal against the holder using the old state and the original draws. The two routes are a seeker accusing X's holder and someone accusing that holder in return while the holder seeks a different object.

| Selected X holders | First accused over X | First accused as seeker of another object | Total |
| --- | ---: | ---: | ---: |
| All erased M base selections of i | 576 | 22 | 598 |
| Subset with no eligible X pair at +1 to +5 | 324 | 20 | 344 |

In the subset, 324/344 (94.2%) first drew an accusation over X after +5. The other 20 first drew one over a different object. This identifies how a name entered the ballot among eventual selections. It cannot tell us how often suppressing later proposals would change the winner. That requires a separate intervention. Both tables are exploratory and leave the 16 registered decisions unchanged.

## Interpretation

Girard's discussion of the master and pupil and of reciprocal imitation in *The Scapegoat* (CBC, 2001) motivates two distinctions. A rival can be the person who originally encouraged imitation, even after the model link changes. Under double mediation the person being copied can in turn imitate the imitator and renew their desire. M uses a current link. It has no special memory of who transmitted a desire and no mechanism that reinforces desire in response to being imitated. Existing accusations can still circulate when a link ends. The observed holding effect is a simulation result. These examples supply no quantitative prediction for it.

The common entry isolates a post-removal rule change. It leaves open how often each rule would generate a crisis from the start. The three rules change competition across all objects, so a lower holding effect can reflect fewer chances to propose as well as different competing votes. A shared object and a current model link cannot show that the desirer copied that object from the holder. Rivalry probabilities and copying are model assumptions. The experiment studies a pathway from G3 through G4 into target selection. It identifies no victim mark, intent or guilt. [G5](../../claims/claims.yaml) remains open.

## Reproduction

Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e3f
python -m eval.e3f --replay
python -m eval.e3f.followup
python -m eval.e3f --case 40 possession_2 15006
python -m unittest eval.e3f.test_e3f -v
```

The [simulator](../e3f/model.py) generated 33,912 paths and 947,790 follow-up updates. The [archive](../e3f/trials.jsonl.gz) includes input states, entry ballots, repairs, plans and path ballots. The [scorer](../e3f/score.py) reconstructs the [ledger](../e3f/outcomes.csv) and [results](../e3f/results.json), including the first five opportunity rounds. [Archive checks](../paired_archive.py) compare the digest and both outputs. Replay regenerates each trajectory. Only `--write` replaces the evidence after replay. The [follow-up](../e3f/followup.py) replays desire sources and first accusations. See the [tests](../e3f/test_e3f.py).

IDs start at zero. Time zero is the intervention. The ledger names paths by context, assignment, rule and variant. A blank target and hit on a run path indicate a miss. The L columns are fractions before conversion to points. The assignment and rule columns ending in `all` and `x` count eligible pair-updates, `proposals` counts directed X proposals, and `changed` records any early ballot difference for that context. The archive uses -1 for abstention or a vacant slot.
