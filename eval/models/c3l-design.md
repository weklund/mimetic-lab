# C3l · The Power of Dissent · Preregistration

[Milestone 30](https://github.com/weklund/mimetic-lab/milestone/30) · [Priority 2, competing explanations](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/42cfe488e4494c87dd469fb623d02b0317e663ad)

**Can a lone voter redirect the crowd, or mostly delay its return to the original target?** [C3k](c3k.md) found fewer returns after spontaneous reversals than after abstentions. A reversal was rare and the groups differed in how often they departed. We know the C3k results, including the three exploratory checks and the numerical transition model. That model makes the new interventions calculable. This is a prospective test of contrasts on fresh draws, with no claim of blindness to the mechanism. Publish the design and L321 through L361 before implementing, computing the new contrasts or sampling C3l.

## L321 · First-break law

Before imposing a departure, consider an **unforced** unanimous roster with fixed directions. All four posts seen by each voter favor the same target, giving lead seven toward that target on any route. The two simultaneous ballots are independent given the current state. Conditional on still being unanimous, each tick uses the same pair of three-way probability laws for retain, abstain and reverse. Let p and q be retention probabilities in A and B and let a and b be reversal probabilities. No independence after a break is needed.

Prove in Lean from these normalized ballot laws that survival through d further ticks is (pq)^d. The first break at tick d+1 has probability (pq)^d (1−pq). The masses for A alone, B alone and both at that tick are (pq)^d times (1−p)q, p(1−q) and (1−p)(1−q), respectively. Solo reversal masses replace the corresponding departure factor by a or b. For any finite deadline show that the B share of solo departures is p(1−q) / ((1−p)q + p(1−q)), and its share of solo reversals is pb / (aq + pb) when the respective conditioning mass is positive. Include the no-break boundary in the survival identity and audit axioms. The theorem covers these finite probabilities. No Lean claim about the Python sampler, numerical calibration or behavior after a break is proposed.

## One forced pair

Use the same twelve slots, clock, private signals and five pressure functions as [C3k](c3k-design.md). Begin with everyone naming the original target (+1). Orient labels so group A's direction supports it and group B's favors the alternative (−1). This is the opposing environment. Relabeling both groups or reversing both signs preserves the corresponding laws. Each tick one voter in each group replaces the oldest vote simultaneously from the previous roster. Everyone updates once per six ticks.

At tick zero force exactly the next pair of ballots. Write **K** for keeping the original target, **Z** for a blank, and **R** for naming the alternative. Codes list A first. The resulting roster has five older pairs of original votes followed by this pair. There is no other intervention. Run the full three-by-three grid in each world.

| A / B | Keep | Blank | Reverse |
| --- | --- | --- | --- |
| Keep | KK continued agreement | KZ B abstains | KR B reverses |
| Blank | ZK A abstains | ZZ both abstain | ZR A abstains and B reverses |
| Reverse | RK A reverses | RZ A reverses and B abstains | RR both reverse |

The two forced voters keep their new ballots until their next scheduled turn. Fresh signals match the group direction with probability 2/3 independently at every turn. Use routes 1100 and 0011 separately, plus local 0000 for context. Bits in order of ages 1, 2, 4, 5 select the other group's post at a one and one's own group at a zero. Observe ticks 1 through 60 inclusive. The outcome at zero never counts. Keep updating after any return.

Keep the C3j ballot law. Multiply the signed panel sum by 7/4. Use the odd pressure functions U sign, W signed square root, R linear, V signed square and T signed indicator at absolute lead at least three. All vanish at zero and are normalized to root mean square two on leads 1 through 4. With y the sum of pressure and private sign, select Alex (+1), Casey (−1) or blank in that order with weights 2^(y/2), 2^(−y/2), 2 using the first normalized cumulative weight strictly above the uniform draw. R as a ballot code is distinct from response family R.

## Outcomes and interpretation

Each world supplies one paired history per assignment, route and response rule. Denominators are **all 65,536 worlds**. For the eight forced breaks classify the first subsequent unanimous nonblank vote by its target. Original, Alternative and Neither by tick 60 form a partition. Count a first return to the original by tick 12 separately. Also record the first time of each target, cumulative first returns, current unanimity for each target and the probability of **ever** reaching the alternative through tick 60, including paths that first returned to the original. Record terminal agreement with either target.

KK may never break. Give it the same first-observation fields, explicitly labeled as continued or renewed unanimity. Only the common ever-alternative endpoint enters registered comparisons with KK. Use the distinction between first and ever to avoid counting rapid confirmation of agreement in KK as a forced-break recovery. In broken arms the original cannot return before lag six. Only RR can reach the alternative at lag five. Other broken arms require at least six ticks for either target.

## Predictions

In each row assign IDs in U, W, R, V, T order. In a **solo** comparison hold the identity of the designated voter fixed. For aligned A use ZK and RK. For conflicting B use KZ and KR. Require both identities separately on both connected routes. Alignment compares KR with RK once per route. Include all local intervals as prespecified diagnostics without scoring them. Differences below are treatment minus reference in percentage points.

| IDs | Metric | Required comparison |
| --- | --- | --- |
| L322 to L326 | Early | Solo blank minus solo reversal on original first by tick 12 ≥ 5 |
| L327 to L331 | Loss | Solo blank minus solo reversal on original first by tick 60 ≥ 5 |
| L332 to L336 | Redirect | Solo reversal minus solo blank on alternative first by tick 60 ≥ 5 |
| L337 to L341 | Unsettled | Solo reversal minus solo blank on neither by tick 60 ≥ 5 |
| L342 to L346 | Alignment | KR minus RK on alternative first by tick 60 ≥ 5 |
| L347 to L351 | Second | RR minus each solo reversal on alternative first by tick 60 ≥ 5 |
| L352 to L356 | Ever | Each solo reversal minus KK on ever alternative by tick 60 ≥ 5 |
| L357 to L361 | Balance | Each solo reversal minus ZZ on original first by tick 60 within [−5,5] |

The central convex predictions are L330, L335 and L340. Loss equals Redirect plus Unsettled exactly. Report all three to distinguish redirection from a lack of observed return. These tests are dependent. The Ever contrast asks whether a reversal can redirect relative to continued agreement even if the first return went the other way. The Balance comparison holds the initial sum of the pair at zero. It distinguishes a difference in source or placement from a difference in the aggregate sum. It does not equate future exposure paths.

Before trials check indicator support and full-sample precision. Each paired indicator difference lies in [−1,1]. Compute 15 contrasts per route × three routes × five rules = **225** simultaneous 95% two-sided Hoeffding intervals with Bonferroni correction. Radius is √(2 log(9000) / 65536), approximately 1.667 percentage points. Use unrounded bounds. For a minimum reproduce when every required lower bound is at least .05 and refute if any upper bound is below .05. For equivalence reproduce if all required intervals lie entirely inside [−.05,.05], and refute if any lies wholly outside. Otherwise leave stated. No extensions or endpoint substitutions. Always show absolute rates to expose rare events.

## Independent checks

1. Reconstruct the roster by voter identity using scalar probability cutoffs. Compare all ballot hashes, event records, curves and terminal states, reconstruct differences within each world and verify every decision. Test corruption and boundary clocks.
2. Calculate the first-target and ever-alternative probabilities independently by finite-state propagation or backward recursion over paired ballots. Use the forced state for each arm. Stopping at the first agreement is appropriate for first returns. The ever-alternative calculation stops only at the alternative. Report any numerical predictions outside the simultaneous intervals. These calculations do not rescore the claims.
3. Weight the eight forced breaks by their unforced joint ballot probabilities conditional on a break under L321. Recover C3k's opposing-evidence first-return curves for all three routes and five rules within 1e−10. This checks the model link. It does not count as an independent replication.

Use Python 3.12 and [pinned packages](../e2/requirements.txt). Generate row-major float64 PCG64 uniforms from SeedSequence([87321, stream]). Stream 0 supplies 120 signal correctness draws per world, matching below 2/3. Streams 1 through 5 supply 120 ballot draws per world for U, W, R, V and T respectively. Use A then B within ticks. Reuse future draws across forced pairs and routes. No draw at tick zero. Run 135 cells, **8,847,360 histories and 1,061,683,200 post-intervention ballots**. Archive the forced pair, first times for both targets, terminal state of agreement, per-tick curves, full ballot hashes, summaries, intervals, checks and decisions. Replay all five families.

These are causal contrasts of forced ballots within a specified voting process. The initial unanimous state removes differences in how agreement arose. The public ballot is manipulated, while the voter's beliefs and motivation are unobserved. No human behavior, victim selection or peace after expulsion is established. G4 and #66 remain open.
