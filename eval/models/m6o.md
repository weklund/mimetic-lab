# M6o · A Test Worth Running

[Registration](m6o-design.md) · [Review log](../m6o/evidence.md) · [Blank specification](../m6o/blank.md) · [Replay](../m6o/README.md) · [Milestone 56](https://github.com/weklund/mimetic-lab/milestone/56)

**Stop on these routes. P1 remains suspended.** We found a procedure that lets a group exclude members. We could reconstruct who was eligible in principle, yet could not establish independent measurements of why anyone might be singled out. No route received the required independent confirmation. Preserve the one M6 empirical test.

On a constructed roster, we could distinguish the vulnerability rule from any mixture of three rivals with **42 independent groups** under one set of assumptions. Reducing the assumed signal by half raised the requirement to **604**. Losing a single crucial observation could erase the distinction altogether. These are conditional calculations. We have no evidence that real groups match either scenario.

## 1. Who was eligible at the first ballot?

[Charness and Yang's instructions](https://faculty.econ.ucsb.edu/~charness/papers/endogenous.pdf#page=28) separate leaving voluntarily from being excluded by others. In Stage 1 of the 2006 draft, people first decide whether they wish to stay. Those willing to stay vote on the others who also wish to stay. Support from at least half the relevant voters retains a member. A tie therefore retains. The first collective ballot requires enough eligible voters. The group can exclude nobody or several members.

An eligibility log must preserve the initial group, the decision to stay and **every remaining alternative before voting**, including people receiving zero support. Counting voluntary departures as exclusions would change the question. The observed information in the instructions concerns prior contributions. A contribution level does not establish a shared rule breach. Strategic motives for changing the group remain plausible. Restricting a future analysis to rounds with exactly one exclusion would require independent justification.

### Documentation and limitations

The [frozen ratings](../m6o/ratings.csv) use Y for documented support, N for a conflict and ? for unresolved. Confirmation concerns a separate reader of the stripped procedure. Event, roster and exposure describe what instructions specify. Link, timing, independence and access concern records and checks. Meaning asks whether the act expresses blame. Separation includes precision. V, D, W and A are defined below.

| route | quarantine | confirmed | event | roster | exposure | meaning | link | timing | independence | access | V | D | W | A | separation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ostracism | no | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |
| exclusion | no | ? | Y | Y | Y | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |
| policy | yes | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |

* **Ostracism.** No verified instruction boundary was available from the [working paper](https://homepage.coll.mpg.de/pdf_dat/2005_24online.pdf) in this review. Unknowns remain open.
* **Exclusion.** The Stage 1 voting rule supplies a useful procedural precedent. Ten fields and an independent confirmation are missing. A screen does not establish that the underlying records were saved.
* **Policy.** A title filter exposed part of a qualitative results sentence in a differently titled paper by the same authors. We stopped that route, withheld every field and added one quarantine. No choices, sample counts, numerical findings or effect estimates were reviewed. The policy-vote control is unresolved. See the [incident and reading limits](../m6o/evidence.md#reading-boundary). All four earlier quarantines remain.

No route supplies a verified cue column. With all columns unknown, a common uniform prediction is possible even if the roster were known. The calculations below do **not** impute any of these studies' missing facts.

## 2. Which predictions survive missing information?

Consider three equally visible alternatives. Suppose independent evidence marks person 0 as conspicuously vulnerable (V), person 1 as previously coercive (D) and person 2 as breaching a previously shared rule (W). Prior backing is adequate and equal, so the weak-alliance rule (A) has no favorite. Each rule selects uniformly from its marked set, falling back to the whole roster when empty. These operational choices are lab assumptions. In particular, misconduct and vulnerability could coexist in real life.

We ask one primary question. Does a fixed score favor V even against **any mixture of D, W and A**? For each of the 4,096 ways to hide some of the twelve facts, allow all binary completions and different mixture weights under each explanation. A strict difference must survive the least favorable completion on each side. A group indicator scores membership as one and everyone else zero. Unrestricted scores allow any three weights. Overlap means even those weights fail under [M6n](m6n.md). The six pairwise comparisons are diagnostics.

| contrast | indicator | unrestricted | score_only | overlap |
| --- | --- | --- | --- | --- |
| V:DWA | 272 | 336 | 64 | 3760 |
| V:D | 1536 | 1536 | 0 | 2560 |
| V:W | 1536 | 1536 | 0 | 2560 |
| V:A | 768 | 768 | 0 | 3328 |
| D:W | 1536 | 1536 | 0 | 2560 |
| D:A | 768 | 768 | 0 | 3328 |
| W:A | 768 | 768 | 0 | 3328 |

**L977 was refuted.** The two tests agreed on every pairwise comparison. Against the pooled rivals, 64 masks required numerical weights. An independent calculation checked all 28,672 comparisons by shifting and scaling any nonconstant score to a permutation of (0, t, 1) and intersecting the permitted intervals for t.

### A concrete counterexample

Hide V2 and D0, keeping everything else fixed (mask 12). V can name 0 or split between 0 and 2. D can name 1 or split between 0 and 1. W names 2 and A is uniform. Scoring only person 0 gives a worst-case tie at one half. Including person 2 would allow W the maximum. Including person 1 would do the same for D. Leaving out 0 would allow V the minimum.

Give people 0, 1 and 2 scores **1, 0 and 1/2**. The smallest V expectation becomes 3/4. No rival exceeds 1/2. A mixture cannot improve that maximum. The half weight demonstrates mathematical separation. A behavioral application would need a substantive justification for that score and a separate power calculation.

### How much documentation is enough?

The minimum counts cells verified at their specific reference values. A zero is a measured absence. The first witness lists the verified cells, with the numeral indicating the person. All counts here concern **group indicators**. The stress row uses half signal and ten percent recording contamination.

| goal | working | minimum | at_minimum | first_verified |
| --- | --- | --- | --- | --- |
| all pairs | 18 | 9 | 2 | V0 V1 D1 D2 W0 W2 A0 A1 A2 |
| primary | 272 | 5 | 2 | V0 V1 D0 W0 A0 |
| primary stress | 144 | 6 | 4 | V0 V1 V2 D0 W0 A0 |

**L979 reproduced.** Nine verified facts suffice for all six pairwise distinctions. No smaller set works. The clean primary comparison requires five. The minimum for a known reference pattern is weaker than a guarantee for any possible answers. These are counts over artificial masks, with no frequency interpretation.

### What happens when a source fails?

The pairs column counts the six clean pairwise group distinctions that survive each loss. The primary gap is the largest guaranteed probability difference at full signal. The stress gap, n and k use the stress setting below. A zero gap gives no threshold for this indicator test.

| source | pairs | primary_gap | stress_gap | n | k |
| --- | --- | --- | --- | --- | --- |
| complete | 6 | 2/3 | 1/5 | 42 | 23 |
| cell V0 | 5 | 0 | 0 | none | - |
| cell V1 | 6 | 1/6 | 0 | none | - |
| cell V2 | 6 | 1/6 | 0 | none | - |
| cell D0 | 6 | 1/2 | 1/8 | 103 | 58 |
| cell D1 | 5 | 2/3 | 1/5 | 42 | 23 |
| cell D2 | 6 | 2/3 | 1/5 | 42 | 23 |
| cell W0 | 6 | 1/2 | 1/8 | 103 | 58 |
| cell W1 | 6 | 2/3 | 1/5 | 42 | 23 |
| cell W2 | 5 | 2/3 | 1/5 | 42 | 23 |
| cell A0 | 5 | 0 | 0 | none | - |
| cell A1 | 5 | 2/3 | 1/5 | 42 | 23 |
| cell A2 | 5 | 2/3 | 1/5 | 42 | 23 |
| row V0 D0 W0 A0 | 5 | 0 | 0 | none | - |
| row V1 D1 W1 A1 | 5 | 1/6 | 0 | none | - |
| row V2 D2 W2 A2 | 5 | 1/6 | 0 | none | - |
| cue V0 V1 V2 | 3 | 0 | 0 | none | - |
| cue D0 D1 D2 | 3 | 0 | 0 | none | - |
| cue W0 W1 W2 | 3 | 0 | 0 | none | - |
| cue A0 A1 A2 | 3 | 0 | 0 | none | - |
| independent lose main | 6 | 2/3 | 1/5 | 42 | 23 |
| independent lose backup | 6 | 2/3 | 1/5 | 42 | 23 |
| copies lose main | 0 | 0 | 0 | none | - |
| unlocated error | 0 | 0 | 0 | none | - |

**L978 and L983 were refuted.** Losing V0 lets V be all clear and coincide with A. Losing A0 lets A mark precisely the same person as V. Losing V1 leaves a clean gap but no positive stress gap. Losing an entire row defeats the stressed indicator for all three people. Two files derived from the same ledger fail together. A separately collected accurate register preserves the original calculation under either single loss.

**L980 reproduced.** Filling a missing cell with its reference value never reduced a gap in 172,032 comparisons. V against D, V against W and D against W survived every *located* single erasure. When a single error can be anywhere, each of these rules could instead have an empty column and give uniform choice. Allowing different hidden records under different explanations then defeats even their pairwise contrasts.

## 3. Is the difference measurable?

Let s be the weight on the rule, with the remaining weight on uniform choice. With probability at most e, an arbitrary replacement name can appear in the record. The replacement can favor a different side for each explanation. These parameters are hypothetical. They describe errors in recording the selection separately from unreliable cues.

For a nonconstant indicator with full-signal gap g, uniform noise leaves a difference of s g. Contamination can place the replacement outside the group on the left and inside it on the right. The worst gap becomes (1 − e) s g − e. A constant score guarantees zero, so the optimized gap is the larger of that expression and zero. Strict advantage requires e < s g / (1 + s g). **L981 reproduced** under direct enumeration of all replacement names across 344,064 comparisons.

### Independent groups needed for the primary comparison

For the complete roster the optimal positive group is person 0 alone (group mask 1). Count how often this person is selected. Reject the pooled rivals for at least k such selections across n independent groups, with one comparable collective choice per group. The largest rival probability is p0 and the smallest V probability is p1. We require one-sided size at most 5% and power at least 80%. All smaller n were checked, with the smallest size-valid k each time. When group mask 0 wins a tie, it is the empty group and both displayed probabilities are zero by convention.

| s | e | group | gap | p0 | p1 | n | k |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1/4 | 0 | 1 | 1/6 | 1/3 | 1/2 | 58 | 26 |
| 1/4 | 1/20 | 1 | 13/120 | 11/30 | 19/40 | 134 | 59 |
| 1/4 | 1/10 | 1 | 1/20 | 2/5 | 9/20 | 604 | 262 |
| 1/4 | 1/5 | 0 | 0 | 0 | 0 | none | - |
| 1/2 | 0 | 1 | 1/3 | 1/3 | 2/3 | 16 | 9 |
| 1/2 | 1/20 | 1 | 4/15 | 11/30 | 19/30 | 23 | 13 |
| 1/2 | 1/10 | 1 | 1/5 | 2/5 | 3/5 | 42 | 23 |
| 1/2 | 1/5 | 1 | 1/15 | 7/15 | 8/15 | 359 | 184 |
| 1 | 0 | 1 | 2/3 | 1/3 | 1 | 3 | 3 |
| 1 | 1/20 | 1 | 7/12 | 11/30 | 19/20 | 3 | 3 |
| 1 | 1/10 | 1 | 1/2 | 2/5 | 9/10 | 6 | 5 |
| 1 | 1/5 | 1 | 1/3 | 7/15 | 4/5 | 15 | 11 |

**L982 was refuted.** With half signal and no recording error the first feasible test needs 16 groups. With ten percent error the probabilities are 40% and 60%. At least 23 selections in 42 groups yields size at most 3.751% and power at least 80.316%. Four perfectly repeated ballots per group would amount to 168 ballots and still only 42 independent decisions.

At quarter signal and ten percent error we forecast no positive gap. The boundary is actually 1/7. A five-point gap survives. The largest rival probability is 40% and the smallest V probability is 45%.

**How close is the 604-group result?** Requiring at least 262 selections in 604 independent groups gives a false-positive rate of 4.9626% and power of 80.0105%. That clears the 80% target by just **0.0105 percentage points**. Among all smaller samples, the best power at a false-positive rate of at most 5% was 79.5294%, with a cutoff of 260 in 599 groups. These percentages are rounded after the [exact binomial calculation](../m6o/power.py). The minimum applies to this fixed, nonrandomized test under the assumed probabilities. It exceeds our 200-group planning benchmark.

Across [90 distinct probability pairs](../m6o/budgets.csv), four positive gaps did not reach the targets through 2,000 groups. The cutoff is a search limit. A separate [full distribution calculation](../m6o/audit.py) checked every minimum and cap decision. The six diagnostic comparisons have separate budgets. There is no joint error guarantee. These budgets apply to a fixed information pattern with independent decisions. Pooling different patterns or conditioning on single outcomes in a multi-target procedure needs further work.

### Sensitivity across masks

Entries count masks out of 4,096 with a strictly positive group gap. No precision threshold is applied in this table.

| s | e | V:DWA | V:D | V:W | V:A | D:W | D:A | W:A |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1/4 | 0 | 272 | 1536 | 1536 | 768 | 1536 | 768 | 768 |
| 1/4 | 1/20 | 144 | 1152 | 1152 | 512 | 1152 | 512 | 512 |
| 1/4 | 1/10 | 144 | 896 | 896 | 256 | 896 | 256 | 256 |
| 1/4 | 1/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1/2 | 0 | 272 | 1536 | 1536 | 768 | 1536 | 768 | 768 |
| 1/2 | 1/20 | 272 | 1536 | 1536 | 768 | 1536 | 768 | 768 |
| 1/2 | 1/10 | 144 | 1152 | 1152 | 512 | 1152 | 512 | 512 |
| 1/2 | 1/5 | 64 | 448 | 448 | 256 | 448 | 256 | 256 |
| 1 | 0 | 272 | 1536 | 1536 | 768 | 1536 | 768 | 768 |
| 1 | 1/20 | 272 | 1536 | 1536 | 768 | 1536 | 768 | 768 |
| 1 | 1/10 | 272 | 1536 | 1536 | 768 | 1536 | 768 | 768 |
| 1 | 1/5 | 144 | 1152 | 1152 | 512 | 1152 | 512 | 512 |

### Exploratory follow-up · Which facts deserve an independent backup?

After seeing the results, we checked a short description of **all** surviving masks at half signal and ten percent contamination. This was not a registered prediction.

1. Verify V for **all three people**, including both measured absences. Verify that person 0 has adequate support (A0 is clear).
2. For D, establish either that person 0 did not coerce or that person 1 did.
3. For W, establish either that person 0 did not breach the shared rule or that person 2 did.

These conditions were necessary and sufficient on the reference grid. If D0 and W0 are both known clear, 42 independent choices suffice. Otherwise a rival may share its choice between person 0 and another person. The required count increases to 103. The table partitions the masks by the required number of groups.

| n | masks |
| --- | --- |
| 42 | 64 |
| 103 | 80 |
| none | 3952 |

This suggests a targeted alternative to duplicating all twelve fields. Protect V0, V1, V2, A0, D0 and W0 at an **independent origin**. If the primary register fails, those six correctly verified facts preserve the 42-group budget on this roster. A backup copied from the first register would not. The claim about six facts is conditional on their values, accurate checks and known membership and exposure. It does not establish what an independent source would cost or whether one exists.

## Decisions and next step

| claim | status | first_failure |
| --- | --- | --- |
| L977 | refuted | mask 12 V:DWA |
| L978 | refuted | cell V0 |
| L979 | reproduced | - |
| L980 | reproduced | - |
| L981 | reproduced | - |
| L982 | refuted | quarter signal gap 1/20 |
| L983 | refuted | cell V0 |

The registered stop rule applies. A prospective design would still have to establish the meaning of blame, account for exits and multiple targets, justify the measurements and bound realistic errors. No empirical access, contact or recruitment is authorized. L959 remains refuted and L774 stated.

### Clarifications after review

**Source identity.** The registration used the shorthand *Exit, exclusion, and group formation*. The [frozen ledger](../m6o/evidence.md#exclusion) refers to Charness and Yang's 2006 working paper *Exit, Exclusion, and Mergers: Endogenous Group Formation and Public Goods Provision*, Appendix, Instructions, PDF pages 28–29, Stage 1. The procedural ratings apply only to that draft. Future reviews must follow the [outcome-blind review rules](../../ROADMAP.md#outcome-blind-review-of-candidate-studies), including a fresh independent reader, fixed bibliographic metadata and pre-extracted blank instructions. All five quarantines remain in force.

**G5.** [M6l completed the Second Brain consultation](../m6l/evidence.md#g5-and-the-second-brain) and revisited the primary passages and interviews. A real offense can coexist with selective blame. Record linkage, marker stability and verification independence are assumptions the lab added. Independent human review of the passages and the claim map's wording about guilt remains open. G5 therefore stays provisional.

[Public registration](https://github.com/weklund/mimetic-lab/commit/66b8117b20ab4a64c815c76fb10dd1a64415a3fc) preceded discovery. The [ledger](https://github.com/weklund/mimetic-lab/commit/fd5a57ac1f390013741f1b4ecbb3c7e6e0fc80a0) preceded the calculations. [Implementation](https://github.com/weklund/mimetic-lab/commit/38a4b0ebdc375b8577cfbf6811af5f523a414335) · [Exact archives](https://github.com/weklund/mimetic-lab/commit/ef1870610045e243c10f62554200a8f958417db3) · [Replay instructions](../m6o/README.md)
