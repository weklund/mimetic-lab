# E3h · When the Object Disappears

## Question

Can conflict outlive the contested object, and do retaliation or a model's sanction redirect the first unanimous accusation? [E3g's follow-ups](e3g.md#who-switched-when-the-holding-effect-barely-changed) found extensive switching under reciprocal influence even though selection of the holder changed little in aggregate. E3g also ended a rival's special status when shared desire ended. Here we separate enduring hostility, retaliation and punishment for successful imitation.

This file fixes the sample, mechanisms, controls, endpoints and all decisions before E3h implementation, pilots or trials. E3g supplied the question. No E3g observations enter the tests.

## Common entry

Use 3,200 fresh integer seeds 23000 through 26199. Follow [E3g entry](e3g-design.md#common-entry-and-pairing) under possession and squared copying with 40 people, no initial votes, synchronous H3, mu .10, beta 1, alpha .15, eta .10, tau 1, mediation .50, gamma 2 and decay .02. Stop at the first post-decay trigger by 600. Count misses, exact entries, abstaining holdouts and competing votes. Only 38 of the 39 others naming v with a competing vote h to w qualifies. Remove v once using the E3 repair and unused control draw.

Use E3e selection after repair, including the child-3 tie order, h and w exclusions, demand counting all living desirers and the same exclusions for missing X, Y or c. X is the most sought eligible holding with at least three desirers. Keep the original assignment only. The original X holder i is neither h nor w. No swap, further removal, retrial or selection by eventual agreement. Use one observation per usable seed for every test.

## Paired interventions

Separately **keep** the residual vote h to w or **erase** it. Separately **retain** X or **withdraw** it immediately before +6. Withdrawal makes X unheld for all remaining rounds. Leave the original holder's prestige bonus unchanged and allow existing desires for X to be copied as usual. The label can persist after the object becomes unavailable. No ordinary X contest or new invitation over X is possible after withdrawal. Never delete a public vote, pending sanction or enduring relationship merely because X disappears. If agreement precedes withdrawal, that outcome counts in both conditions.

Run the four mechanisms A to D and invitation control I in each of these four contexts. Add control K only with withdrawal in each vote context. This yields 22 paths per seed. All mechanisms start at +1 with empty memories. Each alternative adds just its stated change to A. Apply changes across all objects. All branches share the continuing E2 update draws indexed by original ID and round. Use two additional independent PCG64 streams from SeedSequence([40, seed]), child 4 for a row-major (100, 40, 40) array of extra proposal draws indexed by round, speaker and target, child 5 for (100, 40) invitation draws indexed by round and pupil. No branch shifts a draw when an event is skipped.

## Four mechanisms

**A · Object-dependent rivalry.** Use E3g R. A living desirer d and distinct living holder r must both want the held object and differ in old prestige by at most one. Require a current d to r model link or a remembered contest between those people in these roles over this object. Both directed proposals have independent .10 chances. Record the contest after any raw proposal, before resolution, and keep the record across link changes and prestige gaps. Clear it when either desire leaves or the object is withdrawn. Ordinary copying of hostility can continue.

**B · Object-independent rivalry.** Remember the unordered pair and originating object of every ordinary raw contest under A. Preserve this history after either desire changes or the holding disappears. Starting on the next update a historical pair within one prestige point can propose in both directions with independent .10 extra draws even without the object, shared desire or model link. Skip extra draws for a pair already eligible under A that round. Use only one extra opportunity per direction even with multiple historical objects. A proposal from history alone does not create a new ordinary record. The added memory never expires within follow-up. **K** is B with just the X history erased at withdrawal. Preserve all other history and all ballots. This isolates the contribution of a rivalry that began over X.

**C · Reciprocal escalation.** If a living j publicly named k in the previous ballot, k can now propose j with probability .50 independently for each accuser. Include a surviving vote at time zero when kept. No prestige or object test applies to retaliation. A new accusation can induce a reply only on a subsequent round. The resulting proposal can be displaced or decay.

**D · Double bind.** When pupil d has a living model r who wants a different, currently held object, r explicitly invites d to copy it with probability .25. An invitation guarantees adoption on that update. Otherwise use the ordinary .15 copy draw. No invitation if d already wants it. Evaluate ordinary contests on the old state as always. If the teacher still wants the same object after the update and the adopting pupil's new prestige is at least the teacher's new prestige, queue a sanction from that same teacher against that pupil for the very next update. Each queued sanction generates an extra accusation proposal with probability .50 even if a link or holding has since changed. The queue then expires. No spontaneous adoption triggers a sanction. **I** makes identical invitations and adoptions without sanctions. Only the sanction distinguishes D from I. The incompatible incentives are imposed by the lab. This one-step sanction rule and the prestige proxy do not establish a psychological double bind.

All extra proposals use the same resolution as ordinary ones. Combine distinct candidate IDs in a set for each speaker. Use draw 5 (zero-based) on the sorted set, falling back to the old vote if empty. Continue with E2 mediation, H3 and decay. Duplicate proposals add no weight. No extra proposal creates ordinary rivalry memory. Only public votes enter the next update as prior accusations.

## Outcomes and decisions

Score the first exact target from +1 through +100. Exact means all 38 other survivors name that person. Stop there or at +100. Define V as that ID or missing. Define H as one if V is the original X holder i and zero otherwise. Define T as the update of first agreement, assigning 101 to a miss. This is a capped waiting score including nonagreement. Report the hit count separately.

A **switch** S(U,V) requires exact agreement under both mechanisms and two different targets. All other pairs score zero, including one-sided misses. Report the five disjoint counts of same target, different targets, hit lost, hit gained and both missing. The denominator is all usable seeds. Report the conditional switch fraction among joint hits only as a diagnostic. A paired difference in the chance of selecting i can be small even when switching is common.

The primary setting is withdrawal. E3g motivates separate switching claims for the two ballot contexts because their agreement rates and exposure durations differ. Use the erased context for the registered holder, waiting and control contrasts. Publish both contexts and both availability conditions descriptively regardless of verdict. Each ID below is a separate test. IDs within a row follow the listed order.

| IDs | Vote | Comparison | Threshold |
| --- | --- | --- | --- |
| L66 to L68 | Erase | S(A,B), S(A,C), S(A,D) | greater than 5% |
| L69 to L71 | Keep | S(A,B), S(A,C), S(A,D) | greater than 5% |
| L72 to L74 | Erase | H(B) − H(A), H(A) − H(C), H(A) − H(D) | at least 2 percentage points |
| L75 to L77 | Erase | T(A) − T(B), T(A) − T(C), T(A) − T(D) | at least 2 updates |
| L78 | Erase | S(I,D), contribution of sanctions given invitations | greater than 5% |
| L79 | Erase | S(K,B), contribution of retaining X history | greater than 1% |
| L80 | Erase | H(A retain) − H(A withdraw) | at least 5 percentage points |
| L81 | Erase | L80 difference minus [H(B retain) − H(B withdraw)] within seed | at least 2 percentage points |

The five-percent floor asks whether changing a rule redirects at least roughly one in twenty paths. The X-only control has a lower floor because a proposal over X must have occurred by +5. Persistent rivals may keep the holder at risk. Retaliation and sanctions may redirect votes to other people. Extra proposals may shorten waiting. These are directional forecasts, including when there are competing reasons for the reverse.

Require at least 40 usable seeds before removing any ties or leave the claim stated. Use a family threshold of .05/16 = 1/320. For switches use the exact one-sided inclusive binomial upper tail at the stated nonzero floor, over all usable seeds. Require the observed fraction strictly above the floor and the tail at most 1/320. For signed differences require the inclusive observed mean margin including ties and the inclusive one-sided fair sign tail among nonzero differences at most 1/320. All ties give p = 1. Use exact integer comparisons before rounding. Reproduced means both conditions passed for that ID. Otherwise with sufficient coverage the ID is refuted on this grid. Do not substitute a conditional rate, pool contexts, extend the grid or add confirmatory endpoints.

## Evidence and limits

Archive entry, repairs, selection, ballots and activation counts. Verify the baseline against E3g R, switch partitions, proposal direction and timing, extinguished versus retained memory, the identity of the inviting and sanctioning teacher, common draws, exact replay, no divergence before withdrawal, K matching B through +5 and identical desire and model paths for D and I while observed together. Report raw activations, including invitations, threats, sanctions, retaliation, proposals from historical pairs and those using X history after withdrawal. Disclose first agreement, selection of i, capped waiting, all tests and exclusions.

G3 motivates object rivalry, G4 the possibility of self-sustaining hostility and G5 the identity endpoint. Proposal probabilities, prestige as threat, the five-round delay and the intervention itself are lab choices. A switch measures sensitivity under matched random draws. It does not establish guilt, empirical behavior, or the truth of the textual claims.
