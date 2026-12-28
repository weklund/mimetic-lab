# Mimetic Lab

A laboratory for experiments in mimetic theory and computational social science.

The question, the method, the milestones, and the process are in [`ROADMAP.md`](ROADMAP.md) (proposed). The claims under test, each with what would make it fail, are in [`claims/claims.yaml`](claims/claims.yaml); the scheme is [`claims/README.md`](claims/README.md). Nothing in this repository is evidence that Girard's anthropology is true; see the epistemic limit in the claim map.

## Projects

### Formal Verification: Sack's Mimetic Theory ([`lean/`](lean/))

Lean 4 formalization of theorems from Graham Alexander Sack's "Geometries of Desire: Simulating Rene Girard's Mimetic Theory" (2021).

**Main result**: Theorem 1 (Convergence of Desire). In equilibrium, all nodes in a minimum mutual mediator set have the same object of desire. This is agreement at a fixed point, not a claim that any dynamics reach it. Theorems 1 to 5 are proved in Sack's wording; one weak-component corollary (claim S4) is stated.

See [`lean/README.md`](lean/README.md) for status, how "proved" is checked, build instructions, and epistemic limitations. Claims S1 to S4 in [`claims/claims.yaml`](claims/claims.yaml) record what each proof does and does not establish.

### Reproduction: Black 2026 ([`eval/`](eval/))

An evaluation contract ([`eval/contract.md`](eval/contract.md)), a trial schema, judges, and archived traces for reproducing Maxwell Black's 2026 simulation tables from his unmodified code at a pinned commit. A judge PASS is a statement about Black's model, and upgrades a B claim only.

### The lab's own model ([`eval/models/`](eval/models/))

**[I7, Who Checks the Checkers?](eval/models/i7.md)** In the paid coin model, two measurements of the same private cue distinguish coordination from selective copying in the population if their errors are independent, symmetric and each below 50%. Both error rates may be unknown. Linking 256 checks to 1,024 reports raised accuracy from 49.92% to 80.52% for accounts that match on unlinked observations. With partial sharing, two accounts gave exactly the same paired observations. [Lean proof](lean/SackTheorem/ImperfectVerification.lean) · [Preregistration](eval/models/i7-design.md) · [Decisions](eval/i7/verdicts.csv) · [Milestone 41](https://github.com/weklund/mimetic-lab/milestone/41)

**[I6, When Evidence Repeats Itself](eval/models/i6.md)** With nine readings per group, 20% shared error and 10% error per reading, an analyst assuming independence confidently mislabeled 61.18% of learning trials and 63.39% of coordination trials as copying. Allowing shared error brought both rates below 0.5% with over 99% abstention on those trials. In the paid coin arm, an unknown shared error rate can make coordination and selective copying indistinguishable. Coordination with a shared error probability of 4/27 and copying with no shared error give the same observations for any number of readings of one record. [Lean proof](lean/SackTheorem/RepeatedEvidence.lean) · [Preregistration](eval/models/i6-design.md) · [Decisions](eval/i6/verdicts.csv) · [Milestone 40](https://github.com/weklund/mimetic-lab/milestone/40)

**[I5, Imperfect Private Evidence](eval/models/i5.md)** With reports from all 512 groups and a known 5% reporting error rate, balanced forced-choice accuracy exceeded 82% for both learning versus selective copying and coordination versus selective copying. At 10% error, both comparisons fell below 80%. When the error rate is unknown, coordination can generate exactly the same observations as copying in the paid coin arm. [Preregistration](eval/models/i5-design.md) · [Decisions](eval/i5/verdicts.csv) · [Milestone 39](https://github.com/weklund/mimetic-lab/milestone/39)

**[I4, Why Do People Follow?](eval/models/i4.md)** Varying source reliability and matching incentives separated three specified rules in over 97% of trials at 256 independent groups. Selective imitators could still reproduce the learner's and coordinator's public records exactly. Recording private evidence broke those ties in the model. [Preregistration](eval/models/i4-design.md) · [Decisions](eval/i4/verdicts.csv) · [Milestone 38](https://github.com/weklund/mimetic-lab/milestone/38)

**[I3, Partial Display Control](eval/models/i3.md)** At 512 independent worlds, uniform offers to 21% of worlds without opposing votes gave at least 80% power in all 40 settings with reliable delivery. At half delivery the requirement rose to 94%. An added display can reduce detection when it cannot change the response. [Preregistration](eval/models/i3-design.md) · [Decisions](eval/i3/verdicts.csv) · [Milestone 37](https://github.com/weklund/mimetic-lab/milestone/37)

**[I2, Practical Mechanism Recovery](eval/models/i2.md)** At 256 independent groups, a classifier called copying in 83.63% of trials under both copying and a changing outside signal. A randomized display detected influence in 91.50% of copying trials and gave 3.95% false alarms under the signal. The experiment tests responsiveness to a visible choice. [Preregistration](eval/models/i2-design.md) · [Decisions](eval/i2/verdicts.csv) · [Milestone 36](https://github.com/weklund/mimetic-lab/milestone/36)

**[I1, The Observational Equivalence Theorem](eval/models/i1.md)** Fix the visibility schedule before each person casts one binary vote. Under I1’s uniform ticket rule, copying matches some shared-propensity model on every ordered history exactly when everyone sees every earlier ballot or nobody sees any. A three-person example shows why voter assignment and the order of votes matter. [Lean proof](lean/SackTheorem/Identification.lean) · [Exact checks](eval/i1/results.json) · [Milestone 35](https://github.com/weklund/mimetic-lab/milestone/35)

**[C3p, The Timing of Influence](eval/models/c3p.md)** Under all five rules an initial lead reversed on the last display. Early and late target balance stayed within one point. In the convex model the ranking of ages 3 and 4 reversed when we changed the matching order. [Timing theorem in Lean](lean/SackTheorem/Timing.lean) · [Preregistration](eval/models/c3p-design.md) · [Milestone 34](https://github.com/weklund/mimetic-lab/milestone/34)

**[C3o, The Memory of the Crowd](eval/models/c3o.md)** Matching the newest five pairs of votes guarantees identical futures under common inputs ([Lean proof](lean/SackTheorem/CrowdMemory.lean)). Under convex response, two pairs sufficed to bring late target balance within one percentage point. The one-pair result remains open. [Exploratory replay](eval/models/c3o.md#exploratory-analyses-of-public-history) · [Preregistration](eval/models/c3o-design.md) · [Milestone 33](https://github.com/weklund/mimetic-lab/milestone/33)

**[C3n, The Persistence of Target Identity](eval/models/c3n.md)** Under convex response, four reversals instead of one equally recent reversal shifted unanimous time toward the alternative by 1.45–1.62 points at ticks 109–120. Division differed by less than 0.01 points. At ticks 229–240 both target differences were within one point. [Preregistration](eval/models/c3n-design.md) · [Milestone 32](https://github.com/weklund/mimetic-lab/milestone/32)

**[C3m, The Persistence of Dissent](eval/models/c3m.md)** In the convex model, one reversal instead of a blank raised early division by about 15 points. The difference fell below one point in the last 12 ticks. Repeated withdrawal reduced agreement on the original target and increased support for the alternative. [Preregistration](eval/models/c3m-design.md) · [Milestone 31](https://github.com/weklund/mimetic-lab/milestone/31)

**[C3l, The Power of Dissent](eval/models/c3l.md)** Under convex response, one reversal instead of one abstention reduced returns to the original target by 20–21 points. About four-fifths of that drop appeared as no unanimity by tick 60. The alternative gained about four points. [First-break proof](lean/SackTheorem/FirstBreak.lean) · [Preregistration](eval/models/c3l-design.md) · [Milestone 30](https://github.com/weklund/mimetic-lab/milestone/30)

**[C3k, The Fragility of Consensus](eval/models/c3k.md)** With opposing evidence and convex response, the first agreement lasted a median of seven ticks. After a break, 68.40–71.00% reached unanimity again within 60 ticks. More than 92% of those returns named the original target. [Preregistration](eval/models/c3k-design.md) · [Milestone 29](https://github.com/weklund/mimetic-lab/milestone/29)

**[C3j, Competing Realities](eval/models/c3j.md)** Even when private evidence favored opposite targets, the two matched cross-group routes raised unanimity over local voting by 19.98 points in primary and 19.81 in split under convex response. Only 14.05% and 13.81% were unanimous at the final tick. [Preregistration](eval/models/c3j-design.md) · [Milestone 28](https://github.com/weklund/mimetic-lab/milestone/28)

**[C3i, The Divided Crowd](eval/models/c3i.md)** At fixed display ages, one cross-group source per panel raised unanimity by 12.40 points under convex response in the primary opening. Only the convex rule cleared the five-point minimum for gains in unanimity. [Preregistration](eval/models/c3i-design.md) · [Milestone 27](https://github.com/weklund/mimetic-lab/milestone/27)

**[C3h, The Spacing of Influence](eval/models/c3h.md)** Average effects stayed within five points for all five response families. One convex comparison showed a gap of over eleven points. Both timing and who could see whom differed between the schedules. [Preregistration](eval/models/c3h-design.md) · [Milestone 26](https://github.com/weklund/mimetic-lab/milestone/26)

**[C3g, First Exposure versus Repeated Reinforcement](eval/models/c3g.md)** Earlier repeats beat an earlier first display by 5.38 points under linear response and 13.04 under convex response. Matching total advancement narrowed those gaps to 0.72 and 2.11 points. [Preregistration](eval/models/c3g-design.md) · [Milestone 25](https://github.com/weklund/mimetic-lab/milestone/25)

**[C3f, Transmission Speed versus Panel Overlap](eval/models/c3f.md)** Moving four appearances two turns earlier increased unanimity by 8.49 percentage points. Increasing adjacent overlap from zero to two changed it by 0.007 points on average. [Preregistration](eval/models/c3f-design.md) · [Milestone 24](https://github.com/weklund/mimetic-lab/milestone/24)

**[C3e, Visibility versus Accumulated Weight](eval/models/c3e.md)** The C3d gain replicated at 42.06 percentage points. Raising the weight of a random four increased unanimity by 42.46 points. At the middle weight the newest four outperformed a random four by 11.94 points. [Preregistration](eval/models/c3e-design.md) · [Milestone 23](https://github.com/weklund/mimetic-lab/milestone/23)

**[C3d, The Accumulating Crowd](eval/models/c3d.md)** Counting eleven positions instead of four increased both visibility and available pressure. Unanimity rose by 41.96 percentage points under the original scaling and only 0.90 points after wider calibration. [Lean](lean/SackTheorem/AccumulatingCrowd.lean) proves when a lead sustains itself under deterministic choices. [Preregistration](eval/models/c3d-design.md) · [Milestone 22](https://github.com/weklund/mimetic-lab/milestone/22)

**[C3c, The Shape of the Snowball](eval/models/c3c.md)** Convex and threshold responses missed the acceleration prediction. A post-review check showed the separate five-point margin for local convergence was impossible. The observer rejected all 512 cases of breakdown at a large lead with fixed panels, yet only 26 of 512 cases between the linear and diminishing curves. [Registration](eval/models/c3c-design.md) · [Milestone 21](https://github.com/weklund/mimetic-lab/milestone/21)

**[C3b, Contagion Without Rivalry](eval/models/c3b.md)** Without prior rivalry, one accusation raised the target’s mean vote share by 11.23 points under reinforcement and 6.97 under imitation of the leading side. A blinded observer recognized the leading-side rule in 765 of 768 cases. It also chose that label for 640 of 768 cases generated by an omitted rule. [Registration](eval/models/c3b-design.md) · [Milestone #20](https://github.com/weklund/mimetic-lab/milestone/20)

**[C3, Blinded Mechanism Recovery](eval/models/c3.md)** Noisy private reports increased recovery by 13.02 points. The full design recognized the lab’s rule for hostility with source memory in 126 of 1,024 cases and left 860 unresolved. [Registration](eval/models/c3-design.md) · [Frozen predictions](https://github.com/weklund/mimetic-lab/commit/97ae1cf7d39ca70ba17af3d51b3ddbd1d9db3a0d) · [Milestone #19](https://github.com/weklund/mimetic-lab/milestone/19)

**[C2, Why Bystanders Join](eval/models/c2.md)** Hostility and conformity gave identical probabilities to all 81 public sequences in the default scene. Private inclination differed by 17.48 points. Six of nine [registered predictions](eval/models/c2-design.md) reproduced. See the [calibration exception](eval/models/c2.md#calibration-exception). [Milestone #18](https://github.com/weklund/mimetic-lab/milestone/18)

**[C1, The Model as Obstacle](eval/models/c1.md)** Four of six rules gave identical private nominations in the [registered](eval/models/c1-design.md) primary comparison. Three additional controls separated those rules. [Lean proof](lean/SackTheorem/SourceControl.lean) · [Milestone #17](https://github.com/weklund/mimetic-lab/milestone/17) · [Village questions](ROADMAP.md#the-village-research-track)

**[R1, Robustness and Replication](eval/models/r1.md)** Four of five [preregistered findings](eval/models/r1-design.md) reproduced in the reference setting. The effect of holding a sought object remains unresolved when an accusation is visible. See the [14 changes in assumptions](eval/models/r1.md#how-far-the-findings-travel). [Milestone #16](https://github.com/weklund/mimetic-lab/milestone/16) · [Research priorities](ROADMAP.md#research-priorities)

**[E3h, When the Object Disappears](eval/models/e3h.md)** After withdrawal, adding sanctions to invitations switched the first unanimous target in 870 of 1,412 trials with the last vote erased and once with it kept. Five of 16 predictions passed. [Three exploratory follow-ups](eval/models/e3h.md#three-exploratory-follow-ups) trace the accuser, the rivals and the pupil. [Registration](eval/models/e3h-design.md) · [Milestone #15](https://github.com/weklund/mimetic-lab/milestone/15)

**[E3g, The Original Model and Double Mediation](eval/models/e3g.md)** Holding the sought object raised unanimous selection by 17.60 to 20.13 percentage points when the last accusation was erased and at most 0.11 points when it survived. None of the 15 claims met the requirement to pass in both contexts. [Registration](eval/models/e3g-design.md) · [Milestone #14](https://github.com/weklund/mimetic-lab/milestone/14)

**[E3f, The Model Becomes the Obstacle](eval/models/e3f.md)** Adding a direct model link to the shared-desire requirement reduced the effect of holding the sought object on unanimous selection by 6.48 percentage points with a surviving accusation and 10.33 without it. Requiring shared desire alone reduced it only with the accusation kept. [Registration](eval/models/e3f-design.md) · [Milestone #13](https://github.com/weklund/mimetic-lab/milestone/13)

**[E3e, The Object of Desire](eval/models/e3e.md)** In 1,372 matched starts, acquiring the sought object increased the chance of becoming the first unanimous target by 11.88 percentage points with the competing accusation kept and 30.83 points with it erased. Receiving an unwanted object changed selection by less than a quarter of a point. The network transfer passed both tests. Temporary protection fell short of the two-point minimum. [Preregistration](eval/models/e3e-design.md) · [Milestone #12](https://github.com/weklund/mimetic-lab/milestone/12) · [Replay](eval/models/e3e.md#reproduction).

**[E3d, The Marks of the Victim](eval/models/e3d.md)** In 58 of 1,380 eligible starts under squared possession rivalry, all 38 legal nominations and abstention led to the same first unanimous target. The five survivors with the most current rivals included that person in 54 of 58 cases. Only 10 of the 58 repeated for the same person across all choices with fresh draws. An [exploratory comparison](eval/models/e3d.md#does-demand-for-an-object-predict-the-same-people) found the same 54 hits by ranking holders by eligible demand. [Preregistration](eval/models/e3d-design.md) · [Milestone #11](https://github.com/weklund/mimetic-lab/milestone/11) · [Replay](eval/models/e3d.md#reproduction).

**[E3c, Who Becomes the Next Target?](eval/models/e3c.md)** Across 1,896 eligible starts, redirecting one accusation increased the named person's chance of becoming the first unanimous target by 41.43 to 91.24 percentage points across four settings. The advantage held for lower and higher prestige and degree (L25, L27 and L28). The stricter test of following both nominations (L26) fell short in one setting. Prior hostility (L29) remains inconclusive. An [exploratory recount](eval/models/e3c.md#exploratory-four-branch-analysis) found the same first target in all four futures for 57 of 515 eligible squared-possession starts. [Design](eval/models/e3c-design.md) · [Replay](eval/models/e3c.md#reproduction).

[E3b, The Last Accusation](eval/models/e3b.md). In 951 eligible starts, E3b varied one accusation within the same group. Under both linear rules, expulsion delayed concentration relative to clearing votes when that accusation was erased. Keeping the accusation reversed the mean comparison. The registered interaction passed both tests (L24). The broader predictions about spread, concentration and unanimity (L21 to L23) each fell short under at least one squared rule. [Target identity analysis](eval/models/e3b.md#exploratory-target-identity-analysis) · [Design](eval/models/e3b-design.md) · [Replay](eval/models/e3b.md#reproduction).

[E3, Does Expulsion Restore Peace?](eval/models/e3.md). Removing the most accused person delayed single-target concentration compared with random removal in all eight settings (L18). Single-target concentration returned within 100 rounds in 1,336 of 1,515 cases. The tests of later hostility beyond passive decay (L19) and extra delay beyond clearing the same accusations (L20) passed in zero and two settings respectively. [Holdout analysis](eval/models/e3.md#exploratory-holdout-analysis) · [Design](eval/models/e3-design.md) · [Replay](eval/models/e3.md#reproduction).

[E2c, The Search for a Victim](eval/models/e2c.md). Shared desire improved early prediction of the first unanimous target (L15). None of 1,403 hits survived twenty further rounds without a break, yet 1,151 returned to the original person. The tests of decay and replacement (L16 and L17) failed the [registered criteria](eval/models/e2c-design.md) in two comparisons each. [Replay the histories and branches](eval/models/e2c.md#reproduction).

[E2b, The Speed of the Snowball](eval/models/e2b.md). Squared copying reduced mean waiting time by 72% to 90% across four comparisons, including the shared-desire control (L13). In none of the four did it produce the [registered increase](eval/models/e2b-design.md) in accelerating trajectories (L14). [Replay all 1,600 trials](eval/models/e2b.md#reproduction).

[E2, endogenous hostility and nonlinear amplification](eval/models/e2.md). L2 failed six of nine [registered checks](eval/models/e2-design.md). Across the three scored sizes, the full model, the model without mediated hostility and the model with linear copying each reached exact unanimity in 60/60 runs. With 20 people, the median wait rose from 11 to 184 rounds when copying became linear. [Replay all 720 trials](eval/models/e2.md#reproduction).

[M5b, does dissent survive update order?](eval/models/update-order.md). The same withdrawal on a five-person tree can restore the original victim, select someone else or leave a permanent split. [Lean proofs](lean/SackTheorem/UpdateOrder.lean) and a [census](eval/enumeration/update-order-results.json) cover sequential convergence, victim selection and order independence (L10 to L12).

[M5, The First Stone](eval/models/first-stone.md). When nobody names a target, copying alone cannot introduce it. How far can one new accusation travel? Can a single withdrawal break unanimity even if the dissenter rejoins immediately? The [Lean proofs](lean/SackTheorem/FirstStone.lean) give the propagation bound and the exact condition for one-round recovery (L8 and L9).

[M4b, tipping points](eval/models/tipping-point.md). Lowering one person's threshold can create unanimity, undo it or change the victim. The [Lean proof](lean/SackTheorem/TippingPoint.lean) characterizes a class of cascades. The [E0 census](eval/enumeration/e0-results.json) covers every legal start on connected graph representatives through six vertices (L6 and L7).

[M4a, side-taking](eval/models/side-taking.md). Can we tell whether agreement came from independent judgments or from watching others? [Lean proofs](lean/SackTheorem/SideTaking.lean) and [enumeration tests](eval/enumeration/test_side_taking.py) cover fixed points, cascades, a paired visibility experiment and the immediate effect of expulsion (L1, L3-L5).

The [four-stage model](eval/models/minimal-model-v0.md) specifies the wider experiments. E2 stops at the first trigger. E2b and E2c keep the whole group in place. E3 follows survivors, E3b isolates one surviving accusation and E3c varies who it names. E3d checks every possible recipient and abstention. E3e changes the conditions of rivalry and social vulnerability after removal. E3f compares three rivalry rules after that same removal. E3g varies the source of imitation, memory, reciprocal feedback and proposal timing. E3h withdraws the sought object and tracks who becomes the next target under four rivalry rules. The effects of recognition and the emergence of ritual remain open.

### The Village

[The Village research track](ROADMAP.md#the-village-research-track) studies artificial inhabitants independently of the mathematical program. [V0a](https://github.com/weklund/mimetic-lab/issues/90) asks whether an agent distinguishes visible disagreement from abstention. For generative studies, start with the [ODD+LLM guide](village/README.md) and [study template](village/odd-llm.template.yaml).

## License

MIT License, Copyright (c) 2026 Wes Eklund
