# 1490. Can we update a packed index exactly?

Register the [client and protocol](../research/index-updates/README.md)
before measurement. Follow decision 24, ADR 0031 and the
[scan exchange](1472-scan-exchange.md). Use three earlier synthetic
queries from three noise families, no recordings. These edits are
dependent. Test correctness only.

Hypothesis: compact and merge the existing index, recompute the full
skip policy, rerun the whole fitted combined search and regroup.
Require exact agreement with a fresh build at each of 18 states
including three starts. Check mapping, ordered lists with repetitions,
raw and scanned slices, ranking with ties, long-list access, ordered
trace, every raw detection and absence, both clocks and copy groups.
Require query visits to the isolated hash under both scan decisions,
including direct refinement at 64 and narrowing at 65 and 66.
Return to earlier states. Require identical captures and audits on
repeat. Reject a changed weak clock even if grouping agrees.
Keep failures. Report missing coverage separately from mismatches.

Count actual retained, removed, renumbered and newly generated postings,
record hashes, writes, capacities and bytes per posting. Compare
retained keys with the preceding search to test naive detection reuse.
Do not reuse detections or change any product path. No conclusions
about accuracy, performance, a public interface or adoption.
