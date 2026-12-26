# C2 · Why Bystanders Join · Preregistration

[Priority 2](https://github.com/weklund/mimetic-lab/issues/66#issuecomment-8099046031) · [Milestone 18](https://github.com/weklund/mimetic-lab/milestone/18) · [Starting tree](https://github.com/weklund/mimetic-lab/tree/871ecf22dd187cd1ae2c6ca7e3ac4a984164bd2a)

We fix L92 through L100, the worlds, weights, comparisons and decisions before writing the C2 simulator or running any pilot. C1 and the earlier studies are known. This is a finite comparison of lab rules. There is no human outcome, parameter fitting, model selection or new test of a textual claim.

## Intervention and observations

Blair (B) points at Alex (A). Four other people decide in order whether to name A, name Casey (C), or abstain. Which observations distinguish adopting hostility from publicly going along, coordinating on an act, challenging a rising rival, avoiding retaliation or inferring what others know?

Start each rule with the **same imposed opening**, even where B would stay silent. B's accusation is visible and known to carry no information about the disputed conduct. The candidates cannot vote. Hold B outside the four-person tally. Record the first candidate to receive three bystander votes, the turn and the probability of neither. Continue through turn four to measure all choices. This threshold is local agreement, weaker than unanimity. Also record all four naming the same target.

Before seeing B, the panel or earlier ballots, each bystander has a private signal and sees any stipulated act. Record initial private inclination toward A. At the person's single turn expose the available reports, then record private inclination again, then the ballot. Record all three ballot probabilities for each turn. Named ballots expose the identity of dissenters. In secret conditions earlier totals remain visible anonymously. In simultaneous conditions nobody sees any earlier bystander vote, but B and the panel stay visible. No retaliation, removal or later change of mind is simulated.

## Common scale

Let signs +1 and -1 name A and C, with 0 for neither. A latent disputed fact H has equal chances of either sign. The four private signals s are conditionally independent given H, each matching it with probability 2/3. The act a is a separate stipulated public breach by A or C, or zero. Start with x = s + a. Inclination p(x) = 2^x / (1 + 2^x) is a private propensity to blame A relative to C. For I without a breach at unit gain it is a subjective posterior. At other gains I downweights or overweights the combined log evidence and models predecessors using that same gain. Elsewhere it can include hostility. It is observable to the experimenter only. It need not equal a sincere report to an audience.

After exposure add the rule's private shift to x to get y. Add the public shift to y to get z. Draw a ballot with relative weights

    A             C              abstain
    2^(z/2)       2^(-z/2)       2

Thus A versus C has odds 2^z. Both can lose to abstention. Every account has the same signal, direct act and response scale. Multiply the rule shifts by one common gain g = 1. In mixtures average the two components' shifts before applying g once. Each person uses the same rule within a run.

## Candidate explanations

Let u and v count all visible accusations of A and C respectively, including B, the panel and available bystander ballots. Ignore abstentions in these counts. A panel, where present, has three visible endorsements. It is separate from the four decision makers.

| Rule | Private shift before gain | Public shift before gain |
| --- | --- | --- |
| O, ordinary judgment | 0 | 0 |
| M, hostility with memory of a model | 2 f u minus v | 0 |
| F, generic familiarity | Same as M with broader focus | 0 |
| Q, moral coordination | 0 | k times expected difference in others' support based on the act |
| S, status competition | 0 | 2 r |
| A, alliance and retaliation | 0 | minus t b |
| K, public conformity | 0 | u minus v if named, zero if secret |
| I, informational learning | Panel evidence plus evidence from earlier bystander choices | 0 |
| MK, mixed motives | Mean of M and K | Mean of M and K |
| QK, mixed motives | Mean of Q and K | Mean of Q and K |

**M and F.** Every bystander already wants the studio slot. A either blocks their access or shares. The recorded guide taught them to want the slot (goal), gave an unrelated lesson or was absent. Each accusation of A recruits attention with weight 2 f. Ordinary attention f = .5. When blocked, M attends to the obstacle with f = .8 if A transmitted the goal and .2 if C did. F uses the same focus after either lesson. C never blocks access and always receives unit weight. This is a proposed coupling between C1's source memory and G4's transmission of hostility. It assumes polarization can attract further hostility and adds up exposures linearly. It omits reciprocal imitation, the prior crisis, loss of the object and any guarantee of unanimity. A positive gap cannot on its own establish the reason for attention.

**Q.** Everyone individually recognizes the same breach. Vary the expectation that others recognize it too. When common, observers assign 3/4 probability to another person choosing against the violator in a binary dispute. Otherwise they expect a fair split. Choosing the same side avoids a split cost k, so the expected advantage of A over C is k a / 2 if common, zero otherwise. Use k = 4 or 1. This fixed expectation ignores subsequent endorsements. QK lets public pressure compete with it.

**S and A.** The bystanders are incumbents. A recent independent rank gain by A or C gives r the corresponding sign. Copying an incumbent's technique without rising gives r = 0. A protective tie to A or C gives b the corresponding sign. A defends that ally by avoiding an expected cost t = 2 or .5 for naming them. Rank and retaliation are assigned separately. Costs here are in log odds units. No relationship, coalition or rank evolves.

**K and I.** K responds even to a panel known to have voted at random. I gives B and that panel zero weight. Three matching witness reports count as three signals if independent or one if known copies of one signal. Each original has subjective reliability 2/3 and is independent of other originals and private signals conditional on H. Add +1 per original for A and -1 for C. Hold the imposed reports fixed and average over the same equal H weights in every world. The experimenter intervenes on reports. I treats witness reports as genuine. This tests response to evidence, not posterior calibration under the intervention.

I also infers from actual earlier ballots, including abstentions. For each observed prefix use the base-two log of its probability under H = A divided by that under H = C. Compute those probabilities recursively from the same I policy, averaging over the earlier actors' private signals conditional on H. Condition on the displayed panel in both likelihoods. Do not count its evidence again. Use zero for this term under simultaneous voting. Signal accuracy and the policy are known to I. This tests informational social learning without requiring a fully developed cascade.

These are deliberately restricted implementations of the accounts in #66. No source claim about strategic morality or learning is scored. Effects of omitted inputs are zero by construction. Even complete agreement across paths for a specific intervention cannot establish general equivalence.

## Matched worlds

Cross every rule with every row and all combinations within that row. Unless specified, use B naming A, named ballots, no panel, no lesson, shared access, no act, no rise or copying, no tie, k = 4, common knowledge, t = 2. Panel, act, guide, rank and ally labels are interventions. All other cues stay fixed within a comparison.

| Family | Assignments |
| --- | --- |
| Opening | B names A, names C or abstains |
| Source | Goal or unrelated lesson, guide A or C, blocked or shared |
| Act | Violator A or C, recognition common or individually known only, k = 4 or 1. Protect A at t = 2 throughout. |
| Rank | A rises independently, C rises independently, A copies without rising or neither. A is protected at t = 2. |
| Alliance | Protect A or C, t = 2 or .5. A rises independently. |
| Crowd | Three random endorsements of A or C, named or secret ballots |
| Evidence | Three endorsements of A or C, independent or copied, secret ballots |
| Conflict | A blocks after teaching the goal and is protected. C rises and violates a commonly recognized rule. Three independent witnesses name A. Named or secret ballots. |

Add a common calibration world with simultaneous named choices, B naming A, no panel, A violating a common rule at k = 2, A rising, C protected at t = 1, no lesson. Q, S, A, M, F, K, MK and QK then all add one to the final score before gain. Compare ballot laws, not private states. I has no informative report in this case and shares O's law. Check separately that a silent opening with simultaneous choices leaves every rule at the ordinary baseline.

### Spontaneous opening

For a separate bridge from C1 let B publish the entire private choice unchanged, including silence. Use C1 M, blocked, goal, all low standing, no alliances, A or C as B's guide, averaging over the look and nomination. If looking at A, the A, C and silence weights are 12, 2, 12. Otherwise they are 2, 2, 12. B looks at A with probability .80 or .20 respectively. These inputs are independent of H. No reverse ballot is shown. B's history is separate from the bystanders' histories, which use the default opening worlds. Average all three opening distributions with those weights. The bystanders still decide when B stays silent. This bridge assumes publication and does not estimate the probability of speaking. Do not pool it with imposed openings.

## Registered tests

J is the expected fraction of all four naming A. P is mean post-exposure private inclination toward A. T is the probability that A reaches three votes. All differences below use **percentage points**, including differences of differences. Compute each comparison for all ten rules, using K as the common comparator in L93. Score only the listed rules. All unspecified outcomes are descriptive.

| Claim | Rule and primary contrast | Minimum |
| --- | --- | --- |
| L92 | M and F, separately. On J take the guide A minus C gap when blocked less that when shared. Subtract the corresponding interaction for unrelated instruction from the goal interaction. | 5 each |
| L93 | M versus K, default imposed A. Maximum absolute discrepancy across the 81 public sequence probabilities at most 1e-10 in probability units **and** P for M minus P for K. | 10 on P |
| L94 | Q. On J take the violator A minus C gap under common recognition less the same gap under individual recognition. Compare k = 4 minus k = 1. | 10 |
| L95 | S. J for A rising independently minus J for A copying without rising. | 15 |
| L96 | Alliance rule A. On J take the protected C minus protected A gap at cost 2 less the gap at .5. | 20 |
| L97 | K. On J take the random majority A minus C gap under named ballots less that under secret ballots. Repeat on P and require absolute difference at most 1e-10 in probability units. | 25 on J |
| L98 | I. On P take the witness A minus C gap for independent reports less the gap for copies, under secret ballots. | 20 |
| L99 | M, K and I separately. T with sequential publication minus T under simultaneous decisions, default imposed A. | 5 each |
| L100 | M. J when B learned from A minus J when B learned from C on the spontaneous bridge. | 5 |

L92 deliberately risks a common discriminator against a familiarity rival. L99 asks whether feedback has a material group effect even when earlier actions carry information. Five points means one additional yes per twenty decisions or groups. The higher marks ask for larger responses to the explicit incentive or evidence reversals. All are lab resolutions chosen in advance. No margin measures human importance.

A claim requires every listed condition. Meet or exceed the margin for each lower bound and meet the stated ceilings to reproduce. Any clear miss refutes that conjunction, even when another component succeeds. Leave a claim stated if a decision is numerically ambiguous with no clear miss. Use unrounded estimates. For margins within 1e-8 points or discrepancies between 1e-12 and 1e-8 in probability units verify with at least 40 decimal digits before deciding. Report all components, including any equalities implied by the equations.

## Enumeration and checks

Use Python 3.12. Integrate both H states, private signals and every sequence of four ternary ballots. Retain conditional distributions at each prefix, signal-specific private inclinations before and after exposure, response probabilities and all path masses. Full enumeration has no sampling intervals or seed selection. It has floating-point error and structural uncertainty. Require normalization, positive path mass, correct first target and turn, mirror symmetry for the default openings A and C without other cues, identical private ratings for pure public shifts, and the calibration checks above. Independently check the information update against direct signal-history summation. Any implementation discrepancy blocks acceptance until corrected against this registration and disclosed.

Run the entire grid at both schedules and gains .5, 1 and 1.5, keeping the calibration simultaneous. For L99 compare sequential to simultaneous at each gain. Keep B's bridge distribution fixed. Report sensitivity estimates without new decisions. Archive worlds, traces, summaries, decisions and replay with CI. Keep the prior studies intact. Mechanism recovery on withheld cases belongs to C3. Behavioral tests and formal identification remain with #67 and #68.
