# 1051. Reconcile the two saved representations

The [1050](1050-passage-inventory.md) run at `fb05667a` stopped at the
exact measurement comparison before any candidate count or output.
The private log ends with exit 1. On the same pinned inputs a diagnostic
compared `signature` fields by ordered file pair with `math.nextafter`.
All 17,120 keys are unique in both copies. Keys and hits agree. The
differing doubles are all adjacent representable numbers, consistent
with reading JSON and writing it again in 0295's second clustering
(`commands/clusters.rs`, `--reuse-pairs`). Coverage differs on 7,457
rows, speed on 5,392, query start/end on 23/14 and found start/end on
1,823/1,602. We have not established the cause independently.

Before counting, amend just the comparison. Require the same unique
directed keys and hits, and equal or adjacent finite measurements
(retain 1050's null convention for invalid times). Fail on a change
in validity, any crossing of 20%, 40% or 80% coverage or of any
registered duration on either clock or their minimum. Compare flags
only as in 1050. Use the original fields for every count. No rounding,
cutoff change, data substitution or new eligibility rule.

Preserve the initial revision as `REGISTERED-1050`, set `REGISTERED`
to this amendment commit and repeat the [command](../session-174-checklist.md).
