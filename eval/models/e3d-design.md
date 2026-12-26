# E3d · The Marks of the Victim

## Prediction before redirection

Can we identify, before the surviving accuser chooses a recipient, someone who becomes the first unanimous target under **every legal choice** by that accuser? [E3c's exploratory comparison](e3c.md#exploratory-four-branch-analysis) found 57 such matches in four futures out of 515 eligible starts with squared possession rivalry. That observation motivates the primary setting and the need for an exhaustive comparison. It supplies no E3d observations.

This registration fixes the design before E3d implementation, pilots, simulations or scoring. A match across choices could depend entirely on the particular future random draws. We will also change those draws.

## Sample and entry

- Primary setting: possession rivalry with squared copying, 3,200 fresh seed IDs 7000 through 10199. This allocates most starts to the setting where E3c found the most four-way matches. Its prevalence is unknown under the stricter definition.
- Descriptive checks: possession with linear copying, shared desire with linear copying and shared desire with squared copying each reuse IDs 7000 through 7399. Total 4,400 starts. Never pool settings, add seeds, replace a miss or seek a later trigger.
- Use [E3c entry](e3c-design.md#grid-and-entry) unchanged. Start with 40 people and no targets. Synchronous H3, mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, decay .02, recognition and self votes off. Trigger on the first post-decay ballot with at least 38 of 39 possible votes for v by update 600. Count misses, exact entries, abstaining holdouts and competing votes separately.
- Only a competing vote h against another survivor w qualifies. Remove v once, using [E3 deletion and repair](e3-design.md#interventions-at-t) and the same third stream, including its unused initial deletion draw. Preserve original IDs. The target's own vote is free.

## Forecasts fixed at the repaired state

Before evaluating **any** future, rank all 39 survivors, including h and w, by each of the following five rules. Each outputs a shortlist of exactly five IDs. No rule reads the residual ballot, the future draws, future ballots or the eventual match status. The same uniformly shuffled order of ascending living IDs breaks ties for all rules in a start. Use NumPy PCG64 from child index 3 of SeedSequence([40, seed]). Report ties across the fifth and sixth positions and lists for every eligible start.

| Claim | First five in this order | Definition |
|---|---|---|
| L31 | Most current rivals | Number of distinct living people with whom the survivor could exchange a proposal in the first rivalry stage, before stochastic gates. For each desirer and distinct living holder, require absolute prestige difference at most one and, under shared desire, that the holder also wants the object. Count both endpoints. Deduplicate a pair eligible through two objects. |
| L32 | Most prior accusations | Total incoming votes through T minus one, counting repeated votes. Exclude the trigger round. |
| L33 | Lowest degree | Fewest living neighbors after removal. |
| L34 | Highest prestige | Most living followers plus the holding bonus after repair. |
| L35 | Lowest prestige | Fewest by the same measure. |

These are separate forecasts. Overlapping lists are allowed. Five names cover 5/39 of the population. Under a uniform independent guess this is the exact success probability even when the actual targets have a nonuniform distribution. A pass is predictive, with no claim that a trait causes selection. Rival exposure comes from the model's proposal rule. Neither degree nor prestige directly measures protection or marginality. The [G5 question](../../claims/claims.yaml) about whether guilt explains selection remains outside the model.

## Exhaustive choices and new draws

1. From the same repaired state set h's sole remaining ballot to abstention or to each of the 38 other survivors, including w. The accuser cannot self-name but may become the target. Nothing else varies across these 39 paths. Use the continuing update stream with identical original-ID-indexed draws across choices. No further removal.
2. Measure the **first** exact target from +1 to +100 inclusive. Exact means all 38 other survivors name the same individual. Stop recording each path at this hit or +100. Agreement time may vary. A miss contributes no identity.
3. An invariant target requires 39 observed first exact hits with one identical ID. Classify every eligible start as no hits, partial (1 to 38 hits), complete with different targets, or invariant. Report distinct IDs, hit counts and the largest count for any one target. A single miss rules out invariance.
4. For **each invariant start only**, repeat the exhaustive comparison from the identical pre-vote repaired state with fresh shared update draws, PCG64 child index 4 of SeedSequence([40, seed]) starting at its first draw. L36 succeeds for this start only if all 39 choices again reach the **original** invariant target. A new invariant ID, disagreement or any miss counts as a loss. Report those categories. Never choose the more favorable stream.

## Seven primary decisions

Use the squared possession setting alone. One observation per qualifying seed for each test. Branches are never independent samples. For each row require at least 40 observations in the specified denominator, the stated margin and an inclusive one-sided binomial upper tail at most 1/140 (0.05 divided by seven) under its null probability. Compare rational thresholds with integer arithmetic. Too few observations leaves the claim stated and inconclusive. Otherwise record reproduced if both criteria pass or refuted on this grid if either fails. No fitting, resampling, optional stopping or changes to margins.

| Claim | Denominator | Success | Margin | Null probability |
|---|---|---|---|---|
| L30 | All eligible starts | Invariant target | More than 5% | 1/20 |
| L31 to L35 separately | Invariant starts | First five include that target | At least 25% | 5/39 |
| L36 | Invariant starts | Identical invariant target with fresh draws | Strict majority | 1/2 |

The lab asks whether invariance exceeds one start in twenty, whether a five-person list achieves roughly twice uniform coverage and whether a majority persist on a second draw. These thresholds are design choices. Conditional accuracy answers **who**, given that an invariant target occurs. It cannot predict whether there will be one. Also give successful forecasts divided by all eligible starts, counting noninvariance as zero, to expose this distinction.

## Evidence and limits

For each setting publish coverage, outcome categories, forecast counts, repeat outcomes, target roles (h, w, other) and a per-start ledger. Archive initial inputs and entry ballots, the common trigger and repaired state, pre-vote features and rankings, and every primary and repeat ballot through its endpoint. Verify summaries from the archive and replay from seed. A fixed accuser, one immediate removal, a 100-update horizon and common draws delimit the claim. The study cannot identify a victim under every accuser or random future. It measures public agreement without a ritual, second sanction or evidence of guilt.
