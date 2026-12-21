# 1030. Can the original counted hits alone supply the third window?

Retrospective on 1021 (0850 design, 044/222/281, seed 2410, speed 0.97).
After the [recipe](../publication/unmixdb-window-test.md) through scoring,
run 1010 to produce rescues.json, then from the same directory run
`python3 -IB "$root/scripts/analysis/fixed_hit_replay.py" . rescues.json --early early.json`.
Keep this new trace private. Check L spans against the report, both
searches against native replay and shifted-only against merged credit
on misses. Count full-period rounding moves and exact vs rounded passes.
Require design and digest list, 117 targets × six, report, native replays,
both scores, omitted folds and agreement with score.json and 1011
(463 L, 559 L+S, 563 L2r, misses 94/2/6/137). Stop on corrupt, clamped
or mismatched inputs and explain before interpretation. No candidate
or below-floor evidence counts as failure. Bound unresolved outcomes
as all failures and all successes if recovery is impossible.

Fix the denominator at the 96 L+S rescues over L. Credit the exact file
with positive overlap, repeat at IoU ≥ 0.30. Join S by play only.
For one retained first-search fit require full count failure at zero
and success at +5 s (240 distinct hit entries in ≥3 qualifying bins).
A reselects from full hits. B reselects inside the inclusive 0851 label.
C regroups just the in-label IDs selected at full zero, losing none.
IDs index one saved vector. Equal coordinates can be distinct entries.
Use 0790 bands (±24 reach, first densest width ≤2, minimum three).
Require each successive stage on the same fit, candidate span and its
merged file event both credited. Count once. Report count, emission,
credit, actual selected sets, play intersection, targets and six cells.
Check period, grid order, ties and boundaries. Separately cross-tab
continuous full and clipped feasibility on 239 misses against 0851,
and trace the four early 15 s successes. No audibility inference.

Primary B, secondary C. Resample all 117 sorted target names, keeping
six renders together, Python Random(171).choice, 10,000 draws of 117.
Recompute ratios of sums. Count and omit empty draws, withhold intervals
above 1% empty. Drop floor(2.5% of valid draws) from each sorted tail.
A lower endpoint above 0.5 supports a majority for that stage, upper
≤0.5 contradicts it, otherwise unresolved. Keep 1011's 97-target interval
separate. Omit each of 24 surroundings in turn and give the range.
If B fails, limit claims to supported full-query results. If C fails,
avoid attributing rescues to repartition alone. No tuning or new test.
