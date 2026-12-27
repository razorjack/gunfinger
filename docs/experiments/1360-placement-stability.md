# 1360. How often does moving a blend five seconds change the answer?

Retrospective on [1080](1080-mixing-conditions.md), [1316](1316-anchor-intervals.md)
and [1350](1350-window-repeat.md). Known Default and Recount changes
690 and 128 suggest 611 more blends credited twice and 49 more at least
once. Test the accounting on actual pairs, including double gains.
No new recordings, efficacy criterion, tuning or change to 1080.

[Commands and definitions](../session-214-checklist.md). Verify 174 hashes
and regenerate both 1350 files byte for byte. Run the [scorer](../../scripts/analysis/placement_stability.py)
separately on pinned v2 and current v3. Check both against saved decisions
and compare files and both credits per query across versions.
Stop on any integrity failure. Preserve and report outcome differences.
Exclude the 702 control plays. Pair by target, length, context slot and
join. Check all fixed fields, schedule and times in samples against
[the generator](../../scripts/analysis/mixing_conditions.py). Earlier
phase ≥5 s. Later phase <5 s. No access to the rendered samples.

Primary descriptive outcome per 2,808 pairs (117 targets, 24 contexts)
is positive overlap of the exact file, earlier and later separately.
Compare Default to each union, then Search to Recount, 240 hits in
three windows. Report all four states, transitions, directional gains
and losses, twice, either and disagreement. Check names anywhere,
source alone, other files, blanks, omissions, best IoU ≥.30 and false
events. Repeat paired transitions for IoU. Cross-check opposite starts
with each shifted component alone. Also compare both unions with
an exact exchange that credits both starts if Default credits either.
Break down by duration, join, louder context and speed, including zeros.

Hold Default fixed. Within duration × speed × join, allocate each
union's observed gains uniformly among misses, independently per
start. Compute expected twice and sharp bounds. Repeat within target
× duration × join. This is a recall-matched reference, no null test.
For twice, either and once and paired differences resample all 117
whole targets with replacement 10,000 times. Also bound deleting any
12 targets and remove all targets using one context at a time.
Report zero errors with block limits only as hypothetical benchmarks.
No independence claim across renders, contexts or studies.
