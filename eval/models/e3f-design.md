# E3f · The Model Becomes the Obstacle

## Question

Does holding the sought object still steer unanimous selection when the holder must also want it, and then must also be the desirer's model? In the [E3e follow-up](e3e.md#did-either-holder-want-x), early rivalry mattered even in starts where neither potential holder wanted X during the five proposal rounds. That comparison grouped starts by observed desire. Here we change the rule within each start.

This registration fixes the sample, interventions, directions, margins and reporting before any E3f code, pilots or trials. No earlier observations enter the new tests. We measure a change in the rule **after the first removal**. Applying each rule from initialization would change who enters the comparison.

## Common entry

1. Run all 3,200 fresh seeds 15000 through 18199 under [E3e entry and repair](e3e-design.md#population-and-fixed-choices). Start with 40 people and no votes. Use synchronous H3 in `possession_2` with mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, gamma 2 and decay .02. Use the E2 graph and PCG64 streams. Stop at the first post-decay trigger by update 600, when at least 38 of 39 others name v. Count misses, exact entries, abstaining holdouts and competing accusations. Only the last group qualifies. Remove v once, preserving the single vote h to w, and use the E3 model repair including the unused control draw. No retrials or later removals.
2. Reuse E3e selection. Permute the 39 ascending survivor IDs with child index 3 of SeedSequence([40, seed]). Exclude h and w as focal people. Among eligible holders pick a with the highest demand for its holding X (at least three living desirers, counting the holder where applicable), then b with an undesired holding Y, then c without a holding. Break ties by first in the order. Count exclusions for missing X, Y or c in that priority order. Keep c only for identical eligibility. Ignore network transfers and panels.
3. In separate contexts **keep** h's accusation or **erase** it. For each, use assignment A (original holdings) and B (swap X and Y between a and b). Denote the resulting X holder by i and the Y holder by j. Both have the same holding bonuses across assignments. No redistribution of desire. Swapping can change the number of external desirers by one. Use the same continuing update stream for every branch, with nine draws per original person ID per round, including skipped stages.

## Three nested rules

From +1 onward apply the assigned rule to **every object**, freshly evaluated on the state before each synchronous update. For each living desirer d of an object with distinct living holder r, require an absolute prestige difference at most one, including the existing holding bonuses. The following additional conditions gate **both** directed proposals for this pair. Each eligible direction has its original independent .10 chance.

| Rule | Additional requirement |
| --- | --- |
| P · possession | None. Holding the desired object suffices at close prestige. |
| S · shared desire | r also wants that same object. |
| M · mimetic rivalry | S holds and d currently names r as its model. A neighbor, reverse link or former model alone is insufficient. |

M requires a directed model link and common desire at the same instant. It does not establish where either desire came from. All rules retain the same desire and model updates, mediation, copying, proposal resolution and decay. Ballots do not feed into models or desires. The rule can affect competing sources of hostility anywhere in the group.

For each rule, context and assignment run **base** and **pause** from the same repaired state. Pause suppresses only rivalry proposals over X, in both directions for updates +1 through +5. Restore the assigned rule without that exception at +6. Retain ownership, bonuses, desires and all other contests throughout. This gives 24 paths per usable seed.

## Endpoint and claims

Stop each path at its first exact agreement through +100 or at +100 for a miss, always recording through at least +5. Exact means all 38 other survivors name the same person. The target's own vote is free. For a given path I(k) is one if the first exact target is k, zero otherwise. A miss gives zero for every k.

For each rule R and context, calculate these differences **within a seed**, averaging A and B equally.

- H(R) is the mean of I(i) minus I(j) on base paths. Equivalently it averages each person's change in selection when receiving X instead of Y.
- F(R) is the mean of I(i) on base minus I(i) on pause. This isolates the first five rounds of proposals over X given the rule for all objects.

| Claim | Directional contrast | Minimum mean in percentage points |
| --- | --- | ---: |
| L43 | H(P) | 10 |
| L44 | H(S) | 10 |
| L45 | H(M) | 10 |
| L46 | F(P) | 5 |
| L47 | F(S) | 5 |
| L48 | F(M) | 5 |
| L49 | H(P) minus H(S) | 2 |
| L50 | H(S) minus H(M) | 2 |

The first six reuse the L38 and L40 margins. The final two require a two-point drop at each restriction, chosen as a practical threshold for this comparison. Compare rules directly on matched seeds. Separate pass or fail decisions alone do not establish attenuation.

For each of the 16 claim-context tests, use all usable seeds including zero opportunities, ties and misses. Require at least 40 before removing ties. Compare the mean including ties to the inclusive margin. For direction omit zero differences and take the inclusive upper tail of a fair binomial at the observed positive count among nonzero signs (all ties gives 1). Require p at most 0.05/16 = 1/320. Compare both criteria with exact integers. The sign test concerns direction among discordant seeds. The margin is a separate observed magnitude requirement. A claim is reproduced only if both criteria pass in both contexts, refuted on this grid otherwise, or stated for insufficient coverage. No pooling, extension, replacement or new endpoints after inspection.

## Diagnostics and scope

Report entry and exclusion counts, first targets (i, j, other, miss), and each test's positive, zero and negative counts, mean, tail and decision. For each rule and assignment count eligible desirer-holder pair-updates during +1 to +5 before the pause, for all objects and for X. Count assignments with any X opportunity, with at least one X proposal before resolution, and with a changed ballot by +5 under pause. Report the fraction selecting i on base among assignments with an X opportunity, separately by context, as a descriptive diagnostic. Opportunities have the same distribution in both contexts because voting never changes desire, models or prestige. These counts measure how often a rule can operate. They cannot isolate willingness to imitate from opportunity or justify excluding inactive starts.

Archive all inputs, entry ballots, repaired states, plans and continuation ballots. Reconstruct decisions from ballots and verify deterministic replay. Check nesting of opportunities, pause timing, both proposal directions, equal bonuses, correct model-link orientation, and agreement of P and S with the existing transition.

G3 motivates the rival conditions, G4 motivates hostility copying, and G5 motivates measuring target identity. Rivalry probabilities and copying are supplied by the model. We do not test whether hostility arises spontaneously, the object recedes, a victim is marked or guilty, or defenders deter an attack. All claims are about this finite experiment.
