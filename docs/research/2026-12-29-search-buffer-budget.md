# Limiting temporary search buffers

A Rust caller can opt in to a byte allowance on one call to a
[prepared index](../../crates/gunfinger-core/src/identify.rs). The
existing `identify`, `identify_with_cancel` and CLI searches have no
limit. This is an internal operation under [ADR 0031](../adr/0031-embedding-gunfinger.md).
There is no recommended size or stable public interface.

For example, given a prepared index and canonical mono samples, try a
two-worker search with 64 MiB for the five buffers. If the reservation
fails, retry with one worker and 128 MiB. Each attempt starts from
scratch. In a caller that shows progress, reset the display on retry.

```rust
use gunfinger_core::identify::{Cancellation, Mode, SearchError};

let cancel = Cancellation::default();
let result = index.identify_with_budget(
    samples, Mode::Gaps, 2, &cancel, 64 << 20, |_, _| {},
);
let answer = match result {
    Err(SearchError::Buffer(_)) => index.identify_with_budget(
        samples, Mode::Gaps, 1, &cancel, 128 << 20, |_, _| {},
    ),
    other => other,
}?;
```

## What is charged

Every worker draws from the same allowance in bytes for the duration
of this call, including each silent key-lock search. A concurrent call
gets its own allowance even on the same index with the same cancellation
flag. A zero-byte call can finish if these buffers stay empty.

- Discovery collects hits from posting lists, groups them by file
  and aligns the hits of one file. These three vectors retain their
  capacities across windows. A fourth holds candidate ranges through
  sorting and selection.
- Fitting collects hits near the alignment. This fifth vector can grow
  across a whole play after discovery scratch has been freed. Fitting
  consults raw postings, including lists omitted from discovery.

The [1542 sample](../experiments/1542-resource-drain.md) observed five
vectors at window completion. Three coincide with the discovery hit
vectors above. The other two were posting list references and end
offsets. Those are outside the allowance. Candidate ranges and fitted
hits were outside that window sample.

The [buffer implementation](../../crates/gunfinger-core/src/buffer.rs)
checks the required length, capacity growth and allocation layout.
Growth requests at least four elements, twice the previous capacity
or the required length, whichever is largest. The caller pays for
capacity, including unused slots. Four 8-byte hits growing to eight
require 32 + 64 = 96 bytes free of other charges during replacement.
The previous allocation stays charged until its storage drops.
Clearing a vector retains the charge. Growth can fail even if the
final capacity alone would fit. A different worker schedule changes
which allocations overlap and which capacities workers retain.

A successful reservation covers the requested capacity before allocation.
The allocator can return excess capacity. The worker discards that
allocation before use and stops the search. The limit covers admitted
bytes. It cannot cap what the allocator briefly provides or retains.

## What happens on failure

A worker that cannot reserve space stops the request without waiting
for other workers to free space. Invalid sizes and allocation failure
also stop the request. The error names a buffer. Concurrent failures
can race to report different names. The index remains reusable.

[Cancellation and progress](2026-12-29-prepared-cancellation.md) still
apply. A callback can be in flight when another worker stops. Even
full progress leaves fitting, possible recovery and grouping outstanding.
An admitted sort, copy, allocation or callback can finish. Wait for
synchronous return. All workers have then joined. A recorded start error
takes precedence over caller cancellation, which takes precedence over
`SearchError::Buffer`. None returns a partial answer. Refusal leaves
the caller's flag alone. Use a new flag after cancellation.

Other allocations can still exhaust memory. The index, input samples,
FFT plans and scratch, peaks and points, sort scratch, the small list
of selected ranges, lines, chains, shifted counts, progress handling,
grouped results, stacks and allocator overhead are examples. The
allowance gives no whole-call or process RSS bound. See the [dense
study](2026-12-29-dense-memory.md) for examples and measurement limits.
