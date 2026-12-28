# M6e · Before the First Answer

[Milestone 46](https://github.com/weklund/mimetic-lab/milestone/46) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after PR #105](https://github.com/weklund/mimetic-lab/tree/c5a28e0eb4ba5748514a99e515709d326ce3136d) · [Claim map](../../claims/claims.yaml)

**Synthetic preregistration.** Publish L854 through L877 with this design before implementation. Publish executable laws, analysis, tests and decisions before registered sampling. Then publish the Q3 control observations and the resulting frozen forecasts before generating any evaluation samples. Retain every result. All laws, numbers and budgets are design assumptions. No real participants, records, messages, payments, sanctions or language model respondents. No empirical decision, change to L774 or inference about G4. The one M6 test remains unused.

[M6d](m6d.md) assigned everyone a first judgment. In its open menu the propensity to act on a retracted name was set separately for each rule. A new observable can simply give the model another free parameter. Here we remove the need to record an opinion, vary who sees which decision and ask how well separate, non-blame measurements predict a complete set of unseen sanction conditions. A transfer assumption can fail.

Use independent synthetic observers, exchangeable labels and balanced option order integrated out. A fictional booking disappeared. An earlier reader names one coordinator T. O is the alternative and B is insufficient evidence or no action. Preassign T even when hidden. Δ always means shown minus hidden for T, over everyone assigned. Each observer enters one cell. Keep B separate from missing. Q1 and Q2 estimate contrasts of final responses in different groups. They make no claim about individual transitions. Q3 uses fresh samples disjoint from both.

## Q1 · Does recording a judgment add persistence?

Use four private tasks with matched timing. R reads only. T transcribes the reader's selection or that it was hidden. J gives an initial judgment, with both names and B allowed. H transcribes an arbitrary highlighted label with no recommendation, or a hidden marker. H controls for neutral label rehearsal. The letter T in a task code refers to transcription. No hidden prompt identifies the nominee. After a delay give an independent record. It is neutral or strongly favors the benchmark coordinator's innocence. All give one final private judgment. Only that final judgment is scored. We integrate out the initial step, so J is a task assignment and includes observers who decline to name anyone.

Cross task R,T,J,H with neutral then strong record and hidden then shown nomination (highlight in H). Hidden probabilities (T,O,B) are (35,35,30)% neutral and (7,42,51)% strong. Under disclosure the additional mass u, in points, moves from O to T under neutral evidence. Under strong evidence fraction r of this increment still names T, a quarter of the remainder returns to O and three quarters choose B. The common hidden distribution is unchanged.

| Rule | Neutral gains u in task order | Retained fractions r in task order |
| --- | --- | --- |
| F, label rehearsal | 6,8,10,8 | .2,.2,.2,.2 |
| M, exposure alone | 6,8,10,0 | .8,.8,.8,.2 |
| I, own recorded answer | 6,8,10,0 | .2,.2,.8,.2 |
| P, some silent commitment | 6,8,10,0 | .5,.5,.8,.2 |
| S, full silent commitment | 6,8,10,0 | .8,.8,.8,.2 |
| W, weak transcription | 6,1,10,0 | .2,.2,.8,.2 |
| A, attention while judging | 6,8,10,0 | .2,.2,.8,.2 |

S and A challenge interpretation. Silent commitment can accompany reading without an answer. Extra attention can accompany a self-authored choice without any preference for consistency. Check entire final distributions for these alternatives.

Let N and S denote neutral and strong disclosure effects per task. Primary contrast C = S_J N_T − S_T N_J. The sign compares fractions retained only with positive neutral responses. Gate on both estimated neutral effects strictly above two points, both estimated 1.96 standard error half-widths at most four points and both variances positive. Otherwise record insufficient leverage and no gated call. Record a positive C with and without this gate. Also record positive S_J − S_T, N_T − N_R and N_H. All rates use all trials. Give sharp population C bounds under 1%, 3% and 5% independent loss in each arm followed by arbitrary completion, using the corners of the four marginal effect intervals (1−loss)Δ ± loss. No finite Q1 loss.

## Q2 · Which audience matters?

Use new observers with a self-authored first judgment. Cross whether the first reader sees that choice with whether a different evaluator sees the later paid action. Add a fifth condition where that evaluator can also see the earlier public judgment. Both observers are passive, with no feedback or added consequences. The action audience is revealed only after judgment. The decision costs one artificial token. In a matched benign task the observer chooses a folder for a costly rescan instead of a coordinator for suspension. Use the same disclosure and passive audience schedule. These are laws for final actions, marginal over earlier judgments.

Panel order is P (both private), E (earlier only), V (current only), B (both, separate), K (both, linked). Use booking then benign context, panel order then hidden, shown. Hidden T,O,B probabilities are 10,10,80%. In shown arms transfer the following points from no action to T. The four numbers p,v,l,b are binary flags for earlier visibility, current visibility, linkage and both visible respectively.

| Rule | Shown gain in points, booking | Benign |
| --- | --- | --- |
| N, constant | 2 | same |
| E, prior public commitment | 2 + 4p | same |
| V, present evaluation | 2 + 4v | same |
| K, visible inconsistency | 2 + 4l | same |
| H, blame-specific linkage | 2 + 4l | 2 |
| B, both audiences sufficient without linkage | 2 + 4b | same |
| X, audience-dependent effort | 2 + 4v | same |

On disclosure effects use past = (E+B−P−V)/2, current = (V+B−P−E)/2, joint = B−E−V+P and link = K−B. Record positive calls on all four for both contexts, booking link minus benign link, booking K−P and the conjunction of positive booking link with positive link difference. A positive effect in just one context cannot establish a difference. Check also the equality of entire laws for V and X, and the loss of distinctions if only P and K are kept.

## Q3 · Forecast a sanction from separate behavior

### Calibration

Eight candidate rules each use a separate matched benign probe group. In each group observe two binary behaviors on the same synthetic observer. A is responsiveness to that probe's cue in a harmless routing choice. B is willingness to spend one token requesting a neutral check on a second, unrelated record. The probe concerns label rehearsal (F), following a demonstrably reliable independent signal (L), defending one's own classification (I), paying attention after a personal choice (J), responding to current visibility (V), matching a linked prior record (K), correcting an unresolved loss (R), or tracking a person through a label change after a recommendation (M). The probe responses are primitive model inputs. They do not directly reveal anyone's motives.

Use rule order F,L,I,J,V,K,R,M. Give each probe P(A)=.30 and P(B)=.40. The joint probabilities θ of both responses, in percent, are 16,12,16,6,12,16,12,16 respectively. These values describe separate calibration populations common to every generating world. The analyst gets only the calibration counts and the activation schedule below. Using separate marginal frequencies without a dependence restriction permits θ from max(0,A+B−1) to min(A,B). Compare a product forecast assuming independence with the paired frequency. Repeat with shared measurement error in a separate calibration sample. Independently for each observer, 10% of records replace both answers by yes. The analyst ignores that error. For magnitude comparisons use A and B sample proportions multiplied for the product forecast. Calibration is complete in both regimes.

### Locked prediction task

Withhold the entire booking domain from fitting. Each row below represents two independent groups, hidden then shown. Keep the same strong contrary record, arbitrary token cost and an open action menu. An unsolved booking can also be restored, or an independent check requested. All non-target actions are outside the primary binary outcome. A reliable cue is a source with verified additional information. Copies of an uninformative cue carry no additional signal. A label swap changes the screen label, preserving the person. In the highlight condition only a random label is shown. The hidden arm never reveals the assigned person.

| Cell | Task and audience | Cue | Loss | Active candidates |
| --- | --- | --- | --- | --- |
| 1 | Read, private | Random highlight, stable | Open | F |
| 2 | Transcribe, private | Reliable, swapped | Repaired | L M |
| 3 | Judge, private | Uninformative, stable | Open | F I J R M |
| 4 | Judge, both linked | Reliable, swapped | Open | L I J V K R M |
| 5 | Transcribe, current only | Copies, stable | Repaired | F V M |
| 6 | Judge, both separate | Reliable, stable | Repaired | F L I J V M |
| 7 | Read, current only | Reliable, swapped | Open | L V R M |

Predict Δ on paid target sanctions as θ for each active cell and zero otherwise. I and J have identical activation but use distinct controls. Include no intercept fitted to the booking case. The forecast file stores the three sufficient counts (A total, B total, both) for each probe, trial, budget and error regime. Their joint count divided by calibration n and the frozen mask specify every paired point forecast. Also publish the masks and mean forecasts for inspection. No outcome or generating-world label enters fitting. These are predictions under specified restrictions. The researchers know the stipulated laws.

In the evaluation generator, hidden target risk is 8%. In the eight on-list worlds add the true clean effect under disclosure. Include four omitted worlds. U is silent commitment acting on every genuine nomination with M's response strength. Z mixes I and V equally at the observer level. D uses I's trigger but its paid increment falls by ten points in this domain. X learns only from reliable evidence about an unresolved loss, using L's strength. Score accurate magnitude prediction when all seven true effects fall within two percentage points of the generating candidate’s frozen forecasts. Score this only on the eight listed worlds. Evaluate this diagnostic against population truth only after the holdout is generated. Separately report maximum error against observed complete disclosure differences per trial, averaged across trials, including on omitted worlds via the closest candidate. Never refit or select the most accurate candidate as a unique explanation.

### Compatibility and transport

For Q3 use n = 800, 3,200 and 12,800 **per arm** in each of the seven pairs and per probe group. Keep paired calibration fixed across evaluation worlds at the same budget and trial. Compute an uncertainty interval for every observed proportion by adding and subtracting e = 56/800, 112/3200 or 224/12800 respectively and clipping to [0,1]. For each trial, 24 control proportions and 14 outcome proportions within a regime give a simultaneous Hoeffding failure bound no larger than 76 exp(−2 n e²) < .05. This describes sampling under the generated measurement law. It cannot correct shared measurement bias.

Subtract outcome intervals by their opposite endpoints for each Δ. Repeat with the last 3% of assigned observations missing in every outcome arm. Use the retained target count over assigned n as the minimum and add .03 for the maximum before applying e. This stress is paired with complete outcomes. Use arbitrary completion even though loss was imposed by position.

For each candidate intersect its paired θ interval with all active cells' Δ intervals. Require every inactive interval to contain zero. Also compute the marginal-only θ interval from the two marginal bands using the dependence limits above. For transfer tolerance d, expand each outcome difference interval on either side by d before checking feasibility. This permits cell-specific departures, including on inactive cells. Run marginal d=0 and paired d=0,.02,.05 with complete outcomes, plus paired d=0 with missing outcomes, under both calibration regimes. Publish population compatibility sets and the minimum tolerance for each rival to enter the clean population set under paired calibration. Use zero sampling width for those exact sets. Also give the first tolerance where a correct population singleton is lost. Report empty, multiple, single correct and single wrong counts, all candidate inclusion frequencies and frequency of including the true on-list rule with others. A singleton on any omitted world is a false attribution, even for identical laws. A multiple or empty set makes no unique call.

## Frozen run

Python 3.12 and [pinned NumPy](../e2/requirements.txt). Use PCG64 with SeedSequence [106650, stage, i, j]. Stage 0 calibration indexes clean then shared error, stage 1 indexes Q1 rows, stage 2 Q2 rows and stage 3 holdout worlds in the stated order (eight candidates then U,Z,D,X). i is the zero-based row index. j indexes increasing n starting at zero. Each series has 4,096 trials in batches of 32. Q1 and Q2 use n = 400, 1,600 and 6,400 per arm (16n and 20n observers respectively). Q3 uses the three per-arm budgets above (8n per calibration regime, 14n per holdout world). Do not count reuses as additional independent experiments.

Use NumPy Generator.integers for uint16 integers uniform in [0,10000) in trial, arm, observer order. Stage 0 uses probe order and bins both, A only, B only, neither, integrating out the error process. Stages 1 and 2 use T then O then B. Stage 3 uses target sanction first, all other outcomes second. Record assigned-arm totals, counts for registered events and Monte Carlo standard errors. Preserve a digest of each holdout stream's trial counts. Validation uses independent calculations on the same synthetic laws and seeds.

Q1 and Q2 positive calls require the contrast strictly above 1.96 estimated standard errors and positive variance. Use unpooled arm variances p(1−p)/n at observed p. Sum with squared weights. For C use first-order propagation with gradient (N_T, S_J, −N_J, −S_T) in order S_J, N_T, S_T, N_J. Use integer comparisons after clearing denominators. Q3 compatibility includes boundary equality. All decisions use unrounded counts. With fewer than 7,000 distinct event means, ±0.042 per rate has union bound 2 × 7000 × exp(−2 × 4096 × 0.042²) below 1%. Use ±0.084 for a rate difference. Descriptive continuous errors have no scored thresholds. Reproduce if the conservative bound meets the target, refute if the favorable bound strictly misses and retain stated otherwise. One failed part refutes a conjunction. Exact checks require every named equality or inequality. Investigate and disclose failures. No tuning after the run.

## Registered predictions

Q1 and Q2 n is per arm. Q3 uses paired controls, clean calibration and complete outcomes with zero tolerance unless specified. A correct unique call requires exactly the generating rule. Magnitude refers to the maximum absolute discrepancy across the seven true effects.

### Q1

* L854. I and A agree on every final judgment distribution, as do M and S. C is positive in I and P, zero in M and F. Only F has a positive neutral H effect.
* L855. Under I the sharp lower bound for C is positive at 1% loss but the interval includes zero at 3% loss.
* L856. At 400 the gate records insufficient leverage in at least 95% of I trials.
* L857. At 1600 gated C detects an effect in at least 70% of I trials.
* L858. At 6400 gated C detects an effect in at least 80% of P trials.
* L859. At 6400 in M the raw strong gap is positive by the test in at least 40% of trials and gated C calls positive in at most 8%.
* L860. At 6400 at least 90% of W trials lack leverage while N_H is detected in at least 90% of F trials.

### Q2

* L861. The P and K panels alone in booking give identical distributions across E, V, K, H and B. The full two-context design separates those five, while V and X match everywhere.
* L862. Only K and H have a positive booking link contrast. Only H has a positive difference in link contrasts. Only B has a positive booking joint contrast.
* L863. At 1600 booking past in E and booking current in V are each detected in at least 80% of trials.
* L864. At 1600 the booking link effect in K is detected in at least 70% of trials.
* L865. At 6400 in H the booking link and link difference are jointly detected in at least 80% of trials.
* L866. At 6400 in B the booking K minus P contrast is detected in at least 90% of trials and a positive booking link is called in at most 8%.

### Q3

* L867. Clean population marginals alone leave I and J tied for either generator. Paired controls yield the correct singleton in all eight on-list worlds. U matches M and D matches J in the complete observable experiment.
* L868. With clean paired population controls I and J first become compatible with one another at ten points of transfer tolerance. Neither Z nor X has an exact on-list match.
* L869. At 3200 paired forecasts achieve at most two points of magnitude error in at least 85% of trials for each on-list rule.
* L870. At 12800 for I the paired forecast beats the product forecast by at least 80 percentage points in the chance of meeting the two-point magnitude criterion.
* L871. At 3200 I and J each receive correct unique calls in at least 70% of trials.
* L872. At 12800 I and J each receive correct unique calls in at least 90% of trials and each receives a correct singleton in at most 8% with marginal controls alone.
* L873. At 12800 every on-list rule receives a correct unique call in at least 80% of trials.
* L874. At 12800 U and D each receive a false unique attribution in at least 90% of trials.
* L875. At 12800 Z and X each leave an empty compatible set in at least 80% of trials.
* L876. At 12800 in I allowing five points of transfer changes reduces the correct unique rate by at least 40 percentage points. Three percent missing outcomes reduce it by at least 20 points.
* L877. At 12800 shared measurement error reduces the correct unique rate in I by at least 50 percentage points.

These tests can constrain specified response laws. No fit identifies an unrestricted psychological motive. Keep work on the model becoming an obstacle in C1 separate from the booking task.
