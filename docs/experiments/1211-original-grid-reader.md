# 1211. Read the original grid without requiring a second one

The [1210](1210-cue-placement.md) search at `b886dd18` completed all
336 groups. Both historical placements, integrity checks and controls
passed in collection. The first score stopped in the summary with
`KeyError: 'overlapping'`. No result file was written. See the
[commands and logs](../session-198-checklist.md).

The grid diagnostic built both counts before selecting the first.
Default reports contain only the first. The fabricated segment used
in the test included both. A new default-only example reproduces
the failure. Request the original count alone for grid zero. The
second count still requires shifted evidence. All 26 tests pass.

Keep the failure, the registered design, comparisons, thresholds
and all frozen reports. Repeat only the scorer from this correction.
