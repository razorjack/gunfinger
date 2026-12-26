# 1250. Why do the counts change one period later?

Retrospective on [1212](1212-cue-placement-results.md). Reuse only
[1210](1210-cue-placement.md) groups 4 and 5, all 24 synthetic families
192000–192023, sides, joins, controls, indexes and rules. Pair 62 with
687 hops in 36 s within each cell. Run the other two onsets for batch
integrity only. [Commands and checks](../session-202-checklist.md).

**Primary.** Predict that on more than half of 144 partial queries A
has one reported segment at each placement, equivalent fitted lines,
different refinement frame phases and different original hit counts.
Predict that realigning the frame starts restores equal original hit
counts on over half of those pairs. Require verified equal translated
phase as well as equal counts for recovery. Test each rule separately.
Predict identical unit-rung points, pairs and window assignments after
translation but differing points on rungs whose hop leaves a remainder.
Test those predictions on all partial observations. Record exceptions.

[Probe](../../scripts/analysis/period_probe.py) the actual ladder, lines,
chains, suppressions, fits, nearby hits and winners. For each refinement
repeat its local measurement once with the span start rounded down to
a multiple of its own hop. Keep the end, alignment, grid and index.
Never feed this into selection. Compare only corresponding reported
single segments, including changed fits. Check both shifted-command
grids separately. Count losses, gains, ties, equal counts with changed
winners and differences remaining after the intervention. Use the
[comparison definitions](../session-202-checklist.md#comparisons).

[Run](../../scripts/analysis/period_run.py) in release. Verify digests,
catalogues, samples and padding. Freeze numbered reports and traces
before joining roles. [Score](../../scripts/analysis/period_score.py)
only after registration. Require exact 1210 report replay, controls,
unchanged partial confident files, all A credits and 142/144 changed
signatures with A and 131/144 without per rule before trace analysis.
[Check winners](../../scripts/analysis/period_hits.py) against both
commands and reports. Stop on mismatch or integrity failure. Preserve
failures and record mechanical repairs before resuming unchanged.
No exclusions, new draws, tuning, policy changes or field inference.
