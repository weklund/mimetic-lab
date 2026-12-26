# E3b · The Last Accusation

## What can one surviving accusation change?

In [E3's exploratory analysis](e3.md#exploratory-holdout-analysis), at 40 people with linear copying, the mean advantage of expulsion over clearing reversed when a competing accusation remained. The groups differed before intervention. This protocol precedes all E3b pilots and trials. Change just that vote within the same starting state, measure new hostility, time to concentration and renewed unanimity separately, then test the interaction suggested by E3.

## Starts and eligibility

Use [E3's inputs](e3-design.md#starts-and-eligibility), Python 3.12 and [pinned dependencies](../e2/requirements.txt). Register **N = 40**, fresh seed IDs **4000 through 4599** inclusive. Cross possession and shared-desire rivalry with linear and squared H3 (gamma 1 and 2). Four cells of 600 starts, 2,400 total. Reuse the graph, holdings, models, desires and indexed draws within seed. No initial targets. Ordinary synchronous E2 updates with mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, decay .02, no self votes or recognition. At 20 the E3 threshold requires unanimity and leaves no naturally surviving accusation.

Stop at the **first** E3 trigger in rounds 1 through 600 inclusive, after decay. At least 38 of the other 39 name v. The vote of v is free. Classify each start exactly once.

- No trigger by 600 is a miss.
- All 39 name v is exact entry among non-targets.
- If 38 name v, the remaining non-target h either abstains or accuses another survivor w.
- **Only the last case, h naming w, is eligible.** No waiting for a more convenient trigger, resampling or forcing a vote into an empty state. Report all four counts. Conclusions condition on this entry event within each rule.

## Interventions and coupling

Freeze the complete state at T, including the selected person v, the holdout h and the survivor w. For every eligible start, cross two decisions at that instant.

| Branch | Treatment of v | Vote from h to w |
|---|---|---|
| remove_keep | Expel v and erase incident votes | Keep |
| remove_erase | Same expulsion | Replace with abstention |
| clear_keep | Erase the same incident votes while v stays | Keep |
| clear_erase | Same clearing while v stays | Replace with abstention |

The eligibility decision is locked before edits. An additional identity check changes h's vote to v before erasing incident votes. In both treatments this must yield exactly the same world and state as abstention. Both routes delete the vote. The model has no memory or response to that prior alignment, so equal states with the same draws give one trajectory. Do not count them as separate observations.

Use [E3 deletion and repair](e3-design.md#interventions-at-t), stable original IDs, and the same T repair uniforms in both removal branches. Consume the unused random deletion index in the third stream before repair draws, as in E3. No model changes on clearing. Use the original PCG64 update stream, one shared 40 by 9 array at every update including departed slots. Preserve all other inputs. Observe +1 through +100 even for entry at 600, without further interventions. The edited ballots at +0 contribute to no score. Anyone can accuse again through the ordinary dynamics.

## Claims and units

The first three claims compare **remove_keep against remove_erase**, separately in each of four cells. A positive effect favors the stated claim.

- **L21 · Spread beyond the original pair.** Count distinct unordered pairs with at least one accusation during +1 through +5. Exclude {h,w} in either direction in both branches, even if it breaks and returns. Count each other pair once. Require **at least five additional pairs on average** with the vote kept, one per early update on average. This counts breadth of overt hostility, including votes aimed at w. It need not indicate mutual fighting.
- **L22 · Time to single-target concentration.** Let W be the number of initial updates before any one person receives strictly more than 80% of possible non-self votes among living people. After removal this requires 31/38 and after clearing 32/39. Score 0 at +1, 99 at +100 and 100 for no crossing. Require **at least five fewer rounds on average** with the vote kept, using W(remove_erase) minus W(remove_keep). Retain E3's margin of 5% of follow-up.
- **L23 · Return to exact unanimity.** Score one if any target receives every other living person's vote at least once from +1 through +100, zero otherwise. This requires 38 votes after removal. The new target's own vote is free. Require **at least ten percentage points more hits** with the vote kept, one additional hit per ten starts on average. Hitting 80% alone is insufficient.
- **L24 · Does the last vote matter more after removal?** In each of the **two linear cells**, require **at least five rounds on average** for [W(remove_erase) minus W(remove_keep)] minus [W(clear_erase) minus W(clear_keep)]. This paired interaction tests whether retaining the vote cuts the advantage of departure over clearing by at least E3's margin. E3 suggested the reversal under both linear rules. Show both squared contrasts descriptively, with no decisions for them. The comparison includes the loss of an actor, network and holdings changes and a change in denominator.

## Decisions and descriptive checks

Use all eligible starts within each cell. Require at least 40 per required comparison. Insufficient coverage anywhere required leaves the claim stated and inconclusive. Include ties in mean effects and exclude them from the one-sided exact sign tail. Among d non-ties, sum the fair binomial probabilities from the observed number of wins through d, with p = 1 for all ties. Each comparison must meet both its mean margin and **p <= 1/280** (0.05 divided by 14). Use integer arithmetic for decisions. All required comparisons must pass for reproduced, otherwise refuted on this grid given sufficient coverage. No pooling, optional stopping, tuning or upgrading a descriptive finding.

Report all 14 decisions, win/tie/loss counts and mean effects. In all four branches also report mean early pair count, mean W, counts of crossings and exact hits, and how often the first concentrated target is w among crossings. Record first crossing and exact hit rounds and identities separately. Describe the mean number of distinct reciprocal pairs (both directions in the same round, excluding {h,w}) and distinct people targeted during +1 through +5. Count each pair or person once per window. These measures help distinguish spreading opposition from convergence on the same person.

Archive the starting inputs, entry ballots and eligible branch histories including +0. Recompute the ledger and decisions from the ballots and replay all trajectories. The claim map treats all thresholds, durations and interventions as lab choices. A competing accusation is a public vote. No inference follows about intent, assent, guilt, renunciation, misrecognition, ritual, human conflict or durable peace in G6.
