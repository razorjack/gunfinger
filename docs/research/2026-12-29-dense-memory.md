# Temporary memory in prepared identification

A 16 MiB allowance per worker can run out in two places. Discovery
can fill several buffers before finding even one play. Fitting can
exceed the allowance in a single vector after discovery finishes.
These are counterexamples on constructed indexes. They say nothing
about how often either happens on a music collection.

## Two ways past the estimate

The [earlier study](../experiments/1542-resource-drain.md) sampled five
vectors at the end of a window. On the [wide case](dense-memory/README.md#fixtures-and-checks)
that sample alone reached 33,399,300 bytes with one worker. The query
lasts nine seconds. All its anchors fit in one window, so no two lines
can link across windows. Yet the largest batch held 1,914,624 hits.
Each hash can still refer to 2,304 postings because equally full lists
at the cutoff stay in the search. Repetition within files and across
copies both matter.

The worker first collects hits in posting order and then groups them
by file. At the request peak those two eight-byte hit buffers held
16,777,216 and 15,316,992 bytes of capacity. While both remained live,
one file needed 1,276,416 bytes of aligned hits and 2,097,152 bytes for
candidate ranges. Clearing scratch between windows retains capacity.
Splitting work by file count cannot bound hits per file.

The [skew case](dense-memory/README.md#fixtures-and-checks) repeats peak
coordinates. Duplicate targets can occupy both pair slots. The resulting
index is deliberately artificial. The largest completed window sample
stayed under 16 MiB with one worker. It measured 12,992,516 bytes.
Including the other live buffers, discovery alone reached 17,260,993
bytes on that worker. Fitting then accepted 559,616 hits
for one candidate. A fit hit takes 24 bytes and the vector had room for
1,048,576, making 24 MiB. The discovery buffers had already been freed.
Fitting consults raw postings, including lists omitted from discovery.
A check on scanned list lengths alone would miss this cost.

## What was live together

The table gives bytes at separate high points of the first observed
run with ordinary vector growth. Worker means the largest simultaneous
working payload on any one worker. Request includes shared data and
the private answer while it belongs to the call. The right column
counts the payload of the returned answer again for comparison only.

| Case | One worker | One-job request | Largest worker of three | Three-job request | Answer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Normal | 226,270 | 257,342 | 201,664 | 594,026 | 786 |
| Long | 490,072 | 540,185 | 490,072 | 1,103,745 | 770 |
| Gap | 211,610 | 220,074 | 211,610 | 532,350 | 1,044 |
| Wide | 35,524,625 | 35,641,385 | 42,802,725 | 114,290,391 | 450 |
| Skew | 25,183,560 | 25,200,792 | 25,183,560 | 50,383,936 | 786 |

The borrowed PCM spans 288,000 to 4,160,000 bytes. Prepared vector
and path capacities span 8,394,189 to 16,066,602 bytes. Neither enters
the table. The client's index construction, progress capture, diagnostic
searches and event recorder are separate too. The recorder can hold up
to 200,000 events per call, each with a string reference and five words,
plus spare capacity. Timing and process memory include these costs.

During the three-worker wide peak, three collection buffers held
50,331,648 bytes together and their grouped copies held 54,908,928.
Two fitting workers on skew held 50,331,648 bytes together. Scratch
sizes depend on which rungs a worker claims and what it previously
grew. In contrast, ordering results by job position gives the same
[answers](../experiments/1571-dense-parity.md) across these schedules.

## What the meter misses

An event records a change in owned capacity at a probe. No allocator
hook runs. On the full window path an independent sample reads vector
capacities directly. Elsewhere a probe can miss short overlaps or keep
a charge across a handoff. For example, the block schedule counts all
rung slots through the discovery call, even after a block drains. Its
slots are larger in the trial because each completed payload carries a
meter. Merged lines are observed again at the caller. During suppression
the input sample includes chain indexes until the loop ends, including
any already discarded. The worker result arrays remain counted through
join. The compacted return and the next caller sample can leave a gap.

The ring and FFT input, output, scratch and window are visible.
Opaque plan storage, sort workspaces, allocator rounding and caching,
thread stacks, some short-lived collections, gap join copies and
formatting temporaries are outside the observations. This is a sampled
history of selected payloads. RSS covers different memory and can rise
after the last owner releases a vector.

## What a caller could rely on

The [prototype](dense-memory/meter.rs) reserves room for a replacement
before growing a collection, grouped hit, aligned hit, cluster range
or fitted hit vector. Workers share the same request counter. If the
old and new allocations cannot coexist, the worker signals refusal
without waiting. The caller gets an error after workers join and
can retry against the same immutable index. [1573](../experiments/1573-growth-refusal.md)
checks this at a tight limit. A different schedule may fit under a
limit that failed once.

The counter caps admitted bytes for those five families. The allocator
may supply more space than requested before the code can detect and
discard the excess. Explicit replacement also forces copying where
ordinary growth might extend in place. The other measured allocations
alone reached 935,948 bytes on long with three workers in the first
budget run. Most of the measured peak on small inputs can lie outside
the five families. Other calls would have their own counters.

The smallest useful production experiment would pass a request budget
explicitly through discovery and refinement, return a distinct error
through the existing join path and test all five families before
growth. Keep the scope visible to callers. A bound on the whole
operation would also need limits on input duration, concurrency,
intermediate and returned evidence, and separate treatment of sorting
and FFT allocation. We have no process memory limit or proposed default.

Keep this prototype outside the product. A shipping change needs new
approval, direct prepared and CLI comparisons and the [staged regression
procedure](../evaluation.md#before-changing-detection) at both scales.
Inspect each sweep before any set scans. Keep the failures and the
checked comparison restrictions. Generated signals cannot replace that
comparison or establish accuracy.
