# Cancelling a search or an index edit

All [eight states](../experiments/1541-resource-parity.md) gave the same
ordered answers as a clean rebuild. [Interrupted work](../experiments/1542-resource-drain.md)
left the old index usable. Sharing an admission limit worked on these
generated inputs. The temporary memory estimates need further testing
before a caller could rely on a process memory limit.

## Ownership and publication

The [study client](library-resources/README.md) takes prepared records
or canonical mono samples. It runs the existing combined fitted trace
and groups the resulting detections. The caller supplies the library
order and owns its file keys. An answer owns its ordered key map so
it can outlive the snapshot. Its local IDs have no other meaning.

Keep a published index immutable. An edit borrows it and reserves
space for a second one. Copy offsets and postings in chunks of 4,096,
copy the file table, then apply the [packed edit](2026-12-28-index-updates.md)
to the private copy and rank the lists again. This adds a full read
and write of the old index even before compaction. For these small
indexes the offset table alone costs 8,388,612 bytes each time.
Reject an edit if both generations cannot fit. A caller could instead
discard the old generation first, losing availability on failure.

The synchronous return offers a complete new snapshot. Only the
caller installs it. Concurrent readers can retain the old one.
Multiple writers need a caller-side generation check or serialization.
We did not test a shared pointer swap, persistence or crash recovery.
After publication, search the full query again and regroup. Reusing
old detections can [split copies](../experiments/1432-watcher-index.md).

## Progress and interruption

Use a fresh [request](library-resources/control.rs) per call. Another
thread can poll a consistent snapshot or cancel. There is no user
callback on a worker. Cancellation before admission ends the request.
During execution it changes running to stopping under the same lock
that admits counted units. In-flight loops see a separate stop flag.
The final decision under that lock determines whether to return the
private value. On cancellation or worker failure the caller discards
it outside the lock before releasing the slot and scratch charge.
A cancellation accepted before this decision wins. Later requests
to cancel return false. A failed or cancelled search never returns
an empty success.

The initial state is `Ready`. Successful admission changes it to
`Running`. A stop in flight passes through `Stopping` while the
request drains. The terminal states are `Complete`, `Cancelled`
and `Failed`. A caller can retry with a new request and the same
snapshot. A refused reservation also ends in `Failed`.

The caller sees completed block and rung combinations from discovery.
Keep separate starts and retirements for the other units. Retirement
includes work abandoned partway through. The drain count measures
retirements after the stop. Counts across kinds overlap. One dispatch
can contain a refinement, which can contain a posting visit. Totals
depend on the input. Finishing the ladder cannot mean 100% complete.

| Work | Where we check |
| --- | --- |
| Construction and edit | Each peak during validation, each anchor, counted or filled pair, prefix chunk, ranked list, copied chunk and compacted or merged bucket. Check the inner posting loops too. |
| Discovery | Before dispatch and between rungs, at each FFT frame and anchor, during target scans, on gathering up to 256 postings from a list and through hit grouping. |
| Coordinator and refinement | Between phases, while linking, suppressing and copying trace rows, at each fitted candidate and on each refinement posting. |
| Grouping and return | Each admitted segment or play, copy comparison and segment comparison, then before the publication decision. |

The stop checks in the [disposable core](library-resources/instrument.py)
can abandon internal work with empty vectors. Only the outer request
can return results. Scoped workers inherit that request, stop taking
jobs and join before the call releases its slots. Passing a typed
context and propagating errors explicitly would be preferable to the
thread-local adapter in shipping code.

These are local bounds on admitted work. An individual sort, allocation,
bulk copy, FFT call, some hit and line scans and destruction of discarded
data can continue. Timing includes scheduling. The interlock deliberately
holds an admitted unit to exercise that race. There is no deadline or
claim about every arrival time. A file adapter would also have to stop
and reap its child and retain the independent stall policy of ADR 0018.

## What the allowance covers

After [final review](../experiments/1543-resource-lifetime.md) the
[pool](library-resources/src/pool.rs) admits the requested workers
and bytes together under the request lock or returns an error
immediately. It never waits for a second resource while holding
the first. There is no fairness or queue policy.
A build or edit occupies one slot. During parallel
search the coordinator hands its slot to the scoped group and resumes
after all joins. The activity meter counts these computing roles,
including blocked test units. It excludes the thread creating and
joining workers during that handoff, observers and other caller work.
A pool cannot constrain requests sent to another pool.

The hard byte limit applies to reservations. For these fixtures allow
16 MiB per live snapshot and 4 MiB per answer until dropped. Check
their vector and string capacities before return. Charge another
24 MiB for a build or edit, or the submitted PCM bytes and 16 MiB
per requested search worker until completion. The temporary charges
are estimates. For example, a fresh build needs an extra table of
next slots and an edit can grow the postings and sort incoming pairs.
No posting layout changed.

Sample the combined capacities of the posting list references, two hit
vectors, aligned hits and end offsets at window completion. Separately
observe the largest peak, point, refinement hit and merged line vectors.
These maxima need not coincide. Checking them after growth cannot
prevent an allocation failure. Other intermediates, FFT plans, allocator
overhead, thread stacks, caller-owned records, other copies of PCM,
the capture writer and external processes are outside these observations.

## What to try next

Start with the internal worker loop on the default fitted path. Pass
an explicit stop handle into scoped work, report fallible spawn and
join every started worker. Keep the existing no-stop behavior and
progress callback for current clients. Before using this in a product,
check the inner loops and caller work under load and put fallible
capacity checks before growth. Test the file adapter separately.
The interface, supported inputs and adoption remain open.

A shipping change needs new authorization and the [staged regression
procedure](../evaluation.md#before-changing-detection) with the actual
parent and candidate at both scales. Inspect each sweep before any set
scan. Apply decision 5 only through the checked comparison of known
failures. Require strict report comparisons including omissions and
direct CLI and grouped-operation checks as in [1420](../experiments/1420-shared-identification.md).
Keep the existing thresholds and all failures visible. These generated
queries cannot establish accuracy or replace that regression.
