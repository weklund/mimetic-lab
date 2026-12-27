# C3j · Competing Realities · Preregistration

[Milestone 28](https://github.com/weklund/mimetic-lab/milestone/28) · [Priority 2, competing explanations](https://github.com/weklund/mimetic-lab/issues/66) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/79405faf887427e4bf25364d63703445875db392)

**Can the twelve voters converge when each group’s private evidence systematically favors a different target?** In [C3i](c3i.md) even disconnected groups shared a latent direction. With convex response and the primary opening they reached unanimity at least once in 68.39% of worlds. We know the C3i results, including the exploratory symmetry and persistence findings. We will publish this design and L246 through L295 before implementing C3j or sampling new worlds. No earlier observations enter the estimates.

## Intervention

Use the [C3i process](c3i-design.md) with fresh draws. Each world has two fair signs A and B drawn independently, held for all 120 ticks. Each voter gets a fresh private sign on each turn. It matches the voter's **group direction** with probability 2/3 independently conditional on the directions. Use the same correctness draws in all three environments.

| Environment | Direction in group A | Direction in group B |
| --- | --- | --- |
| Shared | A | A |
| Independent | A | B |
| Opposing | A | −A |

The signs give tendencies toward Alex (+1) and Casey (−1). Neither is ground truth. Opposing directions allow individual signals to agree. Independence concerns directions across the two groups. Voters within each group still share a direction. Each group by itself has the same marginal signal process in all environments.

The independent arm has an exact check. Whenever B equals A the entire independent trajectory must equal the shared one. Otherwise it must equal the opposing one. This holds for each world and route under our pairing. Thus for any event defined by the ballot history, its **population** probability under independence is the midpoint of the two extremes. The random mixture need not give the exact arithmetic midpoint in this sample. Simulate all three directly, count the two strata, check every ballot against the selected trajectory and publish the empirical midpoint residuals. The middle arm offers a check on the implementation and an interpretable benchmark. It cannot supply independent corroboration of either extreme.

## What stays fixed

Two named groups of six update simultaneously, one voter per group per tick, oldest positions first in a cycle. Keep voting through tick 120. Each sees four posts aged 1, 2, 4 and 5, including blanks. Run all sixteen reciprocal four-bit routes in that age order. At a zero take the post from the same group, at a one from the other group. Everyone has four sources and four recipients. Each fully observed post has the same four exposure ages. Verify against the C3i graph census. Compare environments within exactly the same routing.

The signed panel sum times 7/4 gives the lead. Keep the five odd pressure functions, zero at ties and normalized to root mean square two over positive integer leads 1 through 4. On positive leads q use sign U = 1, diminishing W = √q, linear R = q, convex V = q² and threshold T = 1 if q ≥ 3 and zero otherwise. With y equal to private sign plus pressure, use weights 2^(y/2), 2^(−y/2), 2 for Alex, Casey and blank in that order. Take the first cumulative probability strictly above the uniform draw. In every family and environment run a paired control O with pressure zero using that family's ballot uniforms. Its ballots must be independent of routing given inputs, so compute it once per family and environment per opening.

Run three openings separately. At dates −5 through 0, A then B at each date, **primary** has eleven blanks then one Alex vote. **Split** randomly permutes five Alex, five Casey and two blanks. **Opposed start** has all A voting Alex and all B voting Casey. This last stress test is an initial state and can occur in any evidence environment. The initial state never counts toward an endpoint. The direction signs are drawn independently of the opening.

## Measurements and contrasts

A hit means all twelve vote for the same nonblank target after a completed tick at least once by tick 120. A sustained hit requires seven consecutive unanimous ticks anywhere in the run. Terminal means unanimous at tick 120. Opposition requires the two named groups to be unanimous on opposite targets simultaneously at least once. A world can both hit and oppose. Use **all** worlds as denominator for these probabilities. Keep first times, first target and alignment with each group direction, both internal unanimities, opposition without a hit, and opposition of the actual disconnected components as diagnostics. Label alignment by group. No single direction is correct for everyone.

Define M as the equal mean over 1100 and 0011. Both connect all voters and match local 0000 on successive panel overlap. Route 1001 also leaves two disconnected sets, each mixing three voters from each named group. The C3i odd-date swap preserves the shared evidence law with primary and split. With opposing directions the swap moves voters across different signal environments. Its symmetry need no longer hold. This motivates the Mixing test.

Compute these **eight paired differences** separately in each environment, opening and response family. Use hit probability unless indicated. Average placements equally within worlds.

| Name | Difference |
| --- | --- |
| One | Mean of 0001, 0010, 0100, 1000 minus 0000 |
| Matched | M minus 0000 |
| Pressure | M minus O |
| Sustained | M minus 0000 on sustained hits |
| Terminal | M minus 0000 on terminal unanimity |
| Opposition | 0000 minus M on named opposition |
| Mixing | 1001 minus 0000 |
| Reach | Mean of 1010, 0101 and 0110 minus 1001 |

Three more differences per opening and rule give 27 in all. **LocalLoss** is shared minus opposing hit probability at 0000. **MatchedLoss** is shared minus opposing at M. **Interaction** equals LocalLoss minus MatchedLoss, or equivalently the opposing Matched gain minus the shared Matched gain. It measures how much more the routing intervention helps under opposing evidence. A positive interaction can arise because the local baseline falls. Report both levels.

## Predictions and failure conditions

Within each row assign IDs in U, W, R, V, T order. Every prediction requires **both primary and split** separately. The opposed start is a prespecified stress test with intervals and no decisions. The central tests are L259 and L264. Does convex response under opposing evidence beat both a local social process and a private-only control? Sustained agreement, opposition and reach address separate questions.

| IDs | Prediction in percentage points |
| --- | --- |
| L246 to L250 | Shared Matched gain ≥ 5 |
| L251 to L255 | Independent Matched gain ≥ 5 |
| L256 to L260 | Opposing Matched gain ≥ 5 |
| L261 to L265 | Opposing Pressure gain ≥ 5 |
| L266 to L270 | Opposing Sustained gain ≥ 5 |
| L271 to L275 | Opposing Opposition reduction ≥ 5 |
| L276 to L280 | Opposing Mixing gain ≥ 5 |
| L281 to L285 | Opposing Reach gain ≥ 5 |
| L286 to L290 | MatchedLoss within [−5, 5] |
| L291 to L295 | Interaction ≥ 5 |

Use 32,768 independent paired worlds per opening. Check support with [feasibility.py](../feasibility.py) before trials. Use simultaneous two-sided 95% Hoeffding intervals with Bonferroni over 27 × 3 × 5 = **405** estimates. Every contrast is a paired value in [−1,1] except Interaction in [−2,2]. Use radius √(2 log(16200) / 32768) in probability units, about 2.4323 points, **doubled for Interaction**. The independent world is the sampling unit. Shared draws, deterministic identities and route averages do not multiply the sample size.

For a minimum, reproduce if both lower bounds reach .05, refute if any upper bound falls below .05. For equivalence, reproduce if both intervals lie wholly inside the closed band and refute if either lies wholly outside. In all other cases leave stated. Use unrounded values. No additional draws, endpoint changes or exceptions for rare events. Report absolute event rates so readers can assess the scale of the band. Other counts, plots and diagnostics are descriptive.

## Reproduction and limits

Use Python 3.12 and [pinned dependencies](../e2/requirements.txt). Generate row-major float64 uniforms with PCG64 and SeedSequence([85246, opening, stream]). Openings are 0 primary, 1 split, 2 opposed. In stream 0 draw 242 columns per world. The first two yield signs A and B, positive below .5. The remaining 240 columns are matches below 2/3, A then B within each tick. For split use a stable argsort of twelve stream 1 uniforms per row to index five +1, five −1 and two zeros. Streams 2 through 6 supply 240 ballot uniforms in the same order for U, W, R, V and T. Reuse them across routes, controls and environments within each family.

Run 3 openings × 3 environments × 5 families × 17 cells = **765 cells**, 25,067,520 histories and 6,016,204,800 ballots. Archive openings, directions, event records, curves, SHA-256 ballot hashes, estimates, intervals and decisions. Replay the archives. Reconstruct all ballots separately using graph edges and the scalar probability cutoffs from the C3i audit. Compare events, curves, mixture membership and paired decisions. Test corruption and document deviations.

This experiment concerns assigned pressure functions, paths and noisy signs about two external targets. Altering a route can change feedback paths as well as group contact. Agreement need not last or indicate truth. No human subjects, reciprocal escalation of desire, expulsion or peace are modeled. G4 and #66 stay open.
