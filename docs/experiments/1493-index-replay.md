# 1493. Replaying the count by field

The [1491 comparison](1491-index-parity.md) used a separate local
recount for the fields that changed on retained files. After review
we added that count to the [tracked replay](../research/index-updates/README.md#replay).
The registration, Rust client, adapter and default score are unchanged.
The Python tests now use the same pinned modules as the audit.

Rebuild after removing the target. Run the same 41 searches on the
same three synthetic queries and compare with both original runs.
Run both versions of the audit on the fresh capture. Compare the
new field reports on all three captures with the independent counts.
Repeat the weak endpoint fault.
See [commands](../session-226-checklist.md#final-review-and-replay).

All 47 tests passed. The third capture and both scores matched the
original bytes. The field reports agreed on all counts, including
the two changed hit counts and no grade or row count change. The
altered capture also reproduced byte for byte and failed only at
ordered search, exit 1. The capture took 134.76 s with 53,412 KiB
peak RSS on a shared host. This is a repeatability check only.
