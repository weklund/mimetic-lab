# C3c · The Shape of the Snowball · Preregistration

[Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66) · [Milestone 21](https://github.com/weklund/mimetic-lab/milestone/21) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/d1d7867f960cb205225d152d28e14669223fefd5)

We know [E2b](e2b.md) and the [C3b follow-ups](c3b.md#two-exploratory-analyses-after-review). Increasing successive **mean** votes in C3b occurred even with diminishing private pressure. A classifier missing that rule often became more confident in a wrong answer with more groups. We now ask four questions.

1. Which individual responses produce increasing recruitment within a single sequence?
2. After a false start, which produce a sudden unanimous vote?
3. Can a blinded observer recover the response family from repeated groups?
4. Can the observer tell when its entire list of explanations fits poorly?

These are new lab predictions about G4. We impose an initial history. There is no simulated origin of a crisis, no struggle for an object, no removal, no claim about innocence and no human evidence. The scale, observation window, equations and decision limits below are modeling choices. We test one fixed curve from each family. Do not infer that any text uniquely specifies its curvature.

## What counts as equal strength?

Blair's opening and any accompanying accusations are assigned and uninformative. The four visible slots are ordered from oldest to newest. A dose of k consists of 4−k blanks then k matching accusations. A dose of one for Alex is three blanks followed by A. A dose of four is AAAA. The lead d counts A minus C, with blanks and abstentions counting zero. In **rolling** groups, append each ballot, including an abstention, and drop the oldest slot. In **fixed** groups the panel never changes. The analyst knows the panel and the rule for updating it.

Each family adds a private shift equal to sign(d) times the following magnitude at k = |d|, scaled by a positive constant. Every shift is zero at a tie.

| Code | Family | Raw magnitude at a positive lead |
| --- | --- | --- |
| U | Capped leading side | 1 |
| W | Diminishing | square root of k |
| R | Linear | k |
| V | Convex | k squared |
| T | Threshold | 1 at k of three or four, otherwise 0 |

Scale each vector over k = 1, 2, 3, 4 to root mean square **2**. Thus the five curves have equal mean squared pressure over equally frequent positive doses, with symmetric negatives. For a direct sensitivity check scale instead to mean absolute magnitude 2. This holds one feature of pressure constant. Realized exposures and vote probabilities need not be equal. U, W and R now have different amplitudes from C3b.

Use the [C2 response](c2-design.md#common-scale) with no act or public pressure. Each group has one equally likely latent side H. A voter independently sees its sign with probability 2/3 conditional on H, the opposite sign otherwise. Given signal x of +1 or −1, y = x + gain times private shift. Ballot weights for A, C and abstention are 2^(y/2), 2^(−y/2) and 2. Before and after reports are independent draws given the state, with probability e + (1−2e)/(1+2^(−z)) of reporting A at z = x and y. A private report can itself reflect others' judgments. The reference uses gain 1 and e = .10.

## Twelve sequential voters

Compute the exact distribution over all 3^12 paths, or an equivalent finite sum, conditional on H before averaging H once. Split each path into three four-voter blocks. Use rolling groups under every family for silence and one, two, three and four initial accusations of Alex. Include both normalizations at gain 1 and .75. Include a no-influence control O with zero private shift for the same signals and ballot law. O is a direct control only. Random votes alone can give an apparent acceleration or a sudden finish. There is no early stopping. Reports do not affect voting.

- Track the count of A in each block, retaining abstentions. Acceleration means the second increase is strictly larger than a strictly positive first increase on that path. Archive the probability, the three means, each turn's probability, and the probability of this event for C as a symmetry check.
- A false start requires a strict leader with two or three votes in block one. In block two it ties or trails and neither target has more than two votes. Both targets must have received a vote by the end of block two. A sudden finish means all four in the last block name the same target after this false start. Publish false-start frequency, joint frequency and conditional finish probability, split into return of the early leader and redirection. Also publish unconditional last-block unanimity. This is local agreement among four new voters. The earlier participants do not revise their choices.
- Use exact point comparisons at **one opening accusation, reference gain and RMS scaling** unless specified. Use unrounded percentages. Check normalization, mirror symmetry and a separate recursion. If an effect lies within 1e-8 points of a nonzero margin, use at least 40 decimal digits to decide it. A zero denominator leaves a conditional component unresolved.

| ID | Predictions about the paths | Decision limits |
| --- | --- | --- |
| L119 | V and T each raise acceleration versus R | Each difference ≥2 percentage points |
| L120 | After a false start, V and T each raise conditional sudden finishes versus R | Each difference ≥5 points |
| L121 | U, W and R each produce increasing recruitment even without an increasing marginal response to positive leads | Acceleration exceeds O by ≥1 percentage point for each under both normalizations |

Two points is one additional accelerating sequence in fifty. Five points is one additional finish in twenty eligible sequences. One point above O requires extra accelerating sequences beyond the background rate. Conditional comparisons concern different selected groups. They do not estimate an effect within the same false starts.

## Blinded observations

Use all five candidates with equal prior weight. Generate additional cases from D, k^(3/4), intermediate between W and R, and B, magnitudes (1,2,3,0), a breakdown of reinforcement at the largest lead. Use the same symmetry and RMS rule. Keep D and B out of inference. This gives the observer both a near miss and a qualitatively different alternative to detect.

Generate 512 independent replicate indices per generator in each of four settings, **14,336 shuffled cases**. Use reference, weaker gain alone (.75, .10), noisier reports alone (1, .25), and both (.75, .25). The observer always uses the reference parameters. No refitting.

Each case contains two independent allocations of 96 groups apiece, fixed then rolling. Each group has four new voters. Within each allocation repeat a 24-group block four times. For each dose in ascending order, assign A then C with three consecutive groups per side. Use the first 24, 48 and 96 groups. Both views see ordered votes. The richer view includes both reports at every turn. Conditions and true labels are hidden. There are 2,752,512 groups. None are part of calibration.

For each candidate compute the joint probability of the observations. Sum over a voter's possible signals, multiply across voters conditional on the common H, average the two H values once per group, then multiply across groups in log space. Only the visible ballots update exposure. Give a closed-list label if the unique best has normalized weight at least .80. Treat log gaps at most 1e-10 as ties. Otherwise return unresolved. Compute this separately at each budget and view.

## Testing whether any candidate fits

A large relative weight alone cannot rule out a bad menu. Separately test the fit of each candidate to each case. Orient ballots and reports toward the imposed side by interchanging A and C as needed. Within each group measure signed vote count (opening side minus opposite) and signed **after** report count. At each dose, sum over groups and subtract the candidate's expected total. Divide the squared residual by the variance of that total, using the exact four-voter distribution. Sum over all four doses for votes alone. For the richer view also add the four analogous terms for after reports. The likelihood still uses both reports.

For each candidate and allocation independently draw 4,095 calibration cases from its exact joint group probabilities at the reference setting. Use inverse CDF in lexicographic ballot path order A, C, abstain, then ascending eight-bit report code, oriented to A. Use PCG64 via SeedSequence([314159, allocation index, candidate index]) and a 4095 by 96 uniform array in the same panel order. Use the same prefixes and projections as in the study. This calibration includes dependence between votes and reports. Round discrepancies to nine decimal places before ranking to protect equality. Use p = (1 + number of calibration discrepancies at least as large) / 4096. This is a simulation rank check under a specified candidate, not the probability that it is true.

Reject the whole list only when **every** candidate has p ≤ .05. Record rejection separately from an unresolved label. Otherwise keep the closed-list decision. This tests a limited set of discrepancies and can miss other forms of poor fit. A shared fixed calibration bank means the intervals below are conditional on that bank. Publish closed decisions, rejection counts, post-screen confusion matrices and per-rule precision over equally prevalent generators. Leave undefined quantities blank.

## Registered recovery decisions

Primary settings are reference, fixed panels, both reports and votes, 96 groups, .80 cutoff. Recall means correct labels **after** screening divided by all true cases including unresolved and rejected ones. The focal mean gives each of the five candidates equal weight.

| ID | Prediction | Decision limits |
| --- | --- | --- |
| L122 | Recover every candidate | Each of five recalls ≥60% |
| L123 | Increasing the budget from 24 to 96 groups improves mean recall | Gain ≥15 points |
| L124 | At 24 groups adding reports improves mean recall over votes alone | Gain ≥5 points |
| L125 | At 24 groups fixing the lead improves mean recall over rolling exposure | Gain ≥5 points |
| L126 | The fit test seldom rejects a true candidate set | For each of five generators rejection ≤10% |
| L127 | The fit test detects both omitted responses | Rejection ≥60% separately for D and B |
| L128 | Few omitted cases receive a confident label after screening | Any assigned label ≤5% separately for D and B |
| L129 | Recovery withstands joint misspecification | Mean recall under both changes minus reference ≥−10 points |

The three-in-five target and five-point error and measurement benchmarks carry over from C3b. Ten points allows a practical margin around nominal rejection or tolerable loss of recall. Fifteen points asks for a sizable return on quadrupling the sample. Archive weaker gain alone and noisier reports alone as descriptive controls.

Use approximate simultaneous 95% Monte Carlo intervals for **18** components. Use z = NormalDist().inv_cdf(1 − .05/36) throughout. For 14 single rates use Wilson intervals with n = 512. For each of four mean differences, take the five paired differences in correctness per replicate index, average within that index, then use mean ± z times the sample standard error over the 512 indices. The first groups are shared across budgets and projections. Allocations and settings use independent draws paired by index for these contrasts. Leave zero-variance differences unresolved.

Reproduce a claim only if every component's interval is wholly within its allowed region. Refute if any lies wholly outside. Otherwise leave stated. Include the boundary. Exact enumeration uses point intervals. No tuning or removal of misses after the draw.

## Separation and verification

Use Python 3.12 and pinned NumPy, zero-based indices and PCG64 via SeedSequence([fresh 128-bit master, index]). Assign streams in setting order above, then U, W, R, V, T, D, B order. Draw by replicate, allocation, group, then 17 uniforms in C3 order (H, then signal, before, after and ballot per voter). Shuffle cases together with stream 1000. Hold the master and ordered truth keys outside the checkout.

Publish the registration before implementation or trials. Use a separate inference process with only masked observations, assigned situations and the five reference likelihoods. No truth, seed, generating code, settings, omitted equations or scorer. Publish the data, key commitment, all closed calls and all five fit ranks before opening the key or evaluating the study. This is procedural blinding by one researcher. Verify every row and preserve the original archive.

Test scale, ties, invalid inputs, mirrors, path mass, projection, explicit summation over the 16 four-voter signal histories, exposure history, independent calibration streams, screen and threshold boundaries, nesting, denominators, key checks and replay. Check the twelve-turn results against a second finite calculation. Report discrepancies and correct against this design. Do not upgrade G claims. [Behavioral evidence](https://github.com/weklund/mimetic-lab/issues/67) and [general identification](https://github.com/weklund/mimetic-lab/issues/68) remain open.
