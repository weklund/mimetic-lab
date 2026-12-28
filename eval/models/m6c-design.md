# M6c · From Naming to Hostility

[Milestone 44](https://github.com/weklund/mimetic-lab/milestone/44) · [Priority 3, issue #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after PR #103](https://github.com/weklund/mimetic-lab/tree/ade18524b1dac8f6df7056d18ce40abb673fa043) · [Claim map](../../claims/claims.yaml)

**Synthetic preregistration.** Publish the design and L814–L833 before implementation. Publish the executable study and decision rules before the registered draws. Retain failed predictions. L774 remains untested and no G claim changes. No participant, language model respondent, payment, delivery or real sanction. This extends a fictional case. It is not a protocol approved for human use.

[M6b](m6b.md) found that a focal label and adopted hostility could produce identical ballots under five probes. Group totals also hid who switched. Here we follow one synthetic observer across three decisions. Can persistence, personal cost or a credible challenge separate those accounts? How often could a nonhostile rule pass the same tests?

## One record per observer

Keep [M6a’s booking case](m6a-design.md). T is the preassigned coordinator, O the other coordinator, B explicit insufficient evidence. Identities and order are balanced and exchangeable, so integrate them out. Use independent synthetic observers with complete records except in the exact loss audit. No panel shocks. Each observer enters one cell. No observer sees both assignments.

1. An earlier reader's nomination of T is hidden (VH) or shown (VS). The first judgment X is visible to the reader in both arms. Its visibility never changes.
2. Only after X, vary whether the reader sees the second judgment Y (stay or gone), whether Y follows immediately or after a delay, and whether an independent record is neutral or strongly favors T's innocence. Both arms get the same record about the same coordinator in a given condition. The record is generated independently of the earlier reader. No screen identifies it as a check on that reader or reveals the hidden nomination. In VH, T is the benchmark chosen in advance for both the update and the unseen nomination. Delay is an abstract opportunity to reconsider. No second display of the nomination.
3. After Y, disclose the price of a private action. Z is an optional sanction against T or O, or B for no action. The action costs zero or one artificial token to the observer. A sanction would remove a fictional coordinator's booking privileges. No benefit to the observer and no audience for Z. Only the person named at Y can be sanctioned. That eligibility restriction is an assumption, so track both targets and any sanction.

Cross both levels of all five factors in the exact study. In the finite study allocate evenly across the four delayed, gone, paid cells (hidden/shown × neutral/strong). N is total observers across those four cells. A comparison within one evidence condition uses N/2 observers. This is a disclosure contrast with X always public. It cannot estimate the four-arm audience interaction or the effect of naming on sanctioning.

## Generators

The following choices are deliberately artificial, including what counts as credible. They encode plausible distinctions to test the measurement strategy. These are extensions of selected M6b rules. M6b cancellation occurred **before** the first ballot.

* Unaided inclinations T, O and B have masses 35%, 35% and 30%. In VS, move a mass u from O to T at X. At full strength u = 10%, at half strength 5%. In VH or the null rule u = 0. Only these moved observers can have a special response. This coupling of potential choices is an assumption.
* With probability 20% immediately or 40% after delay, replace the inclination by a fresh unaided draw and erase special status. Otherwise keep X, except that a moved E observer returns to O when the audience leaves. This return also ends special status.
* A neutral record leaves that provisional judgment unchanged. A strong record leaves a provisional T with the survival probability below. Of those who retract T, one quarter name O and the rest choose B. O and B remain unchanged. The result is Y.
* Given a name at Y, sanction it with probability 60% for free. Paid probabilities appear below. A redirected name uses the ordinary policy. All chance decisions are conditionally independent given the specified history and type.

| Rule | Special response if still active | Strong survival | Paid action |
| --- | --- | ---: | ---: |
| N | No disclosure effect, ordinary policy | 20% | 15% |
| E | Anticipated evaluation, active only if the audience stays | 20% | 15% |
| F | Persistent focal label, no change to action policy | 20% | 15% |
| L | Treat the nomination as information, pay to act on it and revise normally | 20% | 50% |
| M | Adopt hostility, resist correction and pay to act | 80% | 50% |
| D | Nonhostile duty to stand by an induced public commitment | see below | see below |

Ordinary responses always use the N row. For D an independent 75% commitment overrides ordinary revision on a strong challenge. At positive price, an independent 7/17 obligation to enforce overrides ordinary reluctance when the induced T survives. Either override or ordinary willingness suffices. With no fee, use the common free rule. Once an observer has refreshed or retracted, D has no further override. These parameters deliberately seek an observational counterexample. D is not an empirical estimate of duty. No claim of identification outside these laws.

## Estimands and checks

Enumerate all 27 histories (X,Y,Z) including zero cells with rational probabilities. For each fixed rule, strength, audience, delay, record and price, write Δ for VS minus VH over everyone assigned. Archive both arm levels and differences. For a linked comparison retain all observers, including those with B. Also report conditional rates descriptively. Conditioning on X = T compares different synthetic populations.

**Q1 · Persistence.** Track X = T, Y = T, X = Y = T, X = T followed by O or B separately and the fraction retaining T among initial T judgments. Compare ΔY after removal against continued visibility at both delays. Under neutral evidence, check the formula u times the chance of no refresh, with zero in the null and withdrawn E. Examine whether linked persistence can be positive even with no marginal effect.

**Q2 · Costly action.** Track paid and free ΔZ for each name, Δany, Δ(X = Y = Z = T) and the fraction acting against T among those initially naming T. Report the change in the T effect with price. Under delayed private neutral conditions, check whether the entire joint law distinguishes F, L and M. A target shift with no increase in total sanctions is possible.

**Q3 · Disconfirming evidence.** Compare delayed private paid ΔZ for T after strong and neutral records. Measure residual action and the contrast R = Δstrong − ½Δneutral. The half-retention benchmark is a planning choice. A positive residual alone is a weak test of resistance. Compare exact joint laws under M and D in every cell. Repeat the exact grid at half strength.

For each of the following binary margins with difference d audit sharp completion bounds if an independently missing fraction r of records in each arm is lost after X and neither Y nor Z can be recovered. For **marginal** Y = T and Z = T, generate the observed population with independent loss, then relax independence in the analysis. The interval allowing arbitrary completions of those missing outcomes is (1−r)d ± r. Give the zero boundary |d|/(1+|d|). Evaluate 1%, 3% and 5%. This is a sensitivity calculation under unrestricted completion of each margin individually, without imposing the generator on missing outcomes. No random loss in the finite tests.

## Finite experiment and scoring

Use Python 3.12 and [pinned NumPy](../e2/requirements.txt). For each generator in table order cross full N = 400, 1,600, 4,800, 12,800 then half N = 4,800. For row indices i, j starting at zero, use PCG64 with SeedSequence [106630, i, j]. Draw 16,384 trials per series, in batches of 128. Generate uniform uint32 integers from zero inclusive to the least common denominator of the four cells' history probabilities exclusive. Draw in trial, cell, observer order. Cells are neutral VH, neutral VS, strong VH, strong VS. Use cumulative inversion over histories in T,O,B order at each step, Z fastest. Use the first cumulative endpoint strictly greater than the draw. Preserve the same history for every analysis in the trial. Archive aggregate history counts by cell, event counts, rates and plug-in Monte Carlo standard errors.

For each binary event take the VS minus VH difference of observed proportions. Use the unpooled normal standard error from independent cells, with each variance term p(1−p)/n at observed p and n = N/4. For R multiply neutral variance terms by ¼. Call positive only when the estimate exceeds 1.96 standard errors and variance is positive. Use exact integer comparisons. This approximate test is itself under evaluation. No claim of simultaneous coverage for a participant experiment.

* **Persistence** requires a positive Y = T difference under neutral evidence. Also score a positive joint X = Y = T difference separately.
* **Action** requires a positive Z = T difference under neutral evidence. Also score the joint X = Y = Z = T and any sanction separately.
* **Residual** requires a positive Z = T difference under strong evidence. **Resistance** requires positive R.
* **Simple screen** requires persistence, action and residual in the same trial. **Strict screen** also requires resistance. Report both unconditionally for each generator. Neither screen is a classification of motives. Report strong Y = T detection separately.

Use 30 independent series with ten event means per series. Apply ±0.022 to each simulated probability and ±0.044 to a difference of two rates. The simultaneous failure bound for all means is at most 2 × 300 × exp(−2 × 16384 × 0.022²), below 1%. Compare exact unrounded counts. Reproduce when the conservative bound meets the threshold. Refute if even the favorable bound strictly misses. Otherwise retain stated. Conjunctions require every part and one clear failure refutes. Exact predictions require all named comparisons, with no allowance. Investigate and disclose failed invariants. No tuning or optional stopping.

## Registered predictions

Use full strength unless specified. Finite comparisons always use delayed private paid cells and total N. Exact predictions use both strengths unless restricted. Percentages for detection, including screens, are fractions of trials. Points refer to percentage points.

### Q1

* L814. The neutral follow-up formula holds for all rules, audiences and delays. In delayed withdrawn E the linked persistence difference is strictly positive despite a zero marginal difference.
* L815. At 4,800 the persistence call rate is at most 5% under both the null rule N and evaluation rule E.
* L816. At 1,600 the persistence call rate is at least 80% in each of F, L and M.
* L817. At 4,800 the persistence call rate is at least 80% in each of F, L and M.
* L818. At half strength and 4,800 the persistence call rate in M is at least 50%.
* L819. At 12,800 in E the linked persistence call rate exceeds the marginal call rate by at least 20 points.

### Q2

* L820. With delayed private neutral judgments F, L and M agree on every free history. Charging separates F from L and M, which still agree. Paid F raises target sanctions with zero change in total sanctions.
* L821. At 1,600 the action call rate in M is at least 80%.
* L822. At 4,800 the action call rate in each of L and M is at least 80%.
* L823. At 4,800 the action call rate in M exceeds F by at least 50 points.
* L824. At 12,800 in F the action call rate is at least 30% while detection of more sanctions overall is at most 5%.
* L825. At 4,800 in M the linked triple call rate exceeds the marginal action call rate by at least ten points.
* L826. At full strength, 3% independent loss permits zero paid target effect but excludes zero follow-up effect in delayed private neutral M. At 1% loss the paid target interval excludes zero.

### Q3

* L827. Under delayed private paid conditions a strong record leaves positive target action effects in F, L and M. Only M of these three has positive R. M and D agree on all histories across the entire exact grid.
* L828. At 4,800 the simple screen passes at least 80% of M trials.
* L829. At 12,800 the simple screen passes at least 20% of L trials.
* L830. At 12,800 the strict screen passes at most 5% of trials in each of N, E, F and L.
* L831. At 12,800 the strict screen passes at least 80% of M trials.
* L832. At 12,800 the strict screen passes at least 40% of D trials.
* L833. At 4,800 the simple screen pass rate in M falls by at least 40 points at half strength.

The registered product is a synthetic measurement audit. All thresholds are planning judgments. Generator letters always denote rules when listed alongside other rules. Any future human study still needs its own design, review and registration. The lab's single empirical test remains unused.
