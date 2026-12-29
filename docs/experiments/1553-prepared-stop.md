# 1553. Interrupt the scoped search

[1550](1550-prepared-cancellation.md), [release checks](../session-233-checklist.md#candidate).
Run the [identification](../../crates/gunfinger-core/src/identify.rs) and
[worker](../../crates/gunfinger-core/src/parallel.rs) tests on generated
samples. Use a 24 s signal in two files, plus 11 s of silence. No
timing threshold. The test build alone can hold or fail a worker start.

All six tests passed. A pre-cancelled call produced no progress.
With two workers, stop while the first callback waits. Separate single
worker checks stopped inside frame analysis, fitted measurement, copy
grouping and final return. Only frame cancellation preceded completion
of discovery in these four cases. A retry restored the same grouped
copies and settings. Silence reached full progress before recovery.
Stopping in that search or failing its start produced an error.
Retry returned no plays and searched the full range.

Hold a worker inside frame analysis and fail the second start. The
first retired before return, no third started and no unfinished rung
reported progress. The error survived cancellation during shutdown.
Without that cancellation the original flag remained usable. A worker
panic still unwound after a concurrent start failure. A reference count
checked disposal of a cancelled answer. These tests force particular
schedules and simulate start errors. They establish no latency bound.

Final review suggested a control for existing infallible callers.
An optimized [scratch test](../session-233-checklist.md#final-review)
compiled the identical worker source and failed the first or second
start on 100 integers. With no worker the caller processed all items.
With one worker that worker finished the queue. Both preserved the
complete order and scratch count. The prepared path still returns
the start error in either case.
