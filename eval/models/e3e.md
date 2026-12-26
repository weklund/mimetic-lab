# E3e · The Object of Desire

**The chance of becoming the first unanimous target increased when a person acquired the object others wanted.** Swapping that object between two holders increased the recipient's selection rate by **11.88 percentage points** with the surviving accusation kept and **30.83 points** with it erased. Receiving an object nobody wanted changed the rate by less than a quarter of a point in either context.

[Registration 2bab4d9](https://github.com/weklund/mimetic-lab/blob/2bab4d9fc28aba6a737d6a58fd65db41b2c04fcc/eval/models/e3e-design.md) preceded implementation and all 3,200 starts. [E3d's exploratory result](e3d.md#does-demand-for-an-object-predict-the-same-people) motivated the question. Its observations never enter these decisions. E3e includes every usable start, even if a path misses agreement. It does not require the same person to be selected under every ballot.

## Six paired comparisons

All effects below are percentage points. The two columns use the same starts and random draws. A pass required the registered magnitude and exact direction test in both columns.

| Claim | Vote kept | Vote erased | Required gain | Grid verdict |
| --- | ---: | ---: | ---: | ---: |
| L37 · Bare possession | +0.09 | +0.20 | +1 | Refuted |
| L38 · Holding the sought object | +11.88 | +30.83 | +10 | Reproduced |
| L39 · Redirected desire | +9.84 | +28.13 | +5 | Reproduced |
| L40 · Early rivalry | +11.99 | +27.73 | +5 | Reproduced |
| L41 · Fewer connections | +4.60 | +13.09 | +2 | Reproduced |
| L42 · Lack of protection | +1.24 | +1.90 | +2 | Refuted |

- **Ownership and desire.** Compare giving an unwanted object to a nonholder (L37) with swapping sought X and unwanted Y between two owners at fixed holding bonuses (L38). L37 includes the bonus and its downstream effects. L38 can also change whether X's holder wants X. L39 moves half the initial demand for X, rounded down, to Y while keeping ownership fixed. The selection advantage of holding X then shrank to 2.04 points with the vote kept and 2.70 with it erased.
- **Rivalry.** L40 compares ordinary proposals with a five-update pause on proposals about X, in both directions. With the vote kept, the X holder was the first exact target on 334 of 2,744 base paths and only 5 of 2,744 paused paths. With it erased the counts were 865 and 104. Other objects, desires, copying and the holding bonus remained active throughout.
- **Network position.** In L41 the holder of X had four fewer neighbors in the thin path than in the thick path. Each path transferred two edges between holders in opposite directions. This changed the risk of selection while preserving initial model links, edge count and the degrees of all other people. It estimates this joint change to the two neighborhoods.
- **Temporary protection.** In L42 two neighbors refused to accuse the X holder during the first five updates. Both directional tests passed. Both effects fell short of the two-point margin. The erased estimate was 1.8950 points. No threshold was adjusted. Refusal prevents immediate unanimity against that person by construction. At +20, fifteen updates after refusal ended, mean vote shares were still lower by 1.13 points with the ballot kept and 1.85 with it erased. That diagnostic has no pass criterion.

The larger effects with erasure are descriptive comparisons between contexts. We did not register a test of their differences.

## One start in detail

Seed 11019 is the first usable start in which the target followed X under both assignments with the competing vote kept. In round 72 person 29 was removed. Person 1 still accused 31. Twenty-three survivors wanted object 0 and nobody wanted object 14. Neither of the two owners wanted object 0.

| Who holds object 0 | Who holds object 14 | First exact target, base | First exact target, rivalry over 0 paused |
|---|---|---|---|
| 4 | 7 | 4 at +73 | 31 at +11 |
| 7 | 4 | 7 at +66 | 31 at +11 |

This example was selected for illustration. The paired effects include unchanged targets, partial responses and misses. Only 64 of 1,372 starts with the ballot kept and 246 with it erased followed X under both assignments.

## Coverage and controls

We ran 40-person groups with possession rivalry and squared copying. Stop at the first post-decay trigger by update 600. There were 10 misses, 990 exact entries, 808 abstaining holdouts and **1,392 competing votes**. Remove the leading target once and repair the links. Exclude the accuser and the original recipient from the focal pool. Choose by pre-vote demand with a fixed tie order. Twenty starts lacked an eligible holding with at least three desirers. No further starts lacked an unwanted holding or a nonholder.

For the remaining **1,372 starts**, person a held X, person b held Y, and person c held nothing. The count of X desirers includes any owner. Neither a nor b wanted X in 539 starts, only a in 275, only b in 285 and both in 273. All 1,372 admitted the protection comparison. Network transfers were feasible in both directions for 1,131, only from a for 87, only from b for 102 and neither for 52. Only L41 uses the smaller denominator.

Assignment A keeps a and b's holdings and B exchanges them. Use **i** for the assigned X holder and **j** for the other original owner. In bare, j gives Y to c. Contexts keep and erase the one remaining accusation. Every comparison shares the same future draws indexed by original person and update within a start. Exchanging object labels everywhere in both holdings and desires reproduced every base A ballot in **2,744 of 2,744 controls**. Controls contribute no statistical observations.

## How to read the scores

Each person's selection indicator is one for the first exact target through +100 and zero otherwise. Exact agreement requires all 38 other survivors to name that person. The target's own vote is free. Only the first hit counts, even when the path continues through +20 for the diagnostic.

Within each assignment let D be the indicator for i minus that for j. For L37 use half the change in j's advantage over c from bare to base. For L38 use base D. For L39 subtract split D from base D. For L40 and L42 subtract i's indicator on the modified path from its base indicator. For L41 subtract i's thick indicator from its thin indicator. Average each difference across A and B within the same seed. Each seed contributes exactly once per context and comparison.

| Claim | Context | Starts | Wins | Ties | Losses | Points | One-sided p | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L37 | keep | 1372 | 10 | 1357 | 5 | +0.0911 | 0.150879 | No |
| L37 | erase | 1372 | 18 | 1344 | 10 | +0.2004 | 0.0924667 | No |
| L38 | keep | 1372 | 265 | 1104 | 3 | +11.8805 | 6.76464e-75 | Yes |
| L38 | erase | 1372 | 609 | 754 | 9 | +30.8309 | 3.18878e-167 | Yes |
| L39 | keep | 1372 | 180 | 1174 | 18 | +9.8397 | 4.25528e-35 | Yes |
| L39 | erase | 1372 | 433 | 908 | 31 | +28.1341 | 4.53024e-92 | Yes |
| L40 | keep | 1372 | 266 | 1106 | 0 | +11.9898 | 8.43376e-81 | Yes |
| L40 | erase | 1372 | 568 | 790 | 14 | +27.7332 | 3.24653e-148 | Yes |
| L41 | keep | 1131 | 119 | 982 | 30 | +4.5977 | 4.79167e-14 | Yes |
| L41 | erase | 1131 | 273 | 839 | 19 | +13.0858 | 4.24248e-59 | Yes |
| L42 | keep | 1372 | 36 | 1333 | 3 | +1.2391 | 1.80444e-08 | No |
| L42 | erase | 1372 | 54 | 1316 | 2 | +1.8950 | 2.21628e-14 | No |

The mean includes ties. For the sign test, exclude zero differences and take the inclusive upper tail of a fair binomial at the observed wins. Require at least 40 starts before dropping ties, the registered mean margin and p at most 1/240. The scorer compares exact integers before rounding. A refuted claim failed its registered criterion on this grid. A small effect can have a clear direction and still fail.

## First targets and follow-up votes

These descriptive counts combine A and B in each row. Hits partition into i, j, c and other. A miss by +100 contributes zero for every person's indicator. Early counts refer to i as the first exact target by +5. The last column is the mean fraction of the 38 possible votes for i at +20 on all listed paths.

| Context · path | Paths | Hits | Miss | i | j | c | Other | i by +5 | i share at +20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| keep · base | 2744 | 2537 | 207 | 334 | 8 | 11 | 2184 | 0 | 13.70% |
| keep · bare | 2744 | 2530 | 214 | 348 | 6 | 14 | 2162 | 0 | 13.94% |
| keep · split | 2744 | 2525 | 219 | 172 | 116 | 10 | 2227 | 0 | 6.83% |
| keep · pause | 2744 | 2600 | 144 | 5 | 4 | 7 | 2584 | 0 | 0.78% |
| keep · thin | 2262 | 2142 | 120 | 319 | 4 | 5 | 1814 | 0 | 14.61% |
| keep · thick | 2262 | 2108 | 154 | 215 | 9 | 8 | 1876 | 0 | 11.74% |
| keep · protect | 2744 | 2536 | 208 | 300 | 8 | 11 | 2217 | 0 | 12.57% |
| erase · base | 2744 | 2504 | 240 | 865 | 19 | 22 | 1598 | 12 | 31.71% |
| erase · bare | 2744 | 2510 | 234 | 880 | 16 | 30 | 1584 | 14 | 32.19% |
| erase · split | 2744 | 2465 | 279 | 415 | 341 | 21 | 1688 | 1 | 16.19% |
| erase · pause | 2744 | 2552 | 192 | 104 | 23 | 30 | 2395 | 0 | 4.22% |
| erase · thin | 2262 | 2141 | 121 | 860 | 11 | 17 | 1253 | 18 | 36.65% |
| erase · thick | 2262 | 2056 | 206 | 564 | 24 | 25 | 1443 | 5 | 27.84% |
| erase · protect | 2744 | 2505 | 239 | 813 | 20 | 23 | 1649 | 0 | 29.85% |

## Did either holder want X?

This exploratory analysis counts how many of a and b wanted X at entry, then counts how many ever wanted X in the five states used to propose rivalry at +1 through +5. Each definition partitions all 1,372 starts separately. We replay the original desire stream for both assignments. Neither votes nor ownership labels change it at fixed bonuses. Group membership always uses the unsplit stream, even for L39.

| Timing · holders wanting X | Seeds | Kept L38 | L39 | L40 | Erased L38 | L39 | L40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Entry · neither | 539 | +9.28 | +8.53 | +9.18 | +25.23 | +25.70 | +24.21 |
| Entry · one | 560 | +12.41 | +9.55 | +12.50 | +31.61 | +27.41 | +30.09 |
| Entry · both | 273 | +15.93 | +13.00 | +16.48 | +40.29 | +34.43 | +29.85 |
| Five updates · neither | 474 | +8.44 | +7.81 | +8.33 | +24.05 | +23.95 | +23.00 |
| Five updates · one | 582 | +12.63 | +10.40 | +12.71 | +31.70 | +29.73 | +30.15 |
| Five updates · both | 316 | +15.66 | +11.87 | +16.14 | +39.40 | +31.49 | +30.38 |

All effects are paired means in percentage points. In the 474 starts with neither holder interested throughout the window, suppressing early X rivalry still reduced selection of X's holder by 8.33 points with the accusation kept and 23.00 points with it erased. The possession rule permits proposals against an uninterested owner. Shared desire elsewhere or later is possible. These groups differ in other ways and cannot identify the effect of imposing a shared-desire rule.

## Where did selection go after temporary refusal?

This second exploratory comparison pairs each base path with its two-neighbor refusal path. A veto changes an early ballot. Away counts a first exact target of i in base followed by someone else or a miss under refusal. Into counts the reverse switch. Each context has two assignments per seed.

| Context | Pairs | Veto | Away | To someone else | To a miss | Into i | Net away |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Kept | 2,744 | 736 | 37 | 33 | 4 | 3 | 34 |
| Erased | 2,744 | 1,026 | 54 | 47 | 7 | 2 | 52 |

Among switches away, 33/37 and 47/54 ended in exact agreement on a different person. None of those replacements belonged to the panel. All switches away involved a base hit **after** +5, so none merely blocked an already imminent exact hit during the refusal. A miss means no exact agreement by +100. Both follow-ups are descriptive and leave all twelve registered decisions unchanged.

## Scope

L38 to L40 concern how a position in object rivalry can steer later selection through hostility copying. The claim map links that pathway to G3 and G4 and retains G5 for the identity measured. Possession permits rivalry without shared desire or a direct model link. Objects can remain salient. The experiment identifies no victim mark and supplies no evidence of guilt.

L41 varies network exposure at both holders. Degree alone cannot establish who would intervene. L42 measures passive refusal only. It omits the prospect of vengeance discussed by Johnathan Bi in his fourth Girard lecture, active defense against accusers and the risk of becoming a target described in Girard's discussion with David Cayley (*The Scapegoat*, CBC, 2001), and voluntary substitution as in Judah's offer for Benjamin. There is no defender-risk rule. The missed L42 margin leaves those mechanisms untested. [G5](../../claims/claims.yaml) remains open.

The [follow-up script](../e3e/followup.py) checks the registered evidence before recomputing the two tables. The study covers one model setting, one removal, two residual-ballot contexts and one follow-up horizon.

## Reproduction

Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e3e
python -m eval.e3e --replay
python -m eval.e3e.followup
python -m eval.e3e --case 40 possession_2 11019
python -m unittest eval.e3e.test_e3e -v
```

The [simulator](../e3e/model.py) produced 36,488 intervention paths and 1,431,136 path updates, excluding label controls. The [archive](../e3e/trials.jsonl.gz) preserves inputs, entry, plans and ballots, including controls. The [scorer](../e3e/score.py) and [archive checks](../paired_archive.py) verify the digest, [ledger](../e3e/outcomes.csv) and [decisions](../e3e/results.json). Replay regenerates the trajectories. Only `--write` replaces evidence after generation and replay. See [tests](../e3e/test_e3e.py).

IDs start at zero. The ledger names each path by context, assignment and variant. Its `target` and `hit` fields record the first exact ID and relative update. Both are blank for a miss. A missing branch has no `votes20` value. On an observed branch that field counts votes for i at +20. The L columns store within-seed differences as fractions before conversion to points. An archived ballot uses -1 for abstention or a vacant slot. Time zero is the intervention.
