# E3 · Does expulsion restore peace?

## Question and prior evidence

[E2c](e2c.md) let everyone stay. A first unanimous vote often returned after a break. [L5](side-taking.md#expulsion-control) guarantees a large immediate advantage for deleting the most accused person at high concentration. Counting the erased votes as peace would build an answer into the intervention. This protocol precedes any E3 pilot or trial. It separates time to crisis, later tension beyond passive decay, and the contribution of departure beyond clearing votes.

## Starts and eligibility

Use Python 3.12 and [E2 dependencies](../e2/requirements.txt). Register **N = 20 and 40**, fresh seeds **3000 through 3199** inclusive at each size, possession or shared desire crossed with H3 exponent 1 or 2. Eight cells of 200 starts, 1,600 histories. Use [E2c's inputs](e2c-design.md#fixed-grid-and-clocks) through the trigger. Start with empty targets, connected Watts-Strogatz k = 6, rewiring 0.15, N/2 objects, distinct holders, ordinary synchronous nine-draw updates, mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, decay .02. Recognition and self votes are off. Shared rivalry also requires the holder to want the object in the old state.

Take the **first E2 stage 6 trigger** after decay in rounds 1 through 600 inclusive. At T some v has at least min(19/20, (N - 1)/N) of the N - 1 possible non-self votes. This needs 19/19 or 38/39. Record exact unanimity separately. The victim's own vote is free. A miss contributes to coverage and has no post-treatment outcomes. Keep every trigger, with no replacement seeds. Compare branches within the same complete state. This targets the effect conditional on triggering under each rule. Cross-cell differences are descriptive.

## Interventions at T

1. **Selected** removes v. **Random** removes a uniformly drawn original person at the same instant, including v. Keep same-person draws as ties.
2. **Clear** erases exactly the same incoming and outgoing votes as selected, retaining every person, model, holding and edge. **Keep** changes nothing. Neither deletes anyone.
3. For each actual deletion, drop incident votes and edges only. Surviving votes, desires and IDs persist. The departed person's objects become unheld and can still be desired but cannot generate rivalry. Remove the departed person's model link. Anyone who lost a model chooses uniformly among sorted living neighbors, or has no model when isolated. An isolate skips model choice, desire copying and mediation. It can still compete and use its own H3 proposal. Prestige counts living followers and holdings only.
4. Use the original PCG64 update stream and full N by 9 draw array per round shared across branches, indexed by original ID even after departure. In the independent third E2 stream draw one uniform integer in [0,N) for random deletion, then N uniforms at T and each follow-up round for possible model repairs. Select index floor(u times degree). No branch-dependent draw consumption.
5. Observe T+1 through **T+100**, including late entries, with no further deletions for any scored branch. In parallel keep two **passive** versions of the selected and random post-deletion ballots. Only apply the same indexed 2% decay draws each round. No updating or new votes in these two controls. They measure how much of the initial gap persists by fading alone.

## Outcomes

At T before and immediately after intervention report directed accusations and unordered hostile pairs (either direction counts, reciprocal votes count once). Separate deleted pairs and the residual. Check both directed bounds from L5. Exclude the intervention snapshot from all scored windows.

- **L18 · Delay relative to random removal.** Crisis means any person's vote share **strictly above 80%** of the other living people. Measure leading crisis-free rounds up to 100. A crisis at +1, including an uninterrupted one, scores 0, at +100 scores 99, and none scores 100. Require **at least five more rounds on average** for selected than random. Report the number with no crisis through +100 in all four active branches. A delay alone permits diffuse hostility.
- **L19 · Fewer hostile pairs beyond passive decay.** For each run compute the average count of hostile pairs over **+51 through +100**. The benefit is (random minus selected) under active updates **minus** (random minus selected) under passive decay. Require **at least one pair on average** of additional reduction. Use the 50-round totals for exact arithmetic. The last half starts after roughly one mean vote lifetime under decay alone. This benchmark removes the passive gap, though active copying can also renew a concentration already present at T.
- **L20 · Benefit beyond clearing.** Require **at least five more leading crisis-free rounds on average** for selected than clear. This compares departure, lost holdings and network changes together with retaining everyone after the same votes vanish. The threshold denominator follows the living group. There is no public sanction or belief variable.

Five rounds is 5% of the observation window. One pair is the smallest nonzero instantaneous count. These margins, both clocks, the crisis threshold and the control choices are lab decisions. No source assigns them to Girard.

### Decisions

For each of three claims in each cell use all triggered seeds. Positive per-seed benefit is a win, negative a loss. Include ties in the means. With W wins and L losses use the exact one-sided fair sign tail from W through W+L, excluding ties (all ties give 1). Require both the stated mean margin and **p <= 1/480** (0.05 divided by 24). The sign test concerns direction among discordant seeds, separate from the magnitude criterion. No independence across cells is assumed for the correction. A cell with fewer than 40 triggers makes the corresponding claim inconclusive (stated). Otherwise all eight cells must pass for reproduced, any failure means refuted on this grid. No pooling, tuning or optional stopping. Report all counts, effects and decisions.

### Additional descriptive checks

For each active branch retain the history of unordered hostile pairs from round 1 through T. Among pairs with both people still present, exclude those hostile immediately after intervention from the at-risk set. Count distinct at-risk pairs becoming hostile during +1 to +100. Split these into renewed (seen at any time through T) and first-ever pairs. A gap in the history does not erase a past rivalry. Also compare these counts on the identical pairs eligible under both deletions. This measures public accusations, irrespective of the stage that generated them.

Separately follow a **repeated selected-removal** policy for 100 rounds after T. Start as selected. Apply the same adaptive trigger on the living population after each update once at least ten rounds have elapsed since the last deletion, including exactly ten. At most one removal per round. Record all removal rounds and IDs, intervals, and fraction of original N removed including the first, conditional on entry. This schedule bounds further removals at ten. Keep this trajectory out of L18 to L20.

Archive inputs, entry histories, branch ballots and policy events. Replay every history, regenerate the ledger, and report denominators and descriptive checks alongside the three decisions. These are finite model claims. Even a pass on all three would leave G6 open. Belief in guilt, misrecognition, the sacred, ritual, a return to all-against-all conflict and human evidence are outside these measures.
