# M6k · Independent Verification of Identity

[Milestone 52](https://github.com/weklund/mimetic-lab/milestone/52) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67) · [M6j](m6j.md) · [Base after #111](https://github.com/weklund/mimetic-lab/tree/afeb5c5f480967cf8b4dc7f81966a577474839dd)

## Registration

Publish L942 through L953 as stated and this design before implementing or running the experiment. M6j showed that an apparent change can come from matching two different people. Which independent observation could settle the question? Separate the diagnosis from the numerical comparison that motivated it. Use only artificial records. Keep both [M6g quarantines](../m6g/evidence.md#reading-boundary), G5, L774 and the unused M6 empirical test intact. No new Lean or empirical claim.

## Three approaches

1. **Independent identity verification (I).** A separate identifier check tells whether two alternative appearances in different events belong to the same person. Allow every cross-event pair, including unreported links. Can this distinguish false and missed links from a real change? What does it buy for the score?
2. **Dated marker observation (D).** An independent record gives the binary flag of one still-hidden alternative at the time of that event, before selection. The check supplies no cross-event identifier. Can flags alone settle the diagnosis? How many must be observed to recover the comparison?
3. **Both (B).** Choose freely from both sources. Is either indispensable? How much verification is sufficient, and does adapting to answers help?

Independence here means an external measurement of the underlying fact, with no reuse of the report as confirmation. In the main comparison each answer is accurate and costs one unit. Equal cost makes the information comparison interpretable. It makes no prediction about money, effort or attainable accuracy in archives.

## Finite population

Use the [M6j records and score](m6j-design.md#records-and-score). Two ordered events each have one distinct selected person with known binary flag yᵢ and hᵢ other eligible appearances, hᵢ independently 1 or 2. Only those alternatives may be linked. Use all four ordered selection vectors and weights (1/2,1/2), (1/3,2/3), (1,0). For alternative flags x and event sums Xᵢ use exact values

    D(x) = Σᵢ wᵢ [yᵢ − (yᵢ + Xᵢ)/(1 + hᵢ)].

Use all partial one-to-one matchings across events as reported R and as truth H. Include empty matchings. For each R enumerate every (H,x) satisfying one of these mutually exclusive descriptions. A stable matching requires equal flags on every true link. No restriction applies to unlinked positions.

| Class | Relationship and flags |
| --- | --- |
| N, clean | H = R, stable |
| F, false link | H is R with exactly one link removed, stable |
| M, missed link | H is R with exactly one legal link added, stable |
| C, change | H = R with exactly one discordant link |

Include false links with agreeing flags. Never tell the analyst that an error occurred. Check the F, M and C world keys against M6j before masking. For the paired comparison specifically, start from the discordant F and C worlds. Pair by report, disputed edge, true flags, shape, mask, selections and weights. Cross-check against M6j's archived 10,848 pairs in each mode. Their disputed edge is available for evaluating the pair only. The main experiment has to discover any informative checks from the evidence.

Enumerate each alternative as hidden, observed zero or observed one. Use **flags** (this evidence alone) and **total** (also disclose the accurate sum of marked alternative appearances, including repeats, from zero through h₁ + h₂). Retain records with at least one compatible world. Check their projection against M6j's up-to-one-change reconstruction. A baseline record consists of shape, R, revealed flags including mask, optional total, y and weights. Count each such record once in each applicable menu and target, regardless of the number of compatible worlds. Report modes separately since adding a total can split a record. These grid counts have no assumed sampling distribution.

## Targets and budgets

Recover (a) class N/F/M/C, without requiring the edge, (b) exact score, (c) sign with negative, zero and positive distinct, and (d) joint class and exact score. A target is settled if it takes one value on a nonempty set of compatible worlds. A guarantee must work for **every** possible answer pattern from that record.

For a fixed plan minimize the size of a subset separating every pair of worlds with different targets. For adaptive choice start at the full compatible set. Stop at zero further cost if settled. Otherwise minimize over questions splitting the current set, charging one plus the larger remaining cost of the two answer groups. Use infinity when no plan succeeds. No repeated queries. A query constant in the current set cannot improve either minimum. Choose from the evidence and previous answers only. Verify fixed minima against direct answer groups and check adaptive costs by independent small cases and replay of the recurrence. Agreement of the two strategies on which targets are possible is mandatory.

Publish both histograms of minimum costs from zero through eight and an unresolved column, by mode, menu and target. Include counts of strict adaptive savings. The zero column contains targets already settled at baseline. Distinguish a favorable answer from a guarantee. For example, H = R remains possible for each permitted flag vector. Thus learning the matching might help on a particular branch without helping in the worst case. A full two-link report may require checking both links and four flags to exclude hidden changes. An empty report with four alternatives may require all four possible links and four flags for the joint target. Savings from branching are forecasts to test.

## One erroneous answer

Separately ask every available question in a menu once, including logically redundant checks. Exclude initially disclosed flags. For each baseline record, each compatible actual world and each available question, flip exactly that answer. Skip menus with no question. Count these labeled trials separately by mode and menu. Hold baseline evidence accurate. A trusting analyst retains worlds matching every answer. Report contradictions, feasible singleton wrong classes, feasible singleton wrong scores and strict sign reversals (all remaining scores strictly opposite to the actual score). A cautious analyst retains all worlds differing on at most one answer. Report truth losses and singleton class, score and joint recoveries. Check all three menus. These counts weight records with more worlds and questions more heavily. They do not estimate a field error rate. They test full audits only.

## Registered statements

* L942. The three problem classes reproduce the M6j worlds exactly. Including clean reports, the feasible flag vectors in every record equal the M6j family allowing at most one change.
* L943. Each discordant false match pairs uniquely with a change on the same reported edge. All dated answers agree and exactly one identity answer differs. With all flags known and one discordant reported edge, checking that edge alone settles the class.
* L944. Complete identity answers always identify a false or missed link when one exists. At least one record still admits a clean report and a change after every identity answer is known.
* L945. Whenever the baseline score or its sign is ambiguous, identity checks alone cannot guarantee recovery of that target. At least one particular identity answer pattern nevertheless resolves a previously ambiguous score.
* L946. Dated checks always suffice for the score and sign. Without a total or visible alternative flags, the minimum worst-case cost for the score equals the number of positive-weight alternative positions, even with both sources and adaptive choice.
* L947. For every nonempty reported matching, dates alone cannot guarantee the class. For some empty report, a dated answer pattern rules out an initially possible missed link.
* L948. Together the two sources always recover the class and score. Some records require access to both sources to guarantee the class alone.
* L949. Without a total, the largest minimum combined budgets are six answers for the class and eight for the joint target, under both fixed and adaptive choice.
* L950. Adaptive choice never costs more than a fixed set for any menu or target. For at least one record it strictly lowers the combined worst-case cost of the class.
* L951. For at least one record adaptive choice strictly lowers the combined worst-case cost of recovering both class and score.
* L952. With a full combined audit and one wrong answer, exact trust sometimes yields a feasible wrong class and sometimes a feasible score of strictly opposite sign.
* L953. Allowing at most one wrong answer always retains the actual world in the stress test. For some combined audit this protection leaves the class ambiguous and for some it leaves the score ambiguous.

## Decisions

Apply each statement to the entire specified grid, pooling existential checks over modes unless specified. Archive counts, first deterministic examples for existential tests and first counterexamples or missing witnesses for failures. Each complete conjunction earns `reproduced` only if all its parts hold. A counterexample or absent required witness after exhaustive search earns `refuted`. Incomplete work or a broken integrity check leaves affected statements `stated`. Preserve failed forecasts. Recompute the archives, report tables, statements and decisions offline. The study tests measurement under explicit assumptions. A resolved comparison cannot attribute motives or establish Girard's account of selection.
