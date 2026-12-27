# 1425. The extraction preserves all twelve parent reports

[1420](1420-shared-identification.md), [checks](../session-220-checklist.md).
Candidate patch SHA-256
`a1bd6937b710f9a675f9b46efc73df94e1624f1bb8e7a02e5ee5c9dacb227c3e`.
Verified the release binaries and this diff before the two stages.

Both sweeps reproduced [1422](1422-parent-sweeps.md) byte for byte,
including every question, detection and speed error. Same 80 sources
in 79 clusters, 720 questions per scale. Small passed with zero wrong.
NAS failed on the same seven errors, with no change in evidence.
Decision 5 allowed the development comparison. Both audits passed.

Both fresh `regress --no-rerun --strict` comparisons exited 0.
Independently checked the entire JSON against the corrected 211 reports
and the fresh parent, excluding only scan wall_seconds. All twelve
agreed. This includes all 207 confident scan detections, weaker
candidates, plays, credits, omissions and order. The counts and
calibrations are those of [1423](1423-parent-scans.md). No scan
errors. In protocol order the candidate scans took 8.61, 8.36, 7.99,
6.20 and 8.82 s on small and 39.06, 38.73, 38.63, 30.65 and 47.84 s
on NAS. Times are indicative only.

Both strict comparisons to December 15 exited 1. The five small and
six NAS differences remain exactly those of the adopted correction.
No change to the references, thresholds or scoring. The harness calls
lower-level searches. [1424](1424-shared-cli.md) checks CLI wiring
and the new Rust operation separately. This establishes parity on
these inputs and gives no evidence of improved accuracy.
