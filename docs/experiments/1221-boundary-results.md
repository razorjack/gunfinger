# 1221. Four hits from two peaks in one frame

[1220](1220-boundary-hits.md) at `b88ddf13`, [commands](../session-199-checklist.md)
and [analysis](../research/2026-12-26-boundary-hits.md). All 3,456
reports matched group 6 of 1210, including controls. No exclusions.
Each index gave the same passing pairs. Each row has 72 queries,
144 possible query-file pairs and 24 reused synthetic families.

| Copy | Onset (s) | Affected | Pairs | Families affected | Additional hits before → after exclusion |
|---|---:|---:|---:|---:|---:|
| Last | 2.992 | 9 | 14 | 3 | 265–505 → 261–501 |
| Last | 3.008 | 6 | 9 | 2 | 265–410 → 261–406 |
| First | 2.992 | 0 | 0 | 0 | |
| First | 3.008 | 0 | 0 | 0 | |

All nine exceptions per index met both predictions. Each segment
counted four hits in [5,15) s. Two anchor peaks from one 128 ms
frame each paired with the same two targets. The anchors fell
30.5–36.25 ms before the mapped splice at 15.008 s. Their frame
included 93.25–96 ms after it. All four entries also counted on the
original grid, where only two windows qualified.

Excluding hits whose central anchor frame straddled the splice and
reselecting on the same fit left no qualifying line in [5,15).
All nine still had at least 240 hits in two windows. The same pattern
held for all 14 at 2.992 s. The five pairs lost with the later onset
had enough hits but too few windows. No relative passed on the
original grid. The [1212](1212-cue-placement-results.md) prediction
from the nominal interval remains false. Geometry alone cannot
identify which samples produced a peak. No new rule or field inference.
