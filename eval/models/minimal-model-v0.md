# Minimal model v0: Girard's cycle as emergent behaviour

Proposed spec, updated 2026-12-25. M4-minimal-model covers L1 and L2. [M4a](side-taking.md) isolates the deterministic H1 step and a single removal for L1 and L3-L5. [M4b](tipping-point.md) covers E0 and L6-L7. [E2](e2.md) tests L2 through the first trigger. The wider stochastic model remains open. The headings follow the ODD protocol (Overview, Design concepts, Details).

Epistemic line: this is the lab's own model. A result here upgrades an L claim only, never a G claim. It is a statement about which stated rules are sufficient for which outcomes, not about people.

## 1. Purpose

Find the smallest model in which Girard's four stage cycle emerges from the micro rules rather than being assumed, and measure which rules carry the weight. The four stages, with the claim each stands in for:

1. Desire is borrowed from a model (G1), and near models become rivals while distant ones do not (G2).
2. Shared desire for an object that cannot be shared produces hostility between the rivals (G3).
3. Hostility transmits mimetically and the pull of a target grows with the number already against it, until the group is united against one member (G4).
4. Expelling that member ends the crisis, and the peace lasts for a while (G6). Who the member is (G5) is measured, never chosen.

Existing models assume one of these stages. Black (B1 to B4) seeds hostility by an object rivalry rule it never tests (G3 as input). Paes (O1) programs the victim choice. Sack (S1 to S5) has no hostility at all. The majority and voter readings (O5 to O7) have targets but no objects, no mediator, and no aftermath. This model has all four stages, each with a switch that turns it off or replaces it with a null rule.

## 2. Entities, state variables, and scales

Agents: `i` in `1..N`, on a fixed connected undirected graph `Gamma` with neighbour set `Nb(i)`. Only alive agents count as neighbours.

Objects: `o` in `1..M`, each with capacity 1 (held by at most one agent). Objects are not agents; this differs from Sack, where objects are nodes.

State per agent:

| Variable | Values | Meaning |
|---|---|---|
| `alive_i` | 0 or 1 | In the group. |
| `model_i` | an alive neighbour, or none | The mediator whose desire and hostility `i` copies. |
| `desire_i` | an object, or none | What `i` wants. |
| `holds_i` | an object, or none | What `i` has. Fixed in v0 (objects do not change hands). |
| `target_i` | an alive agent other than `i`, or none | Whom `i` is hostile to. Never `i` itself (switch SELF below). |
| `theta_i` | in (0, 1] | Threshold for rule H2, fixed at initialisation. |
| `recog_i` | 0 or 1 | Recognises transmitted hostility as such (stage R). |

Derived: prestige `p_i` = number of alive agents whose `model` is `i`, plus 1 if `holds_i` is an object. Prestige is deference, as in O12; it is not stored.

Scales: `N` from 4 to 40 for stochastic runs (Black's Table 10 range), all connected graphs with `N <= 6` for exhaustive runs of stage 4b alone. One step is one synchronous update of every stage in order.

## 3. Process overview and scheduling

Each step reads the state at the start of the step and writes at the end (synchronous). Switch SCHED replaces this with random sequential update, because O7 showed that the schedule changes the voter model's outcome; the default is synchronous so that the exhaustive runs are deterministic.

1. Mediation (G1, O12). With probability `mu`, `i` resamples `model_i` from its alive neighbours with probability proportional to `(1 + p_j)^beta`. `beta = 0` is uniform choice (a voter model of mediation); `beta > 0` is prestige bias.
2. Desire (G1). With probability `alpha`, `desire_i := desire_{model_i}` when the model has a desire; otherwise keep.
3. Rivalry (G2, G3). If `desire_i = o`, some `j != i` holds `o`, and `j` is near, then with probability `eta` set `target_i := j`, and with the same probability `target_j := i` (the model becomes the obstacle; the rivals become doubles). Near means `|p_i - p_j| <= tau`. Switch TAU_INF makes every model near, which removes G2.
4. Hostility transmission (G4). Two sub steps, both with switches:
   1. Mediated (4a): with probability `lambda`, `target_i := target_{model_i}` when the model has a target other than `i`. Imitate the model's antagonism.
   2. Conformist (4b): let `n_t(i)` be the number of alive neighbours of `i` whose target is `t`, and `k_i` the number of alive neighbours. H1 and H2 count all target labels, including `i`, then apply the self veto. In these two rules abstaining neighbours count in the denominator, and zero degree or no votes leaves the old target in place. H3 retains its original candidate restriction `t != i`.
      1. H1, strict majority (the O5 and O6 rule): adopt `t` if `n_t > k_i / 2`; otherwise keep.
      2. H2, heterogeneous threshold (O8, O9): adopt the unique plurality target `t` if `n_t / k_i >= theta_i`; on a tie, keep. Draw `theta_i` once from `Uniform(theta_min, theta_max)`. A threshold above 1/2 requires a strict majority and can require more. Two votes out of three satisfy H1 and fail H2 at 0.9.
      3. H3, conformist or salience (O11; Black's exponent): choose `t` with probability proportional to `c_t^gamma`, where `c_t = n_t`, plus 1 when `t` is the current target. `gamma = 1` is linear copying (Black's B2 says linear transmission never converges in his model); `gamma > 1` amplifies the leader.
   A rule that would select `i` itself keeps the current target (switch SELF, below).
5. Decay. With probability `delta`, `target_i := none`. Hostility fades unless it is renewed. Without decay there is no peace to measure.
6. Expulsion (G4 to G5). Let `share(v)` be the fraction of alive agents other than `v` whose target is `v`. If `share(v) >= u(n_alive)` for some `v`, and at least `cooldown` steps have passed since the last expulsion, set `alive_v := 0` and clear every target that pointed at `v`. `u` is Black's adaptive threshold (all but at most one holdout, capped at 0.95) so that E1 can dock. Targets among survivors remain. Record the immediate count change due to deletion separately from subsequent behavior (L5).
7. Recognition (stage R, switch, default off). An agent with `recog_i = 1` skips stage 4: it holds only first hand hostility from stage 3. `recog` spreads like desire: with probability `alpha`, `recog_i := recog_{model_i}`. This is the lab's reading of "sacrifice works only while it is misunderstood" (Girard to Cayley, 2001) and of Chavalarias's agents that imitate rules (O2).

Switch SELF: by default no agent ever targets itself, and the victim keeps its own target to the end. The alternative, SELF = on, lets stage 4 select `i` itself when the rule says so, so the victim can join the accusation. The two conventions carry Girardian content: in the Cayley interviews Girard reads Job's friends as delegates of the mob persuading him to accept that he should be the scapegoat, and says the mechanism wants unanimity "like the Moscow trials of 1937". Both conventions are run; neither is "the" model.

## 4. Design concepts: what is assumed and what must emerge

| Girard claim | Where in the model | Assumed or emergent | Ablation |
|---|---|---|---|
| G1 borrowed desire | stage 2 | The copying rule is assumed (it is the premise). Convergence of desires onto few objects is emergent. | `alpha = 0`. |
| G2 internal vs external mediation | `tau` in stage 3 | Rule assumed. Whether distance matters is emergent. | TAU_INF. |
| G3 rivalry produces hostility | stage 3 | The rivalry rule is assumed. A desire for an object held by someone else can activate it even if the holder wants a different object. E2 measures the first hostility from an empty start. Initial scarcity can supply a conflict before any desire is copied. | E2 includes a seeded comparison, a no-rivalry control and a no-desire-copy control. |
| G4 snowball to one | stages 4 and 6 | Must emerge. Never assumed. | `lambda = 0`; H1 vs H2 vs H3; `gamma`. |
| G5 who the victim is | measured at stage 6 | Must emerge. Never chosen. | None. |
| G6 peace after expulsion | stages 5 and 6 | Measure recurrence separately from the automatic removal of incident accusations (L5). | RESET: clear all targets after an expulsion (Paes mode), for comparison only. |
| Misrecognition | stage 7 | Switch. | R on or off, initial `recog` fraction. |

Stochasticity: stages 1, 2, 3, 4a, 4b (H3 only), and 5 are stochastic; seeds are fixed and recorded. Stage 4b with H1 or H2 is deterministic, which is what makes E0 exhaustive.

Observation: every per step series the contract's trial schema names (`alive_ids`, `top_targets`, `modal_agreement` as the share of the top target, `eligible_ids` as agents with a target) is recorded, so the same tooling reads these traces. This does not make them official contract trials; the judges are not used here.

## 5. Initialisation

Two starts.

1. Undifferentiated (the crisis Girard describes, each against each). Draw each initial model uniformly among neighbours and each desire uniformly over objects. Assign the M objects to M distinct random holders, with M < N. Start with no targets and recognition off. In [E2](e2-design.md#inputs) the draws carry no prestige bias. Actual prestige can differ immediately because it counts followers and holdings.
2. Stage 4b alone, exhaustive (E0): `target` is a derangement (every agent targets a distinct other agent), or any assignment with no self target; no objects, no models.

## 6. Outcome measures

1. Single victim state: some alive `v` such that every other alive agent targets `v`. The victim's own target is free. This is the correct unanimity test when self targeting is forbidden; ordinary agreement (every agent holds the same label) is impossible then, which is the flaw in O6's original delta and in PR #30's classifier.
2. Black's measure, for docking: share of the top target at or above `u(n_alive)` for 10 steps.
3. Time to the first single victim state, and the shape of `share(top)` over time (S curve with a critical mass, or diffusive growth).
4. Victim features at expulsion: prestige rank, degree, number of agents whose model is `v`, whether `v` held a contested object, whether `v` was among the first targeted.
5. Peace: steps after an expulsion until any `share(v)` exceeds a crisis level `c_crisis` again, compared with a control run in which a random agent is removed at the same step. Tension: number of hostile dyads.
6. Fraction of the group consumed, and recurrence intervals, against `N` (the shape of Black's Table 10).
7. Attractor class for deterministic runs: single victim, split fixed point, 2 cycle, longer cycle.

## 7. Experiments

E0. Stage 4b alone, exhaustive. [Design](e0-design.md) and [results](tipping-point.md). For each connected atlas representative through six vertices, enumerate all no-self assignments and report the derangement subset separately. H2 uses fixed thresholds here. The no-low control requires a strict majority at every vertex. Then select each agent in turn to need only one vote, retaining the unique plurality test. One vote alone cannot break a tie. Report all attractor classes and paired outcomes. Check T1 on every H1 single-victim state and T2 on every derangement under both rules.

E1. Docking with Black. SEED on (stages 1 to 3 off), H3 with Black's `gamma` grid, Watts Strogatz graph with Black's `k` and `p`, `N = 50`, 600 steps, no expulsion. Expect the qualitative phase boundary (converged count rises across `gamma` about 1.02 to 1.05). This is a docking check with a tolerance to be set before the run, not a contract claim. If it fails, the discrete target representation is the first suspect; a v1 with continuous hostility would then be a different model with its own claims.

[E2. Emergence from the undifferentiated start](e2.md). The [registered design](e2-design.md) specifies nine matched arms, 20 seeds each at N = 5, 10, 20 and 40, and the synchronous H3 choices where v0 left details open. Measure hostility onset, time to exact unanimity and victim features. Stop at the first expulsion trigger or 600 rounds. N = 40 is exploratory. L2 failed six of nine checks at the scored sizes. Even the linear arm reached exact unanimity in 60/60 scored runs.

[E2b. The Speed of the Snowball](e2b.md). Compare linear and squared H3 at 20 and 40 people using [fresh matched seeds](e2b-design.md). Shared rivalry additionally requires the holder to want the held object at the start of the round. Observe 600 rounds without expulsion. Squared copying shortened the wait to first unanimity (L13) but failed the separate test of increasingly large gains for a fixed early leader (L14).

[E2c. The Search for a Victim](e2c.md). Forecast the first unanimous target from earlier votes (L15). From the same first hit, compare five further rounds with and without decay (L16). Track any replacement by a different unanimous target for 100 rounds (L17). The [registration](e2c-design.md) fixes the entry horizon at 600 and follows every hit for the same duration without expulsion.

[E3. Does expulsion restore peace?](e3.md) Use the [registered branches](e3-design.md) at the first adaptive trigger. Selected removal delayed single-target concentration compared with random removal (L18). Late hostility beyond passive decay (L19) and the extra delay over clearing accusations (L20) failed the all-cell requirement. The [deletion control](side-taking.md#expulsion-control), new and renewed survivor pairs and the separate policy of repeated removal distinguish immediate counts from later outcomes.

[E3b. The Last Accusation](e3b.md) Cross removal and clearing with keeping or erasing the final competing vote when the first E3 trigger leaves such a vote. The [registration](e3b-design.md) fixes eligibility at the first trigger, even when this excludes a start. L24 passed under both linear rules. L21 to L23 fell short on the full grid. Counts of hostile pairs, single-target concentration and exact agreement measure different outcomes.

[E3c. Who Becomes the Next Target?](e3c.md) Redirect the last accusation toward two random alternatives in copies of the same repaired state. The [registration](e3c-design.md) separates nomination effects across all eligible starts from joint outcomes conditional on exact hits. L25, L27 and L28 passed. L26 failed one setting and L29 lacked coverage for two comparisons.

[E3d. The Marks of the Victim](e3d.md) Freeze five shortlists before replaying all 39 choices by one surviving accuser. Repeat with fresh draws if the first exact target is identical under every choice. The [registration](e3d-design.md) separates the rate of agreement across choices, prediction conditional on that agreement and persistence under new draws. L31 to L33 passed. L30 and L34 to L36 fell short.

[E3e. The Object of Desire](e3e.md) Vary ownership, demand, early rivalry, local connections and temporary protection after one removal. The [registration](e3e-design.md) fixes six paired comparisons in each of two contexts. L38 to L41 passed. L37 and L42 missed their margins. The refusal rule and network transfers are specific experimental additions.

[E3f. The Model Becomes the Obstacle](e3f.md) Hold entry fixed and gate rivalry after removal by possession, shared desire or shared desire with a directed model link. The [registration](e3f-design.md) separates holding effects, early proposals and changes between rules. L43, L46, L47 and L50 passed. L44, L45, L48 and L49 fell short. The model link reduces opportunities for hostility and cannot establish where a desire originated.

[E3g. The Original Model and Double Mediation](e3g.md) Compare the current model with the immediate transmitter of a desire, memory of a rival and feedback on imitation. The [registration](e3g-design.md) also varies the window for rivalry over X. None of L51 to L65 cleared the two-context requirement. L51 to L62 cleared the thresholds with the vote erased. The feedback mechanism combines reciprocal attention and retention. The full double bind remains outside this experiment.

[E3h. When the Object Disappears](e3h.md) Compare object-dependent rivalry, enduring rivalry, direct retaliation and a teacher who invites imitation and may then accuse the pupil. The [registration](e3h-design.md) distinguishes a change of target from a gain or loss of agreement. After withdrawal, adding sanctions to the same invitations changed the first target in 61.61% of trials with the vote erased and 0.07% with it kept. L68, L70, L77, L78 and L80 passed. [Three exploratory follow-ups](e3h.md#three-exploratory-follow-ups) distinguish direct replies from vengeance by allies, remembered pairs from attraction to a rival and prior prestige from gains in status. The teacher issues no simultaneous conflicting commands.

[R1. Robustness and Replication](r1.md) tests five earlier findings on fresh starts with a second implementation. The [registration](r1-design.md) separates the six primary comparisons from changes to the graph, population size, vote publication, resistance, copying, hostility, decay and endpoint definitions. L82, L83, L84 and L86 reproduced. L85 stays open.

[C3i. The Divided Crowd](c3i.md) uses two synchronized groups of six, each updating one voter per tick. The [registration](c3i-design.md) fixes post ages and varies the supplying groups. With two cross-group sources and the same consecutive overlap, the connected routes outperformed the disconnected route by over twelve points for convex response in both main openings. The other rules fell short of five.

[C3h. The Spacing of Influence](c3h.md) holds first and last exposure, mean age and adjacent overlap fixed. Across the [registered](c3h-design.md) census, all five average effects fell inside the five-point band. A single pair that changes whether voters see across the even and odd positions refuted the uniform convex bound L204 under both openings.

[C3g. First Exposure versus Repeated Reinforcement](c3g.md) varies the timing of the debut and three later displays to different people. The [registration](c3g-design.md) scores each response separately. Earlier repeats clear a five-point gain under linear and convex response. Only the convex advantage over an earlier first display clears five points on the primary grid. Matching total advancement reduces both observed gaps.

[C3f. Transmission Speed versus Panel Overlap](c3f.md) keeps the panel at four positions and total weight at seven. In the [registered](c3f-design.md) comparison, earlier visibility increased hits by 8.49 points. Two additional shared positions changed hits by 0.007 points. Both the first appearance and the repeats shifted together.

[C3e. Visibility versus Accumulated Weight](c3e.md) crosses three exposure rules with three total weights. The [preregistered](c3e-design.md) comparison attributes most of the C3d difference to assigned weight. Selection matters too. At weight seven the newest four positions yield 11.94 points more unanimity than a fresh random four.

[C3d. The Accumulating Crowd](c3d.md) allows twelve voters to revise their positions. The [registered](c3d-design.md) test compares recent, fading and full memory. Full memory produces far more unanimity at the original scale. The five-point prediction fails at the wider scale. [L130](../../lean/SackTheorem/AccumulatingCrowd.lean) proves a deterministic sufficient condition with a boundary case.

[C3c. The Shape of the Snowball](c3c.md) compares five responses at a common strength. It measures increasing recruitment within twelve-turn paths and distinguishes an unresolved label from rejection of all available explanations. The [registered](c3c-design.md) fit check catches a breakdown at large leads under fixed exposure but usually misses an intermediate curve.

[C3b. Contagion Without Rivalry](c3b.md) compares the size and sign of the lead as two ways a bystander could take up hostility. Both predict recruitment without prior rivalry. The [registered](c3b-design.md) observer often mislabels a third, diminishing response when it has only the first two forms of contagion available alongside the C3 candidates.

[C3. Blinded Mechanism Recovery](c3.md) asks whether an observer can recover a hidden C2 policy from repeated four-bystander groups. Its [registered](c3-design.md) classifier operates on two held-out visibility networks. Noisy private reports help overall. The classifier rarely identifies M even when it generated the data.

[C2. Why Bystanders Join](c2.md) compares ten bystander rules in a separate four-voter setting. After the same imposed accusation, adopting hostility and publicly conforming can yield the same law over complete sequences. The [registered](c2-design.md) bridge lets C1 supply the opening separately. The threshold of three votes is weaker than G4 unanimity. No one is expelled.

[C1. The Model as Obstacle](c1.md) isolates a private decision by one seeker and a simultaneous reverse choice before public votes. This is a separate three-person model. Its [registration](c1-design.md) pairs source histories within a fixed access condition. Four rules give identical initial predictions and separate on the diagnostic histories. [L87](../../lean/SackTheorem/SourceControl.lean) states the conditions for complete source blindness.

E4. Recognition. Sweep the initial `recog` fraction from 0 to 1 at the E2 settings that produce single victim states. Measure the peace effect of E3 as a function of recognition.

## 8. Differential predictions

Each is a measurement with rival expectations written down before the run. None is a claim about people until M6 tests it on data.

P1. Victim identity. Girard (G5): not explained by guilt; victims tend to carry signs of marginality. Boehm and Wrangham (O14): the dominant upstart, highest prestige or aggression. DeScioli and Kurzban (O13): the party judged wrong by a shared rule, as against the party with weaker alliances. Prestige rank, degree and allies alone cannot identify act-based agreement. [M4a](side-taking.md#paired-visibility-test) specifies an intervention with a common report, private judgments and controlled visibility before sanction.

P2. Peace. Hostile dyads after an expulsion fall below the random removal control for longer than decay alone explains (G6), or they do not.

P3. Recognition removes the peace effect (G6's rider on misrecognition), or it does not.

P4. Shape of convergence. Threshold and conformist rules (H2, H3 with `gamma > 1`) give an S curve with a critical mass; linear copying (`gamma = 1`) gives diffusive growth. The shape is observable in timestamped data.

## 9. Formal targets

Both were checked exhaustively on every connected graph with up to 7 vertices on 2026-11-12 (T1 on 39,692 single victim states, T2 on 1,612,125 derangement starts), with PR #30's implementation of the O6 rule. Both are now proved for H1 in [SideTaking.lean](../../lean/SackTheorem/SideTaking.lean). The lemma `fixed_iff_local` relates synchronous fixed points to rest under each single-agent update. It says nothing about subsequent sequential trajectories.

T1. Under H1 with no self targeting and keep own on a tie, a single victim state (every `u != v` targets `v`; `v` targets `w`) is a fixed point if and only if no agent other than `w` has `v` as its only neighbour.
Proof sketch: an agent `u != v` with `k` alive neighbours sees `k - 1` votes for `v` and at most one vote for `w` (from `v`, when `v` is a neighbour). If `v` is not a neighbour, all votes are for `v`. If `v` is a neighbour and `k >= 3`, `v` has a strict majority. If `k = 2`, it is a tie and `u` keeps `v`. If `k = 1` and the neighbour is `v`, `u` adopts `w`, unless `w = u`, which self targeting forbids, so `u` keeps `v`. The victim `v` sees only votes for itself, which it cannot adopt, so it keeps `w`.

T2. Under H1 from a derangement, the only agents that change at the first step are leaves whose neighbour's target is not themselves, and they adopt that target. Corollary: on a graph with minimum degree 2, every derangement is a fixed point.
Proof sketch: in a derangement each agent is targeted by exactly one agent, so the targets of any agent's neighbours are pairwise distinct. A strict majority among `k` distinct values exists only when `k = 1`.
The proof of `plurality_derangement_iff` extends T2 to rules that require a unique positive plurality over **all** labels to change, veto self, and follow a permissible sole neighbour's vote. H2 as specified here meets these conditions on fully assigned starts. If the self label is excluded before the tie test, the triangle `(1,2,0)` at threshold 1/2 moves to `(2,0,1)`. Counting first keeps the tie. L2 tests one possible source of symmetry breaking, the mediator in stage 4a. M4a supplies an external response for a different experiment.

On graphs of minimum degree two, changing thresholds alone cannot start H2 from a derangement with this tie rule. A distinct question is which direct responses can start a cascade. [L3](side-taking.md#cascade-criterion) answers that question under H1. [L6](tipping-point.md#what-lean-proves) characterizes when lowering one person's threshold overcomes all blocking groups under additional vote conditions.

## 10. Data sketch for M6

From Claude's memory on 2026-11-12; availability and licensing must be checked before any of this is planned. Before any dataset is opened, the expected sign of each rival in P1 and the expected shape in P4 are recorded on the claim map.

1. Online pile ons (O19). For a sample of targeted accounts: hourly counts of hostile replies and quotes, the target's follower count (prestige), prior ties among participants (allies). Tests P4 (shape of convergence) and P1 (victim features), and P2 if hostility volume after the target leaves or is suspended can be compared with a matched control.
2. The Tolnay and Beck inventory of lynchings in ten Southern states, 1882 to 1930. Victim characteristics and preceding events, for P1's marginality reading; intervals between events in one county, for P2's recurrence.
3. Witch trial records as compiled for Oster (2004) and later work. Timing and victim characteristics.

One dataset, one prediction, one result recorded whatever it is. A second test needs a Lab decision.

## 11. Implementation notes

E0 runs in Python with NetworkX. It uses no random draws. The enumeration tests regenerate the complete JSON counts and agent table through six vertices and check T1 and T2. The replay command in [M4b](tipping-point.md#reproduce) reconstructs per-step JSON series for any case, readable by `eval/judge/judge_common.load_series`. No judge scores them. Stochastic experiments also use NumPy and record their seeds.

## Change log

- 2026-12-26 links C3i and L216 through L245 on cross-group visibility.

- 2026-12-26 links C3h and L191 through L215 on spacing within matched display schedules.

- 2026-12-26 links C3g and L166 through L190 on first and repeated displays.

- 2026-12-26 links C3f and L153 through L165 on timing and repeated exposure.

- 2026-12-26 links C3e and L141 through L152 on visibility and accumulated weight.

- 2026-12-26 links C3d and L130 through L140 on memory, revision and persistence.

- 2026-12-26 links C3c and the L119 through L129 response comparisons.
- 2026-12-26 links C3b and the L109 through L118 contagion tests.
- 2026-12-26 links C3 and the L101 through L108 recovery tests.
- 2026-12-26 links C2, L92 through L100 and the separate bystander comparison.
- 2026-12-26 links C1, L87 through L91 and the private nomination experiment.
- 2026-12-26 links R1 and the tests of L82 through L86.
- 2026-12-26 links E3h and the registered victim switching comparisons.
- 2026-12-25 links E3g and the registered mechanism and timing comparisons.
- 2026-12-25 links E3f and its paired comparisons of three rivalry rules.
- 2026-12-25 links E3e and its paired tests of possession, rivalry and vulnerability.
- 2026-12-25 links E3d and its conditional forecasts, exhaustive choices and repeat under fresh draws.
- 2026-12-25 links E3c, its randomized candidate comparison and the coverage limit for prior hostility.
- 2026-12-25 links the E3b intervention, replay and conditional findings.
- 2026-12-25 links E3, its intervention controls and the three results after the first adaptive trigger.
- 2026-12-25 links the E2c registration and separates selection, continuity and replacement before expulsion.
- 2026-12-25 documents the E2b shared-desire switch and the separate waiting time and recruitment tests.
- 2026-12-25 links the E2 registration, replay and L2 result and clarifies how initial holdings affect prestige and rivalry.
- 2026-12-25 documents deterministic thresholds and links the M4b results for E0.
- 2026-12-25 clarifies the H2 veto, records the scope of T1 and T2 and links the M4a experiment and removal control.
- 2026-11-12 v0: first draft, from the PR #30 fidelity review and the T1, T2 checks.
