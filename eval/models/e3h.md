# E3h · When the Object Disappears

**Who becomes the next target depends on whether a single accusation survives.** With the vote erased and the sought holding X withdrawn, adding sanctions to the same invitations changed the first unanimous target in **870 of 1,412** paired trials (61.61%). With the vote kept, only **one** pair switched under that comparison. Retaliation showed the opposite pattern against ordinary rivalry, with **8 switches with the vote erased and 112 with it kept**. The differences between vote contexts are descriptive. [Three exploratory follow-ups](#three-exploratory-follow-ups) trace who was accused, what the rivals still wanted and when prestige was measured.

**Remembering a rivalry over X rarely changed the victim.** After withdrawal and erasure, 61 paths generated proposals using X history. Keeping that history changed the target once and produced one extra agreement. The original holder was still much more likely to be selected when X remained available under ordinary rivalry (309 versus 81 cases).

[Five of sixteen registered predictions](#registered-decisions) passed. The [registration](https://github.com/weklund/mimetic-lab/blob/2ef57c9a08434d1bc87cf6e77394461a387ac9db/eval/models/e3h-design.md) fixed the mechanisms, controls, grid, thresholds and exclusions before implementation or trials. The [E3g follow-ups](e3g.md#who-switched-when-the-holding-effect-barely-changed) motivated the question. E3h uses fresh seeds.

## What changed?

Start after a single removal. Keep or erase the last competing vote. Independently retain X or withdraw it just before update +6. Withdrawal leaves X unheld. The original holder keeps the prestige bonus, and people can still copy a desire for X. Withdrawal prevents further ordinary contests and invitations over X. Earlier votes, pending sanctions and enduring pair histories can survive. Agreement before +6 counts in both conditions.

| Rule | How a proposal arises |
| --- | --- |
| A · Object-dependent rivalry | As in E3g R, a desirer and the distinct holder must both want the object and be within one prestige point. Require a current link to the holder as model or an earlier proposal in the same spell of shared desire. Each direction has a 10% chance. |
| B · Enduring rivalry | Add a memory of the pair and object after any ordinary proposal. Even after desire or possession ends, each direction has a 10% chance if the prestige gap is at most one and the pair is ineligible under A. Multiple objects give no extra chances. |
| C · Direct retaliation | Add a 50% chance to accuse each person who publicly named the speaker on the preceding ballot. This includes the last vote when kept. |
| D · Invitation and sanction | A teacher with a different, available desire invites a pupil to copy it with 25% probability. Acceptance is automatic. If the teacher still wants the object and the pupil now has at least as much prestige, that teacher has one 50% chance to accuse that pupil on the next update. |
| I · Invitation control | Use D's invitations and adoptions without sanctions. |
| K · History control | Use B and remove just the history over X at withdrawal. |

B, C and D each extend A separately across **all objects**. Invitations supplement the ordinary copying rule. A spontaneous adoption never triggers a sanction. Combine proposals by distinct target before mediation, H3 and decay. Proposals can disappear before publication. D and I share models and desires over their common observed updates. D here is a new rule. E3g D modeled reciprocal attention and desire retention.

## Sample and endpoints

Use possession and squared copying for 40 people on seeds 23000 through 26199. Of 3,200 starts, 6 missed the trigger by update 600, 987 reached exact agreement, 775 had an abstaining holdout and 1,432 had a competing accusation. In the last group 38 of 39 others named the same person. Remove that person once and repair the network. Apply [E3e selection](e3e-design.md) without a swap. Select the most sought eligible holding with at least three desirers, excluding the accuser and their target as holders. Twenty starts lacked X. None subsequently lacked Y or an eligible nonholder.

**All 1,412 usable seeds enter every test.** Four vote and availability combinations each have A, B, C, D and I. Two withdrawal combinations also have K. The 22 matched paths per seed share draws by original person and update. The total is 31,064 paths and 842,530 continuation updates. Each seed contributes one paired observation per test.

* A hit is the first agreement by +100 at which all 38 other survivors name the same person. **S** is one when both paths hit and the people differ. It is zero for the same person or any miss.
* **H** is one for a hit on the original X holder and zero otherwise. **Loss** is H with X retained minus H with X withdrawn under the same rule.
* **T** is the update of agreement or 101 on a miss. Changes in mean T combine timing and the incidence of agreement.

## Registered decisions

Use erasure and withdrawal except where the vote is marked kept or Loss compares availability. Switches must exceed the stated floor with an inclusive one-sided exact binomial upper tail at that floor. Signed differences must meet the mean margin including ties and the inclusive one-sided fair sign test excluding ties. Both require p ≤ 1/320. The minimum was 40 eligible seeds. Decisions use exact integer comparisons. Displayed values are rounded. The sign columns count seeds, with nonswitches in the zero column for S. The unit pp means percentage points.

| ID | Comparison | + | Zero | − | Observed | Required | p | Result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L66 | S(A,B) erased | 1 | 1,411 | 0 | 0.0708% | > 5% | 1.0000 | refuted |
| L67 | S(A,C) erased | 8 | 1,404 | 0 | 0.5666% | > 5% | 1.0000 | refuted |
| L68 | S(A,D) erased | 618 | 794 | 0 | 43.7677% | > 5% | 8.2212e-404 | reproduced |
| L69 | S(A,B) kept | 0 | 1,412 | 0 | 0.0000% | > 5% | 1 | refuted |
| L70 | S(A,C) kept | 112 | 1,300 | 0 | 7.9320% | > 5% | 0.0000017465 | reproduced |
| L71 | S(A,D) kept | 1 | 1,411 | 0 | 0.0708% | > 5% | 1.0000 | refuted |
| L72 | H(B) − H(A) | 1 | 1,411 | 0 | +0.0708 pp | ≥ 2 pp | 0.5 | refuted |
| L73 | H(A) − H(C) | 3 | 1,409 | 0 | +0.2125 pp | ≥ 2 pp | 0.125 | refuted |
| L74 | H(A) − H(D) | 31 | 1,325 | 56 | -1.7705 pp | ≥ 2 pp | 0.99749 | refuted |
| L75 | T(A) − T(B) | 5 | 1,392 | 15 | -0.0269 updates | ≥ 2 updates | 0.99409 | refuted |
| L76 | T(A) − T(C) | 50 | 961 | 401 | -2.4235 updates | ≥ 2 updates | 1.0000 | refuted |
| L77 | T(A) − T(D) | 1,008 | 255 | 149 | +39.8265 updates | ≥ 2 updates | 2.0199e-157 | reproduced |
| L78 | S(I,D) | 870 | 542 | 0 | 61.6147% | > 5% | 5.5052e-738 | reproduced |
| L79 | S(K,B) | 1 | 1,411 | 0 | 0.0708% | > 1% | 1.0000 | refuted |
| L80 | Loss A | 230 | 1,180 | 2 | +16.1473 pp | ≥ 5 pp | 3.9163e-66 | reproduced |
| L81 | Loss A − loss B | 1 | 1,411 | 0 | +0.0708 pp | ≥ 2 pp | 0.5 | refuted |

L68 and L70 cleared the switch floor in different contexts. L77 passed as mean T fell from 59.99 to 20.16 when D replaced A, with hits rising from 874 to 1,350. This gives no separate estimate of speed among paths that would always agree. L78 isolates sanctions given invitations. L80 measures a 16.15 point loss of holder selection under A after withdrawal. B reduced that loss by only 0.07 points (L81). None of the three directional forecasts for selection of the holder after withdrawal passed (L72 to L74).

## Reading a switch

On seed **23010** the original X holder was person 34 and X was object 0. With the vote erased, person 28 invited person 12 to copy a desire for object 9 at +1 under D. At +2 person 28 named person 12. The number naming 12 rose from 1 to 4, 13, 27, 35 and finally 38 at +7. With invitations alone, the first unanimous target was person 23 at +22, also the result under A. The same outcomes occurred when X stayed available. This illustrates a switch initiated before withdrawal and over another object.

Across all erased paths with withdrawal, I → D yielded 870 switches, 282 agreements on the same person, 11 lost hits, 198 gained hits and 51 joint misses. The 870 switches account for 75.52% of the 1,152 joint hits. The registered denominator includes the other 260 seeds. A → D yielded 618 switches. These comparisons cannot be added because their starting targets and hit sets differ. There were also 951 I → D switches with X retained. The large sanction contrast does not require withdrawal.

## All paired outcomes

Read left to right. Lost means only the left path reached agreement and gained means only the right did. The final column conditions on joint hits for diagnosis only. Each row sums to 1,412 before the percentage columns.

### Vote erased

| X | Rule | Same | Switch | Lost | Gained | Neither | Switch / all | Switch / joint |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| retain | A → B | 1,202 | 1 | 0 | 0 | 209 | 0.07% | 0.08% |
| retain | A → C | 1,164 | 12 | 27 | 5 | 204 | 0.85% | 1.02% |
| retain | A → D | 312 | 881 | 10 | 205 | 4 | 62.39% | 73.85% |
| retain | A → I | 758 | 392 | 53 | 155 | 54 | 27.76% | 34.09% |
| retain | I → D | 344 | 951 | 10 | 103 | 4 | 67.35% | 73.44% |
| withdraw | A → B | 873 | 1 | 0 | 2 | 536 | 0.07% | 0.11% |
| withdraw | A → C | 844 | 8 | 22 | 2 | 536 | 0.57% | 0.94% |
| withdraw | A → D | 248 | 618 | 8 | 484 | 54 | 43.77% | 71.36% |
| withdraw | A → I | 556 | 284 | 34 | 323 | 215 | 20.11% | 33.81% |
| withdraw | I → D | 282 | 870 | 11 | 198 | 51 | 61.61% | 75.52% |
| withdraw | K → B | 874 | 1 | 0 | 1 | 536 | 0.07% | 0.11% |
| retain → withdraw | A | 752 | 118 | 333 | 4 | 205 | 8.36% | 13.56% |
| retain → withdraw | B | 754 | 118 | 331 | 4 | 205 | 8.36% | 13.53% |
| retain → withdraw | C | 742 | 106 | 333 | 6 | 225 | 7.51% | 12.50% |
| retain → withdraw | D | 1,243 | 107 | 48 | 0 | 14 | 7.58% | 7.93% |
| retain → withdraw | I | 824 | 301 | 180 | 38 | 69 | 21.32% | 26.76% |

### Vote kept

| X | Rule | Same | Switch | Lost | Gained | Neither | Switch / all | Switch / joint |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| retain | A → B | 1,410 | 0 | 0 | 0 | 2 | 0.00% | 0.00% |
| retain | A → C | 1,257 | 112 | 41 | 2 | 0 | 7.93% | 8.18% |
| retain | A → D | 1,407 | 1 | 2 | 0 | 2 | 0.07% | 0.07% |
| retain | A → I | 1,410 | 0 | 0 | 0 | 2 | 0.00% | 0.00% |
| retain | I → D | 1,407 | 1 | 2 | 0 | 2 | 0.07% | 0.07% |
| withdraw | A → B | 1,409 | 0 | 0 | 1 | 2 | 0.00% | 0.00% |
| withdraw | A → C | 1,257 | 112 | 40 | 2 | 1 | 7.93% | 8.18% |
| withdraw | A → D | 1,407 | 1 | 1 | 0 | 3 | 0.07% | 0.07% |
| withdraw | A → I | 1,409 | 0 | 0 | 0 | 3 | 0.00% | 0.00% |
| withdraw | I → D | 1,407 | 1 | 1 | 0 | 3 | 0.07% | 0.07% |
| withdraw | K → B | 1,409 | 0 | 0 | 1 | 2 | 0.00% | 0.00% |
| retain → withdraw | A | 1,409 | 0 | 1 | 0 | 2 | 0.00% | 0.00% |
| retain → withdraw | B | 1,410 | 0 | 0 | 0 | 2 | 0.00% | 0.00% |
| retain → withdraw | C | 1,371 | 0 | 0 | 0 | 41 | 0.00% | 0.00% |
| retain → withdraw | D | 1,408 | 0 | 0 | 0 | 4 | 0.00% | 0.00% |
| retain → withdraw | I | 1,409 | 0 | 1 | 0 | 2 | 0.00% | 0.00% |

## Agreement, holder selection and waiting

| Vote | X | Rule | Hit | Miss | Holder | Holder / all | Mean T |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| keep | retain | A | 1,410 | 2 | 2 | 0.14% | 6.30 |
| keep | retain | B | 1,410 | 2 | 2 | 0.14% | 6.30 |
| keep | retain | C | 1,371 | 41 | 1 | 0.07% | 21.05 |
| keep | retain | D | 1,408 | 4 | 1 | 0.07% | 7.41 |
| keep | retain | I | 1,410 | 2 | 2 | 0.14% | 6.34 |
| keep | withdraw | A | 1,409 | 3 | 1 | 0.07% | 6.35 |
| keep | withdraw | B | 1,410 | 2 | 2 | 0.14% | 6.31 |
| keep | withdraw | C | 1,371 | 41 | 1 | 0.07% | 21.03 |
| keep | withdraw | D | 1,408 | 4 | 1 | 0.07% | 7.41 |
| keep | withdraw | I | 1,409 | 3 | 1 | 0.07% | 6.39 |
| keep | withdraw | K | 1,409 | 3 | 1 | 0.07% | 6.35 |
| erase | retain | A | 1,203 | 209 | 309 | 21.88% | 43.26 |
| erase | retain | B | 1,203 | 209 | 309 | 21.88% | 43.33 |
| erase | retain | C | 1,181 | 231 | 302 | 21.39% | 46.72 |
| erase | retain | D | 1,398 | 14 | 133 | 9.42% | 17.69 |
| erase | retain | I | 1,305 | 107 | 319 | 22.59% | 36.90 |
| erase | withdraw | A | 874 | 538 | 81 | 5.74% | 59.99 |
| erase | withdraw | B | 876 | 536 | 82 | 5.81% | 60.02 |
| erase | withdraw | C | 854 | 558 | 78 | 5.52% | 62.41 |
| erase | withdraw | D | 1,350 | 62 | 106 | 7.51% | 20.16 |
| erase | withdraw | I | 1,163 | 249 | 96 | 6.80% | 47.33 |
| erase | withdraw | K | 875 | 537 | 81 | 5.74% | 60.00 |

## Raw events

Each nonzero cell gives total events followed by the number of paths with at least one in parentheses. History counts additional directed proposals from remembered pairs. X after is the subset whose history includes X after withdrawal. Threat counts qualifying adoptions, including in I where no sanction follows. Sanction and retaliation count raw proposals before resolution. Paths stop at agreement, so rules can have unequal exposure even when they use identical invitation draws.

| Vote | X | Rule | Ordinary | History | X after | Retaliation | Invitation | Threat | Sanction |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| keep | retain | A | 724 (294) | 0 | 0 | 0 | 0 | 0 | 0 |
| keep | retain | B | 724 (294) | 106 (26) | 0 | 0 | 0 | 0 | 0 |
| keep | retain | C | 2,753 (572) | 0 | 0 | 501,025 (1,412) | 0 | 0 | 0 |
| keep | retain | D | 890 (352) | 0 | 0 | 0 | 18,883 (1,364) | 5,166 (1,258) | 2,222 (929) |
| keep | retain | I | 775 (315) | 0 | 0 | 0 | 16,883 (1,364) | 4,608 (1,258) | 0 |
| keep | withdraw | A | 544 (276) | 0 | 0 | 0 | 0 | 0 | 0 |
| keep | withdraw | B | 544 (276) | 182 (52) | 107 (36) | 0 | 0 | 0 | 0 |
| keep | withdraw | C | 1,371 (427) | 0 | 0 | 500,502 (1,412) | 0 | 0 | 0 |
| keep | withdraw | D | 688 (327) | 0 | 0 | 0 | 17,501 (1,363) | 4,784 (1,251) | 2,049 (919) |
| keep | withdraw | I | 611 (300) | 0 | 0 | 0 | 16,027 (1,363) | 4,374 (1,251) | 0 |
| keep | withdraw | K | 544 (276) | 75 (17) | 0 | 0 | 0 | 0 | 0 |
| erase | retain | A | 3,267 (1,249) | 0 | 0 | 0 | 0 | 0 | 0 |
| erase | retain | B | 3,278 (1,249) | 411 (110) | 0 | 0 | 0 | 0 | 0 |
| erase | retain | C | 3,984 (1,249) | 0 | 0 | 226,694 (1,242) | 0 | 0 | 0 |
| erase | retain | D | 2,266 (639) | 0 | 0 | 0 | 35,174 (1,373) | 9,642 (1,359) | 4,526 (1,286) |
| erase | retain | I | 3,498 (1,339) | 0 | 0 | 0 | 59,968 (1,373) | 16,463 (1,359) | 0 |
| erase | withdraw | A | 2,050 (915) | 0 | 0 | 0 | 0 | 0 | 0 |
| erase | withdraw | B | 2,049 (915) | 447 (137) | 149 (61) | 0 | 0 | 0 | 0 |
| erase | withdraw | C | 2,349 (915) | 0 | 0 | 156,384 (906) | 0 | 0 | 0 |
| erase | withdraw | D | 1,460 (498) | 0 | 0 | 0 | 30,094 (1,369) | 8,406 (1,349) | 3,982 (1,276) |
| erase | withdraw | I | 2,971 (1,207) | 0 | 0 | 0 | 54,245 (1,369) | 15,232 (1,349) | 0 |
| erase | withdraw | K | 2,052 (915) | 300 (82) | 0 | 0 | 0 | 0 | 0 |

## Three exploratory follow-ups

These analyses use the same 1,412 seeds after seeing the registered results. Each switch compares **two possible first targets** on matched paths. The experiment stops at first unanimity, so it cannot show successive victims in one continuing crisis. The [replay script](../e3h/followup.py) checks the archived ballots and proposal counts. The following subsets are descriptive and leave all 16 decisions unchanged.

### Who became the target after retaliation?

With the competing vote kept and X withdrawn, let h be the surviving accuser and w the person h named. Compare ordinary rivalry (A) with direct retaliation (C). Of **112 switches**, **105 (93.75%)** went from w under A to h under C. In every one of these 105 cases, w both proposed and publicly returned the accusation against h at +1. The other seven switches ended on someone outside that pair.

C gives each target one chance per accuser to reply on the next update. A reply can prompt another reply and the group can copy accusations. There is no rule for allies taking vengeance on someone's behalf or directing vengeance indiscriminately at bystanders. Girard discusses the former in David Cayley's [*The Scapegoat*](https://www.youtube.com/watch?v=wTdvSnj5LBk) (CBC, 2001). Johnathan Bi discusses the spread and redirection of vengeance in [Lecture IV on the scapegoat mechanism](https://www.johnathanbi.com/p/lecture-iv-the-scapegoat-mechanism-4f7). The 105 cases describe a reversal within a pair. They do not estimate how often an arbitrary accuser will be punished.

### Did the rivals still want X?

With the vote erased, compare B with K, which drops only the history over X at withdrawal. Withdrawal disables ordinary contests over X by design. B still allows a remembered pair to propose accusations even when neither wants X. The prestige restriction stays in force. The table counts each directed proposal from a pair with X in its history, using both people's desires immediately before that update.

| People in the pair still wanting X | Raw proposals after withdrawal |
| --- | ---: |
| Both | 128 |
| One | 14 |
| Neither | 7 |
| Total | 149 |

These proposals appeared in **61 paths**. Ten included a proposal after shared desire for X had ended. Only three included one while neither person wanted X. In 29 of the 61 paths the public ballot history differed from K. In 59 the two paths reached agreement on the same person. One path gained agreement and one switched people. On the sole switch, both rivals still wanted X at every proposal from X history after withdrawal.

Cayley describes the rival becoming more compelling than the original object. B imposes a memory of the pair. It never measures attraction to the rival. There are very few observations of proposals once both have lost interest in X, so the failure of L79 tells us little about that account of self-sustaining rivalry.

### Did the pupil already match the teacher?

With the vote erased and X withdrawn, compare identical invitations without sanctions (I) and with them (D). Of **870 switches**, the eventual D target received a raw sanction proposal in **868**. For each of those pupils, take the first update with such a proposal against them. Measure prestige just **before the invitation** one update earlier. In **753 of 868 cases (86.75%)** the pupil already matched or exceeded the prestige of every teacher making that first proposal. The rule uses standing after adoption, with no requirement that copying increased it. A raw proposal can be displaced before the public ballot.

In **641 of the 870 switches**, the I and D ballots first differed by +5, before X was withdrawn. The final agreement could still come later. Sanctions apply to all objects, and this contrast cannot attribute the switch to withdrawal.

The registered shorthand *double bind* refers here to invitation followed by possible sanction from the same teacher. Girard describes simultaneous contradictory demands in his conversation with Cayley. D forces adoption and allows a later accusation. It supplies no simultaneous prohibition, no choice for the pupil and no measure of improved skill.

## Scope and reproduction

These are simulated choices after a selected crisis. The experiment fixes the rivalry and copying rules, the five-update delay, prestige as a proxy for threat and the teacher's response. D imposes encouragement followed by possible punishment for successful imitation. It establishes no psychological double bind. A switch measures sensitivity to the specified rule under matched draws. It says nothing about guilt or empirical prevalence. G3, G4 and G5 remain open.

Use Python 3.12 from the repository root.

```sh
python -m pip install -r eval/e2/requirements.txt
python -m eval.e3h
python -m eval.e3h --replay
python -m eval.e3h.followup
python -m eval.e3h --case 40 possession_2 23010
python -m unittest eval.e3h.test_e3h -v
```

The [simulator](../e3h/model.py) records entry, repairs, selection, ballots and event counts in the [archive](../e3h/trials.jsonl.gz). The [scorer](../e3h/score.py) reconstructs the [ledger](../e3h/outcomes.csv) and [results](../e3h/results.json). The [archive checks](../paired_archive.py) verify the digest and contents. Replay regenerates every trajectory. Only `--write` replaces the evidence after replay. See the [tests](../e3h/test_e3h.py) for the baseline, controls and timing.

IDs start at zero. A vacant slot or abstention uses −1. The ledger names paths by vote, availability and rule. The original holder is `a`. Blank target and hit fields on a run path mean a miss. Claim columns give per-seed switch indicators, differences in updates or unscaled differences of indicators.
