# M6k · Independent Verification of Identity

[Preregistration](m6k-design.md) · [Decisions](../m6k/verdicts.csv) · [Replay](../m6k/README.md) · [Milestone 52](https://github.com/weklund/mimetic-lab/milestone/52) · [Behavioral evidence](https://github.com/weklund/mimetic-lab/issues/67)

Imagine two records bearing the same name. In the first, the marker is absent. In the second, it is present. A second source confirms both dated observations. **We still do not know whether the same person changed.** For that we need information about identity. Meanwhile the contribution of these two appearances to the score is already known.

That distinction qualifies the closing suggestion in [M6j](m6j.md#consequence-for-a-behavioral-study). A dated observation that supplies only the marker cannot separate a false link from a real change when both explanations predict the same flags. A document that also verifies who was there supplies both kinds of evidence.

All twelve preregistered predictions reproduced on this finite grid. We counted **28,224 distinct artificial records** across two disclosure modes. The findings concern measurement under a specified reporting model. They do not explain why anyone was selected.

## What an analyst can learn

Each of two events has a selected person and one or two eligible alternatives. The score measures how much more often the selection carries a binary marker than the eligible group, using fixed event weights. Selected people count in their event denominators. Repeated appearances count separately. An analyst sees the reported links, some alternative flags, both selections and sometimes an accurate total of marked alternative appearances. A report may be clean (N), contain one false link (F), omit one true link (M) or correctly link someone whose flag changed (C). These are the four possible diagnoses.

One identity check asks whether a pair of appearances in different events belong to the same person. One dated check supplies the pre-selection marker at one hidden appearance. Each costs one answer. The main comparison assumes exact answers. A guarantee must hold on **every possible branch** given the initial observations.

| Approach | Diagnosis | Exact score and sign |
| --- | --- | --- |
| Independent identifiers | Exposes any false or missing link. Can leave a clean record and a change indistinguishable. | Sometimes resolves a particular case. Never guarantees a previously ambiguous score or sign. |
| Dated markers | Can exclude a particular explanation. Never guarantees a previously ambiguous diagnosis on this grid. | Always sufficient. At most four checks without a total and two with a total. |
| Both sources | Resolves all diagnoses. 4,020 records without a total and 1,968 with a total required access to both. | Recovers both diagnosis and score in every record. The worst adaptive budgets were eight checks without a total and five with one. |

### What follows from the assumptions?

Several results check that the implementation respects the model. Clean reports and changes already cover every flag vector with at most one discordant reported link. Deleting one equality can release at most one disagreement and adding a stable equality introduces none (L942). A discordant false link and its change counterpart share all flags and differ only on that identity by construction (L943). Complete identity answers reveal the true matching (L944), complete dated flags fix the score (L946), and together they determine both targets (L948). An adaptive policy can always follow a fixed plan (L950).

The enumeration measures how many checks are necessary, where adapting strictly saves checks, how often both sources are indispensable on this grid and which errors survive verification.

### Why identity helps on some branches

Every feasible flag vector remains possible when the verified matching equals the report. With no disagreement, the report can be clean. With one disagreement, the marker can have changed. A false link can only release one equality. A missed stable link can only add one. So the answer “all reported identities are correct and complete” preserves the entire initial range of possible scores, including any gaps. This explains why identity alone cannot guarantee a new score or sign.

Yet take an empty report, one alternative per event, equally weighted events, clear selections and a clear second alternative. The unknown first flag gives scores −1/4 and 0. If an identifier reveals a missed link, the model requires stability on it, so the first flag must also be clear. The score is then 0. That inference relies on excluding a simultaneous missed link and change.

### Why a date can settle the score and leave the diagnosis open

Across all 10,848 discordant false matches in each mode, the changed-marker counterpart agreed on every dated answer. The two worlds differed on exactly one identity bit. Once the flags display the discrepancy, checking that pair settles which occurred. With hidden flags the analyst may first have to locate it.

If every reported link agrees, any one reported link could still be false by coincidence. Even with an empty report, two equal flags can belong to distinct people or a missed link. Unequal flags in the one-alternative example do rule out a missed stable link. The possibility of equal flags prevents a guarantee before the answers arrive.

For the score, each hidden flag in a positive-weight event can matter. Without flags or a total the all-clear vector and any single flip are feasible with the report correct. Along that all-clear branch a policy must check every positive-weight position to determine the exact score. This also explains the zero-weight control.

## How much verification is enough?

A fixed plan chooses its checks once it sees the initial evidence. An adaptive plan may choose the next check after seeing each answer. We minimize the number in the worst case for each starting record separately. A strict saving means a smaller worst-case budget on that same record.

| Initial disclosure | Records | Largest fixed → adaptive budget for diagnosis | Largest fixed → adaptive budget for diagnosis and score | Records saving checks for diagnosis | Records saving checks for both |
| --- | --- | --- | --- | --- | --- |
| Flags alone | 8,868 | 6 → 6 | 8 → 8 | 0 | 304 |
| Flags and total | 19,356 | 4 → 4 | 6 → 5 | 192 | 696 |

The 304 and 696 joint savings count 1,000 starting records with a lower worst-case budget. Each record counts once, with no weighting by the probability of possible answers.

**Why eight?** Start with two alternatives per event, no reported links, no visible flags, no total and positive weights. Follow the branch with every flag clear and all four pairs distinct. Each unchecked pair could hide one missed link. Each unchecked flag could move the score. This forces four identity and four dated checks. For diagnosis alone a complete two-link report with all flags hidden can force six checks. Along its clean, all-clear branch either link could be false and any of four flags might reveal a change.

**A two-check plan that beats three fixed checks.** In the [joint witness](../m6k/witnesses.json), the first event has one alternative with unknown flag. The second has two with flags 0 and 1. There are no reported links. Both selections are clear and the weights are equal.

1. Check the missing flag. If it is 0 the score is −1/6. If it is 1 the score is −5/12.
2. Check identity against the second-event alternative with that same flag. A match means a missed link. A mismatch means a clean report.

A fixed plan needs the flag for the score and both possible pairs for the diagnosis. Adaptive choice saves one check here. The exact score alone never benefited from branching. The sign alone benefited on 12 records without a total.

**A three-check diagnosis.** In the other [policy witness](../m6k/witnesses.json), the report is empty, the two pairs of alternatives are indexed (0,1) and (2,3), position 3 is clear and the marked total is two. First read position 0. If clear, only pairs (0,3) and (1,2) can match. If marked, only (0,2) and (1,3) can match. Check the relevant pairs until one matches or both fail. Each pair can be the sole missed link for some compatible flags, so a fixed plan needs all four identity checks.

## If one verification answer is wrong

We separately flipped each available answer once in a full audit of each compatible world. The starting disclosures stayed accurate. Trials weight records by the number of worlds and available checks. They measure sensitivity to particular errors. They do not estimate reliability in an archive.

With both sources and no total, exact trust produced **2,632 strict reversals in 319,296 trials**. In one example there is one alternative per event, no links, selected flags (0,1), alternative flags (1,0) and weights (1/3,2/3). The true score is +1/6. A wrong answer marking the second alternative makes the score −1/6 and leaves a feasible record. Allowing one error retains −1/6, 0 and +1/6.

An accurate total catches every single flipped marker when the other flags are known. That is an arithmetic check. It cannot validate identity. With both sources and the total, exact trust gave 254,208 contradictions and 65,088 feasible wrong diagnoses. There were zero wrong scores among feasible answers. An identity-only audit can still reverse the sign with a total because unmeasured flags can move between differently weighted events.

Allowing at most one wrong answer retained the truth in every trial by construction. The informative result is how much precision remains. For the combined audit, the cautious analyst still recovered the diagnosis and exact score in 127,880 trials without a total and 217,936 with a total, out of 319,296 each. One corrupt answer in a complete audit is a different experiment from stopping after an adaptive sequence.

## Coverage and integrity

The [registration](m6k-design.md#finite-population) defines the score, weights and record keys. We enumerated from the report and compared against [M6j](../m6j/model.py), which starts from truth. The three problem classes reproduced the prior world keys. Adding clean records left exactly the flag vectors permitted by at most one change. Every fixed cost was checked by both pairwise differences and direct answer groups. The adaptive recurrence was replayed and tested against a separate bounded-depth search on smaller rosters.

[Coverage](../m6k/coverage.csv) counts each observable record once. The worlds column counts compatible record and truth pairs, including every mask, selection and weight. Adding a total splits records while keeping the number of underlying cases fixed. Differences between row percentages would mix disclosure with this change in denominator.

| mode | records | worlds | N | F | M | C |
| --- | --- | --- | --- | --- | --- | --- |
| flags | 8868 | 57504 | 14112 | 21696 | 10848 | 10848 |
| total | 19356 | 57504 | 14112 | 21696 | 10848 | 10848 |

[Counterparts](../m6k/pairs.csv) are the same underlying pairs under both disclosures. Each mode expands the shared flags across every mask and selection setting. The final two columns count pairs agreeing on all dates and differing only on the disputed identity, respectively.

| mode | F | C | same_dates | one_id |
| --- | --- | --- | --- | --- |
| flags | 10848 | 10848 | 10848 | 10848 |
| total | 10848 | 10848 | 10848 | 10848 |

### Complete budget distributions

[Minimum costs](../m6k/budgets.csv) use I for identifiers, D for dated markers and B for both. Class means diagnosis and joint means diagnosis plus exact score. Sign treats zero as a distinct answer. Columns 0 through 8 count records requiring exactly that many checks. Never means no guarantee, even after all checks. Saved counts records with a strict adaptive saving.

| Mode | Menu | Target | Plan | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Never | Saved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| flags | I | class | fixed | 96 | 2628 | 1416 | 288 | 420 | 0 | 0 | 0 | 0 | 4020 | - |
| flags | I | class | adaptive | 96 | 2628 | 1416 | 288 | 420 | 0 | 0 | 0 | 0 | 4020 | 0 |
| flags | I | score | fixed | 2984 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5884 | - |
| flags | I | score | adaptive | 2984 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5884 | 0 |
| flags | I | sign | fixed | 5694 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3174 | - |
| flags | I | sign | adaptive | 5694 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3174 | 0 |
| flags | I | joint | fixed | 96 | 1824 | 600 | 32 | 56 | 0 | 0 | 0 | 0 | 6260 | - |
| flags | I | joint | adaptive | 96 | 1824 | 600 | 32 | 56 | 0 | 0 | 0 | 0 | 6260 | 0 |
| flags | D | class | fixed | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8772 | - |
| flags | D | class | adaptive | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8772 | 0 |
| flags | D | score | fixed | 2984 | 3460 | 1872 | 496 | 56 | 0 | 0 | 0 | 0 | 0 | - |
| flags | D | score | adaptive | 2984 | 3460 | 1872 | 496 | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| flags | D | sign | fixed | 5694 | 1610 | 1148 | 360 | 56 | 0 | 0 | 0 | 0 | 0 | - |
| flags | D | sign | adaptive | 5694 | 1610 | 1156 | 356 | 52 | 0 | 0 | 0 | 0 | 0 | 12 |
| flags | D | joint | fixed | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8772 | - |
| flags | D | joint | adaptive | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8772 | 0 |
| flags | B | class | fixed | 96 | 2628 | 2424 | 2268 | 1236 | 192 | 24 | 0 | 0 | 0 | - |
| flags | B | class | adaptive | 96 | 2628 | 2424 | 2268 | 1236 | 192 | 24 | 0 | 0 | 0 | 0 |
| flags | B | score | fixed | 2984 | 3460 | 1872 | 496 | 56 | 0 | 0 | 0 | 0 | 0 | - |
| flags | B | score | adaptive | 2984 | 3460 | 1872 | 496 | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| flags | B | sign | fixed | 5694 | 1610 | 1148 | 360 | 56 | 0 | 0 | 0 | 0 | 0 | - |
| flags | B | sign | adaptive | 5694 | 1610 | 1156 | 356 | 52 | 0 | 0 | 0 | 0 | 0 | 12 |
| flags | B | joint | fixed | 96 | 1824 | 2180 | 2000 | 1772 | 704 | 220 | 64 | 8 | 0 | - |
| flags | B | joint | adaptive | 96 | 1824 | 2220 | 2120 | 1716 | 640 | 180 | 64 | 8 | 0 | 304 |
| total | I | class | fixed | 492 | 10164 | 5928 | 96 | 708 | 0 | 0 | 0 | 0 | 1968 | - |
| total | I | class | adaptive | 492 | 10164 | 5928 | 96 | 708 | 0 | 0 | 0 | 0 | 1968 | 0 |
| total | I | score | fixed | 17220 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2136 | - |
| total | I | score | adaptive | 17220 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2136 | 0 |
| total | I | sign | fixed | 18498 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 858 | - |
| total | I | sign | adaptive | 18498 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 858 | 0 |
| total | I | joint | fixed | 484 | 9644 | 5592 | 32 | 556 | 0 | 0 | 0 | 0 | 3048 | - |
| total | I | joint | adaptive | 484 | 9644 | 5592 | 32 | 556 | 0 | 0 | 0 | 0 | 3048 | 0 |
| total | D | class | fixed | 492 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18864 | - |
| total | D | class | adaptive | 492 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18864 | 0 |
| total | D | score | fixed | 17220 | 1984 | 152 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| total | D | score | adaptive | 17220 | 1984 | 152 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| total | D | sign | fixed | 18498 | 786 | 72 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| total | D | sign | adaptive | 18498 | 786 | 72 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| total | D | joint | fixed | 484 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18864 | - |
| total | D | joint | adaptive | 484 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18864 | 0 |
| total | B | class | fixed | 492 | 10164 | 6984 | 960 | 756 | 0 | 0 | 0 | 0 | 0 | - |
| total | B | class | adaptive | 492 | 10164 | 6984 | 1152 | 564 | 0 | 0 | 0 | 0 | 0 | 192 |
| total | B | score | fixed | 17220 | 1984 | 152 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| total | B | score | adaptive | 17220 | 1984 | 152 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| total | B | sign | fixed | 18498 | 786 | 72 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| total | B | sign | adaptive | 18498 | 786 | 72 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| total | B | joint | fixed | 484 | 9652 | 6816 | 1232 | 988 | 160 | 24 | 0 | 0 | 0 | - |
| total | B | joint | adaptive | 484 | 9652 | 6880 | 1616 | 700 | 24 | 0 | 0 | 0 | 0 | 696 |

### Full audit errors

[One-error trials](../m6k/errors.csv) count contradictions under exact trust separately. A wrong class or score must be a feasible singleton for that target. A reversal requires every feasible score to be strictly opposite to the actual sign. These error columns can overlap. Lost counts actual worlds excluded under the cautious rule. The last three columns count singleton recoveries under that rule.

| Mode | Menu | Trials | Contradictions | Wrong class | Wrong score | Reversals | Lost | Class | Score | Joint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| flags | I | 209568 | 130008 | 60408 | 3944 | 246 | 0 | 88152 | 35200 | 21848 |
| flags | D | 109728 | 6144 | 2400 | 86320 | 3116 | 0 | 0 | 6456 | 0 |
| flags | B | 319296 | 167616 | 86784 | 72160 | 2632 | 0 | 133176 | 157016 | 127880 |
| total | I | 209568 | 139104 | 64416 | 1600 | 8 | 0 | 119616 | 169104 | 103312 |
| total | D | 109728 | 109728 | 0 | 0 | 0 | 0 | 528 | 82096 | 496 |
| total | B | 319296 | 254208 | 65088 | 0 | 0 | 0 | 235872 | 295632 | 217936 |

In the total D row, flipping any single dated flag changes the sum of the fully observed flags by one. Arithmetic forces all 109,728 contradictions. That row gives no evidence about identity.

### Registered decisions

Errors here count failed prediction checks, including absent required examples. They are separate from simulated mistakes. The [claim map](../../claims/claims.yaml) records the result of each [registered conjunction](m6k-design.md#registered-statements).

| claim | status | errors |
| --- | --- | --- |
| L942 | reproduced | 0 |
| L943 | reproduced | 0 |
| L944 | reproduced | 0 |
| L945 | reproduced | 0 |
| L946 | reproduced | 0 |
| L947 | reproduced | 0 |
| L948 | reproduced | 0 |
| L949 | reproduced | 0 |
| L950 | reproduced | 0 |
| L951 | reproduced | 0 |
| L952 | reproduced | 0 |
| L953 | reproduced | 0 |

## Three follow-up analyses after review

These [additional calculations](../m6k/followup.py) use the registered grid. We added them after seeing the results. They leave L942 through L953 unchanged. The pooled counts describe this grid only. The two modes share underlying cases, and disclosing a total can split one starting record into several.

### When can identity settle an uncertain score?

Of **8,020** records with several possible scores, **3,424 (42.7%)** have at least one set of identity answers that fixes the score. In all 8,020 records at least one other possible answer pattern leaves the score ambiguous. There are 4,344 favorable answer patterns across these records. For example, suppose no links were reported. One alternative has an unknown flag and both possible partners in the other event have clear flags. Confirming either match fixes the score, so that starting record contributes two favorable patterns and counts once. We assigned no probabilities to those answers.

The [record counts](../m6k/opportunities.csv) include all 12 selection and weight settings per evidence pattern. Favorable and guaranteed concern initially ambiguous scores. The last two columns concern diagnosis across all starting records.

| Mode | Records | Ambiguous scores | Favorable records | Favorable patterns | Guaranteed | Need both | Clean and change possible |
| --- | --- | --- | --- | --- | --- | --- | --- |
| flags | 8868 | 5884 | 2408 | 2808 | 0 | 4020 | 4020 |
| total | 19356 | 2136 | 1016 | 1536 | 0 | 1968 | 1968 |
| pooled | 28224 | 8020 | 3424 | 4344 | 0 | 5988 | 5988 |

### When are both sources indispensable?

**5,988 of 28,224 records (21.2%)** require both sources to guarantee the diagnosis. We checked the following criterion separately for every record. Both sources are necessary exactly when the initial evidence permits both a clean report and a genuine change.

* If the verified matching differs from the report, the difference identifies a false or missed link. If it agrees, only a clean report or a change can remain. So identity alone can fail only when both are possible.
* In that case the two explanations share the same identities. The change also has a false-link counterpart with identical dated flags. Each source used alone therefore leaves an ambiguous branch. Together they resolve it.

These 5,988 records represent 499 evidence patterns repeated under the 12 settings. The selected flags and weights affect the score but leave these diagnoses unchanged.

### How can a correct score accompany a wrong diagnosis?

Of **319,296** combined trials with an accurate total and one flipped answer, 254,208 contradicted the evidence. **All 65,088 remaining trials had the correct score and the wrong diagnosis.** Every undetected error was an identity answer. It changed which appearances belonged to the same person while preserving every flag in the score.

In the [joint breakdown](../m6k/joint_errors.csv), each trial falls in exactly one of the last five columns under exact trust. Without a total, a marker error could also affect the score alone or both conclusions together. A single mistaken marker can leave both targets intact when its event has zero weight and the diagnosis stays the same.

| Mode | Flipped answer | Trials | Contradiction | Neither wrong | Only diagnosis wrong | Only score wrong | Both wrong |
| --- | --- | --- | --- | --- | --- | --- | --- |
| flags | identity | 209568 | 144480 | 0 | 65088 | 0 | 0 |
| flags | marker | 109728 | 23136 | 10816 | 3616 | 54080 | 18080 |
| total | identity | 209568 | 144480 | 0 | 65088 | 0 | 0 |
| total | marker | 109728 | 109728 | 0 | 0 | 0 | 0 |

## Implications for evidence collection

For a future source audit, record the evidence linking appearances separately from the observation date and marker. Preserve the original report, the independently checked relationships, the unit of any total and contradictions. If the goal is a numerical comparison, establish marker values at the relevant times. If the claim is that a particular person changed, verify identity as well. The two-check example suggests measuring a missing flag before paying to check every candidate pair when the model excludes simultaneous errors.

These budgets depend on the small rosters, one isolated problem, accurate original disclosures, equal costs and access to external answers. Multiple changes, dependent errors, inaccessible checks and unequal costs remain open. Neither candidate source was opened. Both [M6g quarantines](../m6g/evidence.md#reading-boundary) stand. The link to Girard’s G5 is provisional motivation. The lab introduced linkage errors, marker changes and independent verification as measurement assumptions. Whether those assumptions capture anything in Girard’s account of victim selection remains an open source question. L774 remains stated and the single M6 empirical test remains unused.
