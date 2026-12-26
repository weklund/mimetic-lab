# E3g · The Original Model and the Double Bind

## Question and boundary

Which relationship directs rivalry, and when do proposals over a sought object affect the next unanimous target? In the [E3f follow-ups](e3f.md#who-transmitted-the-current-desire), the current holder transmitted the desire in 997 of 2,291 eligible pair-updates. Among 344 selected holders with no eligible early pair, 324 first drew a vote in a later contest over X. Those are selected observations. E3g changes the mechanisms and proposal windows on a fresh sample.

This registration fixes the rules, sample, timing, endpoints, margins and decisions before E3g implementation, pilots or trials. The title recalls the master and pupil example. Double mediation here means feedback from being imitated. No rule models an injunction to imitate followed by punishment for imitating too well. We do not test the full double bind.

## Common entry and pairing

Use all 3,200 fresh integer seeds 19000 through 22199. Repeat [E3f common entry](e3f-design.md#common-entry) under possession with squared copying. Use 40 people, the E2 initialization and PCG64 streams, no initial targets, synchronous H3, mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, gamma 2 and decay .02. Keep each person's source history as specified below. No feedback or persistent rivalry before removal.

Stop at the first post-decay trigger through 600. Record misses, exact entries, abstaining holdouts and competing votes. Require 38 of the other 39 naming v and a surviving vote from h to w. Remove v once, perform the E3 repair including its unused control draw, and use the [E3e selection order](e3e-design.md#population-and-fixed-choices) from child 3. Exclude h and w as focal people. Choose a holding the most desired eligible X with at least three living desirers, then b holding an undesired Y and c holding nothing. Count missing X, Y and c in that priority order. Include the owner in demand. Keep c solely to match eligibility. No network or panel interventions.

For each usable seed **keep** h's residual ballot and separately **erase** it. In A leave X with a and Y with b. In B exchange their objects at fixed bonuses. Write i for the X holder and j for the Y holder. Keep all prior desire sources attached to people. Swapping can change the number of external desirers by one. Use the same indexed continuation draws across every branch, nine per original person ID per update, including skipped stages. No further removals, exclusions, replenishment or selection by outcome.

## Four mechanisms

Apply one mechanism from +1 to every object. A proposal pair always requires a living desirer d and a distinct living holder r of the object that **both currently want**, within one prestige point. Check these conditions before every synchronous update. Eligible pairs have independent .10 chances of a proposal in each direction using the existing draws. Mediation, copying, resolution and decay retain their original order. A reverse link alone never opens a new contest.

| Code | Additional rule |
| --- | --- |
| M · current model | d currently names r as model. This is E3f M. |
| O · original designator | d acquired the current desire from r at the most recent change of desired object. A current link is unnecessary. |
| R · persistent rivalry | Use M or a remembered proposal between this desirer and this holder over this same object during the current shared desire spell. |
| D · double mediation | Use M with feedback on model choice and desire retention after actual adoption. |

**Source memory.** Everyone starts with an unknown source. When a person changes desired object through copying, record their pre-update model as the immediate transmitter. Copying the same object again preserves the source. Reacquisition starts a new spell. A removed source stays in history but cannot qualify as a living holder. O tests the person who transmitted this spell, without tracing a longer chain. It requires neither a prior proposal nor possession at the moment of transmission.

**Rival memory.** Start R with no remembered pairs at removal. Record an eligible pair if at least one unmasked directed proposal is drawn, before resolution, mediation or decay. From the following update, either a current link or this record suffices. Retain the record across model changes and temporary prestige gaps, enforcing the common prestige test each round. Clear it when either party ceases wanting that object. A pause blocks new proposals and new records over X. It never clears an existing record by itself. Thus R can remember a rival who never transmitted the desire.

**Reciprocal feedback.** Start D with no locks. First draw the ordinary update from the old state. Override a locked person's new desire with their old desire. Observe actual changes of desired object after that override. If pupil d has just copied teacher r's old desired object and r still wants it after the update, then r takes d as its model in the new state and retains that object for the next five updates. If several pupils qualify at once take the lowest original ID. Decide all responses from the same old model links and completed desires before redirecting any models. A fresh response refreshes the five-update lock, otherwise decrease it by one down to zero. The reverse link can change normally from the next update. The feedback applies to all living teachers, including nonholders, and cannot create a proposal on the adoption update through a newly formed link. It combines reciprocal attention and reinforced desire in one intervention. Five rounds and deterministic response are lab choices. D has no R memory.

## Timing and observation

Cross each mechanism with these five branches, giving 80 paths per usable seed across assignments and contexts. Suppress both proposal directions over X only, leaving all other processes active, including D feedback.

| Path | Inclusive updates with X proposals blocked |
| --- | --- |
| base | None |
| early | +1 to +5 |
| next | +6 to +10 |
| late | +6 to +100 |
| full | +1 to +100 |

Stop at the first exact agreement by +100 or at +100 for a miss. Exact means all 38 other survivors name one person. The target's own ballot is free. A path that ends before a window opens still counts. Write I(k) for the indicator that k is the first exact target. A miss gives zero for everyone. All comparisons include inactive paths.

In each base path record onset of the first eligible X pair, first raw X proposal in either direction before resolution, and first public ballot against i. Report counts by +1 to +5, +6 to +10, +11 to +100 and unobserved by stopping. Observation ends at agreement or the horizon. The first ballot against i can originate elsewhere. Also count base paths where O admits a former model, R admits a remembered pair without a current link, or D triggers feedback, separately from paths on which a lock actually blocks a change. These are descriptive implementation checks.

## Fifteen registered claims

For each seed, context and mechanism K, average the following over A and B before analysis. Differences are in selection probability. All minimum means are in percentage points.

- H(K) averages base I(i) minus base I(j). This is the average change for a and b when given X instead of Y.
- F(K) averages base I(i) minus full I(i). This tests the contribution of allowing X rivalry throughout follow-up.
- T(K) averages early I(i) minus late I(i). Equivalently subtract the reduction due to the early pause from the reduction due to the late pause. Positive means the longer, later pause reduced selection more.

| Claims | Contrasts in ID order | Minimum |
| --- | --- | ---: |
| L51 to L54 | H(M), H(O), H(R), H(D) | 10 |
| L55 to L58 | F(M), F(O), F(R), F(D) | 5 |
| L59 to L62 | T(M), T(O), T(R), T(D) | 2 |
| L63 | H(M) minus H(O) | 2 |
| L64 | H(R) minus H(M) | 2 |
| L65 | H(D) minus H(M) | 2 |

The first margin repeats E3f's holding threshold. Five points is the minimum for an intervention on proposals. Two points is the minimum for a difference between interventions. O restricts the source, though it can admit a former model. R preserves access and D reinforces desire. These motivate directions without guaranteeing them. All three differences are paired on common seeds. Report base minus early, base minus next and base minus late for i and the matched-duration comparison early minus next descriptively. Late covers 95 possible updates. T alone cannot identify a stronger effect per round. Full need not equal the sum of the two pauses.

Use all usable seeds in each context. Require at least 40 before dropping ties. Compare the mean including ties to its inclusive margin. For direction take the inclusive upper tail for positive signs among nonzero differences under a fair binomial, with p = 1 if all tied. Require p at most 0.05/30 = 1/600. Compare both thresholds using exact integers. A claim is reproduced only if both thresholds pass in both contexts, refuted on this grid otherwise, or stated if coverage is inadequate. No pooled inference across contexts. Descriptive diagnostics cannot rescue a failed test.

## Evidence and limits

Archive initial inputs, entry histories, repaired states, sources, plans, continuation ballots and diagnostics. Reconstruct outcomes from ballots, report first targets (i, j, other, miss), timing, all 30 counts of positive, tied and negative seeds, effects, tails and decisions. Verify deterministic replay, M against the existing transition, source changes, memory loss and persistence, simultaneous feedback, lock expiry, pause boundaries, equal bonuses and no divergence before a pause.

G3 motivates the choice of rivals, G4 the transmission of hostility and G5 the identity measured. All four mechanisms assume proposal probabilities and copying. This is a post-removal experiment conditional on possession entry. It cannot settle the origin of human desire, the disappearance of the object, guilt, protection or a general theory of victim selection.
