# E3e · The Object of Desire

## From prediction to intervention

In [E3d's exploratory comparison](e3d.md#does-demand-for-an-object-predict-the-same-people), a list based on eligible demand for a holding identified exactly the same 54 targets as a list based on potential rivals. The two measures share inputs. In E3e we move a holding, redirect desire, interrupt rivalry, change local connections and add a short period of protection. Who draws the first unanimous votes?

This registration fixes the sample, contrasts and decisions before E3e implementation, pilots or trials. E3d supplied the question. No E3d observations enter the tests. Use all qualifying starts, including those with no agreement. Agreement across every conceivable ballot is outside this study.

## Population and fixed choices

1. Use 3,200 fresh seeds 11000 through 14199 and only [E3d's primary setting](e3d-design.md#sample-and-entry), possession rivalry with squared copying. Start with 40 people, no targets and synchronous H3. Keep mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50 and decay .02. No recognition or self votes.
2. Stop at the first post-decay trigger through update 600 (at least 38 of 39 votes for v). Record misses, exact entries, abstaining holdouts and competing votes. Only a competing vote from h to w qualifies. Remove v once and repair models by the [E3 rule](e3-design.md#interventions-at-t), including the unused third-stream deletion index. Never seek another trigger.
3. Before any continuation draw, uniformly permute the 39 ascending survivor IDs with PCG64 child index 3 of SeedSequence([40, seed]). Use this one order throughout selection. Neither h nor w may be a focal person. Count **all living desirers** of each object, including its owner if applicable. Choose a, the first in tie order among eligible holders of the most desired object X, requiring at least three desirers. Choose b, the first eligible holder of an object Y with zero desirers. Choose c, the first eligible nonholder. Skip and count missing X, Y or c in that priority order. A vacant holding cannot qualify. These three people are distinct. Record if a or b wants X. Moving X can change the number of external desirers by one.
4. Set up two separate contexts on every usable start. **Keep** h's original accusation against w. **Erase** that ballot. Both contexts use identical repairs and future draws. None of a, b or c starts accused. Within each context compare two ownership assignments. A leaves X with a and Y with b. B swaps their holdings, leaving both bonuses unchanged. Call the current X holder i and the Y holder j. No later removal. All update draws come from the continuing entry stream, indexed by round and original person ID across all paths.

## Matched interventions

Fork each assignment separately from the common repaired state. Each row makes only the indicated change to that assignment. All paths keep the same initial models and all other holdings. Dynamics resume normally except while a stated rule applies.

| Path | Intervention |
|---|---|
| base | Use the assignment as given. |
| bare | Transfer Y and its one-point holding bonus from j to c. X stays with i. Nobody desires Y at entry and copying cannot introduce it. This tests the modeled benefit or cost of ownership without direct rivalry over Y. |
| split | Redirect the first floor(k/2) of the k desirers of X in the fixed order to Y once. Preserve everyone's holdings, all other desires and total demand for X plus Y. Desired objects may subsequently spread. |
| pause | Suppress rivalry proposals in both directions over X only, for updates 1 to 5. Keep X's owner, bonus, desires, models, copying and all other contests intact. Restore normal proposals at +6. |
| thin | Transfer two undirected edges from i to j using the procedure below. |
| thick | Transfer two undirected edges from j to i by the same procedure. |
| protect | For updates 1 to 5 only, the first two living neighbors of i in the fixed order abstain whenever their final ballot would name i. Apply after decay, leaving all other votes and updates intact. Restore ordinary voting at +6. |

**Network comparison.** To transfer from u to z, list neighbors m of u in the fixed order. Exclude z, existing neighbors of z, and an edge used by a model in either direction. In lexicographic order of positions in that list take the first pair for which removing both u-m edges and adding both z-m edges leaves the living graph connected. Keep sorted neighbor lists. Preserve all model links, everyone else's degree, the edge count and prestige at intervention. Compare thin with thick only when both directions are feasible. Otherwise omit these paths for both assignments and report which transfer directions were infeasible. The X holder has four fewer neighbors under thin than thick. This jointly changes both holders' connections and local exposure. It estimates the effect of these specific edge transfers.

Protection requires two neighbors for both a and b. Omit both protection paths if unavailable. These exclusions affect only their corresponding comparisons. This stylized rule tests a temporary refusal to participate. It makes early agreement against the protected person impossible. To check for a difference once all can vote again, also record each path's fraction of the 38 possible votes for i at update 20, including after an earlier hit. This diagnostic is descriptive.

## Outcomes and six claims

Run each path through its first exact agreement or +100, whichever comes first, **always continuing at least through +20**. Score only the first exact target in +1 to +100. Exact means that all 38 other survivors name the same person. Their target's own vote is free. For each assignment and path let I(t) be one if that path's first exact target is t, otherwise zero. A miss scores zero for every person. Let D be I(i) minus I(j) in the corresponding path.

Each claim uses the following difference, averaged over A and B **within one seed and one context**. Averaging base D over A and B gives the average change for a and b in their own selection when each holds X instead of Y.

| Claim | Difference before averaging assignments | Minimum mean |
|---|---|---:|
| L37 · Bare possession | ((I(j) − I(c)) in base − (I(j) − I(c)) in bare) / 2 | +1 percentage point |
| L38 · Possession of the sought object | D in base | +10 points |
| L39 · Redirected desire | D in base − D in split | +5 points |
| L40 · Early rivalry | I(i) in base − I(i) in pause | +5 points |
| L41 · Fewer connections | I(i) in thin − I(i) in thick | +2 points |
| L42 · Lack of temporary protection | I(i) in base − I(i) in protect | +2 points |

L37 includes any downstream effect of the holding bonus. L38 compares two holders with fixed bonuses. L39 moves desires at fixed ownership. L40 isolates early proposals about X, leaving later rivalry possible. L41 and L42 distinguish network position from explicit protection. The margins are lab choices. We ask for the largest change when the sought object moves between holders, half that size for the two demand or proposal interventions, and smaller changes for bare ownership and social vulnerability.

## Decisions, controls and evidence

There are **12 decisions**, one per claim in each context. Require at least 40 paired seeds before removing sign ties. For each require both the stated mean margin including zeros and a one-sided exact fair sign tail at most 1/240 (0.05 divided by 12). A positive within-seed difference is a win, a negative one a loss. Exclude zeros from the sign tail, with p = 1 for all ties. Use integer comparisons before rounding. Both contexts must pass for reproduced. Any insufficient comparison leaves the claim stated and inconclusive. With full coverage any failure means refuted on this grid. No pooling, optional stopping, replacement, tuning or conditioning on a hit.

As a deterministic implementation check, exchange X and Y labels in both desires and holdings of assignment A. On every usable seed and context require its base ballots to match the original A base path under identical draws. The check is outside the sample count. A disagreement invalidates the run.

Archive initial inputs, entry ballots, trigger, repaired state, selection order, focal IDs, intervention details and every path's ballots through its endpoint. Publish per-start outcomes, coverage, exclusions, hit and miss counts, first targets, +20 shares, signed differences, all 12 decisions and a replay from seed. These are interventions in a model of public voting, conditional on entry and feasibility. They cannot identify guilt, motives, actual social protection or Girard's account of victim signs. G5 remains open.
