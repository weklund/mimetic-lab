# C1 · The Model as Obstacle · Preregistration

[Priority 2 and the original proposal](https://github.com/weklund/mimetic-lab/issues/66#issuecomment-8099046031) · [Milestone 17](https://github.com/weklund/mimetic-lab/milestone/17) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/e3bb14888de2ccdb20357e10b9d1895942ce2e68)

We fix this design and L87 through L91 before writing the C1 simulator, fitting, piloting or scoring. Earlier work and the illustrative odds example in the design discussion are known. The latter already shows that a probability interaction is possible with additive log odds. These are tests of specified rules on fresh synthetic histories. We have no human outcomes with which to choose a theory.

## Question and scope

Alex (A) and Casey (C) want the last studio slot X. Blair (B) now wants X too. A receives the entitlement by a fair lottery in every case. Does B privately nominate A more often if A inspired the desire than if C did? Does the difference increase when A's use excludes B?

[E3f](e3f.md#who-transmitted-the-current-desire) distinguished a current model from a transmitter. [E3g](e3g.md) changed eligibility for rivalry. [R1](r1.md#did-the-holder-also-want-the-object-and-serve-as-a-model) found a holding advantage even where neither candidate initially wanted X. Here everyone has a choice in every history. We move the intervention before the first public vote.

G1 supplies the motivation for transmitting a desire. We assign the history of adoption. G2's social distance and G3's generation of hostility remain untested. The attention and attribution mechanisms below are lab proposals. They do not translate a textual claim into a numerical law. C2 covers bystanders, including moral coordination, alliances, status, conformity and learning. C3 covers recovery of hidden mechanisms. Both remain in #66. No Village agents, human data or changes to G claims.

## Matched worlds

Each independent block contains all six rules and both assignments of the guide (A or C) in each row below. B sees both people. Only the identity in the history changes between assignments. Everyone's current goal, relationships, conduct, access, and all later draws stay fixed within a pair. The present model link is absent after instruction. B has no prior public vote to copy.

| History | How B came to want X | Access conditions |
| --- | --- | --- |
| neutral | Independent, no guide. Both labels are sham assignments. | shared, blocked |
| goal | Acquired the desire for X by observing the guide | shared, blocked, outage |
| skill | Already wanted X. The guide taught the procedure for X. | shared, blocked |
| unrelated | Already wanted X. The guide taught an equally visible lesson about Y. | shared, blocked |

Shared lets both use X. Blocked denies B access because A uses the slot. Outage denies B the same benefit through an independent equipment failure even though A would share. A retains the entitlement. There is no misconduct. Skill, unrelated and outage are reserved diagnostic cases. No selection on a vote or inspection of those cases for tuning.

**Schedule.** Assign history and access. B looks at one person, then forms a perception of who is responsible for lost access. B and A privately choose simultaneously, with no feedback. A can name B or C or abstain. B can name A or C or abstain. C is a potential source and recipient. There is no group update in C1. Measure A naming B separately. Do not infer anger from a nomination.

## Common response and alternatives

All use the same noisy choice. Base weight for each available nominee j is 2 if j has high standing and 1 otherwise, halved for an ally of the chooser. Abstention weighs 12. For B only, personal loss (blocked or outage) doubles both nomination weights. A perceived obstacle multiplies the weight of the person identified by 6. Only A holds the entitlement. An actor can be blamed even in the absence of a perceived obstacle. A experiences no loss and receives no lesson. A's choice is a directional control.

In the ordinary perception rule B registers A as the obstacle if looking at A during a block, otherwise nobody. Attention is even unless a rule focuses it on the guide, who then receives probability .80. The assignment of attention precedes the perception of access and does not depend on it.

| Code | Explanation | Departure from ordinary competition O |
| --- | --- | --- |
| O | Ordinary competition | None. History is ignored. |
| L | Generic salience on the odds scale | Even attention. Any guide has twice the base nomination weight for B regardless of access. No additional term for obstruction by a guide. |
| F | Familiarity | Focus on the guide after any lesson. |
| T | Attention to a relevant informant | Focus for goal or skill. |
| D | Disappointed expectations | Focus for goal only. Attribute any personal loss to A if watching A, including outage. |
| M | Memory of the model who transmitted the desire | Focus for goal only. Use ordinary perception. |

All six must agree exactly on the neutral calibration cases. We use common stakes and noise levels without fitting or selecting parameters. L is deliberately competitive because normalizing weights can yield an interaction in probabilities even without one in log odds. F, T, D and M have **identical** attention and attribution in the primary four cases by construction. This is an identification limit, not a discovery to score. Test that their paired traces match, even when the primary effect is large. A further rival that remembers a specific promise about X and has the same attention and perception mapping throughout would remain observationally equivalent. There is no exhaustive set of alternatives.

## Reproducible sampling

Use Python 3.12 and 12,000 blocks, one fresh integer seed per block from 40000 through 51999. Counterbalance the six permutations of IDs 0, 1, 2 assigned to (A, B, C) in lexicographic order, indexed by (seed minus 40000) modulo six. Use the independent uniform design idealization across seeds. Take nine successive random() draws from a fresh standard-library Random(seed).

1. High standing for A, B, C, then undirected alliances AB, AC, BC, each true below .5.
2. B's attention, B's nomination and A's nomination, in that order. Reuse the three draws unchanged in every matched history, rule and sensitivity. No post-treatment resampling.
3. Sample from cumulative weights in ascending physical ID order, with abstention last. Take the first cumulative weight strictly above the draw times total weight. Attention uses the same order over A and C only.

One block supplies 108 joint observations at the reference settings. Keep all of them. The sample balances IDs and gives a worst-case standard error of about 1.83 percentage points for a single four-cell contrast bounded by ±2. Precision may be lower for differences between rules. This fixes the simulation budget without a pilot.

## Outcomes and decisions

Y is 1 if B nominates A and 0 otherwise, including abstention. Report all four raw probabilities, source gaps and interactions. For each history at each access level let g be Y with A as guide minus Y with C as guide. The interaction I is 100 times the mean of g(blocked) minus g(shared) within blocks. For the outage diagnostic replace blocked by outage. All units below are percentage points. Use paired differences within each block before uncertainty calculations.

| Claim | Registered comparison | Margin |
| --- | --- | --- |
| L87 | In Lean, equal effective initial states under the same draws, transition and ballot function that ignore provenance imply identical effective states and ballots at every time. Derive the zero paired interaction. | Checked proof and axiom audit |
| L88 | I for M on goal | ≥5 |
| L89 | I for L on goal despite no joint term on the log odds scale against abstention | ≥2 |
| L90 | I for M minus I for L on goal | ≥2 |
| L91a | I for F minus I for T on unrelated | ≥5 |
| L91b | I for T minus I for M on skill | ≥5 |
| L91c | Outage interaction for D minus M on goal | ≥5 |

L91 is one conjunction of three contrasts. Unrelated distinguishes F from the other attention rules, skill separates T from M and D, and outage separates D from M. Five points is a visible change of one nomination per twenty starts. Two points is the smaller resolution sought for the nonlinear rival and excess. Both are design choices. The two additional points in L90 do not constitute a goodness-of-fit test.

For each of six numerical cells use mean ± z times sample standard deviation divided by the square root of 12000, scaling by 100. Use z = NormalDist().inv_cdf(1 - .05/12) for approximate simultaneous 95% coverage by Bonferroni. Compare unrounded bounds. A lower bound at least the margin supports the prediction. An upper bound strictly below it falls short. Otherwise it is unresolved, including zero sample variance. A claim with all required cells supported is reproduced. Any shortfall refutes the registered margin. Otherwise keep it stated. These intervals describe variation across synthetic starts conditional on the rules.

Record every ballot category, attention to A, perceived obstruction, reverse nominations and abstentions. Recompute expected probabilities independently by summing over the 64 equally likely contexts and both possible looks. Report predictions alongside sampled rates. Verify O's exact invariance under source swaps, common neutral outcomes, identical primary paths for F, T, D and M, unchanged reverse votes, full denominators and archive replay. Any implementation discrepancy blocks acceptance until disclosed, corrected against this registration and rerun. Sampling deviations from integrated rates alone are not bugs.

Repeat the six contrasts descriptively with one change at a time. Vary focused attention to .65 or .95, the obstacle multiplier to 3 or 9, or L's salience multiplier to 1.5 or 3. Use the same seeds, pointwise 95% intervals and no new decisions. Publish seed records, contrasts, results, controls and a replay command. Keep all earlier studies intact.
