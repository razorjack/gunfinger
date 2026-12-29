# 1543. Keep the slot until disposal finishes

Final review of [1542](1542-resource-drain.md) found three races in
the accounting. The original runs still describe the measured cases.
They did not establish the slot lifetime during disposal or a reliable
peak on every coordinator return.

1. A cancellation at publication could release the slot before dropping
   the discarded answer. Keep its worker and scratch charged until
   disposal, outside the request lock. During drop, read progress and
   require a competing request to find the only slot occupied.
2. On return from a scoped worker group the coordinator incremented
   activity without updating the peak. Test a new peer starting after
   the last worker exits, before the coordinator resumes. Require two.
3. A cancellation between start and admission could briefly charge
   a stopped request. Serialize reservation and start under the
   request lock. Require zero peak charges if cancellation wins.

[Replay](../research/library-resources/README.md) from a clean target
after these changes. Require the three new tests and all seven old
ones, the same registered checks on two fresh captures, both controls,
agreement with the original complete bytes and the same peak charges.
Keep the revised measurements separate from the registered runs.

At `fad25f49` all ten tests passed. Both fresh captures and summaries
matched both originals byte for byte. Both weak clock faults failed
comparison as required. The peak reservations and measured buffer
maxima matched [1542](1542-resource-drain.md). All 18 stops passed on
each run. At most three units of any kind retired after cancellation.
The largest nested totals were nine and ten. Times through join were
27–1,312 µs and 23–1,174 µs. Full commands took 66.34 and 66.90 s
with 56,392 and 56,664 KiB maximum RSS on a shared host. Indicative
only. See the [checks](../session-232-checklist.md#final-review).
