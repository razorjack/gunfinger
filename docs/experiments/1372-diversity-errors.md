# 1372. No matched first windows on partial cues

[1370](1370-window-diversity.md), [output repair](1371-diversity-count.md),
[commands](../session-215-checklist.md) and [analysis](../research/2026-12-27-window-diversity.md).
Both selections reproduced 1280 and the 1290 census. The independent
check reproduced all matched frame comparisons. Same 24 calibration
families, 576 partial placements per phase, command and catalogue.
Count confident file assertions. Shifted, source present, unique part
first. Compare each error with every eligible correct A assertion
under that selection. Parentheses give error families.

| Phase | Errors | Cases | A | With A on same query | One frame | Crossing exclusion losses |
|---|---|---:|---:|---:|---:|---:|
| 0 | Ordinary | 43 (6) | 181 | 31 | 29 | 41 |
| 0 | Added | 7 (3) | 240 | 6 | 7 | 7 |
| +64 | Ordinary | 39 (6) | 264 | 39 | 30 | 33 |
| +64 | Added | 9 (3) | 264 | 8 | 6 | 9 |

The unmatched direction held. All first windows on wrong calls had
3–4 hits and 1–2 anchor frames. A had ≥17 hits and ≥11 frames.
No equal-count comparisons even before matching total hits. Only one
ordinary error at zero matched on the weakest window, with two A
controls. Frame concordance 0.25, 0 to 0.5 on nonempty deletions.
One family deletion emptied the comparison. Same case on default.
No incremental separation established.

Three additions survived the frame check at +64 in one family with
or without A on either command. All used three query pairs from
three anchors in two frames 96 ms apart and two targets. Removing
crossing anchors left one hit. No A loss from deleting single-frame
windows. No file survival change under alternative tied maxima.
Keep both proposals rejected. These are repeated synthetic observations.
