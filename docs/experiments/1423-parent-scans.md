# 1423. Verified parent reports at both scales

[1420](1420-shared-identification.md), [checks](../session-220-checklist.md).
After inspecting [1422](1422-parent-sweeps.md), both pre-scan audits
passed. The five scans in protocol order had no wrong names or omitted
credits. Counts below are identified references, confident detections
and indicative seconds. The denominators include omitted references.

| Scan | Small | Confident | Seconds | NAS | Confident | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| First | 11/11 | 19 | 8.35 | 11/11 | 40 | 37.51 |
| Leave 3 | 8/11 | 15 | 8.13 | 8/11 | 31 | 38.58 |
| Leave 11 | 0/11 | 0 | 7.96 | 0/11 | 0 | 38.50 |
| Second | 7/7 | 10 | 6.20 | 12/12 | 41 | 30.93 |
| Third | 9/9 | 9 | 8.82 | 17/17 | 42 | 47.40 |

Calibration accepted 559/559 identifying detections on each scale.
Small accepted 0/406 false candidates, with 690 hits at the weakest
identifying match against 100 at the strongest false. NAS accepted
7/31,483 with 704 against 282. No change to 240 hits in three windows.

Both strict comparisons to December 15 exited 1. Five small reports
and all six NAS reports changed. The full reports equalled the sealed
211 correction, ignoring only scan wall_seconds. This reproduces the
individual changes in [1332](1332-development-small.md),
[1333](1333-development-nas.md) and [1334](1334-development-scans.md),
including speed changes in 19 of 207 confident scan detections.
Verified both fresh snapshots and their provenance before extraction.
