# M6q · Did Anyone Change Sides?

[Milestone 58](https://github.com/weklund/mimetic-lab/milestone/58) · [Base after #118](https://github.com/weklund/mimetic-lab/tree/f61a8d1fcaf781319d3be6ca86ecb0428b11afeb) · [Behavioral evidence #67](https://github.com/weklund/mimetic-lab/issues/67) · [Identification #68](https://github.com/weklund/mimetic-lab/issues/68)

## Timing and scope

Publish this plan and L994 through L1003 before new proof, implementation or evaluation. The discussion after [M6p](m6p.md) already proposed a fixed target with four other voters, two yes, two departures and two final yes. Either the dissenters leave or the supporters leave and both remaining dissenters switch. This example is a known check. The proposed formulas and forecasts below are specified before the sweep.

Artificial inputs only. No documentary discovery, opening of candidate sources, recruitment or human data. Preserve all five quarantines, P1's suspension and the unused M6 empirical test. G4 motivates asking how people converge on a target. Holding the target fixed removes the G5 selection question. Both textual claims remain open. A vote change cannot by itself establish imitation, private belief, blame or the cause of a departure.

## Two observations

A target is present throughout and cannot vote. Each other eligible voter answers yes or no about excluding that target at each appearance. Both ballots are complete. The first decision is advisory so every tally can be observed twice. Exclusion requires strictly more than half yes. A tie retains. Unanimity here means all eligible voters vote yes on that target. No abstentions, identity errors, timing within a round or restrictions across voters. A replacement gets a new identity.

The two electorates have c continuing voters, d present only before and e present only after. Sizes n = c+d and m = c+e are positive. Yes totals a and b satisfy 0 <= a <= n and 0 <= b <= m. Continuing yes counts X and Y lie in [L,U] and [P,Q] with L = max(0,a-d), U = min(c,a), P = max(0,b-e), Q = min(c,b). Let K count continuing yes/yes votes, J no/yes, R yes/no and H no/no. Then X = K+R, Y = K+J, T = J+R. Entrants and leavers never count as switches. Zero J can coexist with positive R. Ask about feasible histories, without a probability model.

## 1. Can departures alone produce agreement?

Fix e = 0. Study flips from 2a <= n to 2b > m and the subset with b = m. Use T = 0 for an unchanged completion. Derive minimum departures from the original tally allowing arbitrary selective exits, with a positive last electorate. Check the impossibility at a = 0 and use an unchanged electorate as a control. Report distinct records by n, separating no forced change, forced J, ambiguity and unanimous endings. For L999 count one per (n,m,a,b), including m = n, then limit to m >= 2. Report numerators and denominators. Grid fractions are design summaries.

## 2. What is forced by two tallies and the overlap?

Prove the sharp bounds below in Lean for unbounded natural counts. Feasibility is existence of a nonnegative integer two-by-two transition table on continuers and feasible yes counts outside it. Every such table labels a roster by partitioning its members. No joint attainability of arbitrary combinations of separate extrema is assumed. Check the full attainable sets, including gaps in total changes. Prove the departure criterion and both minimum departure counts with witnesses and necessity. Check each public theorem's axioms in the root build.

Use every n and m from 1 through 7, c from 0 through min(n,m), and every binary vote vector on each roster. Use canonical labeled rosters with the first c positions in common. Relabeling voters does not change any statistic. Count each distinct (n,m,c,a,b) once in the primary summaries. Save the three sets of attainable counts, labeled multiplicity, all bounds, first examples and all finite decisions. Check a second way by enumerating transition tables with multinomial and binomial multiplicities against the vectors. Verify 2^(n+m) assignments per roster and binomial(n,a) times binomial(m,b) per record. Include disjoint rosters, all-zero and all-one ballots and one-voter electorates.

## 3. Which records suffice?

Compare sizes and tallies alone (union over all overlaps, no cap on the identity pool), named rosters with tallies (equivalent to knowing c for counts by relabeling), fully linked individual ballots and anonymous transition counts. Evaluate exact identification of J, R, T and the ordered pair (J,R). A record identifies a quantity if its feasible set is a singleton. Narrowing for L1001 means strictly smaller width for J when overlap is revealed. Linked ballots reveal switches by direct comparison. An anonymous table omits names but still requires correct linkage to produce. No claim of privacy protection.

For each of all 16 subsets of the four supplementary counts X,Y,K,T added to rosters and tallies, group histories by the visible fields. Report counts of distinct observations and numbers identifying each quantity, separately for all cases, departures only, strict flips, unanimous second ballots and departures only ending unanimously. List all inclusion-minimal supplements that identify both directions for every observation in each domain. Minimality is relative to this menu. Different formats have different denominators. Archive indistinguishable witnesses for failed sufficiency. Do not infer motive even with perfect linkage.

## Registered statements

* L994. Given valid overlapping rosters and two binary tallies, the attainable number of continuing voters switching to yes is every integer from max(0,P-U) to min(Q,c-L). The reverse interval is max(0,L-Q) through min(U,c-P). Both pairs of endpoints are attained.
* L995. Under the same assumptions the minimum number changing either way is max(0,P-U,L-Q) and the maximum is min(c,U+Q,2c-L-P). Both endpoints are attainable. A completion with zero switches exists exactly when the two continuing support intervals intersect.
* L996. With departures only, a no-switch completion exists exactly when b <= a <= b+d. For fixed initial n and a with 0 < 2a <= n, a strict majority can first be reached by removing n-2a+1 dissenters, and unanimity by removing n-a. No smaller departure count suffices for the respective outcome.
* L997. On the grid, labeled enumeration agrees with all three sharp results and with the independent table counts. The announced 2/4 to 2/2 record with departures only allows zero, one and two switches to yes.
* L998. On the departures-only grid every retention-to-exclusion record compatible with zero switches also allows at least one switch to yes. At least one such record ends in unanimity, and no unchanged-roster flip permits zero switches.
* L999. Among distinct departures-only retention-to-exclusion records with at least two final voters, strictly more than half require at least one switch to yes, both overall and separately for each initial size from four through seven.
* L1000. On the grid the attainable totals have a missing interior integer exactly when both continuing support counts are fixed and the total bounds differ. In those cases the attainable totals step by two.
* L1001. With unrestricted turnover, tallies alone never force a switch to yes. Revealing the overlap forces one for some records and strictly narrows the interval for more than half of all distinct roster records.
* L1002. On the grid anonymous transition counts and linked ballots always agree on both directional counts and total switches. The two continuing margins suffice for both directions whenever the second ballot is unanimously yes but can fail even for a strict majority flip.
* L1003. On the full grid the only inclusion-minimal supplements among X,Y,K,T that always identify both directions are XYK and XYT. With departures only and unanimous final support, X alone is sufficient and the empty supplement is insufficient.

## Decision rules

L994 through L996 require complete Lean proofs with individual axiom guards. L997 through L1003 require every clause on the specified grid with exact integers. Failure of one clause refutes its conjunction. Keep incomplete checks stated. Report the first counterexample in ascending n,m,c,a,b order where applicable, or the failed aggregate or existence condition. Treat implementation disagreements separately, disclose any corrections and retain original forecasts. If apparent agreement is ambiguous, require a record that establishes a positive lower bound before attributing new votes to continuing voters. Leave a mechanism claim to independent evidence.
