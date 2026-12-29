# Session 233. Interrupt prepared identification

Work on `s233-core-cancellation` from Linux
`e042c5c66f391d14c8eb7924f6fe2a7a1bc9024b`.
Under [decision 24](decisions-queue.md#24-embedding-gunfinger) and
[ADR 0031](adr/0031-embedding-gunfinger.md), let a Rust caller cancel
a search on a borrowed prepared index. Report a failed worker start
even without cancellation. Keep discovery progress and every successful
answer. A failed request must join its workers, discard private state
and allow a fresh search on the same index.

Use a caller-owned one-way stop flag with a final check after grouping.
The last check decides success. A later stop cannot withdraw a value.
Check between jobs and inside discovery, fitting and coordinator loops.
Keep one algorithm for existing low-level callers. Use fallible scoped
starts for prepared searches and propagate the original I/O error
through the CLI before writing reports. Keep programmer panics distinct.
Test a failed second start and cancellation during work with deterministic
synchronization. No production fault switches or timing assertions.

[Checks](session-233-checklist.md) include the unchanged 1410 direct
comparison, the 220 independent client, real worker tests and full
[development regression](evaluation.md#before-changing-detection).
Use only generated fixtures, standard test inputs and the frozen Linux
development comparison at both scales. No validation, listening, new
draws, other recordings, shared writes or publication. Leave resource
budgets, file interruption, API commitments, defaults, scoring and
detector choices open or unchanged.

[Outcome](experiments/1555-prepared-regression.md). The [internal
operation](research/2026-12-29-prepared-cancellation.md) can stop
without replacing the index. Both scales matched the verified parent.
Keep the seven known NAS errors and the frozen reports unchanged.
