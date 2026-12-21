# 1072. Pooling adds four private plays and one public play at 240

[1070](1070-hit-sufficiency.md), `ddaed4f2`. Both [commands](../session-177-checklist.md)
exited 0. [Proof and tables](../research/2026-12-22-hit-sufficiency.md).
On first-search fits and accepted query-file pairs, W2 and L2r at 240
are subsets of V3 at 240 throughout. Of 694 public measured first fits,
629 W2, 563 L2r and 630 V3 pass. Of 9,318 private measured first fits
(including controls and absent queries), 6,373, 5,587 and 6,381 pass.
Each count equals its accepted query-file count. Unmeasured retained
first detections (321 public, 338,822 private) lack replay vectors.

The private report and snapshot checks passed on 9,000 queries, with
18,485 native replays and two clamps below 40. The 0794 counts and
469/476 reproduced. No credited play changes between original and exact
credit. Both public overlap scores give the same paired counts.

| Panel | W2/V3 | Both | W2 only | V3 only | Neither |
|---|---|---:|---:|---:|---:|
| Public 702, 117 targets | 240/240 | 629 | 0 | 1 | 72 |
| | 187/200 | 647 | 3 | 0 | 52 |
| Private 4000, 400 targets | 240/240 | 3643 | 0 | 4 | 353 |
| | 187/200 | 3770 | 22 | 2 | 206 |
| Private 5600, same targets | 240/240 | 5243 | 0 | 4 | 353 |
| | 187/200 | 5370 | 22 | 2 | 206 |

W240 recovers all 1,225 private L misses with 240 hits in too few
windows. V240 adds four of the 246 below 240 on grid zero, on four
targets. At unequal thresholds the private differences go both ways.
No inference about real tracklists, equal risk or independent recordings.
