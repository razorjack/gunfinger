# Measuring temporary capacity in fitted identification

## Fixtures and checks

Use Profile::CURRENT, Method::Fitted and successive upper 24 bits
of a wrapping u32 LCG (seed 235, multiply by 1664525 and add
1013904223), divided by 2^23 minus one. Restart for each query.
Use Both except for Gaps below. Make records from the query peaks
unless specified. Use the normal index builder and skip rule.

| Case | Seconds | Construction | Required exercise |
| --- | ---: | --- | --- |
| normal | 24 | two copies and a sparse record of the first 12 peaks in each of windows 0 and 1 | confident copies and weak evidence |
| long | 130 | one copy | two discovery blocks and fitting |
| gap | 30 | one record from the first 15 s, Gaps | nonempty recovery search |
| wide | 9 | 24 copies, each with 96 repetitions spaced 680 frames apart | no chain, at least 500,000 hits in one part |
| skew | 24 | two copies, repeat each peak at its own coordinates 256 times | confident fit, at least 100,000 refinement hits on one candidate |

These repeated coordinates stress postings artificially. No inference
about typical density. Require scanned lists of at least 512 and 256
postings on wide and skew respectively. Record discarded lists too.
Use the paired public trace and explicit gap join to retain weak
evidence. Compare the entire prepared result to explicit grouping.
In instrumented runs also compare the final pre-grouping detections
directly. Flip one bit of a weak endpoint and remove a growth event
separately. Require rejection of each. Repeat the entire matrix twice
and compare successful answer bytes across all jobs and runs.

## Accounting design

Use safe Rust in a disposable copy. Inherit one request from the caller
on scoped threads. Serialize event updates with a mutex and attribute
scratch to individual worker lifetimes. Keep line payloads across the
handoff to the block merger and finished work through joins. Observe
capacity times element width. Record simultaneous live high water,
including scratch held across rungs. Check the five window vectors at
completion separately. Track points and peaks, spectral buffers,
candidate ranges, fit hits, merged lines, chain and result payloads,
grouping and the private answer. Distinguish shorter phase samples from
continuous lifetimes. Separate borrowed PCM, prepared index, returned
answer and recorder storage. Exclude allocator internals, sort workspace,
FFT plans, stacks and unobserved short intermediates. Show the previous
buffer plus the new capacity as a risk estimate on native growth.

Prototype a shared request allowance for part, grouped, aligned,
cluster candidates and fitted hits only. Before growth, check length,
doubling, byte multiplication and total, reserve the entire replacement
while retaining the old charge, use try_reserve_exact on an empty
vector, check actual capacity and reject excess before installing it.
Release after disposal. The allocator can supply excess even on an
exact request. Track replacements separately from native growth.
No waiting for bytes. Signal refusal through cooperative stop, join,
discard and report failure. Test exact and one-byte-short overlap,
overflow, simulated excess and allocator failure, simultaneous leases,
stop during work and release. On wide require a 1 MiB refusal with
three jobs and exact retry on the same prepared index. Use 1 GiB for
successful budget runs. Check a cancellation after progress and retry.

## Safety and scope

Use locked offline release builds. Limit each process to 8 GiB address
space, cap execution time and serialize runs. Before searching require
at most 1.1 million samples, 3 million stored peaks per case and
6 million postings. Preflight actual query hits on every rung on
dense cases, at most 5 million per rung. Even at 5 million in one
part and one asset, two 8-byte arrays, aligned and candidate arrays
at 16 bytes each with doubling occupy under 480 MB per worker before
replacement or sorting. Allow room for growth, stable sort, fit hits,
the recorder and inputs. Limit event count, stop on a violated guard,
unexpected failure or mismatch and keep the logs. These are engineering
precautions, not proof of an overall bound.

## Review amendments before registration

Run native observation first. Stop before clean replay unless actual
per-candidate raw visits stay within 20 million and accepted hits
within 5 million, including skipped hashes. Check limits inside those
loops, cap each event stream at 200,000 rows and verify identical inputs
and fitted work across successful measured runs. Replay the same
deterministic algorithm on the clean pin under the same process limits,
without inserting counters there. At 24 bytes each, even a doubled
fit vector stays under 240 MB at the hit stop. Limit measured discovery
parts and aligned batches to 5 million as well. Reject a case on breach.

Separate the measured prepared call from the diagnostic trace and a
second prepared capture of pre-grouping evidence. Require real recovery
rungs after the silent pass starts. Check aligned hits and candidates
as well as gathered hits. Repeating peaks can change target selection.
Require the same skew asset to produce scanned alignment, a first-pass
chain and the large fit. Require two workers holding scratch together,
and compare live charges to independent capacity snapshots. Events
record logical ownership at instrumentation points. They can miss brief
overlap around allocation or destruction. Report sampled peaks as such.

Require no allocation call on denial, retain both reservations until
old storage is dropped, then retain the installed charge to disposal.
Test refusal against cancellation and worker failure (start failure
first, then refusal, then cancellation). Force concurrent ownership
in tests. Reject unexpected capacity before use. The allowance caps
admitted bytes and installed payload in five families, not allocator
excess between allocation and inspection. No guarantee for other
requests, uninstrumented buffers or overall memory.

## Replay

From the repository root on Linux, set an absolute private scratch
path OUT that does not yet exist. Use the [session wrapper and limits](../../session-235-checklist.md#replay).
Run with installed stable Rust, Python 3, GNU time and timeout, cached
dependencies and at least 64 GiB free before each command.

```sh
L=docs/research/dense-memory
bash "$L/replay.sh" "$OUT" check
bash "$L/replay.sh" "$OUT" capture first
bash "$L/replay.sh" "$OUT" capture repeat
bash "$L/replay.sh" "$OUT" verify
```

[Preparation](prepare.py) reads Git objects at the pin. Use the original
core, workspace manifests and lock with empty sibling targets. The
client uses the standalone manifest and lock from index-updates at the
same pin, changing its name and adding a build switch. No dependency
edits in the checkout. The measured tree alone gets [probes](instrument.py)
and the [meter](meter.rs). Reject changed anchors or files. Reconstruct
and verify all sources and check executable hashes before each run.
The two cores build in separate target directories. Check the original
client files with rustfmt and format the generated inserts on assembly.
Run Clippy with warnings denied on both libraries and clients and
only targeted release tests. Use fresh output names on failure.

[Fixtures](fixtures.rs) write input rows with sample and posting counts,
logical packed bytes including offsets, skipped nonempty lists, longest
scanned list, dense preflight maximum and a local fingerprint over
sample bits, asset table, nonempty lists, scan lengths and every posting.
DefaultHasher checks replay with the same toolchain. SHA-256 seals
the actual captures. [The client](main.rs) emits round-trip Debug
representations and raw source end bits. Compare all fields in order,
including ungrouped traces and every progress pair sorted by completion
number. The negative control flips one low bit in a weak clock row.

[Audit](audit.py) reads events in request order. Each row has a role
(zero for caller), name, two operands, live payload and charged bytes.
Capacity changes give old and new bytes. Other rows mark work or
reservation changes. An independent recount checks each live total,
the direct five-vector sample, final release and a missing part event.
The summary gives separate peaks by worker and allocation and the
components of the request peak. Shared rung outputs, queued answers
and coordinator state count toward the request. The worker subtotal
includes the worker doing a block merge but excludes transferred outputs.
A native growth risk adds the old payload at that growth only. The
budget run observes both allocations during explicit replacement.
