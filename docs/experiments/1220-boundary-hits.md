# 1220. Which anchors supply the extra window?

Retrospective on [1212](1212-cue-placement-results.md), with outcomes
known. Only group 6 of [1210](1210-cue-placement.md), 36 s at 187 and
188 hops. Both sides, all joins, both relatives, both indexes, both
rules, unshared and negative controls. 24 reused synthetic families
192000–192023, 48 groups of 18, 3,456 reports. No exclusions or redraws.
[Commands](../session-199-checklist.md) and [method](../research/2026-12-26-boundary-hits.md).

Primary per arm, copy last at 188. Predict that on every additional-grid
passing segment of all nine pairs (six queries, two families), the
winning line in [5,15) s includes at least three hits whose anchor
STFT frames straddle 15.008 s. Predict that excluding all such frames'
hits from the full fit, then reselecting all additional-grid runs,
leaves no qualifying line there and no pass. Report each test separately.
Also check the 240 floor after removal. No refit or new search.
Count entries, distinct peaks, frames and targets, positions and
support relative to the splice. No attribution of spectral origin.

Repeat descriptively on every passing segment at either phase and
side, using [15,25) for the shared start. Count queries and B/C pairs,
pair transitions, grid shortfalls and absent reports. No pooling.
Use [scratch probes](../../scripts/analysis/boundary_trace.py) with
[release replay](../../scripts/analysis/boundary_run.py). Verify WAVs
and membership. Freeze numbered reports and traces before joining
to roles. Check [winning IDs](../../scripts/analysis/boundary_hits.py),
survival and both grids. [Scoring](../../scripts/analysis/boundary_score.py)
must match 1210 reports, controls and 1212 summaries. Stop on mismatch
or integrity failure. Preserve failed attempts and record mechanical
repairs before resuming unchanged. No tuning or policy inference.
