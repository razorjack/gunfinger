# Why do old detections change after a library addition?

**The changed first-pass scan decisions reproduced all 30 changes
to old detections.** Replacing those decisions worked in both
directions. The six split groups paired an old detection with a newly
searched copy. Recomputing both sides under the rebuilt policy restored
all twelve copy groups in their original order.

This is a diagnostic of the [watcher](2026-12-27-id-watcher.md)
under [decision 24](../decisions-queue.md#24-embedding-gunfinger).
The [registration](../experiments/1470-old-evidence.md) specifies
the [matrix, sources and checks](old-evidence/README.md).
The [unchanged replay](../experiments/1471-watcher-replay.md)
reproduced the capture and score before the new runs.
We kept the whole query, same PCM, combined fitted search, one grid,
one worker and 240 hits in at least three windows. The comparison
is against a clean rebuild, including any errors it makes.

## Exchanging the decisions

The first pass looks for lines of aligned hits. It skips frequently occurring
hashes, using the rank of each posting list by length across the
whole library. It retains all lists tied at the cutoff. The later
measurement reads the raw lists, including those omitted during
discovery. It measures the candidate file at a speed fitted from
its chain of first-pass lines.

The public trace reports ordered summaries of distinct first-pass
lines. It clamps negative source starts to zero. Chain indices are
available only for detections that survive the search. All line and
chain comparisons below refer to these summaries and surviving chains.

The [historical contrasts](../experiments/1472-scan-exchange.md)
cover 22 updates of 18 mixes from two noise families. Each update
checks the same two old keys even when neither returned anything.
We compared the actual slices returned for scanning with the raw
postings and independently ranked nonempty lists by length. All 44
old and full indexes had ties across the nominal cut. Counting each
hash once per update, 5,084 old lists became available and 2,256
became skipped. The rebuilt index skipped another 831 lists that
had no old postings.

| Index and policy compared on old keys | Reference | Different line summaries / 44 | Different surviving chains / 44 | Different detections / 44 |
|---|---|---:|---:|---:|
| Old, old policy | Rebuild | 40 | 30 | 30 |
| Old, rebuilt policy | Rebuild | 0 | 0 | 0 |
| Rebuilt, old on common hashes | Old search | 0 | 0 | 0 |
| Same, also admit every novel hash | Old search | 0 | 0 | 0 |
| Change policy on old index alone | Old search | 40 | 30 | 30 |
| Change common decisions on rebuilt index alone | Rebuild | 40 | 30 | 30 |

Common hashes are present before the addition. The reverse intervention
kept the rebuilt decisions on novel hashes. Admitting all novel
hashes preserved every old line summary but changed added detections
in 21 of 50 file comparisons across nine updates. Two possible
detections appeared. The old policy alone cannot specify a complete new answer.

Each of the 30 old detections changed in fitted speed and source end.
On 18 the source start changed too. The largest differences were about
0.000002234 in speed ratio and 11.19 microseconds on the source clock.
Only one hit total changed, from 2,233 to 2,245 on the second family's
short mix. We counted every difference. The confident keys, query
endpoints and order stayed the same. The remaining 14 old keys had empty results on
both sides. At fixed policy even the ordered line summaries and
selected chains for old files agreed despite different local IDs,
neighbouring postings, list lengths and other candidates. We verified
the raw posting sequence per file from its peak pairs. These controls
showed no residual difference in the measured fields on these fixtures.
They do not measure the effect of arbitrary reordering within a file.

## One copy in detail

On the first family's copies update, the old index kept lengths up
to two. Of 34,156 lists, 322 were longer and 2,888 tied at two.
The rebuild kept lengths up to five. Of 53,150 lists, 325 were longer
and 648 tied at five. We inspected the first changed aligned posting
of m on the unity turntable rung in window zero. The query points
there have the same context in the first 120 s block and in the full
query. A pair at frame 4.421875 matched a posting at frame 4. The
old search skipped this length-three list. It grew to five and landed
on the new cutoff, so the rebuild scanned it. Both old files held it.
The implied offset is −0.421875 frames, or −6.75 ms. Including that
value in the old first line's 889-hit mean predicts 0.157584 ms
instead of 0.165354 ms. This agrees with the observed single-flip
mean to the precision shown.

| Old file m | First-pass hits in the four selected lines | Fitted speed | Fitted hits |
|---|---|---:|---:|
| Old search | 889, 948, 930, 902 | 0.9999909753802547 | 3,709 |
| Old search with that list admitted | 890, 948, 930, 902 | 0.9999912051614405 | 3,709 |
| Rebuilt policy on either index | 897, 944, 940, 894 | 0.9999907792545247 | 3,709 |

The [tabulation](old-evidence/summary.py) reconstructs the three slopes
from the reported line centres in seconds. Rounding differs from the
fit in frames by less than 4 × 10⁻¹⁶ here. We used the original values
for all comparisons. All these lines came from the same rung.
Their offsets and weights matter because [chain_speed](../../crates/gunfinger-core/src/search/chains.rs)
fits the slope of reference time against query time through the line
centres, weighted by hits. The [fitted measurement](../../crates/gunfinger-core/src/search/refine.rs)
kept the span 0 to 39.76025 s here. The source end moved from
39.76003987306773 to 39.76003889080518 s on the full exchange.
The [copy comparison](../../crates/gunfinger-core/src/plays.rs)
requires identical ordered segments after substituting just the file
ID. The stale segment therefore fails even at equal hit counts.

The single change affected both old keys and reproduced neither
rebuilt detection. It left the old copy split. Switching a list
affects every occurrence on every rung. The trace exposes distinct
lines and surviving chain indices, without the individual contributing
hits or every discarded cluster. We cannot assign the fitted change
to one posting or say that every changed list was necessary.

## Order and reuse

Retaining old evidence preserved all six groups of two new copies
(a and b) and split all six pairs containing an old file and its new
copy (m and d). The four exact stale results were empty loop cases.

With full skip decisions on both subsets we recovered all 50
added-file results and all 44 old-file results, including absences.
Concatenating the old and new results in that order matched the raw
global sequence only 13 times in 22 updates. Remapping to full IDs
and grouping again matched every ordered play. Reversing the full
input order in the representative update changed global order but
preserved every file's detections. In particular d preceded m at 3,709
hits before reversal, and m preceded d afterwards. Stable keys alone
do not determine which equally strong detection comes first.

The conservative test marks all old holders of every hash that
switches between scanned and skipped. In the historical study it
marked all 44 old keys, including 14 unchanged absences. This leaves
no test of retaining an old result. A changed scan decision on a
file's hashes is insufficient to predict that its detection changes.

The [separate fixtures](../experiments/1473-retaining-evidence.md)
exercised two different limits on reuse.

- Adding 64 constructed records with one pair each moved a single
  list from one posting to 65. The cutoff remained three. Only m
  held that hash before the change. Its speed and source end changed.
  The untouched n remained confident and z remained absent. Reusing
  both old results and regrouping with recomputed m and the empty
  additions matched the full result. The test exercised both forms
  of posting lookup directly. We did not observe a specific visit
  by refinement to that long list.
- On the short excerpts both old chains changed but neither fitted
  detection did. The possible old detection and new copy merged
  at 357 hits in two windows. The 38-hit weak detection in two
  windows appeared only before grouping. Direct comparison preserved
  both grades. No weak addition tested the new-only projection.
  Both files were marked, so this fixture tested no retention.

Across the two fixtures we retained one positive and one absence.
The repeated captures test determinism.

## What follows from the implementation

For this search, with identical query points, unchanged ordered
postings for a file and unchanged scan decisions on every hash it
holds, [line construction](../../crates/gunfinger-core/src/search/lines.rs)
receives the same ordered hits for that file. Hashes absent from it
cannot add hits to it. Lines compete within a file and window.
Chaining, suppression and refinement operate per file. Refinement
uses the same file's raw postings whether it filters the whole list
or looks up that file's slice. These dependencies explain why a file
outside the marked set can retain its own rows under those conditions.
They do not preserve cross-file order, prove that all marked files
must change or specify how to update an index. We selected retained
rows after searching every file. We measured no savings.

For the next index comparison keep a whole-query clean rebuild as
reference after additions, removals and replacements. Check all of
the following before considering reuse.

1. Compare file keys and the exact ordered posting frames of each
   key, including multiplicity. Check new, vanished and surviving
   hashes, global lengths, the nonempty count, boundary ties and
   actual scan slices. Keep skipped lists available for refinement.
2. Invalidate changed records and check every surviving holder of
   changed decisions. Verify every retained key separately, including
   empty, weak and possible results. Include a replacement under the
   same key. Require unchanged input and settings for reuse.
3. Preserve the rebuild's ID mapping and tie order. Check raw
   order separately from ordered plays. Regroup all files, including
   old plus new copies and two new copies. Remove one copy and
   replace another. Check representative, member order, both clocks
   and complete evidence. No tolerance for a near match.

These tests do not establish accuracy on music, equivalence for
other playback or grading modes, or a production cache contract.
The [shared operation](../adr/0031-embedding-gunfinger.md) and its
defaults are unchanged.
