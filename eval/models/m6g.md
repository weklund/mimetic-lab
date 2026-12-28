# M6g · Who Else Could Have Been Chosen?

[Milestone 48](https://github.com/weklund/mimetic-lab/milestone/48) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Preregistration](m6g-design.md) · [Evidence log](../m6g/evidence.md) · [Replay](../m6g/README.md)

**Keep the single M6 test available.** We found no documented setting on the registered shortlist that passes the requirements for testing victim selection (P1). The proposed audience experiment (L774) still fails the synthetic feasibility screen under combined stress. Both proposals have a specific path back to review.

**Why the alternatives matter.** Imagine two incidents with two eligible people each. One selected person has a conspicuous marker and the other does not. Exactly half the selected people have the marker. What should we compare that half with?

| Flags of the two unselected people | Share marked among all eligible people | Selected share minus eligible share |
| --- | ---: | ---: |
| Neither marked | 25% | +25 points |
| Only the first marked | 50% | 0 |
| Only the second marked | 50% | 0 |
| Both marked | 75% | −25 points |

Every row gives the same selected records. Changing only the missing comparison group reverses the sign. This [exact example, L906](../m6g/completions.csv), explains the problem with a list of victims. The equal event sizes make the pooled and event-weighted comparisons coincide here. In general the registered comparison weights events equally.

All figures in Q1 are mathematical properties of artificial rosters. The candidate review used documentation, with [two filtering incidents and quarantines](../m6g/evidence.md#reading-boundary). No candidate data files were opened. No empirical association or human outcome was estimated.

## Q1. When do the explanations disagree?

The arguments overlap. Girard allows a conspicuous insider to become vulnerable. A coercive leader may also have violated a rule and lost support. Observing that person's selection would give all four accounts a plausible story. A discriminating observation needs a disagreement specified before the group acts.

| Reading | Narrow prediction with equal exposure | What would count against this particular rule? |
| --- | --- | --- |
| [Girard, G5](../m6g/evidence.md#girard--g5) | V favors a conspicuous person whose vulnerability was independently recognizable beforehand. | Repeated selection of an unmarked rival when the marker and the rival cue diverge. |
| [Boehm](../m6g/evidence.md#boehm--o14) and [Wrangham](../m6g/evidence.md#wrangham--o14), O14 | D favors the person who previously tried to coerce others. | A noncoercive alternative consistently bears the sanction when the coercive actor was equally eligible. |
| [DeScioli and Kurzban, O13](../m6g/evidence.md#descioli-and-kurzban--o13) | W favors the person whose conduct breached a previously shared rule. | The group consistently selects another party despite independently established agreement about the breach. |
| Weak support benchmark | A favors the person with weak prior alliances. | The group consistently selects the better-supported alternative in otherwise comparable disputes. |

These are adverse patterns for simplified rules. Earlier prestige, later accusations and later isolation cannot stand in for coercion, independently judged conduct and prior alliances respectively. Each author supplies a reason to investigate a cue. The binary flags and probabilities are lab assumptions. This design does not test the origins of aggression, contagion, unanimity or the aftermath of expulsion.

### A disagreement a study could use

In a hypothetical group of three, one member is conspicuous, a second has intimidated peers and a third broke an agreed rule. Assume the cues do not overlap, exposure is equal, and alliance support is identical. Mix each registered choice rule equally with an uninformed uniform choice.

| Rule | Conspicuous member | Coercive member | Rule breaker |
| --- | ---: | ---: | ---: |
| V | 2/3 | 1/6 | 1/6 |
| D | 1/6 | 2/3 | 1/6 |
| W | 1/6 | 1/6 | 2/3 |
| A | 1/3 | 1/3 | 1/3 |

A single choice is possible under all four rules. Repeated independent opportunities with separately measured cues could distinguish these specified distributions. When V and A mark exactly the same people, they assign exactly the same probabilities, regardless of sample size. This equivalence also holds when their flagged sets differ but both imply uniform choice, such as all flagged versus none.

### All seven registered checks reproduced

The [enumeration](../m6g/frames.csv) considers every ordered roster, including duplicate profiles. “Distinct” compares probability distributions. “Unique” requires the rules to put all their weight on different individuals. Counts describe the space of inputs. They carry no estimate of how often any input occurs in the world.

| People | Rosters | Distinct V,D,W | Unique V,D,W | Unique V,D,W,A | Identical V,A flags |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 256 | 48 | 0 | 0 | 64 |
| 3 | 4,096 | 2,400 | 48 | 0 | 512 |
| 4 | 65,536 | 52,416 | 384 | 24 | 4,096 |

* **L902 to L904.** A pair can yield three distributions when one rule splits evenly and each other rule favors a different person. Three distinct sole choices require three eligible people. Six of the 48 separating triples have no A flags. Four different sole choices require four people.
* **L905 and L906.** No discrepancy occurred in 4,672 rosters with matching V and A flags. [Witnesses](../m6g/witnesses.csv) show that D and W can still differ from those rules and from one another. The four completions above recover both possible signs.
* **L907.** All 144 single deletions from the 48 separating triples left two sole choices and a uniform fallback. The three distributions therefore remained distinct. This check recomputes on an altered roster. Quietly deleting an eligible person from a real record would change the model being fitted.
* **L908.** All 12 triples with distinct sole choices and equal alliance support gave the mixture table above. Half of a sure choice plus half of one third gives two thirds. Both equal-support encodings leave A uniform.

**Counting check.** With n eligible people, each of four columns has 2ⁿ encodings. A nonempty proper subset occurs once and the whole group has two encodings, all flags and no flags. Let k = 2ⁿ − 2 and let P(n,r) count ordered selections without replacement, zero when r exceeds n. Three distinct distributions have [P(k,3) + 6P(k,2)] × 2ⁿ encodings. The second term chooses which rule is uniform and how its column is encoded. Three different sole choices have P(n,3) × 2ⁿ encodings, four have P(n,4), and equality of V and A leaves 2³ⁿ rosters. These counts agree with enumeration. [All decisions](../m6g/verdicts.csv)

### Clarifications after review

**L903.** Six of the 48 separating triples have an entirely unflagged A column. The broader condition of no sole A choice holds in 30. For each of the six ways to assign V, D and W to different people, five of the eight alliance columns give a tie. One has no flags, three have two flags, and one flags everyone. The registered count concerns just the first case.

**L905.** The archived examples use uniform choice for V and A. For a nonuniform example, assign V and A to the first person alone, D to the second and W to the third. With only two people, give nobody the W flag, so W splits evenly. V and A put all probability on the first person. D and W both differ from that prediction and from each other. The tie between the explanations can therefore survive even when each predicts one person with certainty. [Regression checks](../m6g/test_m6g.py) cover these examples. The registration and archive remain unchanged.

## Q2. Does the documentation define who could have been selected?

The [evidence log](../m6g/evidence.md#q2-candidate-documentation) gives a locator, rationale, missing information and a narrower possible use for every route. **N** is a conflict with the registered design. **?** means the full requirement could not be verified. **Y** would require affirmative documentation. A partial match, such as an author identifier or a field named immunity, is insufficient.

| Route | Event | Roster | Prior | V | D | W | A | Exposure | Access | Separation | Documentary | Effective |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pileons | ? | N | ? | ? | ? | ? | ? | ? | ? | ? | excluded | excluded |
| detox | N | ? | ? | ? | ? | ? | ? | ? | ? | ? | excluded | excluded |
| inventory | ? | N | ? | ? | ? | ? | ? | ? | ? | ? | excluded | excluded |
| oster | N | N | ? | ? | ? | ? | ? | ? | ? | ? | excluded | quarantined |
| scotland | ? | N | ? | ? | ? | ? | ? | ? | ? | ? | excluded | excluded |
| voting | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | unresolved | quarantined |

* **Online.** The lab's proposed pile-on sample begins with targeted accounts. The Wikimedia Detox annotation unit is a comment. Neither design establishes a first group choice among equally exposed individuals.
* **Historical.** The Tolnay and Beck victim inventory and the Scottish survey of accused people both begin after selection into the relevant records. The aggregate Oster design cannot recover an individual opportunity set.
* **Organized voting.** The dictionary suggests how one might reconstruct eligibility. A list of voters, a list of recipients and a list of everyone who could legally receive a vote are three different objects. Strategic elimination also needs an independent justification as a measure of blame.

The effective screen excludes four routes and sets aside two. In a sensitivity check that ignores quarantine, five are excluded and one remains unresolved. No finding here rules out other sources, an independently documented linked design or a narrower question.

## Q3. Which proposal should advance?

| Proposal | Gate | Rating | Basis |
| --- | --- | --- | --- |
| P1 | predictions | Y | The three cue-conflict predictions differ under the stated conditions. |
| P1 | locators | Y | Primary passages support planning for all four authors. The log identifies substitutions. |
| P1 | human | ? | Human review of the readings and scope remains outstanding. |
| audience | contrast | Y | [L774](m6a-design.md) fixes the difference between the visible and confidential disclosure effects. |
| audience | delivery | ? | A proposed script is available. Delivery in a specific setting remains unverified. |
| audience | independent | ? | No independent bound on display failures, loss and dependence was established in the allowed lab documents. |
| audience | feasibility | N | [L901](m6f.md#supplementary-analyses-after-review) failed under combined stress. |
| audience | review | ? | Recruitment arrangements, privacy and ethics review are pending. |

P1 also requires at least one eligible source. Even completing human review today would leave this requirement open. For the audience comparison, five positive scenarios and the null cleared the M6f screen. Under combined stress, 3,083 of 4,096 **synthetic** trials detected the assumed effect at the 25,600-observer ceiling. Even adding the registered four percentage points gives 79.27%, below 80%. The higher budget cannot qualify this proposal. Both platform archives agree on the decision and share seeds.

| Screen | Recommendation |
| --- | --- |
| effective | neither |
| documentary | neither |

**What would change the decision?**

1. **P1.** Start with a blank event form, eligibility rule and field dictionary from a prospective custodian. Require a way to reconstruct the full exposed roster before the decision, including eligible people receiving no support for selection. Verify how conduct, coercion, vulnerability and alliances were recorded independently and when. An unfilled form could reopen design review without revealing anyone's fate. A precision justification, permissions and human source review would still be required.
2. **Audience.** Seek independent operational evidence for a specific delivery system on display reliability, missing responses by assignment and shared-source dependence, without examining naming choices. If that evidence warrants a different stress envelope, register a new feasibility test before scoring it. Preserve L901 under its original assumptions.

The lab still has one M6 empirical test. This milestone supplies no evidence about which rule people use, authorizes no collection and makes no change to G5, O13, O14 or L774 verdicts.

## Supplementary analyses after review

These calculations use the original rules and [frozen ratings](../m6g/ratings.csv). They leave all registered decisions intact. [Replay code](../m6g/supplement.py)

### How often do V and A imply the same choice?

L905 starts from identical flags. Counting equal **distributions** also admits two different flag columns that both yield uniform choice. One flags everybody, the other nobody. With n people this adds two ordered pairs of columns for each of the 4ⁿ ways to assign D and W.

| People | Same flags | Extra uniform matches | All equal distributions | Of these, nonuniform |
| --- | ---: | ---: | ---: | ---: |
| 2 | 64 | 32 | 96 | 32 |
| 3 | 512 | 128 | 640 | 384 |
| 4 | 4,096 | 512 | 4,608 | 3,584 |
| Total | 4,672 | 672 | 5,344 | 4,000 |

The final column counts matches that favor a proper subset. Even a sharp prediction about one person can leave two explanations equally compatible. These are counts of artificial inputs, with no population interpretation.

### What if the comparison groups have different sizes?

For event i let y be the selected person's marker, n the known eligible total including that person, k the number known marked including any marked selection, and m the number whose marker is missing. The event excess is y − (k + x)/n for unknown marked count x between 0 and m. Completing every missing marker as present gives the smallest excess, y − (k + m)/n. Completing them all as absent gives the largest, y − k/n. With independent completions the endpoints can be reached together across events. For equal event weights average each endpoint separately. The width is the **mean missing share**. Pooling people would change the weights.

For example take (y,n,k,m) = (1,3,1,1) and (0,5,1,2). The six possible pairs of counts give endpoints **−2/15 and 7/30**, a width of 11/30. These bounds describe extremes. Integer completions can leave gaps inside them. This is an arithmetic extension of L906 to motivate a general theorem. No new formal claim is scored here.

### Can favorable documentation alone reverse the decision?

Replace every question mark with Y, including the human and operational prerequisites, while retaining all documented failures. Separately lift both quarantines for sensitivity only.

| Missing evidence | Quarantines | Eligible P1 sources | Recommendation |
| --- | --- | --- | --- |
| Unknown | Kept | none | neither |
| Unknown | Lifted | none | neither |
| Favorable | Kept | none | neither |
| Favorable | Lifted | voting | P1 |

Only the joint hypothetical change advances a proposal. Organized voting has no recorded N because all ten gates remain unknown. This gives it no positive evidence of suitability. The result identifies how much would have to be demonstrated before that route could advance. Both quarantines remain in force. The audience feasibility failure survives every row.
