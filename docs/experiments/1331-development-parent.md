# 1331. The parent reproduces both frozen baselines

[Registration](1330-development-regression.md), [commands](../session-211-checklist.md).
On both scales the parent reproduced the frozen sweep byte for byte,
including all speed estimates in [1324](1324-anchor-speeds.md).
All 720 renders and receipts matched. The 80 sources in 79 clusters
gave 60/60 recalled at every speed. Excluded 48 clusters, indexed
212 files on small and 40,563 on NAS. Small passed with zero errors.
NAS failed with all seven errors from [1323](1323-anchor-nas.md).
No addition or disappearance. Decision 5 permitted the development
comparison. Both pre-scan audits passed.

Five scans in protocol order. Results count identified references,
confident detections and credits through clusters. Times in seconds
are indicative. No wrong names, same-title credits or omitted slots
credited. The leave-outs excluded four and 18 small files or 13 and
52 NAS files. The denominator includes omitted references.

| Scan | Small | Confident | Cluster | s | NAS | Confident | Cluster | s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Full | 11/11 | 19 | 0 | 7.72 | 11/11 | 40 | 19 | 36.31 |
| Leave 3 | 8/11 | 15 | 0 | 7.67 | 8/11 | 31 | 14 | 36.22 |
| Leave 11 | 0/11 | 0 | 0 | 7.49 | 0/11 | 0 | 0 | 35.81 |
| Second | 7/7 | 10 | 0 | 5.70 | 12/12 | 41 | 20 | 28.51 |
| Third | 9/9 | 9 | 0 | 8.10 | 17/17 | 42 | 7 | 44.55 |

Both calibrations accepted 559/559 identifying detections. Small
accepted 0/406 false candidates (weakest identifying 690 hits,
strongest false 100). NAS accepted 7/31,489 (704 and 282).
Both strict comparisons exited 0. All six reports per scale matched
apart from wall time. Save each parent in scratch for [1330](1330-development-regression.md).
