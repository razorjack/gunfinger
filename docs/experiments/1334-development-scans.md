# 1334. The correction preserves the NAS development answers

[1330](1330-development-regression.md), [failed sweep](1333-development-nas.md),
[commands](../session-211-checklist.md). Both strict comparisons exited
1. All six reports changed against the fresh parent and the frozen Linux
reports. None missing or incomparable. All scores, omitted slots,
confident files, cluster credits and play spans stayed as in
[1331](1331-development-parent.md). Zero scan errors. Times indicative.

| Scan | s | Confident speed changes | Weak added | Lost | Changed |
|---|---:|---:|---:|---:|---:|
| Full | 38.56 | 4 | 6 | 4 | 2 |
| Leave 3 | 38.34 | 3 | 6 | 4 | 2 |
| Leave 11 | 37.77 | 0 | 6 | 4 | 2 |
| Second | 30.36 | 2 | 1 | 1 | 1 |
| Third | 47.00 | 4 | 3 | 4 | 1 |

Thirteen confident detections of ten files changed only speed, by at
most 3.10e-7 in ratio. The same changes reached 13 play segments,
13 credits and six strongest candidates. No other play or score change.

Weak losses had six hits, additions six or seven, all unfitted in two
windows. The same weak changes recurred in the first three scans.
A six-hit end moved +0.68 s. A nine-hit end moved −4.49 s, losing
three hits and one window, speed 0.997122 to 1.004. In the second mix
an end moved +3.91 s, six hits to seven, 1.078 to 1.076. In the third
an eight-hit interval moved −10.64 s at start and −11.13 s at end,
1.036 to 1.0345. Retained detections changed order except in the third
mix. Matched identical rows first, then by file and confidence. No
ambiguity. Reconstructed the ordered arrays before counting changes.

Calibration accepted 559/559 identifying and 7/31,483 false candidates,
six fewer false candidates than the parent, the net sweep change.
Margins unchanged at 704 versus 282 hits. The threshold is below the
strongest false candidate. No accuracy gain. The comparison supports
the mechanical correction on these inputs but gives no evidence that
the changed fits are better. Leave the patch outside Git for decision.
