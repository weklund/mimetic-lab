# E3b · The Last Accusation

**One surviving accusation reversed the mean effect of removal under linear copying.** With the last vote erased, removing the main target delayed concentration compared with clearing the same incident votes while everyone stayed. With that vote intact, the groups that lost the main target concentrated sooner. This held under both rivalry rules. Squared copying gave a mixed picture.

The [preregistration](https://github.com/weklund/mimetic-lab/blob/ef0eb2b6443c0bd85934cda48051a01d3dac251e/eval/models/e3b-design.md) preceded implementation and all 2,400 starts. The [claim map](../../claims/claims.yaml) requires every registered comparison for each claim to pass. Decisions apply to these model settings.

| Claim | Registered requirement | Passed | Verdict |
|---|---|---:|---|
| L21 | Keeping the vote adds at least five other hostile pairs over five updates | 3/4 | Refuted |
| L22 | Keeping the vote shortens the wait for concentration by at least five rounds | 3/4 | Refuted |
| L23 | Keeping the vote adds at least ten percentage points of exact unanimity within 100 rounds | 2/4 | Refuted |
| L24 | Keeping the vote reduces the delay from departure by at least five rounds under linear copying | 2/2 | Reproduced |

## Same people, different vote

The [E3 holdout analysis](e3.md#exploratory-holdout-analysis) compared different groups. Here, at the first trigger, 38 of the 39 people other than v name v. The remaining person h accuses another survivor w. Copy that exact state four times. Either remove v or clear all votes to and from v with everyone staying. In each treatment either retain h's accusation or replace it with an abstention. All other votes disappear. Reuse the same future draws by original ID. There is no further intervention.

In **all 951 eligible starts**, changing h's vote to v before intervention gave the same full state as abstaining in both treatments. Both edits leave h with no vote once votes against v are cleared. Model links, desires, repair draws and the graph within each treatment agree. The model cannot remember which route led there. These matching states count once.

### Who entered

We used seeds 4000 through 4599 in each setting, with 40 people and up to 600 rounds to reach the first trigger. At 20 the trigger requires all 19 votes and leaves no competing accusation. Possession rivalry allows a conflict when someone wants an object held by another person. Shared desire also requires the holder to want it. Linear and squared copying weight a target by the count of supporting votes or its square. An exact entry has all 39 other people voting for v. The main target's own vote is free. Misses, exact entries and abstaining holdouts have no follow-up. Each row has its own eligible seeds.

| Rivalry · copying | Starts | Misses | Exact | Abstention | Eligible |
|---|---:|---:|---:|---:|---:|
| Possession · linear | 600 | 148 | 77 | 71 | 304 |
| Possession · squared | 600 | 0 | 175 | 164 | 261 |
| Shared · linear | 600 | 57 | 169 | 144 | 230 |
| Shared · squared | 600 | 0 | 241 | 203 | 156 |

There were 205 misses, 662 exact entries and 582 abstaining holdouts. The remaining 951 cases generated 3,804 follow-up paths. The four settings reuse seed IDs. Differences across settings may reflect who entered.

## L24 · Does the effect depend on departure?

Concentration means **more than 80%** of the other living people name one target. Count initial updates without concentration through +100. A crossing at +1 scores zero and no crossing scores 100. Exclude the intervention snapshot. The threshold is 31 of 38 after removal and 32 of 39 after clearing. The denominator is fixed within each keep versus erase comparison.

Each gap is the mean wait after removal minus the mean wait after clearing. A positive gap means removal delayed concentration. The interaction subtracts the gap with the accusation retained from the gap with it erased. Values are in rounds.

| Rivalry · copying | Cases | Erased gap | Kept gap | Interaction | Scope |
|---|---:|---:|---:|---:|---:|
| Possession · linear | 304 | 18.72 | -17.99 | 36.71 | Registered |
| Possession · squared | 261 | 0.18 | 1.10 | -0.92 | Descriptive |
| Shared · linear | 230 | 12.34 | -9.67 | 22.01 | Registered |
| Shared · squared | 156 | 10.66 | 1.13 | 9.53 | Descriptive |

Under linear possession rivalry, the last accusation shortened the wait after removal by 32.55 rounds while lengthening it after clearing by 4.17. The resulting 36.71-round interaction uses unrounded totals. Under linear shared desire the interaction was 22.01 rounds. L24 required the interaction to reach at least five rounds and pass the sign test. The observed sign reversals are an additional description. The two squared interactions have no pass marks.

## L21 to L23 · What changes after removal?

- **Spread.** Count distinct unordered pairs with an accusation in either direction over +1 to +5, excluding the original pair {h,w} even after a reversal. L21 uses kept minus erased. Many people targeting w can add many pairs without fighting each other.
- **Concentration.** L22 uses the erased wait minus the kept wait. The two removal branches have identical populations. This estimates the effect of keeping one vote at intervention. A later update may generate the accusation again.
- **Exact agreement.** L23 uses the percentage point difference in the share of runs reaching all 38 possible votes for any one survivor by +100, kept minus erased. The target may differ from the first person to cross 80%. This is agreement among non-targets only.

In possession rivalry with squared copying, 234 of 261 paths reached exact agreement in **each** removal branch. Sixteen seeds did so only with the vote retained and sixteen only with it erased. An unchanged overall rate can conceal a change in individual paths. With shared desire and squared copying the gain was 5.77 points, short of ten.

## All registered decisions

Each row pairs branches within eligible seeds. W / T / L counts positive, zero and negative effects. Means include ties. The exact one-sided sign tail drops ties. All cells cleared the 40-pair minimum. A pass requires both the stated margin and p at most 1/280, correcting across 14 comparisons. Effects are in pairs for L21, rounds for L22 and L24, and percentage points for L23. Reported figures are rounded. Decisions use integer comparisons.

| Claim | Rivalry · copying | Pairs | Mean | Margin | W / T / L | p | Pass |
|---|---|---:|---:|---:|---:|---:|---:|
| L21 | Possession · linear | 304 | 16.00 | 5 | 232 / 13 / 59 | 1.022e-25 | Yes |
| L21 | Possession · squared | 261 | 0.74 | 5 | 137 / 11 / 113 | 0.07281 | No |
| L21 | Shared · linear | 230 | 19.44 | 5 | 191 / 10 / 29 | 9.754e-31 | Yes |
| L21 | Shared · squared | 156 | 18.51 | 5 | 127 / 6 / 23 | 6.251e-19 | Yes |
| L22 | Possession · linear | 304 | 32.55 | 5 | 203 / 31 / 70 | 1.718e-16 | Yes |
| L22 | Possession · squared | 261 | 3.42 | 5 | 133 / 30 / 98 | 0.01254 | No |
| L22 | Shared · linear | 230 | 26.05 | 5 | 167 / 16 / 47 | 2.915e-17 | Yes |
| L22 | Shared · squared | 156 | 17.55 | 5 | 128 / 8 / 20 | 9.021e-21 | Yes |
| L23 | Possession · linear | 304 | 36.51 | 10 | 122 / 171 / 11 | 3.802e-25 | Yes |
| L23 | Possession · squared | 261 | 0.00 | 10 | 16 / 229 / 16 | 0.57 | No |
| L23 | Shared · linear | 230 | 38.26 | 10 | 106 / 106 / 18 | 1.157e-16 | Yes |
| L23 | Shared · squared | 156 | 5.77 | 10 | 13 / 139 / 4 | 0.02452 | No |
| L24 | Possession · linear | 304 | 36.71 | 5 | 172 / 50 / 82 | 8.391e-09 | Yes |
| L24 | Shared · linear | 230 | 22.01 | 5 | 106 / 62 / 62 | 0.0004274 | Yes |

## All four branches

Early columns are means over eligible starts. Pairs and reciprocal pairs exclude {h,w}. Reciprocity requires accusations in both directions during the same update. The targets column counts distinct people named in the first five updates, including w if named. The last columns are counts over 100 updates. **First w** gives cases first concentrating on the competing target w divided by all cases reaching concentration. Exact counts refer to any target.

| Rivalry · copying | Branch | Cases | Pairs | Reciprocal | Targets | Wait | First w | Exact |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Possession · linear | remove + keep | 304 | 49.76 | 0.88 | 2.71 | 22.71 | 227 / 285 | 141 |
| Possession · linear | remove + erase | 304 | 33.76 | 0.91 | 2.27 | 55.25 | 46 / 178 | 30 |
| Possession · linear | clear + keep | 304 | 61.09 | 1.47 | 3.75 | 40.70 | 138 / 258 | 30 |
| Possession · linear | clear + erase | 304 | 56.29 | 1.69 | 3.86 | 36.53 | 38 / 261 | 42 |
| Possession · squared | remove + keep | 261 | 56.54 | 1.46 | 5.19 | 24.33 | 159 / 245 | 234 |
| Possession · squared | remove + erase | 261 | 55.80 | 1.73 | 5.31 | 27.75 | 9 / 246 | 234 |
| Possession · squared | clear + keep | 261 | 58.36 | 1.49 | 5.31 | 23.23 | 175 / 252 | 247 |
| Possession · squared | clear + erase | 261 | 58.66 | 1.78 | 5.52 | 27.57 | 11 / 250 | 241 |
| Shared · linear | remove + keep | 230 | 45.17 | 0.66 | 2.10 | 14.05 | 198 / 224 | 136 |
| Shared · linear | remove + erase | 230 | 25.73 | 0.69 | 1.63 | 40.10 | 29 / 175 | 48 |
| Shared · linear | clear + keep | 230 | 51.31 | 0.96 | 2.60 | 23.72 | 155 / 217 | 89 |
| Shared · linear | clear + erase | 230 | 38.91 | 1.09 | 2.41 | 27.76 | 28 / 209 | 51 |
| Shared · squared | remove + keep | 156 | 40.81 | 0.49 | 1.91 | 7.72 | 150 / 155 | 151 |
| Shared · squared | remove + erase | 156 | 22.30 | 0.45 | 1.47 | 25.28 | 17 / 144 | 142 |
| Shared · squared | clear + keep | 156 | 43.29 | 0.63 | 2.17 | 6.60 | 151 / 156 | 156 |
| Shared · squared | clear + erase | 156 | 29.13 | 0.65 | 1.85 | 14.62 | 16 / 156 | 156 |

Under linear copying with shared desire, w was the first focus in 198 of 224 crossings after removal with the accusation kept, compared with 29 of 175 with it erased. These denominators depend on whether a path crossed. They describe the focus of the crowd, without a separate decision about identity.

## Exploratory target identity analysis

Under squared copying with possession rivalry, both removal branches reached exact agreement in **234 of 261** cases. Of the 218 cases reaching it in both branches, 142 had different first unanimous targets. In 130 of those 142, keeping the vote led to w while erasing it led to another person. The remaining 12 changed between two other people.

The [post hoc audit](../e3b/followup.py) compares the first exact targets after intervention, regardless of which person crossed 80% first. **Both** counts matched cases with exact agreement on both paths. Among those, **different** counts changes of identity. Read direction from erased to kept. Toward w means w only when retained. Away means w only when erased. The last two columns can sum to less than the number of changes.

| Intervention | Rivalry | Copying | Starts | Exact kept / erased | Both | Different | Toward w | Away from w |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Clear | Possession | Linear | 304 | 30 / 42 | 17 | 2 | 2 | 0 |
| Clear | Possession | Squared | 261 | 247 / 241 | 230 | 168 | 150 | 0 |
| Clear | Shared | Linear | 230 | 89 / 51 | 29 | 13 | 13 | 0 |
| Clear | Shared | Squared | 156 | 156 / 156 | 156 | 135 | 135 | 0 |
| Remove | Possession | Linear | 304 | 141 / 30 | 19 | 6 | 6 | 0 |
| Remove | Possession | Squared | 261 | 234 / 234 | 218 | 142 | 130 | 0 |
| Remove | Shared | Linear | 230 | 136 / 48 | 30 | 23 | 23 | 0 |
| Remove | Shared | Squared | 156 | 151 / 142 | 138 | 119 | 119 | 0 |

The zero away counts describe these paired observations. They establish no general rule. Eligibility for this identity comparison depends on both outcomes and w was already implicated before the intervention. Redirecting a vote toward randomly selected alternatives would separate that prior history from the effect of naming a person. None of these descriptive counts changes L23 or any registered decision.

## Limits

The experiment identifies a within-model effect at a specific kind of entry. Removal changes who remains, holdings and model links. Clearing votes while retaining the group is an imposed control. The comparison cannot establish a response to a public sanction or an act of forgiveness. A larger number of hostile pairs can coexist with a common target. Timing single-target concentration does not measure the duration of diffuse conflict or the restoration of peace. G4 and G6 remain open.

**Camps and rivals.** In CBC *Ideas*, *The Scapegoat* (2001), Girard describes several centers of conflict coalescing into two. E3b has no measure of stable opposing camps. Reciprocal votes alone cannot establish the shared desire or mirroring of Girard's doubles. A count of two targets also leaves the affiliations of their accusers unknown.

**Accusation and dissent.** Here h accuses w. In the CBC discussion of the Gospel minority, dissenters defend the original victim's innocence and are themselves at risk. These ballots record no such defense by h or w. The first person to draw unanimous votes is a voting outcome. No second expulsion or collective judgment of guilt is modeled.

**Assent and recurrence.** The victim's own assent, described as an ideal in the discussion of Job, is outside the non-target vote count. The model has no belief in guilt, misrecognition, revelation of innocence, attribution of peace to the victim, divinization or ritual. In the CBC account, peace can fade and renewed rivalry prompt ritual with a substitute. Here observation begins at the first update and lasts 100 rounds. The clock requires no preceding peace or ritual cycle. L23 measures reaching exact agreement after intervention. Entry itself had a holdout.

## Reproduction

Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e3b
python -m eval.e3b --replay
python -m eval.e3b.followup
python -m eval.e3b --case 40 shared_1 4001
python -m unittest eval.e3b.test_e3b -v
```

The default command verifies the decoded [archive](../e3b/trials.jsonl.gz) against the [ledger](../e3b/outcomes.csv) and [results](../e3b/results.json), including the digest. Replay regenerates every trajectory. The explicit `--write` option regenerates and replays the evidence before replacement. See the [simulator](../e3b/model.py), [scorer](../e3b/score.py) and [boundary and replay tests](../e3b/test_e3b.py).

IDs are zero based. The follow-up path starts at the intervention ballot at index zero. Vacant slots and abstentions use -1. Blank event fields mean no such event or no observation. `other` is w, `focus` the first concentrated target and `unanimous` the first exact target. The ledger stores L23 as a per-start difference in binary outcomes. Multiply the cell mean by 100 for points. The L24 column is also present for descriptive squared comparisons.
