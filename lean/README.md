# Mimetic Lab proofs in Lean 4

This directory covers Sack’s network model, binary majority imitation and [person-valued side-taking](#side-taking-under-strict-majority). Each proof applies to its own model and assumptions. The [claim map](../claims/claims.yaml) records the scope of each result. No proof upgrades a Girard (G) claim.

## Sack’s network model

Claims S1 to S4 concern the appendix theorems of Graham Alexander Sack’s paper.

> Sack, G.A. (2021). Geometries of Desire: Simulating Rene Girard's Mimetic Theory.
> In: Yang, Z., von Briesen, E. (eds) Proceedings of the 2020 Conference of The
> Computational Social Science Society of the Americas. Springer Proceedings in
> Complexity. Springer, Cham. https://doi.org/10.1007/978-3-030-83418-0_13

## Epistemic limitations

**This formalization proves theorems about Sack's graph-theoretic model under the stated assumptions. It does NOT prove that Girard's anthropological theory of mimetic desire is empirically true, nor that human desire operates according to these mathematical structures.** A verified model is a verified design; it says nothing about whether people behave like it. The model has no scarcity, rivalry, crisis, or scapegoat, and nothing here claims otherwise.

## Definitions

1. **Mimetic network** (Sack Def. 1): every node has exactly one outgoing object link and one outgoing mediation link (functions `obj, med : N → N`). Objects are nodes; persons and things are not distinguished.
2. **Equilibrium** (Def. 2): every node desires what its mediator desires, `obj n = obj (med n)`.
3. **Mutual mediator set, MMS** (Def. 3): a set closed under `med`.
4. **Minimum MMS** (Def. 4): a nonempty MMS that cannot be partitioned into two nonempty disjoint MMSs. Lean takes "minimum" to mean indecomposable. Sack's two recorded readings are the whole weak component and the mediation cycle alone. The cycle-only reading takes a minimum set to be one mediation cycle. The smallest or minimal reading takes a minimum set to be a nonempty med-closed set with no proper nonempty med-closed subset. The only-if-minimum partition theorem (`existence_equilibrium_no_narcissism_only_if_minimum`, and the lemma `exists_minimum_mms_partition`) is false under the cycle-only reading: if med is a -> b, b -> b, c -> d, d -> d, the cycles are {b} and {d}, which miss a and c. It is also false under the smallest or minimal reading. Take med a = b, med b = a, med e = a, med c = d, med d = c, so a and b mediate each other, e points at a, and c and d mediate each other. The inclusion-minimal closed sets are {a, b} and {c, d}, and e is in no minimal closed set: any closed set that contains e also contains a and b, and {a, b} is a smaller closed set. With obj a = obj b = obj e = c and obj c = obj d = a, obj n = obj (med n) for every n and obj n ≠ n for every n, so this is an equilibrium with no narcissism, the hypothesis of that theorem, and the nodes still do not partition into minimal closed sets. Informally the same theorem also holds under the weak-component reading, since each part of the covering partition must be a whole weak component (a part containing an off-cycle node contains its mediation path, hence the cycle). That comparison is not proved in Lean; the lemma that every weak component is a minimum MMS is unproved. `convergence_of_desire` (Theorem 1), `non_identity_of_desire` (Theorem 2), and `number_of_objects_bound` (Theorem 5) hold under either reading only because they take a minimum MMS as a hypothesis.

A node may be its own mediator (`med n = n`, Sack's self-mediators) and may desire itself (`obj n = n`, narcissism). Theorems that exclude self-desire say so.

**Equilibrium is a fixed point, not an attractor.** "Convergence of Desire" means agreement at equilibrium, not convergence over time. Nothing here says any dynamics reach equilibrium, and Sack's own three-agent run cycles and never does (notes 5 and 6).

## Status

| Result | Lean name | Status |
|---|---|---|
| Theorem 1, Convergence of Desire | `convergence_of_desire` | **Proved.** In equilibrium, all nodes of a minimum MMS desire the same object. |
| Theorem 1 on weak components (claim S1's wording) | `convergence_on_weak_component` | **Proved.** In equilibrium, nodes in the same weak component of the mediation graph desire the same object. |
| Theorem 2, Non-Identity of Desire | `non_identity_of_desire` | **Proved.** Without self-desire, every node of a minimum MMS in equilibrium desires a node outside it. |
| Theorem 3, Existence without Narcissism, "only if" | `existence_equilibrium_no_narcissism_only_if` | **Proved.** In Sack's words: without self-desire, an equilibrium implies a partition into at least two nonempty disjoint MMSs. Needs `[Nonempty N]`. |
| Theorem 3, "if" | `existence_equilibrium_no_narcissism_if` | **Proved.** Constructs an object assignment from a partition: nodes of part A desire a fixed node of part B, all other nodes desire a fixed node of A. This yields no self-desire (parts are disjoint) and equilibrium (each part is closed under med). |
| Theorem 3, "if", weak-component form (claim S3) | `existence_equilibrium_no_narcissism_if_weak_components` | **Proved.** If the mediation graph has at least two weak components, an equilibrium with no self-desire exists. Applies the partition lemma `two_weak_components_yield_partition` to the basic "if" theorem. |
| Theorem 3 with minimum MMS parts | `existence_equilibrium_no_narcissism_only_if_minimum` | **Proved.** Without self-desire, an equilibrium implies a partition into at least two pairwise disjoint minimum MMSs. The basic "only if" theorem gives two nonempty disjoint MMSs covering the nodes; each splits by induction on cardinality into indecomposable pieces. |
| Theorem 4, Existence with Narcissism | `existence_equilibrium_with_narcissism` | **Proved.** Sack's witness: everyone desires one node, which therefore desires itself. True for a trivial reason; its content is the contrast with Theorem 3. |
| Theorem 5, Number of Objects | `number_of_objects_bound` | **Proved.** In equilibrium, the number of distinct objects is at most the number of parts in any cover of the nodes by minimum MMSs (disjointness not needed). Claim S4's weak-component form follows once weak components are shown to be minimum MMSs. |
| (lab's reading, not Sack) | `unique_narcissist_of_weakly_connected` | **Proved.** On a weakly connected mediation graph in equilibrium, exactly one node desires itself and every node desires it. This is why Theorem 3 needs two components once self-desire is excluded. In Girard's vocabulary it is the coquette; that reading is the lab's. |
| O5, synchronous: all nodes updated each step | `period_at_most_2` | **Proved.** Finite simple graph, binary labels, strict majority, tie keeps own label. Schedule: synchronous: all nodes updated each step. From any initial state the trajectory eventually has period dividing 2 (a fixed point or a 2-cycle). This is the synchronous scope of claim O5: all agents update at once from the same start-of-step state. The 2-cycle (`k2_state01_period_exactly_two`) is a synchronous phenomenon. Sequential, asynchronous, and random-order update are not covered by that period bound. |
| Sequential majority, arbitrary schedule | `seqRun_eventually_constant` | **Proved.** Same graph and rule. Schedule: sequential: one node updated per step, by an arbitrary schedule σ : ℕ → V. The run is eventually constant. At most `G.edgeFinset.card` steps change the state (`seqRun_changes_le_card_edges`). This is not claim O5. It says nothing about the synchronous dynamics, where period 2 can occur, and nothing about Girard's theory. |
| Sequential majority, fair schedule | `seqRun_fair_fixedPoint` | **Proved.** Schedule: sequential: one node updated per step, by an arbitrary schedule σ : ℕ → V, and fair (every node is updated at infinitely many times). The eventual state is a fixed point of the synchronous majority rule (`step G s = s`). This is not claim O5. |

### How "proved" is checked

`lake build` succeeds even with a `sorry` in a proof; the first CI run of this formalization passed with four. So "proved" is checked mechanically, not asserted here:

- Unproved statements are `proof_wanted` (from Batteries), which nothing can use in a proof.
- The audits for [Sack](SackTheorem/AxiomAudit.lean), [binary majority](SackTheorem/MajorityImitationAxiomAudit.lean), [side-taking](SackTheorem/SideTakingAxiomAudit.lean), [tipping points](SackTheorem/TippingPointAxiomAudit.lean), [the first stone](SackTheorem/FirstStoneAxiomAudit.lean), [update order](SackTheorem/UpdateOrderAxiomAudit.lean), [source control](SackTheorem/SourceControlAxiomAudit.lean) and [the accumulating crowd](SackTheorem/AccumulatingCrowdAxiomAudit.lean) use `#guard_msgs` to pin each proved theorem’s exact axioms. Add a guard to the corresponding audit for each new theorem. An unexpected dependency such as `sorryAx` fails the build.
- The library builds with `warningAsError = true` (`lakefile.toml`), so "declaration uses `sorry`", or any other warning, fails the build at the source line.
- CI also rejects any `sorry` or `admit` in the Lean sources.

The files use Lean's module system (`module`, `public import`, `@[expose] public section`), as Mathlib does. That is what lets the build be warning-free.

## Side-taking under strict majority

[M4a](../eval/models/side-taking.md) uses a separate finite graph with explicit neighbor lists. Each person targets another person. The synchronous rule counts all neighbors and keeps the old target when the winner is oneself. The results below live in `MimeticLab.SideTaking`.

| Claim | Main declarations | Scope |
|---|---|---|
| L1 | `single_fixed_iff`, `derangement_change_iff`, `derangement_fixed`, `fixed_iff_local` | T1 and T2 for H1. The schedule equivalence concerns fixed points. |
| L3 | `block_prevents`, `cascade_iff`, `reaches_by`, `pulse_cascade_iff`, `Example.competing_majorities` | No block suffices under `Quiet`. The four-person example shows why the restriction matters. |
| L4 | `snapshot_equivalent`, `Example.paired`, `Example.visibility_contrast` | A direct response can match a single snapshot. The paired intervention fixes the response instead. |
| L5 | `single_clears`, `residual_le`, `star_lower_bound`, `control_lower_bound`, `deletion_advantage` | One removal from a static snapshot, with optional targets. |

The root module imports the proofs and their axiom audit. Each theorem has a guarded axiom list. The Python checks exercise the repository implementation separately. There is no formal Python-to-Lean equivalence claim.

## One lower threshold

[M4b](../eval/models/tipping-point.md) reuses the H1 graph, the self veto and the blocking groups of M4a. [L6](SackTheorem/TippingPoint.lean) lives in `MimeticLab.SideTaking.TippingPoint`.

- `small_trajectory` proves equality with the H1 trajectory at selected degree at most three. `boundary` proves the necessary degree-four vote counts. `Wheel.wheel_tips` exhibits a permanent change, specific to the hub.
- `tipping_iff` tests every H1 block for a named victim under Quiet and local sparsity. `reaches` bounds the time by the starting number of holdouts. `pulse_tipping_iff` derives the vote conditions for a direct response on a derangement with minimum degree two.
- L7 covers a wider finite domain. Its Python attractor counts do not expand the hypotheses of L6.

## One external change of target

[M5](../eval/models/first-stone.md) compares ordinary runs after redirecting one target once. The [proofs](SackTheorem/FirstStone.lean) live in `MimeticLab.SideTaking.FirstStone`.

- L8 uses `no_invention` and `first_stone` for H1 and the M4b lowered threshold. Under Quiet, `first_stone_iff` characterizes success in H1 and `first_stone_persists` gives the time bound.
- L9 uses `withdrawal_iff` for a successful baseline and a Quiet edited state. From unanimity, `repair_iff` gives the exact one-step test at minimum degree three. `repair_four`, `triangle_loss` and `Witness.three_is_sharp` establish the guarantee, a sufficient obstruction for all rounds and the sharp example.

## Sequential H1 with person-valued targets

[M5b](../eval/models/update-order.md) keeps the M5 choices and changes one actor at a time. [UpdateOrder.lean](SackTheorem/UpdateOrder.lean) lives in `MimeticLab.SideTaking.UpdateOrder`.

- L10 uses `discord_drop`, `change_bound`, `settles` and `fair_fixed`. The bound counts changed votes. A fair schedule eventually reaches an H1 fixed point.
- L11 uses `Clique.two_victims` and `Fork.three_outcomes`. Both start from a one-time withdrawal. The five-person example includes a permanent split.
- L12 uses `robust_iff` for a finite test over all fair schedules and `quiet_order_iff` for a static test under Quiet. The executable test takes the form `check g (names g v) s (discord g s)`.

The H1 proofs cover deterministic decisions. [E2](../eval/models/e2.md) tests synchronous sampling under H3. Its refutation of L2 is specific to the registered simulation settings. [E2b](../eval/models/e2b.md) measures the time to a first unanimous vote and short-term recruitment for a fixed leader. The Lean convergence bound counts sequential H1 changes. It gives no bound on either stochastic measurement.

[E2c](../eval/models/e2c.md) records the first unanimous target, interruptions and later returns over a finite window in synchronous H3. L12's guarantee concerns the limit under every fair sequential H1 schedule. The E2c counts impose no such permanence requirement.

## Expulsion and the limits of L5

The L5 deletion bounds concern directed accusations immediately after one person leaves. [E3](../eval/models/e3-design.md) checks both bounds on each triggered state, then starts its clock at the next update. Later times to single-target concentration and hostile pairs are simulation endpoints outside the Lean proof.

[E3b](../eval/models/e3b-design.md) studies the case with one holdout. L5 allows at most one residual accusation. A vote against a different survivor reaches that bound, while abstaining leaves zero. E3b tests what that single vote changes over time. The [paired changes in target identity](../eval/models/e3b.md#exploratory-target-identity-analysis) are observations. L5 places no bound on who is named later.

[E3c](../eval/models/e3c-design.md) holds the residual count at one while changing the recipient of the surviving vote. This isolates recipient identity within a fixed post-removal population. The pairing and statistical decisions are simulation checks outside the L5 proof. The [four-branch recount](../eval/models/e3c.md#exploratory-four-branch-analysis) observes agreement in four specific futures. L5 makes no claim about their eventual target.

[E3d](../eval/models/e3d-design.md) compares every legal ballot from one accuser after L5 deletion. It checks a finite set of continuations at fixed draws. The repeat under fresh draws tests how much those draws matter. Neither comparison proves a claim about all futures. The [tie calculation](../eval/models/e3d.md#how-often-would-low-degree-pass-under-new-tie-orders) keeps every target fixed and varies only the order of tied ranks.

[E3e](../eval/models/e3e-design.md) takes the same repaired state after one deletion and varies ownership, demand, proposals and local ties. These dynamics and the temporary refusal rule are outside the L5 proof. The [E3e follow-ups](../eval/models/e3e.md#did-either-holder-want-x) describe simulation paths. No theorem here identifies a victim mark or models active defense.

[E3f](../eval/models/e3f-design.md) varies the conditions for rivalry after deletion. Sharing a desire with a current model is an observed condition in a simulation. Sack's fixed-point theorem does not imply that the model becomes a rival or a target. The [E3f follow-up](../eval/models/e3f.md#who-transmitted-the-current-desire) reconstructs paths of transmission. A fixed point alone cannot identify that history.

[E3g](../eval/models/e3g-design.md) gives two people with identical current links and desires potentially different histories of transmission or rivalry. The fixed-point results do not determine those histories or when accusations begin. The [switching comparison](../eval/models/e3g.md#who-switched-when-the-holding-effect-barely-changed) concerns first targets on paired simulation paths.

[E3h](../eval/models/e3h-design.md) contrasts targets after a holding is withdrawn. L5 concerns votes immediately after a person leaves. It gives no bound on the identity of the eventual target under new rivalry and sanction rules.

[R1](../eval/models/r1.md) estimates timing and selection under stochastic copying. The deterministic schedule results do not supply a probability for these events. L5 concerns votes immediately after removal. The [follow-ups](../eval/models/r1.md#three-exploratory-follow-ups) track the original target one update later and compare waiting times over 100 updates. L5 supplies no bound on those waits.

## The source of a desire

[C1](../eval/models/c1.md) asks whether the identity of a former model affects a private nomination. [L87](SackTheorem/SourceControl.lean) works in `MimeticLab.SourceControl`. A history may include a private record of the source. Project it onto the information relevant to the process. The two premises of `Blind` require that, at equal projections and with a common draw, the next projections agree and so do the ballots.

- `state_agreement` and `ballot_agreement` propagate those local conditions to every update on a shared tape. A draw can encode a schedule.
- `zero_interaction` gives zero for the difference of within-access source gaps, for any integer score of a ballot. The paired histories must match within access conditions only.
- `withMemory_blind` constructs a process that can retain auxiliary information safely. `leak_witness` shows why equality of projected states cannot guarantee equality of votes if readout consults hidden memory.

The [audit](SackTheorem/SourceControlAxiomAudit.lean) pins all five results. Only `zero_interaction` uses an axiom (`propext`). The simulation checks the ordinary rule on the registered blocks. Applying L87 to a particular program at every possible input requires a separate correspondence proof.

### Scope of the bystander comparison

[C2](../eval/models/c2-design.md) changes the setting after a possible first nomination. A public path can agree across rules even when private inclinations differ. The finite comparison uses four bystanders and checks individual path probabilities. L87 concerns equal effective states under a shared transition and readout. It does not certify the C2 Python policies or establish that their private states agree.

[C3](../eval/models/c3-design.md) adds a blinded prediction task. The base cases give M and F identical likelihoods because the two policies only differ after an unrelated lesson. This is a check on the observation model. Low recovery on the probes is a result about the classifier and measurement budget. It provides no general impossibility theorem.

[C3b](../eval/models/c3b.md) checks another equality by finite computation. With no lesson or obstacle, M, F and R each add the net lead to private inclination on the score scale. Every visible path and report pattern in the tested nonrivalry assignments has the same probability under all three policies. The recovery comparisons and their uncertainty estimates are computational results. C3b adds no Lean theorem.

[C3c](../eval/models/c3c.md) checks finite voting paths with two computations. One sums three successive blocks. The other advances a four-slot history one vote at a time. The agreement concerns a fixed twelve-turn process with five specified curves and a control. The recovery tests are simulation results. C3c adds no Lean theorem.

## C3d · The Accumulating Crowd

[L130](SackTheorem/AccumulatingCrowd.lean) works in `MimeticLab.AccumulatingCrowd`. The net lead is the sum of current positions. `replace_position` subtracts the actor's old contribution before counting the new one. `forced` shows why the total needs one extra vote. If pressure exceeds one at every lead from k onward, an actor facing a total lead of k+1 or more will choose the focal side even with private input −1.

`self_sustaining` proves preservation and nondecreasing lead at every step. `unanimity_after_cover` requires only that each actor has appeared by a given time. Every later state is unanimous. `boundary` shows how a supporter can break the bound one vote lower. All five [guards](SackTheorem/AccumulatingCrowdAxiomAudit.lean) pin `propext`, `Classical.choice` and `Quot.sound`. The [stochastic experiment](../eval/models/c3d.md) allows dissent even at unanimity.

[C3e](../eval/models/c3e.md) varies visibility and assigned weight under noisy voting. The equality of conditional one-round survival at the same weight follows from the unanimous exposure and is checked by evaluating the formula for each panel, side and latent sign. L130 retains its deterministic assumptions. None of the C3e simulation estimates is a Lean theorem.

[C3f](../eval/models/c3f.md) compares exposure schedules at fixed weight. All panels see four matching positions while the roster remains unanimous. The corresponding conditional survival equality is an analytic control. The timing and overlap verdicts are simulation estimates. C3f introduces no new Lean theorem.

[C3g](../eval/models/c3g.md) varies the timing of first and repeated displays. It retains C3f’s survival control. The 25 decisions describe simulations with stochastic ballots and leave the deterministic scope of L130 unchanged.

[C3h](../eval/models/c3h.md) tests the spacing of displays under five stochastic rules. The parity separation in one schedule follows from the even ages and twelve cyclic positions. The reported effects on unanimity are simulation estimates. The scope of L130 is unchanged.

[C3i](../eval/models/c3i.md) tests two groups updating simultaneously. The graph census, clock check and route relabelings are executable controls. The results on agreement and opposition remain simulation estimates. They do not extend L130.

## C3l · The first break

[L321](SackTheorem/FirstBreak.lean) enumerates two independent three-way ballots with fixed laws at each tick of an unbroken spell. Only a pair of votes to keep the target continues the experiment. If retention probabilities are p and q, `survival` gives (pq)ⁿ through n ticks, including pq = 1. `first_break`, `first_types` and `partition` identify the time, side and reversal masses. `total_mass` accounts for spells still running. For any finite deadline with positive conditioning mass, `departure_share` and `reversal_share` cancel a common time factor. These shares are among solo departures and solo reversals respectively.

All 14 [axiom guards](SackTheorem/FirstBreakAxiomAudit.lean) pin the same three standard axioms as L130. [C3l](../eval/models/c3l-design.md) uses the law to weight eight possible breaks. Calibration, the simulation and the dynamics following a break are outside the proof.

## C3o · The memory of the crowd

[L482](SackTheorem/CrowdMemory.lean) represents the public record by six pairs, newest first. The shared time-indexed response can read ages 1, 2, 4 and 5. It can incorporate the fixed route and shared future draws. If the five newest pairs match, `same_step` makes the complete next rosters equal and `same_future` propagates equality for every positive number of steps.

Matching only the four visible pairs fixes the next pair (`same_next_pair`). In `hidden_witness` both groups have equal counts across rosters, but a pair at age three is exchanged with the outgoing sixth pair. An update that copies age four distinguishes them at the second step. This witness shows what the class permits. The [C3o study](../eval/models/c3o.md) separately tests all five probabilistic responses. The proof assumes no further state and leaves the Python implementation outside its scope. All four [axiom guards](SackTheorem/CrowdMemoryAxiomAudit.lean) require no axioms.

## C3p · The timing of influence

[L558](SackTheorem/Timing.lean) exchanges ages 3 and 4 in the roster at tick 47. The first two route selectors can vary independently. Ages 4 and 5 share a selector and enter each voter's sum with equal weight. `exchange` proves symmetry of those two contributions.

Publish the same pair in both histories at 48 and again at 50. These two overrides can have different values. At 49 the swapped pairs enter together, so `free_pair_49` gives identical free ballots. At 50 the oldest pair can still differ. `retained_50` proves that the newest five agree. The C3o step lemma then gives `roster_51`. Induction on the unchanged clock gives `from_51` for every later tick.

All five [axiom guards](SackTheorem/TimingAxiomAudit.lean) pin `propext` alone. The result assumes common time-indexed inputs and no state beyond the roster. The [C3p simulation](../eval/models/c3p.md) tests the case of two blank overrides and separately measures what happens without them.

## M6p · One, Many, or None

[L984 and L985](SackTheorem/ExclusionSets.lean) use a fixed three-person roster. The observed histogram retains empty, single and full sets, plus the number of pairs. The missing pair identities are unrestricted. The proof derives the signed difference in inclusion counts from these eight categories.

* `decompose` and `bounds` isolate the contribution of the two nonneutral pair types.
* `attained_iff` constructs a split for each integer in the sharp interval. `endpoints` gives both extremes.
* `positive_iff`, `negative_iff` and `tie_iff` characterize robust signs and possible equality.

[Seven guards](SackTheorem/ExclusionSetsAxiomAudit.lean) check the dependencies. The [finite experiments](../eval/models/m6p.md) separately introduce votes and voluntary exits. Those behavioral assumptions are outside the proof.

## M6n · From Separation to a Test

[L968 through L972](SackTheorem/ChoiceTest.lean) ask which expected scores distinguish two rules across arbitrary mixtures of their possible laws. Both sides have the same observation space. The mixture weights can differ.

* `group_iff`, `group_only` and `score_only` connect group predictions to indicator scores and prove the two strict four-person examples using the M6m choice rule.
* `mixtures` lifts strict ordering to convex hulls. `weights` converts a functional into per-person scores. `score_iff` and `indistinguishable` use convex separation to characterize exactly when the observed distributions can agree.
* `plan_iff`, `budget_iff` and `minimum_iff` compare success in every answer cell with splitting all ambiguous record subsets. Checks are fixed before answers. The score may depend on answers.
* `quota_mixture` constructs the uniform law by equal inclusion counts. `zero_fails`, `one_works` and `quota_minimum` give the exact minimum for every interior quota.

[Twenty guards](SackTheorem/ChoiceTestAxiomAudit.lean) cover the new theorems. See the [report](../eval/models/m6n.md) for exact checks and interpretation.

## M6m · The Separation Theorem

[L962 through L964](SackTheorem/Separation.lean) compare the choice distributions induced by completed flags. Every nonempty marked set gives uniform choice over that set. The empty set gives uniform choice over the roster.

* `separation_iff` characterizes disjoint law sets when each marked set can vary between required and allowed sets. The person and orientation must work for all completions.
* `guaranteed_gap` and `sharp` establish the optimal universal bound of 1/[n(n−1)] for n ≥ 2. One pair of columns limits the best guarantee across all people.
* `quota_counterexample` and `quota_reversals` show that every interior quota on an otherwise hidden column separates it from the all-clear rule while allowing both signs at every person.

[Fifteen axiom guards](SackTheorem/SeparationAxiomAudit.lean) cover the public results. The [independent enumeration](../eval/models/m6m.md#exact-checks) checks rosters through seven.

## M6i · The Connected Comparison Group

[L919 through L924](SackTheorem/ConnectedComparison.lean) start from the fixed-size M6h score. Each hidden person has one stable binary marker. The marked set S is shared by all events. The weights are fixed and nonnegative.

* `regroup` collects a person's contributions across rosters. `old_endpoints`, `free`, `survival` and `linked_bounds` identify the free endpoints and when they survive added restrictions. `reveal` fixes one shared flag with no prior quota.
* `Sharp` requires both containment and witnesses. `feasible_iff`, `nested` and `directions` establish existence, nesting and strict sign criteria for arbitrary finite families.
* `optimizers`, `quota_bounds` and `linked_quota` give all ties and sharp bounds when exactly q distinct people are marked. `point` characterizes when the score is unique. The ranking argument permits any real coefficients. The roster comparison supplies nonnegative ones.

[Thirteen guards](SackTheorem/ConnectedComparisonAxiomAudit.lean) cover the public theorems. See the [report](../eval/models/m6i.md) for exact examples, including incompatible constraints.

## M6h · The Missing Comparison Group

[L909 through L913](SackTheorem/MissingComparison.lean) concern one selected person per event and a binary marker. The selected person is included in the known count. `Feasible` allows every combination of integer hidden sizes and marked counts within the bounds. The same nonnegative real weights apply to every completion.

* `sharp`, `width` and `signs` prove the capped endpoints are attainable, characterize point identification and decide the strict signs.
* `Uncapped` keeps each minimum but removes every maximum. `uncapped` gives the inequalities and finite attainment criteria. `approximate` builds finite witnesses at arbitrary precision. `limits` proves the greatest lower and least upper bound statements.
* `reveal` moves one bit into the observed counts at fixed size and gives the two endpoint changes and the width reduction.

[Eight guards](SackTheorem/MissingComparisonAxiomAudit.lean) include the event count lemma and all seven public results. The [report](../eval/models/m6h.md) separates sharp bounds from attainable interior values, with a counterexample to unrestricted sharpness under a joint quota.

## M6f · After the File Closes

[L892](SackTheorem/MissingResponse.lean) uses real disclosure effects a, b, c, d in [0,1], positive C = ab − cd and s = a+b+c+d. A common missing fraction m in disjoint pairs of arms permits each retained effect x to vary independently between (1−m)x−m and (1−m)x+m. This interval box is the premise. No independence of a person's choice and their willingness to respond is inferred.

* `cutoff_bounds` places t = C/(C+s) strictly between zero and one.
* `sharp` supplies a feasible witness and proves every feasible contrast is at least (1−m)((1−m)C−ms) through t. The first product uses nonnegative lower endpoints. The other product is bounded even when one or both intervals cross zero.
* `zero_iff` proves that zero is feasible exactly for m ≥ t in the unit range. A witness at t stays feasible in every larger box. There is no need to assume the same corner keeps minimizing.

[Three axiom guards](SackTheorem/MissingResponseAxiomAudit.lean) check `propext`, `Classical.choice` and `Quot.sound`. The [research report](../eval/models/m6f.md) computes examples, unequal-loss bounds and approximate sampling intervals separately in Python. The theorem alone gives no sampling or behavioral guarantee.

## I7 · Who Checks the Checkers?

[L752–L754](SackTheorem/ImperfectVerification.lean) use I6's paid coin response law. `moments` computes signed agreements by summing the full paired masses. `invariant` eliminates both unknown error rates. `identifies` cancels the nonzero measurement agreement and distinguishes the two positive cue–vote agreements by their squares. Recovering the rule fixes both error rates. Only the first account needs the strict half bounds in the proof. The theorem takes equality of the entire paired law as its premise. Applying it to a representative subset also requires that the observer can identify the paired groups and that assignment to verification preserves this law.

`unlinked` applies to either single reading. `partial_sharing` equates the complete paired laws at a positive sharing probability for coordination and zero sharing for selective copying. These are population probabilities. The [registered experiment](../eval/models/i7-design.md) separately asks how accurately a finite sample distinguishes the rules. All [five guards](SackTheorem/ImperfectVerificationAxiomAudit.lean) pin `propext`, `Classical.choice` and `Quot.sound`.

The [M6a audience design](../eval/models/m6a.md) assigns confidential and peer-visible reporting to different observers. It supplies no paired measurements of a single private cue. The identification theorem therefore gives no warrant for inferring an individual motive from the audience interaction.

[M6e](../eval/models/m6e.md) pairs two different behaviors on each synthetic control record. Their joint frequency constrains a forecast only under the declared assumption that it transfers to a sanction in a different setting. These responses do not measure the same private cue. The I7 theorem gives no identification guarantee here. The exact comparisons and shared-error stress test are in Python.

## I6 · When Evidence Repeats Itself

[L730–L732](SackTheorem/RepeatedEvidence.lean) work with finite real-valued mass functions. `common_channel` preserves equality for any conditional distribution of a finite transcript. `witness` and `all_lengths` specialize this to the paid coin display. `sharp_boundary` characterizes intersection of the complete two-report laws even when the downstream rates can differ. `direct_separation` bypasses the shared record. See the [nine axiom guards](SackTheorem/RepeatedEvidenceAxiomAudit.lean) and [registered assumptions](../eval/models/i6-design.md).

[M6c](../eval/models/m6c.md) enumerates a finite transcript of two judgments and a sanction. Under the specified hostility and duty rules its law is identical in each cell. The premise for using `common_channel` is equality of those input laws. Applying the same downstream measurement to either transcript preserves equality. The M6c equality itself is checked in Python. The Lean theorem supplies no assumption about actual observers.

[M6d](../eval/models/m6d.md) changes the conditions generating the transcript. A release can change the response law itself, so the earlier equality alone makes no prediction there. For the new matched pairs, Python checks the full laws again under each intervention. Only then does the same `common_channel` argument apply to any further shared measurement of those transcripts.

## I1 · The Observational Equivalence Theorem

[L634–L639](SackTheorem/Identification.lean) define the law of ordered binary votes, newest first. The ticket probabilities determine all path masses. `observational_equivalence` characterizes representability by a mixture over a single common propensity. `full_uniform` evaluates the integral via the beta function. `random_order_iff` extends the classification to arbitrary pre-existing private votes under independent uniform assignment to positions.

The [three-person examples and disclosure test](../eval/models/i1.md) specify where the conclusions change. The L638 witness `blend_explicit` gives the mixing measure. The post-review results `nearest_blend` and `best_one_record` prove minimum total variation and the sharp equal-prior accuracy bound for one group. The [26 guards](SackTheorem/IdentificationAxiomAudit.lean) pin `propext`, `Classical.choice` and `Quot.sound`. The [Python check](../eval/i1/exact.py) independently enumerates fixed schedules through six voters. It stores the earliest vote in the least significant bit.

The [M6b probe comparison](../eval/models/m6b.md) checks different response laws on one ternary ballot per observer. The I1 theorem concerns sequential binary voting. Its visibility result does not imply that changing the audience can distinguish hostility from repeating a salient name. M6b checks that pair by exact enumeration in Python.

## Building

Requires [elan](https://github.com/leanprover/elan) (the Lean version manager). The toolchain is pinned in `lean-toolchain` (Lean and Mathlib `v4.35.0`).

```bash
cd lean
lake exe cache get   # download prebuilt Mathlib for the pinned manifest
lake build           # builds the library and the axiom audit
```

Run `lake update` only when you mean to move dependencies, and commit the resulting `lake-manifest.json`. CI builds exactly what the manifest pins.

## Files

- `SackTheorem/MimeticNetwork.lean`: definitions and proofs
- `SackTheorem/AxiomAudit.lean`: axiom pins for every proved theorem in `MimeticNetwork.lean`
- `SackTheorem/MajorityImitation.lean`: binary majority imitation, synchronous period dividing 2 and sequential fixed points
- `SackTheorem/MajorityImitationAxiomAudit.lean`: axiom pins for every proved theorem in `MajorityImitation.lean`
- `SackTheorem/SideTaking.lean` implements the person-valued H1 proofs, examples and deletion bounds
- `SackTheorem/SideTakingAxiomAudit.lean` pins the dependencies of every theorem in that module
- `SackTheorem/TippingPoint.lean` and `SackTheorem/TippingPointAxiomAudit.lean` contain L6 and its axiom guards
- `SackTheorem/FirstStone.lean` and `SackTheorem/FirstStoneAxiomAudit.lean` contain L8 and L9 and their axiom guards
- `SackTheorem/UpdateOrder.lean` and `SackTheorem/UpdateOrderAxiomAudit.lean` contain L10 to L12, their axiom guards and executable checks
- `SackTheorem/FirstBreak.lean` and `SackTheorem/FirstBreakAxiomAudit.lean` contain L321 and its axiom guards
- `SackTheorem/CrowdMemory.lean` and `SackTheorem/CrowdMemoryAxiomAudit.lean` contain L482 and its four guards
- `SackTheorem/Timing.lean` and `SackTheorem/TimingAxiomAudit.lean` contain L558 and its five guards
- `SackTheorem/ImperfectVerification.lean` and `SackTheorem/ImperfectVerificationAxiomAudit.lean` contain L752 to L754 and their axiom guards
- `SackTheorem/RepeatedEvidence.lean` and `SackTheorem/RepeatedEvidenceAxiomAudit.lean` contain L730 to L732 and their axiom guards
- `SackTheorem/ExclusionSets.lean` and `SackTheorem/ExclusionSetsAxiomAudit.lean` contain L984 and L985 and their axiom guards
- `SackTheorem/ChoiceTest.lean` and `SackTheorem/ChoiceTestAxiomAudit.lean` contain L968 through L972 and their axiom guards
- `SackTheorem/Separation.lean` and `SackTheorem/SeparationAxiomAudit.lean` contain L962 through L964 and their axiom guards
- `SackTheorem/ConnectedComparison.lean` and `SackTheorem/ConnectedComparisonAxiomAudit.lean` contain L919 through L924 and their axiom guards
- `SackTheorem/MissingComparison.lean` and `SackTheorem/MissingComparisonAxiomAudit.lean` contain L909 through L913 and their axiom guards
- `SackTheorem/Identification.lean` and `SackTheorem/IdentificationAxiomAudit.lean` contain L634 to L639 and their axiom guards
- `lakefile.toml`, `lake-manifest.json`, `lean-toolchain`: build configuration

## License

MIT License, Copyright (c) 2026 Wes Eklund
