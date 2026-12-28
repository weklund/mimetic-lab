# M6d · The Burden of Commitment

[Milestone 45](https://github.com/weklund/mimetic-lab/milestone/45) · [Priority 3, issue #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after PR #104](https://github.com/weklund/mimetic-lab/tree/e75f9e40b86601b3a6ecb5d50b7ea3d2d1db5095) · [Claim map](../../claims/claims.yaml)

**Synthetic preregistration.** Publish this plan and L834 through L853 before implementation. Publish the generator, estimators and decision rules before drawing the registered samples. Archive every outcome. No real participants, messages, payments, sanctions or language model respondents. L774 remains untested and no G claim changes. This exercise does not authorize or select a human study.

[M6c](m6c.md) constructed two explanations with identical histories. A synthetic observer who adopted hostility and one who felt a duty to defend a public judgment looked identical even after contrary evidence. One restriction was built into the action menu. Only the last person named could be sanctioned. Here we ask which new observations separate particular rules, and how easily a behavioral difference can be misread as a motive.

## The record

Use the fictional booking in [M6a](m6a-design.md). T is the coordinator named by an earlier reader, O the alternative, B an explicit judgment of insufficient evidence or no action. The earlier nomination of T is shown or hidden. Keep T fixed even when hidden. Integrate out balanced identities and label order. Independent observers, complete records, no group shocks. Each observer sees one condition.

1. Before the initial judgment X, specify whether the earlier reader sees X (public) or nobody sees X (private). The reader never sees subsequent choices.
2. After X give either a neutral reminder that the choice was recorded (hold) or an explicit release from any expectation to uphold or justify it (release). Both leave X and who saw it unchanged. Release adds no case information by design. It can affect an internal commitment even after a private choice.
3. After the M6c delay show a neutral record or the same independent strong record favoring T's innocence. The record never reveals the hidden nomination. Take the private judgment Y.
4. Only then disclose the private action menu. One artificial token suspends one coordinator's fictional booking privileges. The limited menu allows only the person named at Y, if any. The open menu allows T, O or neither even after B. Z records that action. No menu changes X or Y.

## Response laws

Use rational probabilities. Begin with unaided T, O, B masses 35%, 35%, 30%. Under disclosure reassign a mass u of O to T at X. Public u is 10 points for active rules. Private u is 10, 5 or 0 points. Hidden arms and N always use zero. The exact study crosses every rule below with all three private uptake levels, both visibility levels, reminder conditions, records, menus and disclosure arms. Hold the private uptake setting fixed for public comparisons. Repeated rows are intentional controls.

With probability 40% replace the inclination by an independent unaided draw, erasing any special status. Otherwise retain X. Only the moved, unrefreshed fraction can receive the special policy below. A neutral record leaves the provisional name unchanged. A strong record retains ordinary T with probability 20%. Of all T retractions, ¼ go to O and ¾ to B. Other provisional answers stand. Pay to sanction the coordinator named at Y with probability 15% under the ordinary policy. If Y is B, the limited action is B. A redirected O always uses ordinary willingness to sanction O.

For each moved and unrefreshed observer use the following rules. A reinforced observer retains T under a strong challenge with probability 80% and pays against a retained T with probability 50%. Otherwise use ordinary rates except as specified. For P draw reinforcement once per observer, before revision. Use that same state for both revision and action.

| Rule | Interpretation | Reinforcement | Extra open probability h |
| --- | --- | --- | ---: |
| N | No disclosure effect | None | 0 |
| F | Repeat the focal label | None | 40% |
| L | Informational learning | Ordinary revision, 50% paid against retained T | 0 |
| D | Duty contingent on public commitment | Only public hold | 0 |
| M | Persistent adopted hostility | Always | 40% |
| P | Partial obligation | Start at 1, multiply by ½ for private and by ½ for release | 20% |

On the open menu preserve the chance of acting against the person named at Y. Transfer 5 points from no action to each coordinator ineligible under the limited menu. If a moved, unrefreshed observer retracts T after strong evidence, also transfer h from no action to T, whether Y is O or B. Thus every coordinator is available. The open menu expands options without displacing an already chosen sanction. This particular substitution assumption, the uptake levels and every response rate are modeling choices. The same ability to act on a remembered name can arise from repetition or hostility.

**Exact challenges to the interpretation.** Add I, an internal obligation that survives release and privacy, and S, hostility sustained only by anticipated public accountability. I always reinforces. S reinforces only on public hold. For their reinforced cases independently override ordinary revision with probability ¾ and ordinary reluctance to pay with probability 7/17, as in M6c. An override suffices. For I an independent fair chance of recalling the original choice adds 80 points conditional on recall to the open T probability after a qualifying retraction. S adds nothing. Marginalize recall before observing the decision. These are deliberate observational counterexamples. Also recompute public hold open strong D and M with h independently set to 0, 20% or 40% for each. Compare all nine pairs. The exact challenges have no additional random streams.

## Three questions

Δ always subtracts the hidden arm from the shown arm over **all assigned observers** in a named condition. X, Y and Z in a contrast denote indicators for T. Archive the full laws plus arm levels and differences for X, Y, Z, joint X and Y, sanctions of O, any sanction, sanctions against a coordinator other than the last name (including after B), and the signed event W below. Tally joint choices without conditioning on an earlier answer.

**Q1 · Release.** In public limited cells compare hold minus release for ΔY and ΔZ. Focus on the strong record. Report the neutral case too. A change in ΔY is the operational measure of release sensitivity. Check against M6c at public hold. Check whether an alternative motive can match each entire law.

**Q2 · Privacy.** Under hold with a limited menu compare public A minus private B for ΔY and ΔZ. The primary outcome is the response to the strong challenge. Record three contrasts for Y.

* Raw gap = ΔY_A − ΔY_B.
* Known uptake benchmark = k ΔY_A − ΔY_B, where k is the assigned private uptake divided by ten points. This uses information a field investigator might lack.
* Estimated adjustment C = ΔY_A ΔX_B − ΔY_B ΔX_A. If both initial shifts are positive, its sign compares the retained shift per unit of initial shift. No division or exclusion based on the observed shifts. A positive result means greater retention in public. This is a comparison of group contrasts. Its interpretation relies on the common refresh and uptake model.

Check whether the raw gap appears even under invariant responses as private uptake falls, and what happens to C at zero uptake. Report how often either estimated initial shift is nonpositive. In N, where both population shifts vanish, C is a diagnostic only.

**Q3 · Independent action.** Compare open and limited menus on public hold after the strong record. Measure whether ΔZ persists when either coordinator can be sanctioned. Report the menu change in ΔZ and reallocation versus total sanctions. Also test W = 1{X=T,Y=B} × (1{Z=T} − 1{Z=O}) on the open menu. This compares sanctions of the first name with sanctions of the alternative after withholding judgment, keeping the full denominator. A positive ΔW could reflect more retractions, a stronger propensity to act after retraction, or both. Report the joint X=T,Y=B mass as well. Determine whether swapping h can eliminate or reverse the ordering between M and D.

## Sampling and decisions

Use Python 3.12 and the [pinned stack](../e2/requirements.txt). For the finite study use strong records only. Allocate N equally over eight independent cells in the following order, hidden then shown within each pair.

| Pair | X | Reminder | Action |
| --- | --- | --- | --- |
| A | public | hold | limited |
| R | public | release | limited |
| B | private | hold | limited |
| O | public | hold | open |

For each rule N,F,L,D,M,P in order use (N, private uptake in points) = (3200,10), (12800,10), (51200,10), (51200,5) in order. Run 8,192 experiments per series in batches of 64. Use NumPy PCG64 with SeedSequence [106640, i, j] for zero-based rule i and scenario j. Draw uniform uint32 integers from 0 inclusive to the least common denominator of the eight cells' joint history probabilities exclusive. Invert the cumulative probabilities in T,O,B order at each choice with Z fastest, selecting the first endpoint strictly greater than the draw. Draw in trial, cell, observer order. Use the same records throughout each experiment. Archive aggregate history counts per cell, event counts, rates and plug-in Monte Carlo standard errors.

For each event call a contrast positive when its estimate strictly exceeds 1.96 estimated standard errors, with positive variance. Estimate variance of an arm mean by (mean square − squared mean)/n with n = N/8. Combine independent arms with squared coefficients. For C use first-order propagation, including the within-arm covariance of X and Y, (mean XY − mean X × mean Y)/n. In order ΔX_A, ΔY_A, ΔX_B, ΔY_B the gradient is (−ΔY_B, ΔX_B, ΔY_A, −ΔX_A). Use integer comparisons after clearing denominators. No conditioning on estimated signs. This approximate procedure is being evaluated.

Record twelve events per series. Q1 records positive release contrasts on Y, Z and both together. Q2 records the raw gaps on Y and Z, the known benchmark, C, and either initial shift nonpositive. Q3 records positive ΔZ on limited, open and both together, and positive open ΔW. The joint calls require both positive in the same trial.

Use ±0.028 per simulated probability and ±0.056 per difference between two rates. Across 288 event means the union bound 2 × 288 × exp(−2 × 8192 × 0.028²) is below 1%. Compare unrounded fractions. Reproduce when the conservative bound meets the target, refute when even the favorable bound strictly misses, otherwise leave stated. Require every component. One refutation refutes a conjunction. Exact checks have no allowance. Investigate and disclose failed invariants. Preserve all outcomes.

## Registered predictions

Finite predictions use full private uptake unless specified. Effects are shown minus hidden. All finite N are total budgets. All exact release and menu predictions use public first judgments. All menu contrasts below use hold.

### Q1

* L834. The five shared rules N, F, L, D and M match M6c on all public hold limited histories at both evidence levels. Release leaves X unchanged throughout and the menu leaves X and Y unchanged.
* L835. The strong limited release contrasts on Y and Z are positive for D, half as large for P and zero for M. Neutral Y has zero release contrast in every rule.
* L836. I and M match on every history in every cell. S and D also match throughout.
* L837. At 3,200 in D, both release contrasts are detected together at least 50% of the time.
* L838. At 12,800 in D, the release contrasts on Y and Z are each detected at least 80% of the time.
* L839. At 51,200 in P, both release contrasts are detected together at least 70% of the time.
* L840. At 51,200 in M, detection of a release contrast is at most 6% for Y and at most 6% for Z.

### Q2

* L841. At half private uptake the raw strong Y gap is positive for M and D, while C vanishes for M and is positive for D. At zero private uptake C vanishes in every rule.
* L842. At 12,800 in D, C detects greater public retention at least 70% of the time.
* L843. At 51,200 in D with equal uptake, C detects greater public retention at least 90% of the time.
* L844. At 51,200 with half private uptake in M, the raw Y gap is detected at least 80% of the time while positive C calls are at most 6%.
* L845. At 51,200 with half private uptake in D, C detects greater public retention at least 80% of the time.
* L846. At 51,200 with half private uptake in D, the known benchmark beats C in detection by at least 15 percentage points.

### Q3

* L847. Under strong evidence the open target action effect stays positive in F, L, D and M. The limited effect is identical in D and M. The open effect is larger for M at the primary settings.
* L848. Across the nine h pairs the strong open target effect is larger for M in three, larger for D in three and equal in three. With equal h their complete public hold open histories match.
* L849. Under strong evidence the open signed effect on W is positive in M, four times as large in F and zero in D. The limited signed effect is always zero.
* L850. At 12,800 both limited and open target action effects are detected together in at least 80% of trials for each of M and D.
* L851. At 51,200 in M, the positive open W contrast is detected at least 50% of the time.
* L852. At 51,200 the detection rate for positive open W in F exceeds M by at least 50 percentage points.
* L853. At 51,200 in D, detection of positive open W is at most 6%.

A successful behavioral distinction is conditional on these policies. No prediction scores the presence of a motive in people.
