# 1210. Does placement reverse which cues name an unplayed copy?

Freeze [runner](../../scripts/analysis/cue_placement.py),
[scorer](../../scripts/analysis/cue_placement_score.py) and
[commands](../session-198-checklist.md) before search. Reuse 1150
families 192000–192023 only. Keep both 1200 catalogues at 12 s,
both partial 24 s cues, joins and unit speed. Pair within family,
side and join only. Each side gives 72 pairs per arm and rule.

Primary with A, shifted, 32 s total, move onset 2 to 4 s. Predict
at least one affected-to-clean and no clean-to-affected with shared
end, the reverse with shared start, and all A credits at both ends.
Require all conditions. Affected means B or C confident. Secondary,
same criterion independently for default at 6.992 to 8.992 s in 36 s.
Report all failures. Neither totals alone nor success on one side suffices.

Onsets in 128-sample hops at 8 kHz, 32 s total at 125, 250, 312, 437
and 36 s at 62, 125, 187, 188, 250, 312, 375, 437, 562, 687.
Compare tail padding at common onsets, 62 to 687 and 187 to 188 in 36 s.
Count B/C opportunities per query separately. Predict no confident
relative segment without two boundaries strictly inside its copy
on a passing grid (10 s periods, offsets 0 or 5 s as allowed).
Test across all placements and arms. Report yield, grid disagreements
and missing support. For nonpasses count windows short if any segment
has 240 hits, else hits short if any has three windows, else both
or unreported. Never pool segments or infer hidden hits.
Count grouped names but flag their support as shared. Compare query
positions relative to onset (times to 1 µs), separately from hit and
window counts. For padding also check exact segment equality.

Search both release rules separately with and without A. Freeze
reports, verify designs, digests, membership, settings and levels.
Require exact 1200 file and segment replay at both original onsets
in 32 s. Per side, phase and rule require ≥23/24 clean unshared cuts
with A. Include all joins of unshared and unrelated controls.
No unrelated names anywhere. Stop on integrity or control failure.
Record mechanical repairs before resuming unchanged. Count source,
clean, co-report, substitution, blank, affected, wrong pairs, paired
gains, losses and swaps by side, phase, join, band and family coverage.
No exclusions, follow-up variants, field rate or minimum duration.
