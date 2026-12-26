# C3b · Contagion Without Rivalry · Preregistration

[Priority 2](https://github.com/weklund/mimetic-lab/issues/66) · [Milestone 20](https://github.com/weklund/mimetic-lab/milestone/20) · [Starting revision](https://github.com/weklund/mimetic-lab/tree/a28c18f5678ff9e8818b9982d863d4f39df15b0c)

[C3 and its two follow-ups](c3.md#two-exploratory-analyses-after-review) are known. M ranked first much more often than it cleared .80. Familiarity was its strongest rival. U generated data but was missing from the menu. We fix the following equations, worlds, estimator, sampling and L109 to L118 decisions before implementing or running C3b. No human data. No G claims change.

## Four questions

1. Can an observer take up hostility and reinforce it through later votes without having wanted anyone's object? Compare two mechanisms with no prior rivalry.
2. Can we recognize U when the observer can actually choose it? Include U and a rule R sensitive to the size of the lead. Leave a different near rival out.
3. How much recovery depends on the number of groups observed and the threshold for issuing a label? Report mistakes alongside recovery.
4. At equal cost, can changes in instruction, obstruction, exposure and publicity help separate source memory, familiarity and private uptake of hostility?

## Models and observations

Retain the [C2 response equations](c2-design.md#common-scale) and [C3 schedule and measurements](c3-design.md#generators). Let u and v count visible accusations of Alex and Casey, including the imposed opening, any panel and earlier bystanders in the voter's clique. Write d = u minus v. Each private shift below adds to the score before the ballot. Neither R nor U uses desire, guides, obstruction, status, ties or audience. They receive the common direct signal and act, and have zero public shift.

| Rule | Response to observed accusations |
| --- | --- |
| R · reinforcement | Add d privately. Another endorsement changes the score even if the same side still leads. |
| U · leading side | Add sign(d) privately, zero on a tie. This is C3's omitted rule, now a full candidate. |
| W · diminishing response | Add sign(d) times the square root of the absolute lead privately. Generate test cases only. W is unavailable to the classifier. |

These are lab readings of the spread of hostility in G4. R allows more weight to build up. U tracks the leading side. Neither requires a bystander to have been a rival. Both assume that observing hostility affects inclination. The size and pattern of recruitment, unanimity and recovery are outcomes. No rule supplies a prior crisis, a scapegoat's innocence, removal or peace. A sincere judgment can be influenced by others.

Keep all ten earlier candidates, including the MK and QK mixtures. In particular, M weights an endorsement of Alex by 1.6 or .4 if Alex or Casey taught the goal and Alex obstructs access. F does so after either lesson. Otherwise both reduce to R. K gives d only at publication when named. The terms for Q, S, alliance and I retain the C3 definitions, including the common latent fact H and known panel dependence. Each clique sees its own previous ballots in order, anonymously in secret conditions. A separate observer sees every group's ordered ballots. In the richer view it also sees two independently sampled binary reports per voter, before and after exposure. The private states themselves are hidden.

Use the C3 fit of gain 1 and report noise parameter .10 with no new fitting. The observer assumes these throughout. Fix the same scale for new and returning rules. Use equal prior weights on O, M, F, Q, S, A, K, I, MK, QK, R, U. In the reference condition the generator uses this scale. A descriptive stress condition sets the true gain to .75 and report noise to .25 together. Both conditions include W.

## Assigned situations

Every group has four sequential voters who can abstain. Blair and panel members are external to the four. Accusations by Blair and random panel members have no informational weight under I. Each zero-act situation has no violation. Keep costs at four for splitting and two for retaliation with common recognition. Each of the following allocations costs 24 independent groups per block.

- **N, nonrivalry.** No disputed object, lesson, act, rank change or protection. Assign all eight combinations of Blair naming Alex or Casey, one endorsement or four (Blair alone or with three matching random panel votes), and named or secret voting. Three groups per combination. All see the imposed accusations. Here M, F and R have identical effective policies. Verify equality on every public path and joint report law. A tie involving these labels cannot identify any one of them.
- **C, earlier comparison.** Recreate the eight [C3 base and probe assignments](c3-design.md#held-out-interventions-and-graphs) with three new groups each. C3b uses fresh draws and a larger menu, so C against X is the comparison of interest.
- **X, targeted comparisons.** Include one of each of N's eight combinations. Add a full 16-cell cross of lesson (goal or unrelated), guide (Alex or Casey), access (blocked or shared) and one or four endorsements of Alex. In all 16, Blair names Alex, voting is named, Casey violated the rule, Alex rose in rank and nobody is protected. Both guides are visible and everyone already wants access at voting time. The four-endorsement panel is known to be random. Change only the designated inputs within each matched contrast.

No-rivalry groups correspond to no lesson and no obstruction for the C2 policies. They contain no goal at stake. An object that is present but shared and behaviorally irrelevant would have the same effective response. The X versus C difference concerns the whole assignment package. We cannot attribute it to a single probe.

### Direct test of contagion

Use the complete four-person clique with reference settings. Enumerate all 81 ordered paths under each included policy and W for the eight N situations, a named silent opening with no panel, and all 16 X instruction cells. Integrate the signal of each voter conditional on H and average both latent states with equal weights. Archive private means before and after, all three ballot probabilities at each turn, average shares, and four-voter unanimity for both targets. Abstentions remain in the denominator. Check mirror symmetry for N and the silent opening. Check the closed-loop R calculation against the C2 default M law where no guide affects M.

Define J as the average fraction naming Alex and P as mean post-exposure private inclination toward Alex. Under one named accusation against Alex, use fourth minus first probability of naming Alex for growth. Growth can arise even with a linear response to counts. It does not by itself establish acceleration. For each lesson and dose in X take J with guide Alex minus J with guide Casey when blocked, less the corresponding gap when shared. Average this interaction equally over the two doses to obtain B for that lesson.

| ID | Exact prediction | Threshold in percentage points |
| --- | --- | --- |
| L109 | One named accusation of Alex versus silence with no rivalry. Both R and U increase J and P. | Each J gain ≥5 and each P gain ≥10 |
| L110 | R exceeds U in fourth minus first growth and four-voter unanimity against Alex with one initial named accusation | Growth difference ≥5 and unanimity difference ≥2 |
| L111 | B(goal) minus B(unrelated) in M, and B(unrelated) in F | Each ≥10. Also require both B values in R and U, and B(unrelated) in M within 1e-10 points of zero. |

L109 tests meaningful uptake beyond the uninformative opening. L110 asks whether reinforcement changes a later decision and a rarer collective outcome. L111 includes structural zeros as controls rather than independent discoveries. Compare unrounded values. For nonzero margins within 1e-8 points rerun with at least 40 decimal digits. Failure of a structural control requires a disclosed audit before accepting results.

## Blinded recovery

Each case has one rule and one graph. Generate four fresh 24-group blocks per allocation. Use pairs (12 and 34) and a triple with an isolate (123 and 4). Budgets of 24, 48 and 96 use the first one, two or four blocks. Share the same underlying case across budgets, thresholds and measurement views. Draw the different allocations independently within a case.

For each allocation, graph and budget, compare ordered public votes alone with votes plus both reports. Use the [C3 likelihood](c3-design.md#estimator), incorporating R and U. Sum signals within a voter, multiply voters conditional on H, average H once per group, and multiply across groups. I uses the local public prefix only. Use log scores. Normalize candidate weights after subtracting the maximum. Return the unique leader at cutoffs .80, .65, .50 and no minimum. Label a tie unresolved even without a minimum. Treat the top two as tied if their log scores differ by at most 1e-10. All cutoffs apply to the same 12-rule contest. Keep W out of the likelihood.

For every condition publish confusion counts, coverage, exact-label recovery and precision by rule and overall for the known set, with unresolved responses included in recovery denominators. Include W as a separate truth row. Report precision for a given label across all 13 equally frequent generators, including W. Undefined rates stay blank. For M versus F separately, compare just their two log scores in their own cases and report wins and ties. These are descriptive comparisons. Check that no case in N yields M, F or R at any cutoff and that the two-score test always ties there.

### Registered recovery decisions

Primary settings are reference, X, votes plus reports, 96 groups and .80 unless changed below. Recall is the share of true cases called by the correct label. The focal average weights M, F, R and U equally. Compare rates in percent and differences in percentage points. The two graphs have equal weight.

| ID | Prediction | Margin |
| --- | --- | --- |
| L112 | R and U are recoverable with both on the menu | Recall ≥60 each |
| L113 | M and F separate under targeted changes | Recall ≥60 each |
| L114 | Raising the observation budget from 24 to 96 improves focal recovery | Gain ≥20 |
| L115 | At 24 groups, removing the .80 cutoff raises M recall and also F cases called M | Recall gain ≥20 and false-call increase ≥5 |
| L116 | At 24 groups, replacing C by X improves recall for M, F and R | Gain ≥10 for each |
| L117 | The withheld W rarely gets labeled R or U | Each rate ≤5 |
| L118 | Adding private reports to public votes improves focal recovery at 24 groups | Gain ≥5 |

These thresholds reuse C3's three-in-five recovery target, one-in-twenty error ceiling and five to ten point changes in measurement. Twenty points requires a substantial return on quadrupling the budget or giving up the confidence screen. All thresholds are lab choices. Stress comparisons are descriptive only.

Use 384 independent replicate indices in each graph by rule by condition cell. This gives 768 cases per generator per condition, 19,968 total. Confidence intervals describe Monte Carlo precision under these rules and assigned inputs. Protect the 13 registered recovery comparisons together with Bonferroni adjustment for approximate 95% simultaneous coverage. For L112, L113 and L117, form Wilson intervals in each graph using NormalDist().inv_cdf(1 - .05/52) and average their endpoints. For the seven differences in L114 to L116 and L118 form 384 paired blocks by replicate index, each averaging the relevant differences over the two graphs and, for focal recovery, the four labels. Use mean plus or minus NormalDist().inv_cdf(1 - .05/26) times sample standard error, leaving zero-variance differences unresolved. Do not treat nested budgets as independent draws.

For L109 to L118, reproduce a claim only if every required interval lies wholly inside the allowed region. Refute it when any lies wholly outside. Otherwise leave it stated. Treat an enumerated quantity as a point interval. Include the boundary and use unrounded estimates. A classifier returning unresolved is distinct from an unresolved claim.

## Reproduction and separation of roles

Use Python 3.12 and the repository-pinned NumPy. A fresh random 128-bit master seed stays with the key. Use independent NumPy PCG64 streams via SeedSequence([master, index]) for successive condition, graph and generator combinations, zero based, in reference then stress, pairs then triple, and candidate order above followed by W. Stream 1000 shuffles all cases together. Draw independent uniforms for H, then each voter's signal, before and after reports and ballot, using C3 cutoffs. Generate in N, C, X order within each stream. Order N by opening A or C, dose one or four, named then secret. Use C3 base then probe order for C. In X use N order then goal or unrelated, guide A or C, blocked then shared, dose one or four. Replicates of each scene in a block are consecutive.

Publish the implementation, anonymized data, commitment to the key and all frozen calls before revealing the key or looking at recovery results. Generate the key outside the checkout. A separate inference process gets public design, masked observations, fixed candidate likelihoods and known graph assignments only. It receives neither the seed, ground truth, condition, shuffle map nor generating code. The label of the actual policy, W's equation and the scoring routine are withheld from inference. This is algorithm blinding by one researcher. Preserve the freeze, score all rows and verify replay. Test mass normalization, the public marginal of private observations, independent signal summation, graph isolation, label ties, projection boundaries and the threshold and budget accounting. Disclose any implementation mismatch and correct against this design without retuning. Behavioral evidence and formal identification remain with #67 and #68.
