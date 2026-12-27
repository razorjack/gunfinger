# 1380. Reweight recall at the historical engine settings

Retrospective. The [article](../publication/paper/engines.md) and
[0803](0803-risk-curves-by-condition.md) already report a post hoc
reversal after dropping interruptions. No new observations or fits.

Run `python3 -B scripts/analysis/engine_weights.py counts` and the same
command with `scenarios` instead. Check both files in that order with
`python3 -B scripts/analysis/check_engine_weights.py COUNTS SCENARIOS`.
Use only the pinned 0803 aggregate and 0801's labels and calibration.
Primary descriptive comparison is B4 joint, present test queries at
30 s (307 recordings). Check usual settings separately and all eight
budget readings. Verify the original risk flags. Keep failures in the
count audit but suppress their rankings. No reweighted error estimates.

Require a unique integer under the original two-decimal rounding for
each engine and check paired margins and totals. Require all 18 cells,
2,200 queries, 536 interruptions (four fixed and two drawn recipes)
and 1,664 others. Missing is unknown. Stop on inconsistency.
Reproduction requires the pooled and remaining differences, triplet
minus pair, to round to −9.5 and +1.7 points at B4 joint.

Vary interruption share from zero to one with observed proportions
within groups. Solve for ties and ±5 percentage points, including
endpoints, constant gaps and absent crossings. Repeat with each
interruption subgroup alone, equal conditions within groups and each
condition omitted in turn. Also drop each subgroup and each condition
at remaining query frequencies. Bound arbitrary mixtures over the
observed cells with the other conditions free and then both groups
free. Check all corners, the observed mixture and crossings separately
using the paired margins. Report subgroup contributions and describe
the mixtures giving either sign. Ties require low ≤ 0 ≤ high. Positive
is possible if high > 0, certain if low > 0. Negative is possible if
low < 0, certain if high < 0. These bounds describe observed recipes.

No inference from query independence. Compare with the recorded family
checks on the original pool. Explain limits on target influence, missing
combinations and uncertainty. A lead needs ≥5 points and a 95% family
interval excluding zero, a small gap the whole interval inside ±5.
No real-world frequencies, new interpretations or current engine claims.
