# 1555. The twelve candidate reports match the parent

[1550](1550-prepared-cancellation.md), [commands](../session-233-checklist.md#replay).
Verified the [tested patch](1554-prepared-parity.md), builds and inputs.
Both checked sweeps reproduced [1552](1552-parent-comparison.md) byte
for byte. Each used the same 720 questions on 80 sources in 79 clusters.
All nine speeds recalled 60/60. Small had no wrong answers. NAS still
failed with all seven wrong on the same questions and file. No change
in evidence or fitted speeds from the corrected parent. Inspected both
before audit and scans. Only decision 5 allowed the NAS comparison.

Both fresh `regress --no-rerun --strict` comparisons exited 0.
The independent check matched each complete report to the fresh
parent and both corrected references except scan wall_seconds.
This includes all 207 confident scan detections, weaker evidence,
plays, credits, omissions and order. All remaining references were
identified. No scan errors. Calibration repeated 1552. The five
candidate scans in protocol order took 8.87, 8.87, 8.68, 6.83 and
9.69 s on small, 46.33, 46.38, 45.72, 36.87 and 57.97 s on NAS.
Shared host, indicative only.

Both strict comparisons against December 15 exited 1. The five small
and six NAS differences are exactly those of 1332–34. No baseline
or rule change. The harness tests the underlying searches. See
[1554](1554-prepared-parity.md) for the actual CLI and prepared calls.
