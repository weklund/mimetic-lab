# M6l · Replay the source audit and exact checks

[Plan](../models/m6l-design.md) · [Report](../models/m6l.md) · [Evidence log](evidence.md) · [Blank form](blank.md)

Run from the repository root with Python 3.12 and the standard library.

```sh
python -X warn_default_encoding -W error::EncodingWarning -m unittest eval.m6l.test_m6l -v
python -X warn_default_encoding -W error::EncodingWarning -m eval.m6l --check
```

The offline check recomputes six CSVs and the JSON archive, compares their bytes and verifies the report tables, statements and decisions. Use `python -m eval.m6l --write` to regenerate derived files. The human-readable [ratings](ratings.csv) are an input and never overwritten. No candidate data, browsing, network, vault or random draws are needed for replay.

**Audit only.** Rows marked `quarantine=yes` in [ratings.csv](ratings.csv) preserve provisional observations for traceability. Exclude them from recommendations and secondary analyses pending independent blind review. See the [incident log](evidence.md#reading-boundary-and-incidents).

## What is checked?

* [Documentation](screen.py) requires four named routes, the 13 frozen fields and an explicit quarantine decision. [Routes](routes.csv) counts Y, N and ? on each row. The [decision](decision.csv) uses only unquarantined routes. Code does not verify the truth of a rating or certify the reading boundary. See the dated registration and [incident log](evidence.md#reading-boundary-and-incidents).
* [Exact enumeration](exact.py) reuses the [M6g choice function](../m6g/exact.py) and checks each complete distribution by independent support arithmetic. [Pairs](pairs.csv) covers all ordered pairs of partial columns with independent completions. [Frames](frames.csv) covers all four-column binary frames. A layout passes when no single loss permits any of the six pairs to agree. For single-cell and row losses we cache checks by pairs of columns. This works because the requirements quantify over all losses and all pairs. A loss outside both columns leaves their original comparison intact.
* [Backups](backups.csv) counts subsets of backed rows across the frames with four different sole favorites. Two files with the same origin both fail on loss of that origin. The backup model removes sources one at a time.
* [Verdicts](verdicts.csv) keep each registered conjunction intact. [Witnesses](witnesses.json) stores the first strict examples, first failures and missing required examples. Sizes increase from two to four. Within a size use lexicographic column order, with 0 before 1 before unknown. A frame lists V, D, W and A columns in order. Each position is a person. No one was selected.

The [tests](test_m6l.py) compare interval checks with direct probability comparisons, compare pairwise source losses with full frame deletions on smaller grids, check each backup failure on a known frame and exercise documentary outcomes with artificial ledgers.
