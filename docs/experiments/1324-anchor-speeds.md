# 1324. Speed errors and resources for the assignment comparison

[1321](1321-anchor-correction.md), [small](1322-anchor-small.md),
[NAS](1323-anchor-nas.md), [commands](../session-210-checklist.md).
Mean absolute error in percentage points on the first correct
confident detection of each indexed query. Both builds recalled all
60 indexed excerpts per row, 80 sources in 79 clusters including
omissions. Maxima unchanged. Rounded for display only.

| Speed % | Small parent | Patch | Max | NAS parent | Patch | Max |
|---:|---:|---:|---:|---:|---:|---:|
| −8 | .0018692 | .0018734 | .0065954 | .0019928 | .0019971 | .0066444 |
| −5 | .0046152 | .0045842 | .0160223 | .0045888 | .0045873 | .0131464 |
| −3 | .0054102 | .0054129 | .0137099 | .0050679 | .0050670 | .0135143 |
| −1 | .0042533 | .0042534 | .0127760 | .0042676 | .0042678 | .0148853 |
| 0 | .0021680 | .0021669 | .0061248 | .0022592 | .0022548 | .0058258 |
| +1 | .0041770 | .0041804 | .0121249 | .0040465 | .0040501 | .0130140 |
| +3 | .0047420 | .0047435 | .0146788 | .0048342 | .0048392 | .0159763 |
| +5 | .0048464 | .0048485 | .0145931 | .0050334 | .0050412 | .0140887 |
| +8 | .0021224 | .0021204 | .0068942 | .0021610 | .0021598 | .0069801 |

The sweep commands include local rendering. Wall seconds and maximum
resident KiB from GNU time, 12 cores. One run each, parent first.

| Scale | Parent s | Patch s | Parent KiB | Patch KiB |
|---|---:|---:|---:|---:|
| Small | 80.32 | 75.38 | 167952 | 166612 |
| NAS | 269.06 | 258.98 | 4857484 | 4868376 |

Timing and process memory are indicative. The measurements do not
isolate the extra window arithmetic or establish a speed change.
The constant additional space follows from the traversal in 1321.
