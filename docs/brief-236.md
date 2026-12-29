# Session 236. Optional search buffer budget

On `s236-search-buffer-budget` at `f10c483103492a5212d5194499dcacd1c03936cc`,
test a per-call byte allowance in [prepared identification](adr/0031-embedding-gunfinger.md).
Keep both existing calls and the CLI unbounded. Offer the same progress
and cancellation with an explicit limit. Refuse before growing beyond it,
join and return an error without publishing any plays. Preserve the index.
No default, pool, public API decision, rule, index or scoring change.

Use one optional counter in the request control. Own a reservation alongside
each of the five [studied vectors](research/2026-12-29-dense-memory.md).
Keep storage before the reservation in drop order. Check length, doubling,
bytes and remaining space before reserving an exact replacement. Reject
unexpected capacity. Keep old and new charged until old storage drops.
Limit writes to checked operations and mutable slices. Preserve native
growth for unlimited calls. Use the existing stop and join path, keeping
start errors first and caller cancellation ahead of refusal.

Can enabled limits preserve every answer while failing cleanly under
contention and during silent recovery? See [checks](session-236-checklist.md).

[Release parity](experiments/1584-buffer-parity.md) and
[refusal tests](experiments/1583-buffer-refusal.md) passed.
The [repeat after review](experiments/1586-cluster-stop.md) preserved
both results and all twelve reports. Only the five reservations are
limited. A whole-operation limit remains open.
