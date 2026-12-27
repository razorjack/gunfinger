# Session 221. Checking old mixes after a file arrives

Branch `s221-id-watcher` from `712259a9a4871649ff4c75288d31504455512f43`.
Under [decision 24](decisions-queue.md#24-embedding-gunfinger) and
[ADR 0031](adr/0031-embedding-gunfinger.md), test when an app can
avoid a whole-mix search on a clean rebuild. Compare saved gaps and
padded gaps, full and new files, and the full skip list applied to
new files. Check old results and regrouping as well as discoveries.

Use only fresh deterministic noise generated in memory. Compare the
shared operation with lower-level calls. Score against planted times
and file keys separately from parity. Keep the fitted combined ladder,
240 hits in three windows, all errors and all cases. No product,
workspace, data, decision, threshold or public API changes. No real
audio, historical study inputs, panels, user state or external work.

Register the [probe](research/id-watcher/README.md), labels, comparisons
and tests after independent method review. Run offline in release mode.
Verify independently, review again and record which work an app must
repeat and what these synthetic cases leave open. See the
[checklist](session-221-checklist.md).

The [study](research/2026-12-27-id-watcher.md) records the paired
results. Retain the whole-query rebuild as the reference for a future
index implementation.
