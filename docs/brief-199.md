# Session 199. Hits at a copied edge

Branch `s199-boundary-hits` from local master
`6a1660d7806c80ed28cdca8e6ba0a4f7a0146963`. Explain the nine
additional-grid exceptions per index in [1212](experiments/1212-cue-placement-results.md).
Replay only the 36 s queries at 187 and 188 hops on both sides,
with both indexes, all joins and controls in the same 24 calibration
families. Trace winning hits in scratch, verify the saved reports
and distinguish anchor time from frame support at the splice.

Use tracked methods, authorised calibration designs and digests,
edge reports and catalogue metadata, synthetic tests and public
fixtures only. No new conditions, recordings, reserve, real data,
policy or product changes. Keep D1, D7 and the failed prediction.
See [checks](session-199-checklist.md) for staging and recovery.

[1220](experiments/1220-boundary-hits.md) tests whether the central
frames of at least three winning hits cross the splice, and whether
any line replaces them after removal on the same fit. Check the
window and total-hit requirements separately.

[1221](experiments/1221-boundary-results.md) found four crossing hits
from two anchors in every exception. On the fixed fits the exclusion
removed the third window while preserving at least 240 hits.
