# 1361. The recount completes 611 pairs and reaches 49 more blends

[1360](1360-placement-stability.md), `94c3c3a9`, [commands](../session-214-checklist.md).
All 174 hashes passed. Both 1350 files reproduced byte for byte.
Both matcher replays and independent counts passed. Same 117 targets,
24 reused contexts and 2,808 blends. No new searches. The earlier label
starts in the second half of a period. Delay the music five seconds.
Count exact-file positive overlap. Both versions give the following.

| Policy | Twice | Early only | Late only | Neither | Once | Either |
|---|---:|---:|---:|---:|---:|---:|
| Default | 856 | 394 | 296 | 1,262 | 690 | 1,546 |
| Search union | 1,511 | 37 | 34 | 1,226 | 71 | 1,582 |
| Recount union | 1,467 | 66 | 62 | 1,213 | 128 | 1,595 |

Every change was between blank and the target alone. Best IoU ≥0.30,
name and clean credit agreed per placement. No wrong names, false
events or omitted names. No principal file or credit changed between
versions. The second search alone gained one already credited play.

On Default's 690 one-sided pairs, Search filled 655 gaps and Recount
611. On Default's 1,262 double misses they added one credit on 36
and 49 respectively. Neither added two. This verifies the accounting
suggested by [1316](1316-anchor-intervals.md). From Search to Recount
49 pairs lost a second success and five gained one. Eleven lost their
only success and 24 gained one. Thus 44 fewer twice but 13 more ever.

Both unions completed more pairs than uniform allocation of the same
gains within duration, speed and join would predict. At exactly half
a period the grid opportunities exchange. With perfectly translated
decisions the union would credit 1,546 pairs twice and none once.
[Comparisons, bounds and limits](../research/2026-12-27-placement-stability.md).
Preserve the unresolved 1080 result. No general shift, safety or
product inference.
