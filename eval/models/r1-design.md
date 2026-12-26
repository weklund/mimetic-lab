# R1 · Robustness and Replication

[Priority 1](https://github.com/weklund/mimetic-lab/issues/65) asks which results survive a change in assumptions. This file fixes our choices before writing R1 simulation code, pilots or trials. The reference is [main at PR #64](https://github.com/weklund/mimetic-lab/tree/0fc629fb9abd68dab0432bc4d36b7b6819e7126f). The other [research priorities](../../ROADMAP.md#research-priorities) remain separate.

## Selection and predictions

Choose one result for each link we can intervene on, from group timing through the identity of the next target. These five cover different questions, have numerical thresholds, and admit matched interventions in a common 40-person possession model. We select them with knowledge of earlier results. The new predictions apply to a fresh sample. They do not rescore the old papers, pool contexts, test all their arms or alter a prior verdict.

| Claim | Original comparison | Registered prediction in the common setting |
| --- | --- | --- |
| L82 | [L13](e2b.md) | Squared copying cuts the mean capped wait for exact agreement by at least 20% relative to linear copying. |
| L83 | [L18](e3.md) | Removing the leading target buys at least five more updates before concentration than removing a random person. |
| L84 | [L25](e3c.md) | Changing the one surviving vote increases selection of its named recipient by at least 20 percentage points. |
| L85 | [L38](e3e.md) | Holding the sought object increases selection by at least ten points in each of the kept and erased vote contexts. |
| L86 | [L78](e3h.md) | With erasure and withdrawal, adding sanctions to the same invitations switches the first unanimous target on more than 5% of eligible starts. |

L82 concerns timing, not within-run acceleration. L83 concerns concentration. Report delay against clearing the same accusations without removal, and mean late hostile pairs after selected versus random removal as secondary diagnostics. A delay alone cannot establish peace. L84 distinguishes the recipient from the existence of a vote. L85 separates demand from the survival of a public accusation. L86 concerns two potential first targets. The teacher's sanction can precede withdrawal and apply to another object.

## Independent check before interpreting results

Independently implement the transition, removal, recipient and holding selection, invitation and sanction rules. The new engine may share standard libraries, graph routines and draw conventions. It must not call the original transition or scorers. Before accepting results, compare the first 64 reference seeds with the original Python modules. Include both copying exponents, the trigger and repairs, all eligible interventions and every observed continuation ballot. Require all branch types to occur and zero discrepancies. Check the new alternative update rules on constructed examples. Report and correct any implementation error against this file before scoring, disclose the correction and rerun the fixed grid. A discrepancy left unresolved blocks verdicts. This is a second implementation within one project, without independent authorship.

## Starts and stresses

Use integer seeds 30000 through 31023 inclusive for the reference. Use the same first 320 of these seeds for each stress, with all eligible starts included. No replacements or additional seeds. Settings are paired where possible but eligibility can change. Report the reference on that subset as a descriptive check. Changes below operate from initialization through follow-up. Each row modifies the reference alone except the stated bundle.

| Setting | Change |
| --- | --- |
| reference | N = 40, connected Watts-Strogatz network with degree parameter 6 and rewiring .15, synchronous updates, E2 possession rules |
| ring | Same ring with zero rewiring |
| hubs | Barabási-Albert graph with attachment parameter 3 |
| smaller | N = 30 |
| larger | N = 60 |
| fixed | Publish votes in ascending ID order within every update |
| shuffled | Publish votes in a fresh uniform permutation each update |
| resist | A prior abstainer refuses to publish a new vote with probability .50 |
| heterogeneous | Even IDs copy desire with probability .05, odd IDs with .25 |
| slow-copy | Desire copying .05 |
| fast-copy | Desire copying .30 |
| low-hostility | Proposal probability .05 per ordinary direction |
| high-hostility | Proposal probability .20 per ordinary direction |
| more-decay | Clear each vote with probability .04 |
| combined | Hubs, shuffled publication and resistance together |

Use NetworkX with integer graph seed. Follow [E2](e2-design.md) initialization and nine indexed draws per person and round from PCG64 children of SeedSequence([N, seed]). Child 0 initializes holders, neighbor models and desires in that order. Start without votes. Child 1 supplies the ordinary update arrays in chronological order. Child 2 selects a uniform initial ID for random removal, including the leading target, then N uniform repair draws. Use fresh instances of child 3 separately for [E3c](e3c-design.md) recipient sampling and [E3e](e3e-design.md) tie order, children 4 and 5 for [E3h](e3h-design.md) sanctions and invitations starting at +1. Child 6 supplies an N-ID permutation per absolute update for shuffled publication. Child 7 supplies N refusal uniforms per absolute update. Index every draw by original ID, including vacancies. Share applicable draws across arms. Use the continuing stream immediately after entry for all branches, regardless of ongoing L82 observation.

The reference changes a model with probability .10 using neighbor weights of old prestige plus one. Prestige counts incoming model links plus one for a holder. Copy the old model's desire with probability .15. A desirer and distinct holder within one prestige point can propose each other independently at .10. Sample a distinct proposed target uniformly in ID order, or keep the prior choice. With probability .50 copy the old model's legal public vote when available. H3 samples legal named targets from neighbors plus the provisional choice, weighting counts by exponent 1 or 2. Exclude abstention and self. With probability .02 clear the result. In fixed and shuffled rows, mediation and H3 read the latest published votes, with decay effective immediately. Model links, desire, ordinary proposals and sanctions always use the same old snapshot. One sweep is one update. This tests asynchronous publication only. Resistance vetoes the final choice for an old abstainer using a draw below .50. It leaves other mechanisms intact.

## Entry, outcomes and denominators

Observe the first 600 post-update ballots without removal for L82. A hit on update t scores t minus one, a miss 600. For other outcomes freeze the first squared-path trigger by 600, using the E2 fraction min(19/20, (N−1)/N) of the N−1 possible votes. Never retry. Record no trigger, exact, abstaining holdout only, one competing vote or multiple competing votes.

For L83 use every trigger. Remove the leading target, remove a uniform person or clear only the leading target's incident votes while retaining everyone. Removal vacates the ID, its edges, bonus, holdings, desire, model and all incident votes. Reassign followers uniformly among their surviving neighbors in sorted order using child 2, or leave them without a model. Follow 100 updates without further removal. Concentration means strictly over 80% of possible votes for one person. First crossing at +t scores t minus one, no crossing scores 100. Take selected minus random, also selected minus clear. Count distinct unordered pairs with a vote in either direction per update at +51 through +100, averaging random minus selected over those 50 updates. Retain random draws equal to the selected person.

L84 to L86 require exactly one competing public vote h to w left by selected removal. Additional abstentions are allowed at N = 60. Use the same repaired state for all interventions. Score the first exact target at +1 through +100. A miss contributes zero to every selection indicator. Never restrict analysis to joint hits.

* L84 samples distinct a and b uniformly without replacement excluding the removed person, h and w. Change h's vote separately to a and to b. Average the two candidates' changes in first selection when named versus when the other is named.
* L85 and L86 require E3e selection. Permute survivors, exclude h and w from the focal pool, choose the highest-demand holding X with at least three living desirers, the first eligible zero-demand holding Y and the first eligible nonholder. Resolve ties by permutation order. Report all exclusions. For L85 keep or erase h's vote, then compare the original and exchanged holdings at fixed bonuses and desires. In each context average the two holders' changes in first selection when holding X versus Y.
* L86 uses original holdings and erasure. Follow E3h I and D. Require shared desire and a current desirer-to-holder model link or earlier ordinary proposal in that same spell of shared desire. End that record on loss of shared desire or withdrawal. Invite with probability .25 over a different held desire, forcing adoption. If the teacher retains it and the pupil now matches or exceeds teacher prestige, only D gives that teacher a .50 chance to propose the pupil on the next update. Combine with ordinary proposals without duplication. Withdraw X just before +6, retaining the bonus, desires and pending sanctions. Score one for two distinct exact targets, zero otherwise. Publish same, switched, lost, gained and both missing.

Record two endpoint sensitivities on the same paths, without changing entry. Replace exact agreement by at least 90% of possible votes in L82 and L84 to L86. In L83 require two consecutive updates above 80%, measuring time to the second update. The usual cap applies. Use the first qualifying person under each definition separately. Stop observing a path only once its required endpoints are known or the cap is reached.

## Decision rules

Each seed contributes once per applicable cell. Use a minimum of 60 eligible seeds per cell. All six primary cells use the full reference and the original endpoints. For L82 report 100 times one minus the ratio of mean waits. Use the paired ratio's delta-method standard error from the sample standard deviation of squared wait minus the observed ratio times linear wait, divided by the mean linear wait and square root of the sample size, scaled by 100. For L83 to L85 use the paired mean and sample standard error, scaling selection differences by 100. Use two-sided normal intervals for these means and a Wilson interval for the L86 switch proportion. Use z = the standard normal quantile at 1 − .05/12 for the six primary cells (approximate family coverage 95%). An undefined ratio or zero sample variance for a nonbinary mean leaves that cell unresolved. Report estimates even where coverage is low. No inference about people.

A cell is **supported** if the lower bound reaches the margin (strictly exceeds it for L86), **reversed** if the upper bound is below zero, **below** if the upper bound falls short of the margin (at or below for L86), and **uncertain** otherwise. Report **sparse** below 60. L85 requires both contexts. Map all required cells supported to reproduced, any below or reversed to refuted, and all other outcomes to stated. These are new interval-based decisions. They leave the original sign tests and fixed-grid decisions intact.

Publish all stresses, the matched reference subset and the endpoint sensitivities with pointwise 95% intervals and the same classifications as descriptive diagnostics only. No pooling, model selection or additional confirmatory decisions. Report denominator changes and separate loss of precision from an effect below the margin. Archive seed-level outcomes, ballot fingerprints, summary and a deterministic replay command. Leave G1 to G7 and the Black contract untouched.
