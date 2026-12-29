# Stopping a prepared search

A Rust caller can interrupt [prepared identification](../../crates/gunfinger-core/src/identify.rs)
without discarding the prepared index. Use a fresh `Cancellation::default()`
for each request. Pass a reference to `identify_with_cancel` between
the job count and progress callback. A second thread can call `cancel()`
through a scoped borrow or a shared `Arc`. The flag stays set. Sharing
one flag across calls asks all of them to stop.

Both `identify` and `identify_with_cancel` now return
`Result<Identification, SearchError>`. Existing prepared callers need
to handle the result even when they never cancel. Otherwise a failed
worker start could look like a miss. The CLI uses `identify`, clears
progress on either outcome and applies its existing per-file error
policy before constructing a report. No new switch or signal handling.
Keep this internal under [ADR 0031](../adr/0031-embedding-gunfinger.md).

## Completion and failure

Each call borrows the immutable prepared index. Workers claim items
in order and return results indexed by position. A callback reports
a completed discovery rung in one block. Concurrent calls to the
callback can arrive out of order. Keep callbacks short and nonblocking.
In gaps mode only turntable discovery reports progress. All parts can
finish before linking, refinement, key-lock recovery and grouping.
A callback past its stop check can run after cancellation.

The coordinator checks before each scoped start. If one fails it
records the original I/O error for that request alone. Workers check
before creating scratch and on both sides of claiming work. A check
can race with a stop. Already admitted work can continue to its next
check. Join every started worker before leaving the scope, including
after a failed start. A programmer panic resumes after joins.

Only the final check after constructing the private answer decides
success. A recorded start failure gives `SearchError::Start` even
if the caller also cancelled. Otherwise a set flag gives
`SearchError::Cancelled`. Both discard the private buffers and answer.
A stop after the final check cannot withdraw an answer. Cancel does
not wait for shutdown. Wait for the synchronous return before assuming
that all callbacks have finished. The old low-level functions have no
error channel. If spawning fails there, started workers finish their
queue, or the coordinator runs it if none started. Prepared searches
always report the failure.

## Where a stop is observed

- Discovery checks between rungs, at FFT frames and anchors, while
  collecting posting lists in chunks of at most 256 and every 1,024
  hits in the two counting passes. Check asset batches and merged lines.
- Check links by line, chain construction, suppression comparisons and
  fitted candidates. The fitted reanalysis checks frames, anchors and
  postings even for a single long candidate.
- Check grouping for coverage and for final plays, each recovery range,
  copy comparisons and segment comparisons. Each recovery runs the
  same worker path with the same control and silent progress.

Checks are cooperative. A sort, allocation, bulk copy, a local hit or
line scan, a callback and destruction of discarded state can take time.
No deadline, resource pool, memory guarantee or cancellation of decoding,
indexing, masking or repeat estimation. See [shutdown tests](../experiments/1553-prepared-stop.md)
and the [separate resource study](2026-12-29-library-resources.md).
