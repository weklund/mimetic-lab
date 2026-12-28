# M6f · After the File Closes

[Milestone 47](https://github.com/weklund/mimetic-lab/milestone/47) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after PR #106](https://github.com/weklund/mimetic-lab/tree/6d7e3c9fe23de3027f2b567c870448de8f0fe2e3) · [Claim map](../../claims/claims.yaml)

**Synthetic preregistration.** Publish this design and L878 through L901 before implementing the experiment. Freeze the laws, estimators, tests and decisions in a second public commit before any registered samples. Publish every result. This is the last planned synthetic booking comparison before choosing whether to pursue an empirical question. No human records, recruitment, ballot delivery, language model responses or change to L774, P1 or G4. No choice of a human study.

[M6e](m6e.md) assigns identical final decisions to extra attention while reading and commitment to an answer. Can an unpredictable task revealed only after the file disappears distinguish them? The algebraic loss threshold and its M6e examples were derived during planning on the prior archive. They are known checks. The new finite results are predictions.

## Q1 · Can the prompt act after reading?

A reader names one of two fictional coordinators connected to a missing booking. Assign the benchmark target even when the selection is hidden. In every condition observers know the possible tasks in advance. Assign the task independently of the file. Hold exposure time, later evidence, response options and delay fixed except for the stated interventions. Average over balanced identities and screen order. A hidden prompt never identifies the selection. Final private responses are target, other, or insufficient evidence. A missing record is separate.

* E, early. Announce the task before reading, then close the file.
* L, late. Reveal the task only after the file closes. This is the primary condition.
* O, reopen. As in L, then restore the same file briefly after the instruction. Hidden stays hidden.
* F, memory load. As in L, but replace an equal-duration filler with a competing memory task before responding.

Each panel has three tasks. R reads only, T reports the earlier selection from memory, including options for hidden and cannot recall, and J offers a private judgment with an option to withhold. Only the final private response following a neutral or strong contrary record is scored. The initial response is marginalized. Never condition on recall or on naming someone. The probes below use separate groups.

Within each task let N and S be the final target disclosure effects (shown minus hidden) under neutral and strong records. In order a = S_J, b = N_T, c = S_T, d = N_J, use C = ab − cd. With positive neutral effects this compares shares retained. Score C in each panel and test **E minus L directly**. Also score O minus L, L minus F, and the strong differences J minus R and T minus R in L. These are comparisons of independent groups. A positive late contrast under unpredictable assignment puts pressure on a mechanism restricted to attention at first reading, conditional on identical downstream processing.

## Q2 · Can other mechanisms produce the same response?

Use 48 separate arms per world, in panel order E,L,O,F, then R,T,J, then neutral,strong, then hidden,shown. Follow the [M6e redirect law](m6e-design.md). Hidden probabilities for target, other, insufficient are (35,35,30)% neutral and (7,42,51)% strong. A shown name moves u points from other to target under neutral evidence. Under strong evidence keep fraction r of that gain, return one quarter of the lost gain to other, and move the other three quarters to insufficient.

Neutral gains u are (6,8,10) points in R,T,J, except (4,4,8) under load. W alone reduces the T gain to one point in E,L,F. R and T retain .20 unless specified. The following J fractions and exceptions define all rules. Probabilities are assumptions.

| Rule | E | L | O | F | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| I | .80 | .80 | .80 | .80 | Own judgment changes subsequent processing. |
| A | .80 | .20 | .80 | .20 | Task-specific attention requires access to the file. |
| H | .80 | .80 | .80 | .80 | Rehearsal after the instruction, without commitment. |
| G | .80 | .35 | .80 | .35 | A with the task revealed prematurely to one quarter in closed late panels. |
| D | .80 | .80 | .20 | .20 | A retrieval advantage disappears with renewed access or competing load. |
| P | .80 | .80 | .80 | .80 | Some silent judgment. R and T retain .50 in every panel. |
| W | .80 | .80 | .80 | .80 | Weak neutral transcription except when reopened. |
| N | .20 | .20 | .20 | .20 | Equal retention, including J. |

Use three further independent binary groups of n each. A guess between J and T before the late reveal is correct with probability .50, or .625 for G. Correct recall of the shown name in a separate memory task without and with load has probabilities (.90,.75), except D (.90,.55) and W (.60,.45). These checks can detect specified problems but cannot certify why a choice was made. Record positive tests for guesses above chance and unloaded minus loaded recall.

Compare exact outcome laws under E alone, E and L, all four panels and all panels with probes. Also enumerate compatible candidates for each complete trial using the 48 target frequencies and three binary frequencies. A rule must fit every frequency within e = 40/400, 80/1600 or 160/6400 respectively, inclusive. With 51 proportions the per-trial failure bound under the true law is at most 102 exp(−2 n e²) < .035. This screen uses fully specified candidates. Report empty, multiple, correct alone, wrong alone, and exactly the I,H pair. Never choose a winner on ties. Exact equality also requires every other and insufficient probability to agree.

## Q3 · What would the same observer budget buy?

The resource comparison pays for E and L, J and T, both evidence levels and both disclosure levels (16 arms). R, the other panels and probes are additional research diagnostics, outside either proposed core study. Compare with the four cells PH, PS, VH, VS of the [M6a audience interaction](m6a.md). These denote private or visible and hidden or shown. D_A = (VS − VH) − (PS − PH). This is a matched-cost planning comparison under common sampling rules. It does not repeat M6a's paired source design. Do not equate the effect scales.

Use 16n total observers per design with n = 400, 1600, 6400. Each audience cell gets 4n. Every row uses fresh groups in each design. The timing reference is I. The audience reference uses target risks (35,35,35,45)% and 30% explicit abstention, remaining mass to other. Fix a meaningful reference shift of 60 percentage points in retention (C = .0048 under these gains) or ten points of audience interaction. These are planning choices. Include smaller effects and exact nulls.

| Row | Timing | Audience | Additional conditions |
| --- | --- | --- | --- |
| base | I | reference | Complete |
| half | J retention .50 in both panels | VS 40% | Complete |
| zero | N | VS 35% | Complete |
| mix | Equal independent mixture of I and A | Equal mixture of reference and zero | Complete |
| outage | I | reference | 25% of shown records instead use the hidden law |
| source | I | reference | Shared source |
| one | I | reference | 1% missing in every arm |
| three | I | reference | 3% missing in every arm |
| unequal | I | reference | 3% missing when shown, 1% hidden |
| joint | I | reference | Outage, shared source and unequal loss |

Integrate mixtures and display failures into the assigned probabilities before sampling. For shared sources use independent groups of 16 observers nested within each arm, each with one fair sign shifting target by ±3 points at the expense of other. No source spans arms. Loss is independent after assignment. Analyze all missing outcomes under arbitrary completion. Give population intervals under every row. For complete base laws derive the smallest common missing share admitting zero. Never use simulated latent responses to complete missing ballots.

**Planning decision.** Treat 25,600 as the assumed ceiling and 102,400 as a stress check. For each design require at the ceiling at least 80% positive calls in each of base, outage, source, one, unequal and joint, and at most 8% under zero. Use the same allowances as below. A refuted screen stops that candidate under these assumptions. A stated screen leaves feasibility open. Reproduction qualifies only for further review.

### Missing-response theorem

For four nonnegative retained disclosure effects a,b,c,d at most one with C = ab − cd > 0, assume disjoint arms and the same fraction m missing in each arm. An effect v ranges over [(1−m)v−m, (1−m)v+m]. Arbitrary independent completions give their Cartesian product. Write s = a+b+c+d and t = C/(C+s). For 0 ≤ m ≤ t the sharp minimum equals (1−m)((1−m)C−ms). Both lower endpoints for a,b are nonnegative on this range. For t ≤ m ≤ 1 the box contains a zero contrast. Prove the formula and the exact boundary in Lean with axiom guards. Use rational arithmetic to check all 16 corners at t, just below and just above (one millionth each side) for every positive panel and the positive M6e cases. Check all 21 old loss intervals. Use separate arm limits for unequal loss. No extrapolation of the common-loss formula beyond its domain.

## Frozen sampling and tests

Python 3.12, [pinned NumPy](../e2/requirements.txt). PCG64 SeedSequence [106660,stage,i,j], zero-based row and increasing budget indices. Stage 1 uses the eight Q2 worlds, stage 2 the ten timing rows, stage 3 the ten audience rows. Stage 2 preserves the stage 1 order restricted to E,L and T,J. Each stream has 4,096 trials. Use one vector call over all trials per draw in each arm. Express probabilities in millionths, dividing by 1,000,000 for binomial probabilities. For a shared arm draw the number of positive source groups as Binomial(arm size/16,.5). Use the positive then negative subpopulation. Otherwise use the whole arm. Within each subpopulation sample missing first, then target among retained, then insufficient among retained non-targets using its conditional probability (integer insufficient mass divided by integer non-target mass). Other is the residual. Call even on zero probabilities. Then stage 1 draws the three binary probes in order. Publish aggregate counts, trial digests, event counts, Monte Carlo standard errors and descriptive contrast estimates with uncertainty. Check by independent reconstruction. Seeds and groups are synthetic.

For an arm of size h let [p,q] be observed target over assigned and that plus missing over assigned. Use max x(1−x)/h over that interval plus 15(.03)²/h in shared rows. This adds the known variance contribution from shared signs as a conservative allowance. For disclosure effects subtract opposite endpoints, adding the two variances. For a product interval evaluate all corners. Subtract product intervals by opposite endpoints. Use first-order propagation for C, summing the four variance terms multiplied by the squared maximum absolute endpoint of the respective partner in the product. Sum variances for independent differences. Use unpooled Bernoulli variance for the probes. For clean data report the mean point estimate and mean normal half-width. With loss report mean completion endpoints and mean half-width. These are approximate sampling diagnostics, without a uniform coverage guarantee.

Call positive if the lower endpoint exceeds 1.96 standard errors with positive variance. Compare counts by clearing denominators. Gate each C on both neutral lower effects strictly above .02, both variances positive and both 1.96 half-widths at most .04. Gate differences on both panels. Record inadequate leverage in each panel and positive C before and after gating. Linear contrasts and D_A use no gate. All event rates use every trial. Report direction and uncertainty for the timing difference even when one panel alone is inconclusive.

Under 2,000 scored event means, the family bound 2 × 2000 exp(−2 × 4096 × .04²) is below .01. Allow ±.04 per rate and ±.08 per rate difference, with no rounding before decisions. Reproduce when the conservative bound meets the target, refute when the favorable bound strictly misses, leave stated otherwise. One refuted component refutes a conjunction. Exact claims require every listed check. Only a completed Lean proof with guards earns proved-in-lean. Investigate discrepancies and preserve first results. No post-run tuning.

## Predictions

### Q1

* L878. In E and L, I has C = .0048. A has .0048 early and zero late. Their full early laws agree.
* L879. At 400 per arm at least 95% of I trials lack late leverage.
* L880. At 1600 per arm late C detects I in at least 70% of trials.
* L881. At 6400 per arm late C detects I in at least 90% and is positive in at most 8% under A.
* L882. At 6400 per arm the direct early minus late test detects A in at least 85% and calls positive in at most 8% under I.
* L883. At 6400 per arm under A the late raw J minus R test calls positive in at least 15% of trials despite equal retention.
* L884. At 6400 per arm late C detects P in at least 80% and at least 90% of W trials lack late leverage.

### Q2

* L885. I and H agree on every response and probe. D matches I on E and L but differs on O and F. Only I and H match I across the complete experiment.
* L886. Only G has above-chance advance guesses. The no-load minus load recall gap is greatest under D. Reopening restores positive C in A and removes it in D.
* L887. At 1600 per arm the advance probe detects leakage in G in at least 90% and calls positive in at most 8% under A.
* L888. At 6400 per arm at least 60% of G trials give positive late C despite no commitment.
* L889. At 6400 per arm the reopening minus late test detects A and the late minus load test detects D in at least 85% each.
* L890. At 6400 per arm both I and H yield exactly their shared pair in at least 85% of trials and neither ever yields a singleton under its own label.
* L891. At 6400 per arm A and D each receive a unique correct label in at least 80% of trials.

### Q3

* L892. For nonnegative unit effects with C positive and common loss, the sharp lower contrast through t = C/(C+s) is (1-m)((1-m)C-ms), and zero is attainable exactly when m is at least t within the unit range.
* L893. The rational corner checks recover the boundary for every positive panel and the M6e positive cases, including 2/117, 1/126 and 1/321, and match all 21 M6e intervals.
* L894. The base audience threshold is 1/21. Three percent loss permits zero for timing and excludes it for the audience. Joint stress permits zero for timing.
* L895. At 6400 total observers the base audience test detects at least 90% and the base timing test detects at most 8%.
* L896. At 25600 total observers base timing detects at least 70% and the half-strength timing and mixture late detection rates differ by at most 10 percentage points in absolute value.
* L897. At 25600 total observers both designs call positive in at most 8% under zero and audience detection exceeds timing detection under shared sources by at least 20 percentage points.
* L898. At 102400 total observers one percent loss still permits at least 70% timing detection while three percent permits at most 8%.
* L899. At 102400 total observers the audience design detects the effect in at least 80% under joint stress and at least 90% under unequal loss.
* L900. The timing design clears every feasibility requirement at 25600 total observers.
* L901. The audience design clears every feasibility requirement at 25600 total observers.

In L890 the singleton impossibility is an exact comparison of duplicate candidate columns. In L896 use both signed differences against the upper limit. All timing detection predictions concern gated late C unless another contrast is named.
