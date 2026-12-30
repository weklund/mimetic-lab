# Roadmap

Status: proposed v0.58, 2026-12-30. This becomes the lab's roadmap when Wes merges it with a review beginning "Lab decision:". Until then nothing here changes how any claim is scored.

## Purpose

Mimetic Lab asks one question: which of Rene Girard's claims survive when they are stated precisely enough to fail?

The method is to build the smallest computational model in which Girard's cycle (borrowed desire, rivalry over an object that cannot be shared, convergence of hostility on one member of the group, peace after the expulsion) emerges from stated micro rules instead of being assumed; to find which rules carry the weight; to derive predictions that differ from neighbouring theories; and to test at least one of them against data.

Two further goals follow from that work and are reasons to do it: a working intuition for the ideas that transfers to new situations, and, if the model earns it, a bridge to the imitation models already used in finance and conflict studies.

## What this lab can and cannot establish

A simulation shows that a set of micro rules is sufficient to produce a macro pattern. It cannot show that people follow those rules. The claim map's epistemic limit stands: nothing here is evidence that Girard's anthropology is true. Scale does not change this; a run at N = 50,000 and a run at N = 50 are both statements about the model.

What the lab can establish, claim by claim:

1. Coherence. Do the pieces fall together? That is Girard's own standard; in the Cayley interviews (2001) he says he has no philosophy and asks whether the pieces fit. A model in which the cycle emerges from the rules passes this test. A model in which a stage must be assumed fails it for that stage: Black assumes G3, Paes programs the victim.
2. Load bearing assumptions. Which rules, when removed, remove the outcome. The `depends_on` field of the claim map records this.
3. Differential predictions. Where a Girardian reading predicts something its neighbours do not: who the victim is, whether peace follows, whether recognising the mechanism dissolves it.
4. Theorems about the model, in Lean, where a universal statement is worth the cost.
5. One empirical test, with the expected result written on the claim map before the data is opened.

## Research priorities

The issues describe the scientific questions and the evidence each needs. R1 addressed the first. C1, C2, C3, C3b, C3c, C3d, C3e, C3f, C3g, C3h, C3i, C3j, C3k, C3l, C3m, C3n, C3o and C3p address initiation, spread and recovery under the second. I1 opens the fourth priority with a theorem about complete public histories. I2 tests practical recovery. I3 asks how much control the observer needs when disagreement is rare. I4 asks what a display response reveals about its cause. I5 tests recovery with imperfect reports of private evidence. I6 asks whether repeated reports carry independent evidence. I7 allows verification itself to be wrong. M6a opens priority 3 with a synthetic rehearsal of a proposed human test. M6b studies what would make that test interpretable. M6c follows the same observer from naming to action. M6d asks what public commitment adds. M6e uses separate control tasks to predict unseen actions. M6f moves the prompt past the first reading.

1. [Robustness and replication #65](https://github.com/weklund/mimetic-lab/issues/65). Which findings survive a new implementation, fresh starts and changes in the rules?
2. [Competing explanations #66](https://github.com/weklund/mimetic-lab/issues/66). Which observations separate rivalry from conformity, moral coordination, status, alliances and learning?
3. [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67). Does seeing an accusation change private judgment, public alignment or both? M6a through M6f rehearse a candidate for M6 without collecting responses. M6g compares readiness with victim selection using documentation alone. M6h asks how much incomplete eligibility records can tell us. M6i links the same people across events. M6j tests mistaken links and changing markers. M6k asks which independent checks can resolve them. M6l asks which records could distinguish rival predictions before outcomes are known. M6m studies when disagreement singles out a person and direction. M6n asks what survives variation in unobserved facts across cases. M6o checks what a first collective decision would have to record and how many independent groups might suffice. M6p allows departures before voting and zero, one or several exclusions. M6q asks whether any continuing voter had to change sides.
4. [Identification #68](https://github.com/weklund/mimetic-lab/issues/68). Under what assumptions can an observer infer imitation from a history of public choices?

### The Village research track

The Village and mathematical tracks proceed independently. Village studies can compare against a pinned mathematical model. Proofs, mathematical experiments, claim decisions and their CI do not depend on Village results, LLM access or this documentation standard. V2 limits any interpretation about people. M6 retains its existing scope.

**Village documentation standard · 2026-12-27.** Use [ODD+LLM v1](https://arxiv.org/abs/2611.08932v1) for studies that use language models to generate inputs, act or measure outcomes. The [lab guide](village/README.md) and [study template](village/odd-llm.template.yaml) retain the ODD sections and add architecture, identity, inference, behavioral calls and validation. Record each model role and each call site so a reviewer can trace a visible event back to an intentional choice, a retry or a fallback.

V0a takes a single decision from V0 and asks whether different social histories with the same net vote produce different choices. It can precede building a persistent population. Its results inform V1. The following questions are planned research.

| Stage | Question |
| --- | --- |
| [V0 · The Village](https://github.com/weklund/mimetic-lab/issues/70) | What must the common world let us see and vary? |
| [V0a · The Anatomy of Social Influence](https://github.com/weklund/mimetic-lab/issues/90) | Can an agent distinguish visible disagreement from abstention, and does the difference survive changes in presentation? |
| [V1 · Artificial inhabitants](https://github.com/weklund/mimetic-lab/issues/71) | Can distinct lives yield distinct choices without assigned motives? |
| [V2 · Behavioral calibration](https://github.com/weklund/mimetic-lab/issues/72) | Where, if anywhere, are these agents credible proxies for people? |
| [V3 · The Girardian cycle](https://github.com/weklund/mimetic-lab/issues/73) | Which stages emerge without instructions to enact them? |
| [V4 · Cross-population replication](https://github.com/weklund/mimetic-lab/issues/74) | Do comparable predictions survive across mathematical agents, generative agents and people? |

## Milestones

**[M6q, Did Anyone Change Sides?](https://github.com/weklund/mimetic-lab/milestone/58)**

[Preregistration](eval/models/m6q-design.md) after [#118](https://github.com/weklund/mimetic-lab/pull/118). Can departures produce unanimity without a single vote change? Prove sharp bounds on new support, lost support and total changes. Compare tallies, rosters, anonymous counts and linked ballots on artificial histories. Keep the empirical test unused.

[Results](eval/models/m6q.md) · [Lean](lean/SackTheorem/VoteSwitches.lean) · [Replay](eval/m6q/README.md). Three results proved. Five finite forecasts reproduced and two were refuted. Of 170 distinct flips allowing departures alone as the membership change, 30 permit unchanged votes and 140 require new support. Every three of the four proposed extra counts identifies both directions on the grid.

**Decision.** Track continuing voters separately. Require a positive lower bound before claiming anyone joined. When the last ballot is unanimous for exclusion, subtract earlier supporters among continuing voters from the overlap to get the exact gain. Any explanation of a vote change still needs independent evidence. Keep G4 and G5 open, P1 suspended, the five quarantines intact and the single empirical test unused.

**[M6p, One, Many, or None](https://github.com/weklund/mimetic-lab/milestone/57)**

[Preregistration](eval/models/m6p-design.md) after [#117](https://github.com/weklund/mimetic-lab/pull/117). Prove when an advantage among single exclusions survives unknown pairs. Compare four rules on full exclusion sets and test how voluntary exits affect interpretation. Use artificial inputs only.

[Results](eval/models/m6p.md) · [Lean](lean/SackTheorem/ExclusionSets.lean) · [Replay](eval/m6p/README.md). L984 and L985 proved. Four finite forecasts reproduced and four were refuted. Single exclusions can reverse the ranking from three opportunities onward. Dividing by each person's opportunities left 51 reversed rankings in the artificial grid.

**Decision.** Record original eligibility, exits, stayers and full exclusion sets. Distinguish the absence of a ballot from a vote that retains everyone. Specify the target statistic before examining any outcomes. [Separate convergence on one person (G4) from why that person was selected (G5)](eval/models/m6p.md#what-one-exclusion-tells-us-about-girard). Preserve P1's suspension, the five quarantines and the unused empirical test.

**[M6o, A Test Worth Running](https://github.com/weklund/mimetic-lab/milestone/56)**

[Preregistration](eval/models/m6o-design.md) after [#116](https://github.com/weklund/mimetic-lab/pull/116). Seek blank instructions establishing the first group choice and all eligible people. Measure discrimination between four rules under missing evidence and recording error. Count independent decisions on artificial inputs only.

[Results](eval/models/m6o.md) · [Procedural evidence](eval/m6o/evidence.md) · [Replay](eval/m6o/README.md). Three artificial forecasts reproduced and four were refuted. Of 4096 patterns of unavailable evidence, 272 allow a group indicator against pooled rivals and 64 more require numerical weights. The complete artificial roster needs 42 independent choices under half signal and ten percent contamination. Half that signal raises the requirement to 604.

**Decision.** Stop on the three routes. Keep P1 suspended, all four earlier quarantines and one new quarantine in place, and the single M6 test unused. Apply the [outcome-blind review rules](#outcome-blind-review-of-candidate-studies) before any further search. Establish how to handle voluntary exits, zero exclusions and multiple exclusions before applying a single-choice test.

**[M6n, From Separation to a Test](https://github.com/weklund/mimetic-lab/milestone/55)**

[Preregistration](eval/models/m6n-design.md) following [#115](https://github.com/weklund/mimetic-lab/pull/115). Compare person, group and score predictions. Prove when mixtures defeat every score and which pre-choice checks can restore a distinction. Verify all three questions by exact enumeration with artificial inputs. Keep P1 suspended.

[Results](eval/models/m6n.md) · [Lean](lean/SackTheorem/ChoiceTest.lean) · [Screening procedure](eval/m6n/README.md#screen-an-artificial-design). Five theorems proved and four exact checks reproduced. Among 15,221 ordered pairs, 940 had no shared pure law yet admitted equal mixtures. A fixed plan must split every ambiguous set of records. Any one truthful membership check works for a hidden interior quota against uniform choice.

**Decision.** Before inspecting outcomes, document allowed mixtures and independently justified scores and checks. A common mixture rules out a universal score for that observation model. The screen cannot establish source eligibility. Keep P1 suspended, all four quarantines in place and the single empirical test unused.

**[M6m, The Separation Theorem](https://github.com/weklund/mimetic-lab/milestone/54)**

[Preregistration](eval/models/m6m-design.md) following [#114](https://github.com/weklund/mimetic-lab/pull/114). Prove when two partial columns imply a strict probability difference for a fixed person, find the sharp guarantee and test its limits under exact quotas. Check the predictions by exact enumeration. Keep the P1 suspension and L959 refutation.

[Results](eval/models/m6m.md) · [Lean](lean/SackTheorem/Separation.lean) · [Replay](eval/m6m/README.md). Three claims proved and three reproduced. With independent missing flags, separation is equivalent to a fixed directional contrast. The guarantee of 1/[n(n−1)] is sharp for n ≥ 2. Every interior quota on a wholly hidden column gives a counterexample against uniform choice. All 5,380,839 ordered pairs through seven people matched the equivalence in the independent model.

**Decision.** Check joint constraints before naming a person whose probability must rise. P1 remains suspended. Preserve both sets of quarantines and the single empirical test. L959 remains refuted.

**[M6l, Can the Records Tell the Theories Apart?](https://github.com/weklund/mimetic-lab/milestone/53)**

[Preregistration](eval/models/m6l-design.md) following [#113](https://github.com/weklund/mimetic-lab/pull/113). Review pre-decision rosters, independent sources and the four rival predictions. Revisit G5 and test whether distinctions survive missing evidence. Preserve the M6g quarantines and leave all candidate outcomes closed.

[Results](eval/models/m6l.md) · [Evidence and reading limits](eval/m6l/evidence.md) · [Decisions](eval/m6l/verdicts.csv) · [Replay](eval/m6l/README.md). Seven exact checks reproduced. L959 was refuted because every separated pair gave a directional contrast. Two experimental protocols are quarantined after possible study-size metadata passed a filter. The other routes lack the required first collective choice. No target outcomes were examined.

**Decision.** Suspend P1 pending a clean review of a qualifying protocol. Seek independent review of stripped instructions and a [blank record specification](eval/m6l/blank.md) covering eligibility, exposure, cue timing and independent origins. Preserve the earlier quarantines. G5 remains open, L774 stays stated and the empirical test is unused.

**[M6k, Independent Verification of Identity](https://github.com/weklund/mimetic-lab/milestone/52)**

[Preregistration](eval/models/m6k-design.md) following [#111](https://github.com/weklund/mimetic-lab/pull/111). Can independent identifiers, dated marker observations or both resolve the diagnosis and the score? Compare fixed and adaptive verification budgets and stress each approach with one wrong answer. Keep candidate outcomes closed.

[Results](eval/models/m6k.md) · [Decisions](eval/m6k/verdicts.csv) · [Replay](eval/m6k/README.md). All twelve predictions reproduced. In 10,848 pairs per mode only identity separated a mistaken link from a change. Dates sufficed for the score. Together the sources guaranteed diagnosis and score in all 28,224 artificial records. Choosing checks adaptively saved answers on 1,000 joint records. One bad answer could still reverse the sign.

**Next decision.** For P1, document what verifies identity and what establishes the marker at the relevant time. Check which sources share errors, which checks are available and their cost before relying on these budgets. Keep candidate outcomes closed.

**[M6j, The Uncertain Identity](https://github.com/weklund/mimetic-lab/milestone/51)**

[Preregistration](eval/models/m6j-design.md) following [#110](https://github.com/weklund/mimetic-lab/pull/110). Can a mistaken match give the wrong sign? Can a missed link create false confidence? Is a changed marker distinguishable from a mistaken identity? Compare feasible assignments, score sets and corrections across every registered evidence mask. Keep candidate outcomes closed.

[Results](eval/models/m6j.md) · [Decisions](eval/m6j/verdicts.csv) · [Replay](eval/m6j/README.md). All twelve finite predictions reproduced. Allowing one false match or one changed marker gives identical feasible assignments by construction when the evidence stays fixed. A missed link preserved the actual score. For false matches, an accurate total exposed 154 of 158 reversals as contradictions while creating four new reversals. These are counts of artificial records.

**Next decision.** For P1, seek independent link verification and dated marker observations. Keep separate records of appearances, identify the unit of every total and check for contradictions before interpreting the comparison. Preserve both M6g quarantines and the single M6 test.

**[M6i, The Connected Comparison Group](https://github.com/weklund/mimetic-lab/milestone/50)**

[Preregistration](eval/models/m6i-design.md) following [#109](https://github.com/weklund/mimetic-lab/pull/109). Which values remain possible when the same person appears in multiple rosters? When does a joint restriction eliminate an extreme? Can a known total determine the comparison while individual markers remain unknown? Prove the constrained bounds in Lean and test them on artificial inputs. Keep outcomes closed.

[Results](eval/models/m6i.md) · [Lean](lean/SackTheorem/ConnectedComparison.lean) · [Replay](eval/m6i/README.md). Six claims proved and five reproduced. Linkage alone preserved both endpoints in every case while removing possible scores in 7,328 of 21,780 artificial cases. Knowing the number of marked people narrowed 75,816 of 98,460 quota comparisons. With an interior quota the answer is unique exactly when all person contributions are equal.

**Next decision.** For P1, document whether identifiers and markers persist and whether recorded totals count people or appearances. Check compatibility before evaluating a comparison. Keep both M6g quarantines and the single M6 test in place.

**[M6h, The Missing Comparison Group](https://github.com/weklund/mimetic-lab/milestone/49)**

[Preregistration](eval/models/m6h-design.md) following [#108](https://github.com/weklund/mimetic-lab/pull/108). How far can missing alternatives move the excess of a marker among those selected? What remains knowable without an upper bound on group size? How much does one recovered flag help at a known size? Extend L906 to weighted events, with Lean proofs and exact artificial cases. Preserve both M6g quarantines and the single M6 test.

[Results](eval/models/m6h.md) · [Lean](lean/SackTheorem/MissingComparison.lean) · [Exact replay](eval/m6h/README.md). Five claims proved and five reproduced. With fixed weights and freely combinable completions, the width equals the weighted missing share at the maximum eligible sizes. At fixed size n, one resolved bit removes w/n of width. Without caps, limiting values can be unreachable. Of 57,600 artificial pairs, 2,144 allow both signs while excluding zero.

**Next decision.** For P1, seek an empty form that establishes the eligible denominator before selection. Identify any shared constraints, bound omissions and fix the weighting rule before outcomes. Neither route to M6 is cleared.

**[M6g, Who Else Could Have Been Chosen?](https://github.com/weklund/mimetic-lab/milestone/48)**

[Preregistration](eval/models/m6g-design.md) following [#107](https://github.com/weklund/mimetic-lab/pull/107). Compare P1 predictions, check whether a source documents the people eligible before any targeting and compare readiness with [the audience proposal](https://github.com/weklund/mimetic-lab/issues/67). Keep outcomes closed. The one M6 test remains available.

**[Findings](eval/models/m6g.md).** All seven exact checks reproduced across 69,888 artificial rosters. The same observed selections can show either sign when the unselected people are unknown. Of six documentation routes, four failed on their unit or roster and two were [quarantined](eval/m6g/evidence.md#reading-boundary) after filtering incidents. Ignoring quarantine also leaves no eligible route. The M6f audience feasibility failure stands.

**Next decision.** Preserve M6. For P1, seek an empty event form and documented eligibility rules that capture exposed alternatives before targeting. Check the primary locators with a human reader. For L774, seek independent delivery, missingness and source-dependence evidence before considering a new registered feasibility screen. Neither route authorizes data access or recruitment.

**[M6f, After the File Closes](https://github.com/weklund/mimetic-lab/milestone/47)**

[Preregistration](eval/models/m6f-design.md) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67). Can asking for a judgment after reading change the final response? Do attention, rehearsal or memory explain the same observations? How does feasibility compare with the audience design at equal cost? [Results](eval/models/m6f.md) cover 344,064 synthetic experiments. One theorem proved in Lean, 15 reproduced, six refuted and two unresolved. [All decisions](eval/m6f/verdicts.csv). L774 stays stated.

When instructions arrived after reading, a commitment rule and a rehearsal rule still matched every decision and probe. A mechanism confined to attention during initial exposure lost its effect. The [sharp bound](lean/SackTheorem/MissingResponse.lean) places the first possible zero at 2/117 missing per arm in the baseline timing example. At the assumed ceiling of 25,600 observers the timing design missed its target with complete responses. The audience design passed that condition but missed under combined stress.

**Decision for [#67](https://github.com/weklund/mimetic-lab/issues/67).** Stop this series of synthetic booking studies. Neither design qualifies under the registered requirements. Before spending the single M6 test, decide whether independent evidence supports narrower loss and delivery assumptions for the audience contrast or whether to pursue [P1](eval/models/minimal-model-v0.md#8-differential-predictions). No empirical test, data access or recruitment follows from this result.

**[M6e, Before the First Answer](https://github.com/weklund/mimetic-lab/milestone/46)**

[Preregistration](eval/models/m6e-design.md) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67). Does recording a judgment change how long an earlier nomination matters? Which audience sees the earlier judgment, the paid action or both? Can independently measured behavior predict unseen sanctions? [Results](eval/models/m6e.md) cover 319,488 synthetic evaluations and 24,576 calibration trials. Eighteen predictions reproduced, three were refuted and three remain unresolved. Correcting the repair forecast to the registered schedule after evaluation changed three verdicts. [Original decisions](eval/m6e/as-run-verdicts.csv) · [Corrected decisions](eval/m6e/verdicts.csv). L774 stays stated.

When the proportion of influence retained was the same, a raw comparison favored giving an answer in 54.22% of trials. Adjusting for initial influence reduced this to 2.51%. A separate audience experiment distinguished five response rules that matched under the two extreme conditions. Paired control tasks could forecast an unseen sanction accurately even when two explanations still fit. An omitted rule that generated the same observations led to a uniquely wrong attribution in every trial at the largest budget.

For [#67](https://github.com/weklund/mimetic-lab/issues/67), the next decision is whether the effect of asking for a judgment is worth testing on its own. A claim about motive needs independent evidence bounding changes across tasks and errors shared by the control responses. The booking comparison leaves borrowed desire and rivalry to [C1](eval/models/c1.md). The single M6 study remains undecided. No human data or recruitment.

**[M6d, The Burden of Commitment](https://github.com/weklund/mimetic-lab/milestone/45)**

[Preregistration](eval/models/m6d-design.md) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67). Does releasing a synthetic observer from a prior commitment change the response to contrary evidence? Does a private first judgment produce the same resistance? What happens when either coordinator can be sanctioned? [Results](eval/models/m6d.md) cover 768 exact distributions and 196,608 artificial experiments. Thirteen predictions reproduced, five were refuted and two remain unresolved. [All decisions](eval/m6d/verdicts.csv). L774 stays stated.

Releasing a public commitment reduced the nomination effect on paid action by 2.22 points for contingent duty and zero for persistent hostility. Under unchanged retention but weaker private uptake, the raw public advantage was detected in 92.60% of trials at 51,200 observers. After accounting for the initial shift that fell to 2.43%. The ranking of open sanctions reversed when the assumed response after retraction was exchanged.

The next decision for [#67](https://github.com/weklund/mimetic-lab/issues/67) is whether a change in observable behavior would suffice. A claim about motive would need independent restrictions on who treats release as meaningful and why someone might act on an earlier name. The empirical study remains undecided. No recruitment or participant data.

**[M6c, From Naming to Hostility](https://github.com/weklund/mimetic-lab/milestone/44)**

[Preregistration](eval/models/m6c-design.md) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67). Do synthetic observers keep naming the same target once the audience leaves? Will they pay to sanction that person? Does the effect persist after credible contrary evidence? [Results](eval/models/m6c.md) cover 384 exact laws and 491,520 artificial experiments. Thirteen predictions reproduced, five were refuted and two remain unresolved. [All decisions](eval/m6c/verdicts.csv). L774 stays stated.

The delayed private target effect was six points for a focal label, learning and hostility. Charging reduced the effect on target sanctions to 0.9 points for repetition and 3 for the other two. Strong contrary evidence left 0.6 points for learning and 2.4 for hostility. A nonhostile commitment rule matched hostility in every cell. Even with 12,800 synthetic observers, the stricter screen passed only 45.36% of hostility trials.

Before any human design decision, specify whether a change in action alone would answer the research question. A claim about hostility still needs an independent way to vary commitment or measure motive, plus a defense of the assumptions that make the comparison informative. Keep [#67](https://github.com/weklund/mimetic-lab/issues/67) open. No participant work or selection of an M6 dataset.

**[M6b, Who Speaks, Who Gets Named, and Why?](https://github.com/weklund/mimetic-lab/milestone/43)**

[Preregistration](eval/models/m6b-design.md) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67). Measure the effect of selective silence, distinguish willingness to name from agreement on a target and test whether alternatives to hostility can generate the same ballots. [Results](eval/models/m6b.md) cover 1,851,392 synthetic experiments. Fifteen checks reproduced, eight were refuted and two remain unresolved. [All decisions](eval/m6b/verdicts.csv). L774 stays stated. No participant study.

Power varied by 51.17 percentage points at the same 3% skip rate and 4,800 independent observers. The group margins allowed zero to 35 switches per 100. Five interventions separated six stipulated response rules. Repeating a salient name matched the hostility rule in every condition.

M6c examines whether subsequent choices distinguish motives. Set meaningful effects and missingness assumptions before selecting a sample. The lab still needs to choose between the audience question and P1. [Behavioral evidence](https://github.com/weklund/mimetic-lab/issues/67) remains open.

**[M6a, Does an Audience Change Whom We Blame?](https://github.com/weklund/mimetic-lab/milestone/42)**

[Design](eval/models/m6a-design.md) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67). Cross disclosure of a first reader’s accusation with whether that reader sees the observer’s ballot. [Results](eval/models/m6a.md) from 507,904 synthetic experiments give 12 reproduced checks and two refutations. L774 remains an untested empirical candidate.

At 3,200 observers a ten-point interaction had 82.72% power under independent choices but 76.63% under block variation (L782). Increasing to 4,800 gave 91.23% in the latter case. With 5% independent skips at 3,200, conservative power was 1.92% (L788). Resolve missingness and the interpretation of a private response before settling on a panel size. [All decisions](eval/m6a/verdicts.csv).

Human work would require a design review, source and panel feasibility, appropriate ethics review and a Lab decision between this audience question and the original P1 victim comparison. The one-dataset, one-prediction limit on M6 remains in force. No recruitment or human data access is authorized by this proposal.

**[I7, Who Checks the Checkers?](https://github.com/weklund/mimetic-lab/milestone/41)**

[I7](eval/models/i7-design.md) asks when two fallible measurements of the same cue can identify a decision rule even if neither error rate is known. The [Lean proof](lean/SackTheorem/ImperfectVerification.lean) shows that paired observations identify coordination versus selective copying in the paid coin arm under independent symmetric errors below one half. Disjoint measurement or unknown partial sharing can leave the entire observed law unchanged between accounts.

[Results](eval/models/i7.md) show a 30.60-point gain from linking checks for the matched coin comparison at 2,048 units. A three-point gain at common rates failed in three of four comparisons and remains unresolved in one. With 2,048 reports at 20% error and independent checks at 10%, the independent analyst first met the joint target at 512 checks in B and 1,024 in C. At the shared-error counterexample the same analyst confidently called copying on 84.57% of coordination trials.

Three claims proved and [one exact check plus 18 finite predictions](eval/i7/verdicts.csv). Twelve finite predictions reproduced, five were refuted and one remains undecided. [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) remains open. A behavioral test under [#67](https://github.com/weklund/mimetic-lab/issues/67) would need to justify the independence and timing of private measurements.

**[I6, When Evidence Repeats Itself](https://github.com/weklund/mimetic-lab/milestone/40)**

[I6](eval/models/i6-design.md) asks when repeated reports identify a decision rule, how much shared error can prevent identification, whether repetition increases false confidence and how an observer should spend a fixed budget on independent checks. The [Lean proof](lean/SackTheorem/RepeatedEvidence.lean) shows that in the paid coin arm two readings identify the downstream error rate below one half. If the shared error can reach 4/27, coordination and copying can coincide for every finite number of readings. A separate reading of the original cue at a common error rate below one half breaks the tie.

[Results](eval/models/i6.md) show that with independent errors of 10%, two readings per group cleared both recovery and estimation targets at 512 groups. With 20% shared and 10% downstream error, nine readings led an analyst assuming independence to confidently label copying in 61.18% of learning and 63.39% of coordination trials. Under a shared-error model the analyst withheld judgment in over 99% of those trials.

Three proofs and [one exact check plus 18 finite predictions](eval/i6/verdicts.csv). Fourteen predictions reproduced, two were refuted and two remain undecided. [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) stays open. How much independent verification would support reliable decisions at useful coverage if the reference measurement could also be wrong?

**[I5, Imperfect Private Evidence](https://github.com/weklund/mimetic-lab/milestone/39)**

[I5](eval/models/i5-design.md) asks how much private evidence is needed to tell learning and coordination apart from selective copying. Compare missing reports, inaccurate reports and an analyst who mistakes a noisy report for an exact one. Test when different error rates can make two response rules observationally equivalent.

[Results](eval/models/i5.md) show that 512 reports with 5% error or 384 perfect reports cleared 80% balanced accuracy in both pairs. Combining those losses missed in both. At 20% error, treating reports as perfect led to confident copier labels in 61.47% of learner trials and 63.61% of coordinator trials. With uncalibrated error, a coordinator with a 4/27 flip rate exactly matches a copier with perfect reports in the coin arm. A second independent report separates those accounts in the population.

[Four algebraic checks and ten of 16 predictions reproduced](eval/i5/verdicts.csv). Six predictions were refuted. [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) stays open. I6 takes up finite estimation and correlated mistakes.

**[I4, Why Do People Follow?](https://github.com/weklund/mimetic-lab/milestone/38)**

[I4](eval/models/i4-design.md) varies the reliability of a displayed vote and the payoff for matching it. Compare literal copying, learning from evidence and strategic coordination. Check whether selective copying can reproduce another rule's public record and whether observing the state or private cue helps.

[Results](eval/models/i4.md) show that at 256 independent groups the four-arm classifier correctly identified each of three specified rules in 97.15% to 97.54% of trials. Under weakened imitation it made 32.71% wrong calls and 11.74% correct calls. Selective copying can exactly match learning or coordination in every public arm. For each designated pair, a perfect record of the private cue brought balanced accuracy above 85% at 512 groups.

[Seven calibration checks and six of 16 predictions reproduced](eval/i4/verdicts.csv). Ten predictions were refuted. [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) continues in I5 with missing and noisy reports.

**[I3, Partial Display Control](https://github.com/weklund/mimetic-lab/milestone/37)**

[I3](eval/models/i3-design.md) keeps natural choices between opposing votes. When the latest votes offer no such choice, how often must the experimenter supply a target? Compare uniform offers, priority for close panels and priority for strong leads at the same expected cost. Test dilution, missed deliveries and collecting twice as many worlds without artificial targets.

[Results](eval/models/i3.md) give the first uniform offer rate that reached 80% power across all 40 settings. It was 21% of nonopposing worlds with full delivery and 94% with half delivery. Close-first targeting reduced the full-delivery requirement to 6% for U, W and R but raised it to 47% for T. Extra offers sometimes diluted the signal. Doubling natural sampling met the goal for W, R and V.

[Eleven of 25 predictions reproduced](eval/i3/verdicts.csv). Fourteen were refuted. [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) continues in I4 with competing reasons to respond to a display.

**[I2, Practical Mechanism Recovery](https://github.com/weklund/mimetic-lab/milestone/36)**

[I2](eval/models/i2-design.md) asks how many independent groups suffice for a decision and what happens when the true mechanism is absent from the classifier. Randomized displays test sensitivity to visible votes. The transfer check uses repeated voters and blanks under all five C3p responses.

[Results](eval/models/i2.md) put the first fixed budget meeting both selective goals at 231 independent groups when the generator is on the two-model list. A changing external signal exactly mimics the copying chain in the observational study. At 256 groups the randomized display test detected copying influence 91.50% of the time and rejected 3.95% of the time under that external signal. At 512 worlds no C3p rule met the 80% goal with natural opposing ballots. All five did with artificial targets assigned in every world.

[Fourteen of 22 predictions reproduced](eval/i2/verdicts.csv). Eight were refuted. [Priority 4](https://github.com/weklund/mimetic-lab/issues/68) continues in I3 with partial display control. Attribution of motives remains open.

**[I1, The Observational Equivalence Theorem](https://github.com/weklund/mimetic-lab/milestone/35)**

[Priority 4](https://github.com/weklund/mimetic-lab/issues/68) asks when a record identifies imitation. [I1](eval/models/i1.md) moves from L4's single snapshot to one law for all ordered histories. With one binary vote per person, uniform ticket copying and some shared-propensity judgment model agree exactly under full visibility or complete concealment. Mixed visibility separates them in distribution. The result concerns a fixed schedule and specified rival classes.

[Lean proves L634–L639](lean/SackTheorem/Identification.lean), including the result under random assignment, the exceptions for heterogeneous evidence and lost order, and a two-vote disclosure test. [Exact enumeration](eval/i1/results.json) covers all 33,866 schedules for two through six voters. The [verification plan](eval/models/i1-design.md) records the earlier exploration.

**Open identification questions.** I3 studies the cost of identifying a display response. I4 asks which display experiments separate three proposed explanations. I5 tests how well imperfect cue records resolve the remaining ambiguity. I6 distinguishes repeated readings of one record from independent verification. I1 supplies neither a verdict on human motives nor a behavioral test of G4.

**[C3p, The Timing of Influence](https://github.com/weklund/mimetic-lab/milestone/34)**

The [preregistered study](eval/models/c3p-design.md) separated the timing of a vote from the order used to attribute a gap. The [results](eval/models/c3p.md) show that an initial lead reversed on the last display under all five rules. Both early and late differences in target balance were within one point. Under convex response, interchanging ages 3 and 4 in the matching sequence reversed their ranking. Averaging over all 120 orders left the ranking unresolved.

[L558](lean/SackTheorem/Timing.lean) proves that setting the two new pairs equal across histories at ticks 48 and 50 restores identical rosters at 51 when the older visible slots enter symmetrically. These findings concern the specified public voting process. They leave [competing explanations](https://github.com/weklund/mimetic-lab/issues/66) open. [Identification from histories](https://github.com/weklund/mimetic-lab/issues/68) asks what public records alone can establish about the mechanism.

**[C3o, The Memory of the Crowd](https://github.com/weklund/mimetic-lab/milestone/33)**

The [preregistration](eval/models/c3o-design.md) asks how much of two public histories must agree before their futures coincide. Match progressively more recent pairs after tick 47. Separately hold current totals and the next visible posts fixed while changing the position of two hidden pairs.

[L482](lean/SackTheorem/CrowdMemory.lean) proves that matching the newest five pairs guarantees identical future rosters under shared inputs. The [experiments](eval/models/c3o.md) found that two matched pairs sufficed for late target balance within one point under convex response. One pair remains unresolved. Swapping the hidden third and sixth pairs left the next ballots unchanged but shifted the following vote in all five models. Only the convex rule retained a one-point target shift at ticks 109–120.

[Exploratory replay](eval/models/c3o.md#exploratory-analyses-of-public-history) found that after matching two pairs, 3.81–4.04% of paired rosters under convex response on connected routes still differed at tick 120. When we matched pairs from newest to oldest, adding the fourth pair reduced the late gap more than adding the third in every such comparison. Whether earlier exposure explains this difference remains open.

The proof assumes the public record is the only state. A rule that also carries private histories would need its own test of how much matching suffices. The existing verdicts concern the public model alone.

**[C3n, The Persistence of Target Identity](https://github.com/weklund/mimetic-lab/milestone/32)**

The [preregistration](eval/models/c3n-design.md) asks whether four reversals shift the target of unanimity relative to one equally recent reversal. Compare both targets and division through tick 240. Check whether the same world reaches the same target first in two separated windows.

[Results](eval/models/c3n.md) show that only convex response met the joint persistence test. At ticks 109–120 the extra time unanimous for the alternative was 1.45–1.62 percentage points while the division gap was under 0.01 points in absolute value. By ticks 229–240 all five rules met the one-point equivalence tests for both targets and division. The same alternative came first in both early and late windows more often under repeated reversal in the convex model. The other rules left recurrence unresolved.

The recurrence result combines the chance that the alternative comes first early with the chance that the same alternative also comes first later given that early outcome. In the [exploratory breakdown](eval/models/c3n.md#exploratory-analyses-of-recurrence), the early term exceeds the joint increase and the conditional term offsets part of it. The sets of worlds reaching the target early differ between schedules. Most repeated first targets followed a break. A comparison that fixes the early state could isolate the effect of history. The effect of offering more than two targets also remains open under [#66](https://github.com/weklund/mimetic-lab/issues/66).

**[C3m, The Persistence of Dissent](https://github.com/weklund/mimetic-lab/milestone/31)**

The [preregistration](eval/models/c3m-design.md) tests four questions after the assigned votes leave the roster. How long does a single departure matter? Does repetition add to a recent intervention? Does synchronized timing beat independent timing? Can withdrawals reduce agreement on one target without directing more votes toward another?

[Results](eval/models/c3m.md) show an early reversal effect that fades under convex response. Four reversals increased division relative to one opening reversal. That advantage disappeared against one late reversal. Synchronizing the intermediate dates failed to add five points of division. Two voters repeatedly abstaining reduced later unanimity for the original by 25.87–28.03 points and raised it for the alternative by 7.97–8.47 points. None of the five rules combined the required reduction with both limits on redirection. Twenty-one predictions reproduced, 33 were refuted and L375 on repeated blanks remains open.

The targets in C3m are fixed. An open question for [#66](https://github.com/weklund/mimetic-lab/issues/66) is how much withdrawal redirects votes because there is only one named alternative. That question requires a change to the available choices.

**[C3l, The Power of Dissent](https://github.com/weklund/mimetic-lab/milestone/30)**

The [preregistration](eval/models/c3l-design.md) asks whether a reversal redirects agreement or leaves the crowd divided for longer. Nine interventions start from the same unanimous state. [L321](lean/SackTheorem/FirstBreak.lean) proves the time and type of the first unforced break under fixed paired voting laws.

[Results](eval/models/c3l.md) show that under convex response, reversing instead of abstaining reduced original-first returns by 20.16–21.29 points. The alternative gained 3.98–4.34 points and no return by tick 60 gained 16.18–16.97 points. A reversal and a retained vote also differed from two blanks despite the same initial sum. Seven predictions reproduced, 30 were refuted and three remain open.

An open question for [#66](https://github.com/weklund/mimetic-lab/issues/66) is whether the timing and distribution of exposure explain this difference between equal sums. The comparison changes which ballots people see and leaves later feedback free to evolve.

**[C3k, The Fragility of Consensus](https://github.com/weklund/mimetic-lab/milestone/29)**

The [preregistration](eval/models/c3k-design.md) follows each first agreement for up to 60 ticks and each observed break for another 60. How long does agreement last? Which group first departs or switches sides? Does unanimity return, and does it name the same target?

[Results](eval/models/c3k.md) show a seven-tick median first spell under convex response and opposing evidence. About 96% of breaks were solo abstentions. Across the four main cells 68.40–71.00% of breaks led to another unanimous vote within 60 ticks, and 92.62–92.76% of returns named the first target. The conflicting group supplied over half of solo departures. The stricter 55% minimum remains unresolved. Three predictions reproduced, eight were refuted and fourteen remain open.

[C3l](eval/models/c3l-design.md) isolates the kind of departure by assigning the two ballots and sharing future draws across interventions.

**[C3j, Competing Realities](https://github.com/weklund/mimetic-lab/milestone/28)**

The [preregistration](eval/models/c3j-design.md) asks whether voters can agree when each group receives evidence favoring a different target. Compare shared, independent and opposing directions at fixed routes, signal reliability and exposure times. Measure agreement, persistence and opposition against local voting and check agreement against a private-only control.

[Results](eval/models/c3j.md) show that under opposing evidence the convex rule raised unanimity by 19.98 points in primary and 19.81 in split over local voting. Agreement still fell by more than nine points on the connected routes compared with shared evidence. The additional advantage of contact under opposing evidence did not resolve the five-point interaction test. Thirteen claims reproduced, thirty-three were refuted and four remain open.

[C3k](eval/models/c3k-design.md) follows these questions about persistence in fresh worlds with the same exposure ages and response rules.

**[C3i, The Divided Crowd](https://github.com/weklund/mimetic-lab/milestone/27)**

The [design](eval/models/c3i-design.md) assigns one voter per group to update simultaneously. Vary which group supplies each of four posts while keeping their ages fixed. Compare disconnected and connected routes, and track both collective agreement and opposition.

[Results](eval/models/c3i.md) show a convex gain of 12.29 points in primary and 12.77 in split when two-cross routes connected all twelve voters instead of forming two disconnected sets. Under linear response, contact reduced opposition by more than seven points while raising unanimity by less than two in the matched comparison. Eleven predictions reproduced and nineteen were refuted.

C3i gave both groups a common latent signal. [C3j](eval/models/c3j-design.md) varies this assumption while keeping exposure ages and routes fixed.

**[C3h, The Spacing of Influence](https://github.com/weklund/mimetic-lab/milestone/26)**

The [design](eval/models/c3h-design.md) compares all 60 pairs with matching first and last displays, mean age and adjacent overlap. Each of five responses faces separate tests of average effects, individual schedule differences and paired switches under two openings.

[Results](eval/models/c3h.md) put every average spacing effect inside five points. L204 failed. For one convex comparison the narrow schedule linked two halves of the group that the wide schedule kept separate, with an 11.41-point gain in the primary opening and 11.61 in split. The filtered convex bound remains unresolved.

[Three exploratory checks](eval/models/c3h.md#three-exploratory-analyses-after-review) locate the largest gap in one comparison, trace paired gains to histories with opposing halves and quantify how rare outcomes affect equivalence.

The C3h exception changes timing and connections together. C3i varies contacts at fixed ages with paired updates.

**[C3g, First Exposure versus Repeated Reinforcement](https://github.com/weklund/mimetic-lab/milestone/25)**

The [design](eval/models/c3g-design.md) moves a post's first display independently of its next three. Five response families each face the same timing comparisons. One grid matches the total number of updates gained across the two interventions.

[Results](eval/models/c3g.md) show a repeat advantage of 13.04 percentage points for convex response and 5.38 for linear response. Only the convex advantage clears the five-point minimum on the primary grid. With equal total advancement, the linear effects agree within five points. The convex comparison remains unresolved.

[Three exploratory analyses](eval/models/c3g.md#three-exploratory-analyses-after-review) distinguish relative gains on rare outcomes from absolute gains and show how paired groups can switch even at identical hit rates. Nine of fourteen reproductions concern equivalence under low absolute hit rates.

C3g varied spacing along with the timing of exposure. C3h holds the first and last displays fixed while moving the two inner ones.

**[C3f, Transmission Speed versus Panel Overlap](https://github.com/weklund/mimetic-lab/milestone/24)**

The [design](eval/models/c3f-design.md) varies the delay before people see a vote and the number of positions shared across adjacent turns. Two schedule constructions check how much the result depends on the placement of repeat appearances.

[Results](eval/models/c3f.md) show a larger effect of earlier exposure than of adjacent overlap on the fixed schedules. The advantage held after a divided opening. Both overlap comparisons ruled out a five-point increase. Delaying the newest window left a 4.67-point difference from random selection. Its equivalence to random selection remains open. [Exploratory checks](eval/models/c3f.md#three-exploratory-analyses-after-review) found offsetting changes in 9.59% of primary pairs. Linear and convex rules supplied 88.59% of the speed gain, which largely developed by update 180.

C3f shifted all four appearances together. C3g separates the first display from the three repeats.

**[C3e, Visibility versus Accumulated Weight](https://github.com/weklund/mimetic-lab/milestone/23)**

The [design](eval/models/c3e-design.md) varies how many positions are visible and their combined weight separately. Seeing the newest four provides a recency comparison. Clipping checks whether the same maximum pressure can yield different outcomes.

[Results](eval/models/c3e.md) reproduce the C3d gap at 42.06 points. Switching from the newest four to random sampling at weight four contributes −2.59 points. Averaging over both orders, increasing weight contributes +43.55 points and broader visibility +1.10. This allocation depends on the chosen panels and pressure rules. The weight multiplier is fixed within each run. Only the standing positions evolve. Seeing everyone also removes sampling noise. The five-point visibility band remains unresolved at weight eleven.

At weight seven the newest four raised unanimity by 11.94 points over a uniform sample of four. The next question for [#66](https://github.com/weklund/mimetic-lab/issues/66) is how much comes from seeing the newest vote quickly and how much comes from retaining the same people across visits.

**[C3d, The Accumulating Crowd](https://github.com/weklund/mimetic-lab/milestone/22)**

The [registration](eval/models/c3d-design.md) lets the same twelve people revise their choices. When does a remembered lead sustain itself? Compare three kinds of memory and five response rules. Separate the deterministic theorem from noisy ballots.

[Results](eval/models/c3d.md) and [the proof](lean/SackTheorem/AccumulatingCrowd.lean) distinguish reaching unanimity from keeping it. Under the linear rule with full memory 98.28% ever agreed and 15.76% agreed at the end. Across five rules the gain over rolling memory fell from 41.96 to 0.90 percentage points after rescaling. L139 failed. A question for [#66](https://github.com/weklund/mimetic-lab/issues/66) is how to separate visibility from accumulated weight by varying each independently.

**[C3c, The Shape of the Snowball](https://github.com/weklund/mimetic-lab/milestone/21)**

The [registration](eval/models/c3c-design.md) compares capped, diminishing, linear, convex and threshold responses on a common scale. It separates growth within a sequence from sudden agreement after a false start and asks whether a blinded observer can detect missing explanations.

[Results](eval/models/c3c.md) put acceleration near 1% for the linear, convex and threshold rules, compared with 0.74% in the no-influence control. The [blinded decisions](https://github.com/weklund/mimetic-lab/commit/236c45d976540520c646db2c1dd638316b6f9365) show a limit to checking model fit. With fixed panels the observer rejected all 512 cases of breakdown at the largest lead. It still assigned confident labels in 218 of 512 cases generated by an intermediate curve missing from the list.

[Three post-review analyses](eval/models/c3c.md#three-exploratory-checks-after-review) bound the impossible L120 margin, measure uninterrupted sweeps and compare identical histories. Future preregistrations should check attainable contrasts first.

For [#66](https://github.com/weklund/mimetic-lab/issues/66), an open question is whether the shape remains identifiable when the strength of the response and the noise of measurement are uncertain. C3c keeps the observer's assumptions fixed. Lowering actual strength and increasing noise together caused rejection in 2,483 of 2,560 cases from known families.

**[C3b, Contagion Without Rivalry](https://github.com/weklund/mimetic-lab/milestone/20)**

The [registration](eval/models/c3b-design.md) tests how much an accusation spreads among people with no prior rivalry, puts both the size and sign of the lead on the candidate list, and compares budgets, confidence thresholds and targeted changes to instruction and exposure.

The [frozen predictions](https://github.com/weklund/mimetic-lab/commit/7bcc31a67c0e257a238390bebfc78a6ee43afde5) preceded release of the answer key. [Results](eval/models/c3b.md) show why a high recovery rate can mislead. With 96 groups and reports the classifier recovered the four focal rules 93.00% of the time on average. It mistook the withheld diminishing response for imitation of the leading side in 640 of 768 cases. Under weaker responses and noisier reports together, average recovery fell to 22.10%.

[The two C3b follow-ups](eval/models/c3b.md#two-exploratory-analyses-after-review) show increasing gains under one diminishing response and locate the largest contributions to the erroneous U classification.

The open question for [#66](https://github.com/weklund/mimetic-lab/issues/66) is how to recognize when the available explanations miss the actual response. [#67](https://github.com/weklund/mimetic-lab/issues/67) concerns human evidence and [#68](https://github.com/weklund/mimetic-lab/issues/68) asks what can be identified more generally.

**[C3, Blinded Mechanism Recovery](https://github.com/weklund/mimetic-lab/milestone/19)**

The [registration](eval/models/c3-design.md) asks what an observer can infer about a hidden generating rule from counts, ordered votes, private reports and assigned changes to the situation. The [predictions](https://github.com/weklund/mimetic-lab/commit/97ae1cf7d39ca70ba17af3d51b3ddbd1d9db3a0d) were published before opening the key. [Results](eval/models/c3.md) show 52.67% recovery overall and 12.30% for M, the lab’s rule for hostility with source memory, on the full reference design. The rule that follows the local majority was withheld from the candidate set. Low false attribution coexists with frequent unresolved decisions.

[Two exploratory checks](eval/models/c3.md#two-exploratory-analyses-after-review) show how the decision threshold affects M recall and how often familiarity outranks M. The comparison in [#66](https://github.com/weklund/mimetic-lab/issues/66) now covers initiation, spread and blinded recovery. The next empirical question in [#67](https://github.com/weklund/mimetic-lab/issues/67) is whether private judgments and public decisions respond differently to seeing an accusation. The general conditions for identification remain with [#68](https://github.com/weklund/mimetic-lab/issues/68).

**[C2, Why Bystanders Join](https://github.com/weklund/mimetic-lab/milestone/18)**

The [registration](eval/models/c2-design.md) compares private judgments and public actions after the same accusation, then separately allows Blair to publish the private choice studied in C1. The [report](eval/models/c2.md) finds identical probabilities for every public sequence under hostility and conformity in the default scene, with a 17.48 point difference in mean private inclination. The [exploratory comparisons](eval/models/c2.md#two-exploratory-comparisons-after-review) find matching M and K path distributions in 27 of 37 worlds and equal transmission of Blair’s source effect. The separate status [calibration check](eval/models/c2.md#calibration-exception) failed.

**[C1, The Model as Obstacle](https://github.com/weklund/mimetic-lab/milestone/17)**

The [registration](eval/models/c1-design.md) assigns the history of a desire separately from access. The [report](eval/models/c1.md) shows why the first private nomination cannot distinguish four of the rules on the main histories. The three diagnostic comparisons separate these rules but reuse one numerical contrast. [Issue #66](https://github.com/weklund/mimetic-lab/issues/66#issuecomment-8099046031) tracks C2 on bystanders and C3 on identifying the generating rule.

**[R1, Robustness and Replication](https://github.com/weklund/mimetic-lab/milestone/16)**

The [registration](eval/models/r1-design.md) fixes five new claims about timing, respite after expulsion, redirection, the sought holding and sanctions. The [results](eval/models/r1.md) reproduce four on fresh starts in one reference setting. With an accusation visible, the effect of holding a sought object remains unresolved. The [14 stress tests](eval/models/r1.md#how-far-the-findings-travel) show which findings depend on network structure and publication order.

**[E3h, When the Object Disappears](https://github.com/weklund/mimetic-lab/milestone/15)**

[E3g](eval/models/e3g.md#who-switched-when-the-holding-effect-barely-changed) found that frequent changes of target can cancel in aggregate. [E3h](eval/models/e3h-design.md) counts switches between distinct people separately from gains and losses of agreement. Withdrawal ends ordinary contests over X by design. The alternatives allow a pair to remember past rivalry, a person to answer an accusation directly or a teacher to invite imitation and later accuse the pupil.

[Results](eval/models/e3h.md) cover 31,064 paths. With X withdrawn, adding sanctions to invitations changed the first target 870 times with the vote erased and once with it kept. Against ordinary rivalry, retaliation switched 8 targets with the vote erased and 112 with it kept. Remembering a contest over X changed the target once with the vote erased. [Three exploratory follow-ups](eval/models/e3h.md#three-exploratory-follow-ups) trace direct replies, continuing desire for X and the pupil's prestige before the invitation.

| ID | Question | Done when | Stop rule | Progress and remaining work |
|---|---|---|---|---|
| M1-black-phase-boundary | Does Black's code produce Black's tables? | C-T2, C-T2b and C-T10 verdicts issued under an accepted contract, traces archived. | After the verdicts, no judge or contract work unless a bug changes a verdict. | C-T2 traces archived (PR #28). Contract amendment PR #42 merged (c4e82da): v0.2.1 with rule A, the C-T2b incomplete-cell rule, and Mimetic Proofs as owner of the official C-T2b judge; the contract text still labels the amendment proposed, in effect only when merged with a Lab decision. eval/contract.md Current results: C-T2 PASS pending the v0.2.1 Lab decision, not yet official; C-T2b no official verdict yet. C-T2b traces archived (all 300 trials complete per Current results). Official C-T2b judge merged (PR #43, merge 9cb8064, judged head 8918ff2): eval/judge/table2b-result.json records PASS, 15 PASS, 0 FAIL, 0 INCOMPLETE, nothing provisional. Whether that is an official verdict under the contract's Official verdict condition (3) waits on Wes's answer about the PR #42 review; contract Current results still says C-T2b has no official verdict yet. C-T10 judges merged (PR #29); Table 10 judge fix merged (PR #44, 3c0be40); traces not archived. |
| M2-sack-lean | Do Sack's appendix theorems hold? | Done: S1 to S3 proved, S4 stated. | Stop now. S4's lemma and the minimum set form of Theorem 3 are optional. | Done. |
| M3-literature-map | What has already been formalized or tested under other names? | Every claim O8 to O21 opened by a person, moved off `locator-incomplete`, with its delta to a G claim confirmed or corrected. | No wholesale reproductions. Dock one figure only when M4 needs it. | Drafted from Claude's memory (claim map v0.2.5). None opened. |
| M4a-side-taking | Can visibility distinguish shared judgment from a majority cascade? | Review audited L1 and L3-L5, reproduce the paired cycles, hidden-vote control and competing-majority counterexample, and specify the separate follow-up measure for E3. | Stop at the model comparison. Reserve behavioral evidence for M6. | Proofs and finite checks merged in [PR #50](https://github.com/weklund/mimetic-lab/pull/50). [Milestone](https://github.com/weklund/mimetic-lab/milestone/1) |
| M4b-tipping-point | Which individuals are pivotal under a one-person threshold change? | Audit the L6 tipping criterion and sharp degree bound. Reproduce L7 on every connected atlas graph through six vertices and publish the agent counts. | End at deterministic E0. No human or stochastic claims. | [Results and replays](eval/models/tipping-point.md) merged in [PR #51](https://github.com/weklund/mimetic-lab/pull/51) for [milestone #2](https://github.com/weklund/mimetic-lab/milestone/2). |
| M5-first-stone | How far can one accusation spread, and when can a single withdrawal prevent or break unanimity? | Audit L8 and L9, including the degree boundary. Replay the witnesses under E0. | One external edit, no forced holdouts or claims about belief. | [Proofs and examples](eval/models/first-stone.md) merged in [PR #52](https://github.com/weklund/mimetic-lab/pull/52). |
| M5b-update-order | Can the order of votes decide the victim? | Audit L10 to L12 and compare simultaneous, repeated and fair orders after the same withdrawals through six vertices. | Stop before behavioral or stochastic predictions. | [Results and replays](eval/models/update-order.md) merged in [PR #53](https://github.com/weklund/mimetic-lab/pull/53). |
| E2-endogenous-hostility | Can hostility and unanimity emerge, and do both mechanisms matter? | Test all nine L2 conditions with matched interventions, publish all arms and replays, and record the result. | Stop at the first trigger or 600 rounds. No retuning. | [Registered design](eval/models/e2-design.md) and [720 trials](eval/models/e2.md). L2 failed six of nine checks. Merged in [PR #54](https://github.com/weklund/mimetic-lab/pull/54). |
| E2b-speed | How do the two notions of speed change under a shared-desire control? | Score L13 and L14 independently. Publish the 1,600 histories, paired outcomes, controls and replay. | 600 rounds without removal. No retuning. | [Registered design](eval/models/e2b-design.md) and [results](eval/models/e2b.md). L13 passed four of four. L14 failed four of four. Merged in [PR #55](https://github.com/weklund/mimetic-lab/pull/55). |
| E2c-victim-selection | Who becomes the first unanimous target and how long does agreement last? | Publish L15 to L17 verdicts, histories, branch replays and all 16 comparisons. | No deletion, fixed entry and follow-up windows, no retuning. | [Registration](eval/models/e2c-design.md) and [results](eval/models/e2c.md). L15 passed 4/4. L16 passed 6/8 and L17 passed 2/4. Both required every comparison. Merged in [PR #56](https://github.com/weklund/mimetic-lab/pull/56). |
| E3-expulsion-peace | Does peace persist after removal? | Publish L18 to L20, all 24 decisions, survivor pairs, recurrence and fraction removed by size. | One registered grid. Separate the immediate deletion effect, keep recognition for E4. | [Registration](eval/models/e3-design.md) and [results](eval/models/e3.md). L18 passed 8/8, L19 passed 0/8 and L20 passed 2/8. Merged in [PR #57](https://github.com/weklund/mimetic-lab/pull/57). |
| E3b-last-accusation | What changes when the final competing vote survives? | Publish L21 to L24, four matched branches, denominators and all 14 tests. | First trigger only. No replacement starts. | [Registration](eval/models/e3b-design.md) and [results](eval/models/e3b.md). L21 and L22 passed 3/4 each, L23 passed 2/4 and L24 passed 2/2. Merged in [PR #58](https://github.com/weklund/mimetic-lab/pull/58). |
| E3c-next-target | Who becomes the first exact target after redirection? | Publish L25 to L29, coverage and 32 decisions. | One registered grid, no resampling for hits or attribute differences. | [Registration](eval/models/e3c-design.md) and [results](eval/models/e3c.md). L25 passed 4/4, L26 passed 3/4, L27 and L28 passed 8/8 each. L29 had six passes and two inconclusive comparisons. Merged in [PR #59](https://github.com/weklund/mimetic-lab/pull/59). |
| E3d-marks | Can we predict a common target across all 39 choices? | Publish L30 to L36, all ballots through first agreement or +100 and seven decisions. | Fixed seeds, forecasts before redirection and a repeat under new draws. | [Registration](eval/models/e3d-design.md) and [results](eval/models/e3d.md) on 4,400 starts. L31 to L33 passed. L30 and L34 to L36 failed. Merged in [PR #60](https://github.com/weklund/mimetic-lab/pull/60). |
| E3e-object | Does hostility follow an object, a contest or a vulnerable position? | Publish L37 to L42 with all 12 decisions, exclusions and label controls. | Fixed grid, preselected focal people and paired ownership assignments. | [Registration](eval/models/e3e-design.md) and [results](eval/models/e3e.md) on 3,200 starts. L38 to L41 passed. L37 and L42 fell short. Merged in [PR #61](https://github.com/weklund/mimetic-lab/pull/61). |
| E3f-rivalry | Does the sought holding still steer selection when its holder must want it and be the desirer's model? | Publish L43 to L50 with 16 decisions and opportunity counts. | Fixed entry, 24 continuations per usable seed, no selection by agreement. | [Registration](eval/models/e3f-design.md) and [results](eval/models/e3f.md) on 3,200 starts. L43, L46, L47 and L50 passed. L44, L45, L48 and L49 fell short. Merged in [PR #62](https://github.com/weklund/mimetic-lab/pull/62). |
| E3g-timing | Who becomes a rival, and when does rivalry steer selection? | Publish L51 to L65 with all 30 decisions and onset counts. | Fixed entry, 80 paths per usable seed, no selection by outcome. | [Registration](eval/models/e3g-design.md) and [results](eval/models/e3g.md) on 3,200 starts. L51 to L65 failed the two-context requirement. Merged in [PR #63](https://github.com/weklund/mimetic-lab/pull/63). |
| E3h-switching | Can rivalry outlive the contested object and redirect selection? | Publish L66 to L81 and all switch partitions. | Fixed entry, 22 paths per usable seed, no conditioning on a hit. | [Registration](eval/models/e3h-design.md) and [results](eval/models/e3h.md) on 3,200 starts. L68, L70, L77, L78 and L80 passed. The other 11 failed. Merged in [PR #64](https://github.com/weklund/mimetic-lab/pull/64). |
| R1-robustness | Which five findings survive replication and changes in assumptions? | Check a second implementation, report six primary cells and every stress. | No retuning or replacing sparse cases. | [Registration](eval/models/r1-design.md) and [report](eval/models/r1.md). L82, L83, L84 and L86 reproduced. L85 stays stated. Merged in [PR #69](https://github.com/weklund/mimetic-lab/pull/69). |
| C1-model-obstacle | Does it matter who transmitted a desire when access is blocked? | Prove the source-blind control and report all six comparisons and sensitivities. | Keep the held-out cases and predictions fixed. | [Registration](eval/models/c1-design.md) and [report](eval/models/c1.md). L87 proved in Lean. L88 to L91 reproduced. |
| C2-bystanders | What makes bystanders join the same accusation? | Score L92 to L100, verify information updates and replay every world. | Stop before mechanism recovery or human inference. | [Registration](eval/models/c2-design.md) after [PR #75](https://github.com/weklund/mimetic-lab/pull/75). [Results](eval/models/c2.md) reproduce L93 to L98 and refute L92, L99 and L100. |
| C3-recovery | What can a blinded observer infer? | Publish the freeze, L101 to L108 decisions and replay on both held-out graphs. | No tuning after opening the key. | [Registration](eval/models/c3-design.md) after [PR #76](https://github.com/weklund/mimetic-lab/pull/76). [Results](eval/models/c3.md) reproduce L101, L102, L107 and L108 and refute L103 to L106. |
| C3b-contagion | Can observers distinguish contagion without prior rivalry from source memory and familiarity? | Publish direct tests, blinded recovery and replay for L109 to L118. | Keep every threshold and budget. No retuning. | [Registration](eval/models/c3b-design.md) after [PR #77](https://github.com/weklund/mimetic-lab/pull/77). [Results](eval/models/c3b.md) reproduce L109 through L116 and L118. L117 fails on the withheld rule W. |
| C3c-shape | Which responses accelerate recruitment and can an observer recognize a missing explanation? | Publish all five families, blind decisions, fit checks and replay for L119 through L129. | Keep the two omissions hidden from inference. Preserve failures. | [Registration](eval/models/c3c-design.md) after [PR #78](https://github.com/weklund/mimetic-lab/pull/78). [Results](eval/models/c3c.md) reproduce L123, L124 and L126. L119 to L122 and L127 to L129 are refuted. L125 is unresolved. |
| C3d-crowd | Can remembered support become self-sustaining? | Prove the boundary and test L131 through L140 across three memory rules. | Count current positions once. Keep misses and reversals. | [Registration](eval/models/c3d-design.md) after [PR #79](https://github.com/weklund/mimetic-lab/pull/79). [Results](eval/models/c3d.md) prove L130, reproduce L131 through L138 and L140, and refute L139. |
| C3e-visibility | Which part of the C3d gap comes from seeing more positions and which from accumulated weight? | Score L141 through L152 under five response rules. | Cross visibility with weight. Check recency, clipping and both openings. | [Registration](eval/models/c3e-design.md) after [PR #80](https://github.com/weklund/mimetic-lab/pull/80). [Results](eval/models/c3e.md) reproduce L141 to L144, L147 and L149 to L151. L146 and L148 are refuted. L145 and L152 remain open. |
| C3f-transmission | Do early appearances or repeated positions explain the advantage of recent votes? | Test L153 through L165 across five responses. | Verify delay, overlap and exposure counts. Preserve misses and both schedule designs. | [Registration](eval/models/c3f-design.md) after [PR #81](https://github.com/weklund/mimetic-lab/pull/81). [Results](eval/models/c3f.md) reproduce six claims, refute L155 and L161, and leave L158 to L160 and L164 to L165 open. |
| C3g-reinforcement | Does a new vote matter most on first display or through later displays? | Test L166 through L190 separately by response family. | Audit all three grids, both openings, paired decisions and complete paths. | [Registration](eval/models/c3g-design.md) after [PR #82](https://github.com/weklund/mimetic-lab/pull/82). [Results](eval/models/c3g.md) reproduce 14, refute six and leave L168, L169, L178, L183 and L189 open. |
| C3h-spacing | Do gaps between displays matter under each response rule? | Test L191 through L215 on all 60 matched pairs. | Check every cell and both openings, the residue sensitivity, the switch rates and the 1,240 intervals. | [Registration](eval/models/c3h-design.md) after [PR #83](https://github.com/weklund/mimetic-lab/pull/83). [Results](eval/models/c3h.md) reproduce 20, refute L204 and leave L203, L208, L209 and L212 open. |
| C3i-connectivity | What changes when votes can cross between groups at fixed display times? | Test L216 through L245 across all sixteen routes. | Verify both graphs and outcomes, three openings, the C3h clock comparison and all 330 intervals. | [Registration](eval/models/c3i-design.md) after [PR #84](https://github.com/weklund/mimetic-lab/pull/84). [Results](eval/models/c3i.md) reproduce eleven and refute nineteen predictions. |
| C3j-evidence | Can voters converge under opposing private evidence? | Test L246 through L295 with the same routing in all three environments. | Verify all ballots, mixture identities, paired controls, 405 intervals and fifty decisions. | [Registration](eval/models/c3j-design.md) after [PR #85](https://github.com/weklund/mimetic-lab/pull/85). [Results](eval/models/c3j.md) leave L272, L288, L293 and L294 open. |
| C3k-fragility | How does agreement end and return? | Test L296 through L320 separately on both connected routes and both main openings. | Verify first departures, duration and return curves, all denominators, intervals and numerical benchmarks. | [Registration](eval/models/c3k-design.md) after [PR #86](https://github.com/weklund/mimetic-lab/pull/86). [Results](eval/models/c3k.md) reproduce L314, L318 and L319. |
| C3l-dissent | Can one reversal redirect agreement? | Prove L321 and test L322 through L361 across nine interventions. | Audit the Lean proof, paired ballots, 225 simultaneous intervals and finite-state predictions. | [Registration](eval/models/c3l-design.md) after [PR #87](https://github.com/weklund/mimetic-lab/pull/87). [Proof](lean/SackTheorem/FirstBreak.lean) and [results](eval/models/c3l.md) leave L335, L350 and L355 open. |
| C3m-persistence | What remains after a dissenting vote leaves the roster? | Test L362 through L416 on duration, repetition, coordination and withdrawal. | Audit the schedules, free windows, 390 paired intervals, numerical propagation and decisions. | [Registration](eval/models/c3m-design.md) based on [PR #88](https://github.com/weklund/mimetic-lab/pull/88). [Results](eval/models/c3m.md) leave L375 open. |
| C3n-identity | Does the effect on the target outlast the effect on division? | Test L417 through L481 with fresh paired worlds and twice the C3m horizon. | Audit the first targets, 330 simultaneous intervals, joint probabilities and decisions. | [Registration](eval/models/c3n-design.md) after [PR #89](https://github.com/weklund/mimetic-lab/pull/89). [Results](eval/models/c3n.md) leave eight recurrence claims open. |
| C3o-memory | Which earlier ballots can still affect the future? | Prove L482 and test L483 through L557 with matched histories and a hidden-position comparison. | Require proof guards, exact replay, independent reconstruction and 1110 numerical comparisons. | [Registration](eval/models/c3o-design.md) after [PR #92](https://github.com/weklund/mimetic-lab/pull/92). [Results](eval/models/c3o.md) leave L521 open. |
| C3p-timing | Does one tick of earlier exposure matter? | Swap ages three and four and compare all matching orders under five rules. | Prove L558, replay the control and score L559 through L633 with independent reconstruction and numerical checks. | [Registration](eval/models/c3p-design.md) after [PR #93](https://github.com/weklund/mimetic-lab/pull/93). [Results](eval/models/c3p.md). |
| I1-identification | Which voting histories distinguish copying from shared judgment? | Prove the binary classification, shuffled comparison, exceptions and disclosure contrast. | Audit L634 through L639 and replay every fixed schedule through six voters. | [Plan](eval/models/i1-design.md) and [proof and evidence](eval/models/i1.md). |
| I2-recovery | Is the identifying signal strong enough for a decision? | Test L640 through L661 on finite samples, omitted mechanisms and randomized displays. | Audit all budgets and settings and replay fresh draws. | [Preregistration](eval/models/i2-design.md) after [PR #95](https://github.com/weklund/mimetic-lab/pull/95). [Results](eval/models/i2.md). |
| I3-display | How much control suffices when disagreement is rare? | Test L662 through L686 in 40 settings under three policies. | Verify the power curves, I2 endpoints, shams and fresh simulations. | [Preregistration](eval/models/i3-design.md) after [PR #96](https://github.com/weklund/mimetic-lab/pull/96). [Results](eval/models/i3.md). |
| I4-motives | Why does a participant follow a displayed choice? | Test L687 through L709 under different information and incentives. | Verify the law comparisons, recovery rates, selective imitation and augmented records. | [Preregistration](eval/models/i4-design.md) after [PR #97](https://github.com/weklund/mimetic-lab/pull/97). [Results](eval/models/i4.md). |
| I5-evidence | What if private evidence is measured imperfectly? | Test L710 through L729 across two pairs, five coverage levels and seven error rates. | Verify unknown-error overlap, repeated reports, calibrated and naive decisions and simulation checks. | [Preregistration](eval/models/i5-design.md) after [PR #98](https://github.com/weklund/mimetic-lab/pull/98). [Results](eval/models/i5.md). |
| I6-repetition | When do more reports supply independent evidence? | Prove L730 to L732 and test L733 to L751. | Publish exact identities, calibration, dependence, confident errors and budget comparisons. | [Preregistration](eval/models/i6-design.md) after [PR #99](https://github.com/weklund/mimetic-lab/pull/99). [Proofs and results](eval/models/i6.md). |
| I7-verification | Can fallible checks identify the rule? | Prove L752 to L754 and test L755 to L773. | Report paired identification, linkage, coverage, dependence and every decision. | [Preregistration](eval/models/i7-design.md) after [PR #100](https://github.com/weklund/mimetic-lab/pull/100). [Proofs and results](eval/models/i7.md). |
| M4-minimal-model | In the smallest model with all four stages, which rules let the cycle emerge? | (1) `eval/models/minimal-model-v0.md` implemented with every ablation switch; (2) E0 reports the H1 and H2 attractors and checks the applicable L1 statements; (3) experiment E2 settles L2; (4) one of T1, T2 proved in Lean; (5) docked to Black on one figure (E1). | Fill the ablation table, then stop. No mechanism is added unless a claim on the map needs it. | L1 proved for H1, including both T1 and T2. E0 results in M4b. E2 refuted L2 at the registered settings. The remaining switches and E1 docking are open. |
| M5b-assumption-audit | For every model on the map, which Girardian claims are inputs and which are outputs? | Every `model` and `theorem` claim (B, S, O, L) has `depends_on` with origin and role. | Table filled. | B claims done (PR #27). Sack, Paes and O8 to O21 remain to review. L1 to L901 list their assumptions. E2 separates the first hostility from later amplification for L2. |
| M6a-audience | Does the audience experiment separate two disclosure effects? | Test L775 through L788 on artificial ballots. | Release the protocol, analysis, power grid and every decision. Keep L774 stated. | [Synthetic registration](eval/models/m6a-design.md) after [PR #101](https://github.com/weklund/mimetic-lab/pull/101). [Results and limitations](eval/models/m6a.md). |
| M6b-identification | What can the M6a contrast distinguish? | Test L789 through L813 on artificial ballots. | Archive the loss, identity and recovery results with all decisions. | [Synthetic plan](eval/models/m6b-design.md) after [PR #102](https://github.com/weklund/mimetic-lab/pull/102). [Results](eval/models/m6b.md). |
| M6c-hostility | What does following one observer from a public judgment to private action reveal? | Test L814 through L833 on synthetic records. | Archive the joint laws, finite comparisons and all decisions. | [Synthetic plan](eval/models/m6c-design.md) after [PR #103](https://github.com/weklund/mimetic-lab/pull/103). [Results](eval/models/m6c.md). |
| M6d-commitment | Which effects of commitment can the new observations distinguish? | Test L834 through L853 on synthetic histories. | Publish all three comparisons, exact alternatives and decisions. | [Synthetic plan](eval/models/m6d-design.md) after [PR #104](https://github.com/weklund/mimetic-lab/pull/104). [Results](eval/models/m6d.md). |
| M6e-first-answer | Can controls constrain competing explanations? | Test L854 through L877 on synthetic observations. | Publish independent forecasts, withheld outcomes, audit and decisions. | [Synthetic plan](eval/models/m6e-design.md) after [PR #105](https://github.com/weklund/mimetic-lab/pull/105). [Results](eval/models/m6e.md). |
| M6f-after-close | What does delayed assignment distinguish? | Test L878 through L901 and prove L892. | Publish all decisions, the missing-response theorem, audit and feasibility comparison. | [Synthetic plan](eval/models/m6f-design.md) after [PR #106](https://github.com/weklund/mimetic-lab/pull/106). [Results](eval/models/m6f.md). |
| M6g-eligible-alternatives | Which opportunity sets separate rival choices? | Check L902 through L908 and audit source documentation. | Record eligibility and compare with L774 without outcomes. | [Plan](eval/models/m6g-design.md) after [PR #107](https://github.com/weklund/mimetic-lab/pull/107). [Results](eval/models/m6g.md). |
| M6h-missing-comparison | When can incomplete rosters determine the direction of selection? | Prove L909 through L913 and replay L914 through L918. | Publish all bounds, examples and limitations. | [Plan](eval/models/m6h-design.md) after [PR #108](https://github.com/weklund/mimetic-lab/pull/108). [Results](eval/models/m6h.md). |
| M6i-connected-comparison | What do linked identities and quotas reveal? | Prove L919 through L924 and replay L925 through L929. | Report sharp bounds, feasible assignments and incompatible restrictions. | [Plan](eval/models/m6i-design.md) after [PR #109](https://github.com/weklund/mimetic-lab/pull/109). [Results](eval/models/m6i.md). |
| M6j-uncertain-identity | What happens if links or marker stability are wrong? | Enumerate L930 through L941. | Publish coverage, strict signs, witnesses and all decisions. | [Plan](eval/models/m6j-design.md) after [PR #110](https://github.com/weklund/mimetic-lab/pull/110). [Results](eval/models/m6j.md). |
| M6k-independent-verification | Which independent observations resolve a disputed record? | Enumerate L942 through L953. | Publish minimum budgets, error sensitivity, witnesses and decisions. | [Plan](eval/models/m6k-design.md) after [PR #111](https://github.com/weklund/mimetic-lab/pull/111). [Results](eval/models/m6k.md). |
| M6l-records | Can the records distinguish four predictions? | Audit protocols and test L954 through L961. | Publish evidence limits, exact checks and P1 recommendation. | [Plan](eval/models/m6l-design.md) after [PR #113](https://github.com/weklund/mimetic-lab/pull/113). [Hold P1](eval/models/m6l.md#decisions). |
| M6m-separation | When does separation give a prediction about a specific person? | Prove L962 through L964 and check L965 through L967. | Publish guarded proofs, exact margins and the quota counterexample. | [Plan](eval/models/m6m-design.md) after [PR #114](https://github.com/weklund/mimetic-lab/pull/114). [Results](eval/models/m6m.md). |
| M6n-test | What can a single recorded choice distinguish across cases? | Prove L968 through L972 and check L973 through L976. | Publish guarded proofs, exact certificates and a screening procedure. | [Plan](eval/models/m6n-design.md) after [PR #115](https://github.com/weklund/mimetic-lab/pull/115). [Results](eval/models/m6n.md). |
| M6o-feasibility | Can a first collective choice distinguish rival explanations at feasible precision? | Review blank protocols, compare V to its pooled alternatives and test L977 through L983. | Report a blinded decision and exact independent group budgets. | [Plan](eval/models/m6o-design.md) after [PR #116](https://github.com/weklund/mimetic-lab/pull/116). [Results](eval/models/m6o.md). |
| M6p-exclusions | Can single exclusions reverse a ranking? | Prove L984 and L985 and test selection, dependence and departures in L986 through L993. | Publish guarded proofs, exact laws and all decisions. | [Plan](eval/models/m6p-design.md) after [PR #117](https://github.com/weklund/mimetic-lab/pull/117). [Results](eval/models/m6p.md). |
| M6q-switches | Did anyone change sides? | Prove L994 through L996 and test L997 through L1003 by exact enumeration. | Publish guarded proofs, attainable counts, record comparisons and all decisions. | [Plan](eval/models/m6q-design.md) after [PR #118](https://github.com/weklund/mimetic-lab/pull/118). [Results](eval/models/m6q.md). |
| M6-empirical-test | Does one differential prediction hold in data? | One prediction (P1, the victim question, preferred) tested on one dataset, with the expected result for each rival theory recorded on the map before the data is opened, and the result recorded whatever it is. | One test. A second needs a Lab decision. | Not started. Candidate data in the spec. |
| M7-write-up | What survived? | A synthesis in the repo and in the vault stating, claim by claim, what was proved, reproduced, refuted, or left open. | The lab pauses after M7. | Not started. |

M4b extends M4a’s fixed-point and cascade results to complete deterministic E0. M1 and M3 can continue in parallel. E2 isolates the H3 experiment. The wider M4 model still waits for human review of O8 and O11. O13 is a candidate explanation pending review. M5 follows M4b and uses its deterministic rules. M5b starts with the schedule assumption. The wider audit continues alongside M4. R1 follows E3h. C1 follows R1. C2 follows C1. C3 tests recovery. C3b isolates contagion without rivalry. C3c varies response shape and tests model fit. C3d adds memory and revision. C3e separates visibility from accumulated weight. C3f compares transmission speed and overlap. C3g separates first and later displays. C3h varies their spacing. C3i changes cross-group contact at fixed display ages. C3j changes the dependence between group directions. C3k follows the first agreement through a break and possible return. C3l assigns the departure and tests redirection. C3m measures how long its effects last. C3n separates the target of agreement from its frequency. C3o changes the recent record while holding future inputs fixed. C3p tests timing and attribution order. I1 begins identification from public records. I2 tests recovery with finite samples. I3 varies display control. I4 tests rival reasons to respond. I5 varies the quality and coverage of private evidence. I6 separates common and independent errors. I7 tests imperfect independent verification. M6a rehearses the audience design with synthetic ballots. M6b tests the limits of its interpretation. M6c links later judgments to private action. M6d varies commitment and action eligibility. M6e separates control tasks from withheld outcomes. M6f tests delayed task assignment and compares feasibility. M6g audits competing predictions and eligible alternatives before choosing a study. M6h bounds marker excess with incomplete eligibility records. M6i adds repeated identities and joint constraints. M6j tests uncertain identity and marker stability. M6k tests independent checks. M6l examines candidate documentation and the effects of losing a source. M6m studies the mathematical consequences of the failed L959 forecast. M6n allows mixtures of hidden records. M6o checks first-ballot documentation and the precision of a comparison against pooled rivals. M6p allows multiple exclusions and selective exits. M6q compares the same target across ballots. The remaining comparisons and empirical questions stay open. M7 comes last.

## Process

1. Every PR names in its first line the milestone and the claim it serves. A PR that serves none is closed, not reviewed.
2. One reviewer per PR, named in the PR. CodeRabbit may run; it is not that reviewer. Two review rounds at most, then the Lab merges, closes, or reassigns with a new scope.
3. A Lab decision says what happens next, not only "hold".
4. Agents work from issues. An agent answers a review by amending the PR under review, not by opening another PR.
5. Judge and contract code is frozen when M1 closes, except for a bug that changes a verdict.
6. A claim drafted from an assistant's memory is `locator-incomplete` until a person opens the source. Its statement may plan work; it is not evidence.
7. Claim map rule 2 stands: a passing proof or reproduction upgrades the B, S, O, or L claim it is about, never a G claim.

### Outcome-blind review of candidate studies

These rules apply to future searches for behavioral evidence and to reconsideration of earlier candidates. The [M6o incident](eval/m6o/evidence.md#reading-boundary) showed how a title filter could pass results prose. The automated checks verify the recorded disposition. They cannot control what a reader sees.

1. **Before searching**, separate preparation from assessment. Designate a fresh independent reader who has not seen the candidate's results. The reader may receive only fixed bibliographic fields and pre-extracted, checked blank instructions or instruments. A separate preparer must strip examples, responses, study counts, results and surrounding paper text before handoff. Keep search snippets, full papers and automated text matches out of the review.
2. **At registration**, record the authors, exact title, edition or dated version, stable identifier or URL, condition and instruction locator from the fixed metadata wherever available. Mark unknowns explicitly. Resolve any title or edition mismatch before rating a source. Keep different versions separate and log corrections without editing a frozen registration.
3. **Before advancing**, record the reader's independent assessment of the first decision, the complete eligible roster and the aggregation rule using the [blank form](eval/m6o/blank.md). If a clean extract, verified edition or independent review is unavailable, leave that route on hold. If study information outside the agreed fields appears, stop and quarantine the route. Log the incident without reproducing the material. A new review does not automatically lift an existing quarantine.

## Methodology references

These describe the method and are not claims about mimesis, so they are not on the claim map. All are from Claude's memory on 2026-11-12; verify before citing.

1. Epstein, Generative Social Science (Princeton University Press, 2006). Generative sufficiency: a mechanism that grows the pattern explains it as sufficient, not as necessary or true.
2. Grimm and others, "Pattern-oriented modeling of agent-based complex systems: lessons from ecology," Science 310 (2005). A model should reproduce several patterns at several scales at once.
3. Axtell, Axelrod, Epstein, and Cohen, "Aligning simulation models: a case study and results," Computational and Mathematical Organization Theory 1 (1996). Docking, which is what M1 is.
4. Grimm and others, the ODD protocol for describing agent based models (Ecological Modelling, 2006; updated 2010 and 2020). The spec in `eval/models` follows its headings.

## Change log

- 2026-12-30 v0.58 reports M6q. Three Lean results, five reproduced checks and two refutations. No human outcomes.

- 2026-12-30 v0.58 registers M6q before new proofs and calculations. The motivating example was proposed after M6p.

- 2026-12-29 v0.57 reports M6p. Two Lean results, four checks reproduced and four refuted. P1 remains suspended.

- 2026-12-29 v0.57 registers M6p before proof and exact calculations. The count bound and motivating example were already proposed.

- 2026-12-29 M6o review adds rules for future documentary searches, clarifies the G5 consultation and reports the power margin at 604 groups. The registration, ledger and verdicts are unchanged.

- 2026-12-29 v0.56 reports M6o. Three forecasts reproduced and four refuted. Stop on these routes and keep P1 suspended.

- 2026-12-29 v0.56 registers M6o before source discovery and calculations.

- 2026-12-29 v0.55 reports M6n. L968 through L972 proved and L973 through L976 reproduced. No empirical verdict.

- 2026-12-29 v0.55 registers M6n before Lean implementation and enumeration.

- 2026-12-28 v0.54 reports M6m. L962 through L964 proved in Lean and L965 through L967 reproduced. P1 remains suspended.

- 2026-12-28 v0.54 registers M6m before Lean implementation and enumeration.

- 2026-12-28 v0.53 reports M6l. Seven checks reproduced and L959 was refuted. Suspend P1 pending new evidence.

- 2026-12-28 v0.53 registers M6l before source review and enumeration.

- 2026-12-28 v0.52 reports M6k. All twelve finite claims reproduced. No empirical decisions changed.

- 2026-12-28 v0.52 registers M6k before implementation and exact enumeration.

- 2026-12-28 v0.51 reports M6j. All twelve finite claims reproduced. No empirical decisions changed.

- 2026-12-28 v0.51 registers M6j before implementation and exact enumeration.

- 2026-12-28 v0.50 reports M6i. Six Lean claims proved and five exact claims reproduced. No empirical decisions changed.

- 2026-12-28 v0.50 registers M6i before formal proof and exact enumeration.

- 2026-12-28 v0.49 reports M6h. Five Lean claims proved and five exact claims reproduced. The empirical test remains available.

- 2026-12-28 v0.49 registers M6h before formal proof or exact checks.

- 2026-12-28 v0.48 reports M6g. Neither route clears its screen. Keep M6 available.

- 2026-12-28 v0.48 preregisters the M6g comparison and eligibility rules before the source audit.

- 2026-12-28 v0.47 reports M6f and the sharp missing-response theorem. Both designs missed the planning screen. M6 remains unused.

- 2026-12-28 v0.47 registers M6f on late instructions, competing explanations and equal budgets. No empirical prediction changes.

- 2026-12-28 v0.46 reports M6e, including the first run and cell 6 correction. All prior claims are unchanged.

- 2026-12-28 v0.46 registers M6e on recording an answer, audience visibility and forecasts made before evaluation. No empirical prediction changes.

- 2026-12-28 v0.45 reports M6d on release, different initial responses and the action menu. M6 remains available.

- 2026-12-28 v0.45 registers M6d, three questions about release, privacy and action eligibility. No human prediction changes.

- 2026-12-28 v0.44 reports M6c on later judgments, costly action and resistance to contrary evidence. The empirical test remains available.

- 2026-12-28 v0.44 registers M6c, three questions on persistence, costly action and disconfirming evidence. No human prediction changes.

- 2026-12-28 v0.43 reports M6b on missing answers, selection and competing explanations. M6 remains available.

- 2026-12-28 v0.43 registers M6b synthetic checks. No human prediction changes.

- 2026-12-27 v0.42 reports the M6a rehearsal, its two failed predictions and the missingness boundary. M6 remains available.

- 2026-12-27 v0.42 registers M6a synthetic validation. L774 remains a candidate for later review.

- 2026-12-27 v0.41 reports the paired theorem, partial sharing counterexample and all I7 decisions.

- 2026-12-27 v0.41 registers I7 before proof, implementation and sampling.

- 2026-12-27 v0.40 registered and reported I6 in [PR #100](https://github.com/weklund/mimetic-lab/pull/100).

- 2026-12-27 v0.39 reports I5 recovery under imperfect measurement, unknown error and independent repeat reports.

- 2026-12-27 v0.39 registers I5 before implementation and evaluation.

- 2026-12-27 v0.38 reports I4 public equivalence, finite recovery, weaker responses and additional observations.

- 2026-12-27 v0.38 registers I4 before implementation and trials.

- 2026-12-27 v0.37 reports I3 offer thresholds, paired policy comparisons, dilution, delivery failures and natural sampling.

- 2026-12-27 v0.37 registers I3 before implementation and trials.

- 2026-12-27 v0.36 reports the finite-sample decisions, randomized probes and C3p transfer across 40 settings.

- 2026-12-27 v0.36 registers I2 before implementation and trials.

- 2026-12-27 v0.35 records I1's visibility theorem, exceptions, exact enumeration and remaining questions for #68.

- 2026-12-27 v0.34 reports the timing experiments, all 120 matching orders and the L558 proof.

- 2026-12-27 v0.34 registers C3p after the exploratory matching analysis in C3o.

- 2026-12-27 v0.33 reports C3o, the five-pair proof and the two matching experiments.

- 2026-12-27 v0.33 registers C3o after C3n and its exploratory recurrence analysis.

- 2026-12-27 v0.32 reports C3n, the doubled horizon and joint first-target probabilities.

- 2026-12-27 v0.32 registers C3n after the exploratory target comparisons in C3m.

- 2026-12-26 v0.31 records C3m results, paired schedule checks, the recency comparison and the numerical audit.
- 2026-12-26 v0.31 registers C3m after the C3l distinction between past and current agreement.

- 2026-12-26 v0.30 records L321 and the C3l intervention results, reconstruction and numerical checks.
- 2026-12-26 v0.30 registers C3l after the C3k analysis of first departures.

- 2026-12-26 v0.29 records C3k results, eligibility counts and the finite-state comparison.

- 2026-12-26 v0.29 registers C3k after the gap between first and final agreement in C3j.

- 2026-12-26 v0.28 records the C3j evidence comparisons, mixture checks and all fifty decisions.

- 2026-12-26 v0.28 registers C3j to test the shared evidence assumption in C3i.

- 2026-12-26 v0.27 records C3i results on cross-group information at fixed ages.

- 2026-12-26 v0.27 registers C3i after the C3h disconnected schedule finding.

- 2026-12-26 v0.26 records C3h results and the exploratory recount of opposing groups.

- 2026-12-26 v0.26 registers C3h after the C3g matched comparisons.

- 2026-12-26 v0.25 records C3g results and the equal advancement comparison.

- 2026-12-26 v0.25 registers C3g after the C3f family analysis.

- 2026-12-26 v0.24 records timing and overlap results, both schedule checks and the independent recount.

- 2026-12-26 v0.24 registers C3f after the C3e recency comparison.

- 2026-12-26 v0.23 reports the visibility, weight and recency comparisons with full replay.

- 2026-12-26 v0.23 registers C3e after the C3d scale sensitivity result.

- 2026-12-26 v0.22 records the C3d proof, registered tests, failed scale check and independent recount.

- 2026-12-26 v0.22 registers C3d after the C3c feasibility and trajectory checks.

- 2026-12-26 v0.21 records the C3c freeze, all eleven decisions and the two independent computations.

- 2026-12-26 v0.21 registers C3c after the two C3b follow-ups.

- 2026-12-26 v0.20 records the C3b freeze, blinded replay, failed W control and stress comparison.

- 2026-12-26 v0.20 registers C3b and four follow-ups to C3.

- 2026-12-26 v0.19 reports C3, the blinded prediction freeze and all 19 decisions across eight claims.

- 2026-12-26 v0.19 registers C3, the third part of #66, after merging C2.
- 2026-12-26 v0.18 reports C2 and the original calibration exception. C3 remains open.
- 2026-12-26 v0.18 registers C2, the second part of #66, after merging C1.
- 2026-12-26 clarifies that C1 ends before a public accusation. Its attention rules cover only part of model-obstacle rivalry.
- 2026-12-26 v0.17 reports C1, the negative control and six paired comparisons. C2 and C3 remain open.
- 2026-12-26 v0.17 registers C1 after PR #69 and records the five Village questions.
- 2026-12-26 adds [three R1 follow-ups](eval/models/r1.md#three-exploratory-follow-ups) on persistence, paired waits and the holder as obstacle. All five decisions stand.
- 2026-12-26 v0.16 reports R1 with four replications, one unresolved claim and 14 changes in assumptions.
- 2026-12-26 v0.16 registers R1 after PR #64 and records four research priorities.
- 2026-12-26 clarifies the scope of the E3h rules and adds three exploratory analyses. All 16 decisions stand.
- 2026-12-26 v0.15 reports E3h, all 16 decisions and 32 comparisons of target identity and agreement. G3, G4 and G5 remain open.
- 2026-12-26 v0.15 registers E3h and L66 to L81 after PR #63.
- 2026-12-26 renames the E3g report and milestone to distinguish double mediation from the double bind. Two exploratory audits leave the registration and decisions intact.
- 2026-12-25 v0.14 reports E3g and all 30 decisions. The original-recipient breakdown is exploratory.
- 2026-12-25 v0.14 registers E3g and L51 to L65 after PR #62.
- 2026-12-25 v0.13 records all 16 E3f decisions and opportunity counts. G3, G4 and G5 remain open.
- 2026-12-25 v0.13 registers E3f and L43 to L50 after PR #61.
- 2026-12-25 v0.12 records all 12 E3e decisions. The diagnostic at update 20 has no pass criterion. G5 remains open.
- 2026-12-25 v0.12 registers E3e and L37 to L42 after PR #60.
- 2026-12-25 v0.11 records all seven E3d decisions and separates the exploratory check on tie ordering. G5 remains open.
- 2026-12-25 v0.11 registers E3d and L30 to L36 after PR #59.
- 2026-12-25 v0.10 records all 32 E3c comparisons and the coverage limit on L29. G5 remains open.
- 2026-12-25 v0.10 registers E3c and L25 to L29 after PR #58.
- 2026-12-25 v0.9 records 951 eligible E3b triggers, the linear interaction and three failed grid-wide claims. The G claims are unchanged.
- 2026-12-25 v0.9 puts E3b after PR #57 and registers L21 to L24.
- 2026-12-25 v0.8 records all 24 E3 decisions and the scope of the relative delay. G6 remains open.
- 2026-12-25 v0.8 puts E3 after PR #56 and registers L18 to L20.
- 2026-12-25 v0.7 records L15 as reproduced and L16 and L17 as refuted at the E2c settings. Behavior after expulsion remains open.
- 2026-12-25 v0.7 puts E2c after PR #55 and registers L15 to L17.
- 2026-12-25 v0.6 records the E2b replays, L13 timing result and L14 refutation. E3 and M6 remain open.
- 2026-12-25 v0.6 puts E2b after PR #54 and registers separate tests for waiting time and acceleration.
- 2026-12-25 v0.5 records the E2 test and the scoped refutation of L2. The registered pass marks are unchanged.
- 2026-12-25 v0.5 makes E2 next after PR #53, preserving the assumption audit and the later M6 test.

- 2026-12-25 v0.4 makes update order the next part of M5b after PR #52. The rest of the assumption audit remains open.
- 2026-12-25 v0.3 puts M5 first after PR #51. The existing assumption audit continues as M5b with its original scope. M6 and M7 keep their numbers.

- 2026-12-25 v0.2 makes M4b next after PR #50 and records the E0 scope for L6 and L7.
- 2026-12-25 v0.1 adds M4a as the next milestone and records the scope of L1 and L3-L5. Existing contract decisions and the M6 limit of one empirical test stand.
- 2026-11-12 v0: proposed, with claim map v0.2.5 (O8 to O21, L1, L2, O6 delta corrected) and the minimal model spec v0.
