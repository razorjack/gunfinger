# 1542. Work in flight at cancellation

[1540](1540-library-resources.md), [client](../research/2026-12-29-library-resources.md).
On the copies fixture stop a request with an admitted unit paused.
Time the cancellation call through joining the request thread.
Check all four construction stops, five editing stops and nine search
stops including chaining, fitting, grouping and publication.
For each kind compare starts minus retirements at the stop with
retirements recorded after it. Require equality and no new starts.

The first run passed all 18 stops. Cancellation through join took
26–1,223 µs. At most three units of any kind were in flight, with up
to ten nested units across kinds. All retired. None of those counts
estimates work outside the instrumented loops. Each stop samples one
schedule. There is no worst-case time bound.

Holding two searches and one edit in flight used three computing slots.
A fourth request failed immediately. Cancelling one search freed one
slot. The other search matched the initial answer, and the edited
snapshot matched the clean addition after the second-spawn fault and
retry. The bad incoming record, interrupted edits and a refused second
reservation left ownership of the old snapshot unchanged.

Peak charges were 59,133,952 bytes at one worker, 92,688,384 at three
and 109,879,296 with concurrent requests. That last peak includes two
16 MiB snapshots, two 4 MiB answers, 24 MiB for the edit, two 16 MiB
worker allowances and two charges of 4,608,000 bytes for borrowed PCM.
All leases and active roles returned to zero after the last drops.

Repeat passed, 26–1,864 µs and the same maximum counts. Shared host.
Across both runs the largest measured capacities in bytes were
9,293,180 per index, 9,192 per answer and 448,836 per window worker
sample. Peak and point vectors reached 131,072 each, refinement hits
98,304 and merged lines 8,160. These are separate maxima after growth.
They neither bound RSS nor justify a production budget.
