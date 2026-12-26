# C3d · The Accumulating Crowd · Preregistration

[Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Milestone 22](https://github.com/weklund/mimetic-lab/milestone/22) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/7d0c1a6cd5559efab2e93be6fdfe213ba284a6e4)

In [C3c](c3c.md) four recent votes determined pressure. The last four could agree while the rest disagreed. Everyone voted just once. The review also found an impossible conditional margin for L120. Here we follow the same people over time and count everyone. We know the C3c results. This plan is to be committed publicly before implementing C3d, proving L130 or drawing trials.

We ask when support becomes self-sustaining, how often the whole group reaches agreement, how quickly it happens and how long it lasts. This is a forward simulation. There is no classifier or hidden answer key. The setting is a simplified question about G4. We supply the opening, the two external targets and the response equations. We model no crisis, killing, expulsion or subsequent peace. No verdict upgrades a textual or human claim.

## One deterministic proposition

**L130.** Orient either target as +1. A finite population has standing positions −1, 0 or +1. At each step a single actor replaces their position by the sign of x + f(d), with zero for a tie. The net lead d is the sum of **all other** positions. The private input x lies in [−1,1]. For a positive integer k assume f(d) > 1 at every integer d ≥ k.

If the total lead is at least k+1, every scheduled choice favors the focal side, the lead cannot decrease and every existing supporter remains. From the first time everyone has been scheduled at least once onward the entire population favors that side. Any order and repetitions are allowed. At total k, if a current supporter acts under x = −1 and f(k−1) ≤ 1, their replacement is at most zero and the lead falls below k. Prove both directions of this boundary statement in Lean with an axiom audit. The second part is a conditional counterexample to lowering the guarantee by one. It does not classify every state below the bound.

## Stochastic model

Twelve people can name Alex (+1), name Casey (−1) or abstain (0). A position stays until its owner changes it. The initial list runs from oldest to newest. The primary opening has eleven blanks then one Alex. Update the oldest first, then the next, proceeding cyclically for 20 complete rounds. Each new ballot replaces that person's previous position even on abstention. There are 240 updates and no early stopping. The initial supporter can change at update 12. The actor never sees their own current position.

| Memory | Signed lead d from the other eleven, newest at rank zero |
| --- | --- |
| Rolling | Sum the four most recent positions including zeros |
| Fading | Sum all eleven with weight (4/5)^rank, using integer numerators over 5^10 |
| Full | Sum all eleven current positions, equally weighted |

The fading weights halve in about three turns. They sum to about 4.57. A comparison varies both age weighting and available pressure. Even a small residual imbalance matters for U. Full memory remembers a person once, with no tally of withdrawn accusations.

Use [C3c](c3c-design.md) at gain one. Set f(0) = 0. For positive magnitude q = |d| use U = 1, W = √q, R = q, V = q² or T = 1 if q ≥ 3 and 0 otherwise. Multiply by the sign and scale each family to root mean square 2 on integer magnitudes 1 through 4. Apply these same constants to all memories, extrapolating with no clipping. V can drive probabilities close to one at large leads. O has zero pressure. All arms use a fair latent sign H per group and fresh private signals independently matching H with probability 2/3. Given y = x + f(d), draw A, C, abstention with weights 2^(y/2), 2^(−y/2), 2 in that order. Every ballot has positive probability. Even unanimous groups can lose support. L130 concerns a different, deterministic choice law.

## Fixed simulation budget

Use Python 3.12 and the pinned NumPy. Run 8,192 independent group indices per setting.

0. Primary, one Alex, calibration through 4.
1. Split, a uniform permutation of five Alex, five Casey and two blanks, calibration through 4.
2. Wide, one Alex, calibration through 11 for every memory. Keep T's threshold at three.

In every setting run O once, then rolling, fading, full in that order with U, W, R, V, T inside each. This gives 48 cells, 393,216 paths and 94,371,840 updates. Use PCG64 with SeedSequence([79130, setting number, stream]). Draw float64 uniforms in row order. Stream 0 gives one row of 241 per index, H positive below .5 followed by 240 signal draws matching H below 2/3. For split, stream 1 orders the initial list (+ then − then zero) by ascending uniform keys, stable, twelve per row. Streams 2 through 17 give independent ballot uniforms for the sixteen arms, one row of 240 per index. Choose the first cumulative probability strictly above the draw. Share openings, H and signals across arms within each index. Freeze the positions after update 12 for the one-round comparator, using the same first twelve draws. No extra groups or tuning.

## Outcomes

- A hit requires all twelve standing positions naming the same target simultaneously after some update. Record first time, target, ever hit and final unanimity at 240. Give misses time 241. Also report unanimity at 12, hit by 12, and times among hits. An immediate sweep counts toward a hit.
- Sustained means any hit followed by **twelve further updates** with the same unanimous side, including a later run after a break. Record how often the very first hit breaks in that window, restricting that diagnostic to first hits by 228.
- For the one-seed openings, take the first target to reach four standing supporters and its first times to four, eight and twelve. An accelerating finish requires that side to be first to unanimity and the interval from eight to twelve to be strictly shorter than the interval from four to eight. Retain losses and misses in the denominator. Also report how many finish on that first side. The split start already exceeds four on both sides, so this clock is inapplicable.
- The first side to eight must fall to six or fewer before any hit for a failed coalition. Record its frequency, subsequent unanimity on the same or opposite side, and unresolved failures. L140 scores the joint event across **all groups**. Also count paths where someone changes named side, even across abstentions, including initial endorsements.
- Archive every ballot and the starting positions. Report counts over time for each side, current unanimity and cumulative hits at every update. Check replay of the full archive, independently recount events and check scalar transitions on paths in every cell. Report descriptive conditional denominators. Empty denominators stay undefined.

## Decisions fixed before trials

Primary opening and full memory unless stated. A mean over rules gives each of the five equal weight inside each index. All limits in points refer to absolute percentage points.

| Claim | Quantity | Minimum |
| --- | --- | ---: |
| L131 | Mean hit, full minus rolling | 10 points |
| L132 | Mean hit, full minus fading | 5 points |
| L133 | Mean terminal unanimity, revision minus frozen | 10 points |
| L134 | Mean capped first hit time, R minus V | 12 updates |
| L135 | Sustained, V minus R | 10 points |
| L136 | Accelerating finish, V minus R | 5 points |
| L137 | Sustained, R minus O | 5 points |
| L138 | Split mean hit, full minus rolling | 10 points |
| L139 | Wide mean hit, full minus rolling | 5 points |
| L140 | Mean failed coalition followed by a hit | 5 percent |

Ten points means one extra group in ten, five means one in twenty, and twelve updates give everyone another turn. Use the mean of the paired per-index scores. For each of ten tests use a two-sided Hoeffding interval with half-width (upper support minus lower support) × √(ln(400)/(2 × 8192)). Use support [−1,1] for probability differences, [−240,240] for time savings and [0,1] for L140. Bonferroni gives at least 95% simultaneous coverage under independent indices, including zero observed variance. Reproduce if the unrounded lower bound reaches the minimum, refute if the upper bound falls below it, otherwise leave stated. These intervals concern simulation error alone. All other breakdowns are descriptive.

## Feasibility before the run

The difference of two means cannot exceed the largest possible treatment value less the smallest control value. Apply the [bound](../feasibility.py) to every score. For the binary differences the outer maximum is one. For L140 it is also one. For time savings a conservative outer maximum is 240. None excludes its minimum. Check the following attainable paths as well.

An all-A sequence produces a hit by twelve and holds it, including from the split start. All abstentions miss. A blank first round then all A separates revision from freezing. A miss versus an all-A path saves at least 229 updates. For L136 let updates 1 to 3 choose A, 4 to 8 abstain, then choose A forever. Counts reach four at 3, eight at 16 and twelve at 20. For L140 choose A through 7, abstain through 24 and then choose A. Sharing private signals permits all these paired examples because ballot draws are separate. These checks exclude simple logical obstructions. They do not imply population effects of any particular size.
