# M6j · The Uncertain Identity

[Milestone 51](https://github.com/weklund/mimetic-lab/milestone/51) · [Priority 3](https://github.com/weklund/mimetic-lab/issues/67) · [M6i](m6i.md) · [Base after #110](https://github.com/weklund/mimetic-lab/tree/bdf30ad222496c762ff597975a4a18219ee5aa9a)

## Registration

Publish this design and L930 through L941 as stated before implementing the checker or running the grid. The earlier L906 and M6i examples motivate the boundary checks. All forecasts below concern the specified finite grid. We plan exact tests, with no new Lean claim. Use artificial records only. Preserve both M6g quarantines, G5, L774 and the unused M6 empirical test.

## Three questions

1. **Mistaken matches.** Can treating two different people as the same make an incorrect conclusion look certain? How much does allowing one unknown erroneous link recover?
2. **Missed connections.** Can splitting a genuine link ever produce false certainty? What changes if an auditor can confirm one link is missing without saying which one?
3. **Changing markers.** If identity is correct but one pre-selection flag changes between incidents, what does a stability assumption get wrong? Can the permitted flags distinguish a bad link from a changed marker?

## Records and score

Use two ordered events. Each has one observed selection, plus h₁ and h₂ other eligible people respectively, independently one or two in each event. Give the alternatives separate labels by event and position. Only alternatives may be linked across events. A link is a pair with one endpoint per event. A matching is any set of links with no repeated endpoint, including the empty matching. A linked person appears once per event. Selected people are distinct, outside the matching and counted in their event denominators.

The selections have known pre-selection flags y₁ and y₂. Every alternative appearance has a binary flag. A complete vector x specifies all those flags. If Xᵢ is the number of marked alternatives in event i, use the M6i contrast

    D(x) = Σᵢ wᵢ [yᵢ − (yᵢ + Xᵢ)/(1 + hᵢ)].

Use all four ordered binary selection pairs, with weights (1/2,1/2), (1/3,2/3) and (1,0). Weights, eligibility and observed records remain fixed within each comparison. The target is the set of possible scores on the original appearances.

**Evidence.** Generate an actual vector from the specified truth, then expose every subset of its alternative positions, including none and all. At a given mask use two paired modes. The first discloses just those flags. The second also discloses the true total X₁ + X₂ over alternative appearances. A repeated person contributes twice if marked twice. Using an appearance count keeps the measurement fixed even if identity changes. M6i's quota on distinct people would count different units under different matchings. No total on distinct people is assumed here. The analyst can use only the reported matching, selected flags, roster sizes, weights, disclosed flags and optional total.

## Truth, report and corrections

Enumerate every legal matching and each indicated single error. There is exactly one error or change per generated case. Generate every binary vector consistent with the truth. Use the same evidence for every reconstruction. For stable links require equal flags at their endpoints. Unmatched flags are unrestricted. Always enforce the evidence first.

| Scenario | Truth and actual vector | Report used with strict stability | Reference family for comparisons | Alternative family available to analyst |
| --- | --- | --- | --- | --- |
| Q1 false match | Stable matching, including empty, with at least one legal addition | Add one legal link | True stable matching | Union over deleting zero or one reported link |
| Q2 missed link | Nonempty stable matching | Delete one true link | True stable matching | Union over adding zero or one legal link. Also calculate the union requiring exactly one addition |
| Q3 change | Nonempty matching with exactly one discordant linked pair, every other link stable | True matching | Same matching allowing at most one discordant linked pair | Same as reference |

For Q3, the data generator forces a switch to study this failure. The analyst knows only an upper bound of one when relaxing stability. The reference includes zero changes. Record the changed edge once. Never condition a correction on which edge actually failed. The union over possible repairs means **union of feasible vectors** before scoring. Do not average the models or fill gaps between attainable values.

For the Q1 and Q3 comparison, use the same reported matching, same disputed edge, actual vector, event sizes, selections, weights, mask and disclosure mode. Dropping the changed edge from Q3 specifies the corresponding Q1 truth. Compare the two repairs for every reported matching and generated observation, including Q2 reports and empty matchings. Both use the same score function. This comparison covers the information in these records. Extra identity records or direct evidence about change are excluded.

## Reasons for the forecasts

Adding an equality can discard feasible vectors. Removing one preserves every original vector. With no flags or total, all clear and all marked remain feasible, so linkage errors can hide interior scores without moving the endpoints. Partial observations may force a false equality to point the wrong way. An additional total can either expose that inconsistency or eliminate the last score of the correct sign. A single changing marker and one spurious equality are plausible rival explanations because either relaxes one pairwise agreement. The comparisons below test these expectations on the complete grid.

## Registered statements

* L930. For every false match, the reported assignments and scores are subsets of their reference sets. With no observed alternative flags or total, both endpoints survive, but at least one case loses the actual score inside them.
* L931. In each evidence mode at least one false match produces a feasible strictly wrong direction. At least one produces a contradiction. A match joining equal actual flags never excludes the actual assignment.
* L932. The union obtained by dropping at most one reported edge contains every reference assignment and score in Q1. It weakly widens every nonempty reported interval and retains the actual score in every case.
* L933. Deleting one genuine stable link never causes a contradiction or excludes a reference assignment or score. Both original endpoints survive without flags or a total. At least one deletion adds an interior score under that condition.
* L934. In each evidence mode at least one missed link widens the interval and at least one removes a strict direction. No missed link establishes a new strict direction or reverses the actual sign.
* L935. Allowing at most one additional edge gives exactly the reported assignment set in Q2. Requiring exactly one additional edge somewhere retains the true assignment and sometimes narrows the interval.
* L936. For one actual switch, imposing stability can contradict the evidence and can give a feasible reversed direction in each evidence mode. The stable scores are a subset of the scores under at most one switch.
* L937. Allowing at most one switch retains the actual assignment and score in every Q3 case. Without observed alternative flags or a total the endpoints match stability. In each mode some nonempty stable interval is strictly narrower.
* L938. For every reported matching and evidence record on the grid, allowing at most one false link and allowing at most one changing marker give identical feasible flag assignments and scores. Each discordant Q1 case has a Q3 counterpart and conversely.
* L939. With every alternative flag observed, discordant false matches and switches are infeasible under reported stability. Missed links and agreeing false matches yield the true singleton score. Without flags or a total no scenario gives a strict reversal.
* L940. For both false matches and switches, adding the true appearance total sometimes converts a feasible strict reversal into a contradiction and sometimes converts a feasible report without a reversal into a feasible strict reversal.
* L941. With one alternative per event, selections (1,0), equal weights and no observations or total, a false link between opposite flags removes the actual zero while retaining both endpoints. Missing a stable link adds zero without changing either endpoint.

## Outcomes and decisions

* The counting unit is a labeled combination of sizes, truth matching, error or changed edge, actual vector, selection pair, weights and disclosure mask, counted once in each evidence mode. Cases can share an observation. Count them as a stress grid. There is no population distribution or independence assumption.
* Compare the exact feasible vector sets and their distinct score sets. The interval runs from minimum to maximum. An empty family is a contradiction with no endpoints or sign. Record separately a nonempty report excluding the actual score outside its interval and one omitting it strictly inside the interval. Neither count includes contradictions. Flag assignment loss separately, since another vector can have the same score.
* A strict direction requires a nonempty family with minimum above zero or maximum below zero. A reversal requires the opposite strict sign of the actual score. Zero can never be a reversal. Lost direction means the reference is strict and the nonempty report no longer is. Compare widths only for nonempty intervals.
* Report denominators, contradictions, assignment and score losses, narrower or wider intervals, reversals and lost directions by question and mode. Include correction coverage and width comparisons, matched total transitions, no-evidence and full-mask controls, and concrete witnesses with the underlying records. Keep the first witness in a fixed traversal for each existential condition. Record counts of errors and a counterexample for failed checks. Summaries are descriptive. No cutoffs based on rates.
* Use Python 3.12, exact integer or rational arithmetic and exhaustive enumeration without sampling. Cross-check the reconstruction of stable vectors by shared person flags and by direct filtering of appearance flags. Validate the one-switch family by counting disagreements independently of the deleted-link calculation. An implementation discrepancy blocks a decision until resolved and documented.
* For each claim require all universal checks and every required witness on the registered grid for reproduced. A counterexample or a missing existential witness on the complete grid refutes the conjunction. An incomplete check stays stated. Publish all results, including failures. Do not edit this registration in response to outcomes.

These checks cannot estimate matching accuracy, changes in a real marker, which explanation caused discordance or how people choose whom to target. Unknown roster sizes, within-event mistakes, wrong totals and multiple errors remain outside the design.
