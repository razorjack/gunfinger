# 1422. Both parent sweeps reproduce the adopted correction

[1420](1420-shared-identification.md), [commands](../session-220-checklist.md).
Linux, seed 2026. Both store revisions, all pins and both corrected
sweep digests matched. Each had 720 questions on the same 80 sources
in 79 clusters, with 48 clusters held out. The indexes after exclusion
held 212 and 40,563 files. All 60 indexed excerpts were recalled at
every speed on both scales. Mean and maximum absolute speed errors
below are in percentage points.

| Speed (%) | Small mean | Max | NAS mean | Max | NAS wrong |
|---:|---:|---:|---:|---:|---:|
| −8 | .001873 | .006595 | .001997 | .006644 | 1 |
| −5 | .004584 | .016022 | .004587 | .013146 | 1 |
| −3 | .005413 | .013710 | .005067 | .013514 | 1 |
| −1 | .004253 | .012776 | .004268 | .014885 | 1 |
| 0 | .002167 | .006125 | .002255 | .005826 | 1 |
| +1 | .004180 | .012125 | .004050 | .013014 | 1 |
| +3 | .004744 | .014679 | .004839 | .015976 | 1 |
| +5 | .004849 | .014593 | .005041 | .014089 | 0 |
| +8 | .002120 | .006894 | .002160 | .006980 | 0 |

Small passed with zero wrong. NAS failed on the same seven questions
and file as December 15, one held-out pair. Three windows each with
257, 282, 278, 276, 280, 268 and 280 hits in table order. Only the +1%
error changed fitted speed from +5.505771% to +5.505905%, as in
[1333](1333-development-nas.md). No new or lost errors.
Decision 5 permits only the checked development comparison.
