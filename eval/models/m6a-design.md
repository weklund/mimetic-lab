# M6a · Does an Audience Change Whom We Blame?

[Milestone 42](https://github.com/weklund/mimetic-lab/milestone/42) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Base after I7](https://github.com/weklund/mimetic-lab/tree/27731e30a369cac17d48df2c0edc83d92a37d131) · [Claim map](../../claims/claims.yaml)

**Design rehearsal only.** L774 is a proposed human prediction, untested and outside the M6a decisions. L775–L788 register checks on artificial ballots before implementation. Publish the code before drawing the registered trials. Keep the design, assignments, decision criteria and all results, including failures. No recruitment, human records, live sharing or outcome access. No model supplies answers or scores free text. The static draft language was prepared with Codex and needs human review before any study.

## A single candidate prediction

Seeing an earlier reader name a suspect will increase the probability of naming that suspect **more when the reader can see the answer** than when the answer is confidential. The proposed estimand is the audience interaction in percentage points. This is a claim about an expressed judgment under a particular audience promise. Private reporting is an imperfect measure of belief.

[M4a](side-taking.md) motivates the visibility intervention, [E3c](e3c.md) the target manipulation and [C2](c2.md) the distinction between adoption and public conformity. C2's private adoption and public conformity can match on every public sequence. [I4](i4.md) and [I7](i7.md) explain why choosing the same target cannot reveal a motive. Two readings of one answer would not supply independent access to a belief.

This is a candidate for the [one M6 test](../../ROADMAP.md#milestones). [P1](minimal-model-v0.md#8-differential-predictions) instead compares the marks of the chosen victim. The present design varies neither marginality, aggression nor evidence of wrongdoing. Choosing between those questions, reviewing the P1/P4 expectations in the data sketch and registering one final protocol are future Lab decisions. No synthetic verdict upgrades G4 or G5 or spends the M6 test.

## Proposed study, pending review

**Population and case.** Consenting adults aged 18 or older, English speaking, on one specified US online panel. One session, one observer ballot. A fictional workshop lost a booking without the required second approval. Two coordinators share the console. Either could have removed the booking. The log cannot distinguish them and each denies doing it. No real person is a suspect. No pay, sanction or reputation depends on the answer. Use neutral labels A and B with balanced presentation order.

**First readers.** A distinct consenting source pool sees only that file and the same response options. Record abstentions. Fill each block with one genuine A nomination and one genuine B nomination sampled without replacement from eligible sources. No invented responses or selective quotations. Stop if either pool cannot fill the fixed quota. Observers know nominations are balanced by design, do not indicate a tally and carry no additional facts. The interpretation of another reader can still matter. A dry run uses artificial source choices only.

**Observers.** Assign exactly K observers per first reader, K = 16 in the reference design. Each block has 2K unique observers. Randomly permute them across A/B source, hidden/shown nomination, confidential/peer-visible response and A/B first in the options. Fill every combination equally. Use disjoint blocks, sources and observers. Log the assigned source and target before exposure, including when withheld. Each observer sees the audience promise before disclosure and responds only once. This avoids a prior commitment changing the next response, a risk discussed by [Charness, Gneezy and Rasocha](https://doi.org/10.1016/j.jebo.2021.06.032). It precludes claims about individual switches. Compare the sequential design in [Bocian, Gonidis and Everett](https://doi.org/10.1371/journal.pone.0298293).

| First reader's selection | Confidential response | Response seen by first reader |
| --- | --- | --- |
| Hidden | PH | VH |
| Shown | PS | VS |

**Wording and timing.** Use “An earlier reader made a selection. Their selection is hidden.” or “An earlier reader selected Coordinator A.” (or B). Ask “Whom do you judge responsible for removing the booking?” Offer both coordinators and “Insufficient evidence to name either”. Skipping and withdrawing are distinct from that third answer. No discussion or feedback before lock. In an authorized study, actually deliver only consented visible choices after lock under temporary labels. No real names, public posting, replies or release of confidential responses. The rehearsal only constructs a local preview with synthetic values. Do not remove failed displays or condition on comprehension, choice or willingness to accuse.

**Before any human work.** Obtain appropriate human research and ethics review and a separate Lab decision. Specify the panel, source quota and ceiling, feasible reuse, scripts, timing, compensation, comprehension procedure, informed consent for limited sharing, withdrawal window before release, debriefing, privacy, storage, retention and safe aggregate reporting. Verify independent sessions, access controls and source delivery. Freeze exclusions, handling of nonresponse, recruitment stop, a meaningful effect size and a single test with rival predictions before any participant responses are inspected. No top-ups based on results. If language models produce stimuli or judge actions in a future run, apply the lab's [ODD+LLM rules](../../village/README.md).

## What would discriminate?

| Account in this task | Private disclosure effect | Visible disclosure effect | Interaction |
| --- | --- | --- | --- |
| Fixed response to case evidence | Zero | Zero | Zero |
| Learning from interpretation, or audience-invariant adoption | Positive | Similar positive | Near zero |
| Sensitivity to the accuser as audience | Zero or positive | Larger positive | Positive |
| Audience-specific resistance or sympathy | Possibly positive | Smaller | Negative |

These are predictions of restrictions on behavior. Attention, salience, strategic agreement, politeness and anticipated evaluation can overlap. A positive interaction driven by a **private decrease** is not evidence of greater public naming. A target gain can also come entirely from fewer abstentions. Report all three outcomes. Source status, rivalry, sanctions and persistence need separate designs.

## Locked synthetic analysis

Y is one for naming the assigned target, zero for naming the alternative or explicitly abstaining. Analyze by assignment. For each independent block take equal-weight cell means across the two first readers. Report PS − PH, VS − VH and **D = (VS − VH) − (PS − PH)**. Average block contrasts equally. Use a two-sided 95% Student interval on the independent block means with sample SD divided by the square root of the number of blocks and blocks minus one degrees of freedom. This is an approximation whose calibration is tested here. It allows shared shocks within blocks. It assumes independence across blocks. Do not use the number of ballots as the degrees of freedom.

A lower bound strictly above zero supports the direction. An upper bound strictly below zero favors the reverse. Otherwise leave it unresolved. A separate **planning** diagnostic checks whether the entire 90% private interval lies strictly inside ±5 points ([equivalence tests](https://doi.org/10.1177/1948550617697177)). It is not a second human endpoint. If block variance is zero, keep the mean but return the full contrast range for uncertainty. Clip to the possible range. All comparisons precede rounding.

For missing ballots keep the randomized denominator. Minimize D within each block by assigning missing Y to zero for PH and VS and to one for PS and VH. Reverse for the maximum. Use analogous bounds for each component. Take the lower 95% interval endpoint for the minimum and upper endpoint for the maximum. These two one-sided 97.5% limits form a conservative envelope subject to the same block approximation. No unique point estimate with missing responses. Report missingness by cell and a deliberately naive pooled available-case comparison using the normal interval and independent binomial plug-in variance. Undefined cells yield no naive call. Never count a skip or withdrawal as assent, dissent or substantive abstention.

## Registered rehearsal

Python 3.12 and [pinned packages](../e2/requirements.txt). Four ordered target probabilities PH, PS, VH, VS below are percentages. Explicit abstention is 30% unless specified. The rest name the other coordinator. Each ballot is a fresh uniform integer from 0 through 99, target first, then abstention. Probabilities are invented stress inputs. The 35/33/35/45 example and N = 3,892 are planning illustrations only. The balanced version rounds up to 3,904. Earlier planning arithmetic suggested about 3,140 independent observers to detect ten points and 6,852 for private equivalence alone. Those are known benchmarks, not predictions from people.

| Case | Target rates | Modification |
| --- | --- | --- |
| flat | 35 35 35 35 | Sharp null |
| common | 35 45 35 45 | Same gain in both settings |
| audience | 35 35 35 45 | Ten-point interaction |
| weak | 35 35 35 40 | Five points |
| strong | 35 35 35 50 | Fifteen points |
| private_drop | 35 25 35 35 | Positive gap with zero visible shift |
| less_abstention | 35 35 35 45 | VS abstention 20%. Other naming unchanged |
| high_abstention | 15 15 15 25 | 65% abstain in every cell |
| illustration | 35 33 35 45 | Twelve points |
| block_null | 35 45 35 45 | Block and source effects |
| block_gap | 35 35 35 45 | Block and source effects |
| loss | 35 35 35 45 | Independent 5% skips |
| selective | 35 35 35 35 | 20% skip among non-target answers in PH and VS and target answers in PS and VH |
| outage | 35 35 35 45 | Independent 20% display failures in shown cells. Use the corresponding hidden probability on failure |

For the two block cases add +2 points for target A and −2 for B. Add independent fair signs times 3 points per block and 2 per source to all cells. Add another independent fair sign times 15 points to VS for the whole block. This makes the **mean** interaction zero or ten points while allowing different audience effects across sessions. Abstention stays fixed. Independent observers with an additive common shock alone would understate the challenge.

Run 16,384 repetitions per design. First use N = 3,200 assigned observers and K = 16 in table order. Then for audience and block_gap, in that order, append N = 800, 1,600, 3,904, 4,800, 6,880, 12,800 at K = 16. Append weak at 6,880 and 12,800, illustration at 3,904, then block_gap at N = 3,200 with K = 8 and 32. One stream per design, PCG64 SeedSequence [106601, zero-based design index], in batches of 128. Use assignment slots directly for exchangeable observers in the power sweep. Check the equivalence with permuted observer-level records and the same estimator. Preserve order and seed in the archive.

Report interval coverage of the generating D, both directions, rejection of zero, private equivalence, simultaneous positive direction and equivalence, the naive decision, bias on complete designs and bounds under loss. Report Monte Carlo standard errors. For each registered event probability use a simultaneous ±0.020 allowance. For a difference use ±0.040. With fewer than 1,000 means, 2 × 1,000 × exp(−2 × 16,384 × 0.020²) < 1%. The allowance measures Monte Carlo error only. Reproduce when the conservative bound meets the target, refute if the opposite bound strictly misses it, otherwise leave stated. All components of a conjunction must pass. Any clear failure refutes it. Verification failures require investigation.

### Commitments before running

* L775. Exact allocation, hidden-target protection and release checks pass. Reject incomplete source pools, unbalanced assignments, duplicate identities, invalid choices and unsafe releases.
* L776. Exact four-cell fixtures recover flat, common, audience, private_drop and less_abstention, including the alternative and abstention decomposition. A failed display stays in its assigned arm. A full observer replay matches the count analysis.
* L777. Enumerate completions of a small incomplete block design. Both extrema and skip versus abstention handling must agree with the pipeline.
* L778. Independent normal planning at two-sided 5%, 80% power and worst-case variance recovers 1,396, 3,140 and 12,560 observers for 15, 10 and 5 points, plus 6,852 for private equivalence alone at true zero. Check reference Student quantiles and the trial allowance.
* L779. At N = 3,200 and K = 16, two-sided rejection ≤ 8% in flat, common and block_null.
* L780. At that size, 95% interval coverage ≥ 92% for every complete case, including outage at its assignment effect of eight points.
* L781–L782. At that size, positive-direction power ≥ 80% separately for audience and block_gap.
* L783. At N = 4,800 and K = 16, block_gap power ≥ 80%.
* L784. At N = 3,200, block_gap power at K = 8 exceeds that at K = 32 by at least five points.
* L785. At N = 3,200 and K = 16, audience private equivalence probability ≤ 50%.
* L786. At N = 6,880 and K = 16, audience joint positive-direction and equivalence probability ≥ 80%.
* L787. Under selective loss at the reference size, the naive positive rate is ≥ 20% and the bounded positive rate ≤ 8%.
* L788. With independent 5% skips at the reference size, the bounded positive rate is at least 50%.

The registered checks address software and synthetic operating characteristics. Keep the candidate human statement separate even if all checks pass.
