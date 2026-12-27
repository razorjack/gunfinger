# Updating the packed index after a library edit

All 15 incremental edits gave the same ordered evidence and plays
as building from scratch and searching the whole query. Keeping earlier
detections would have left stale evidence in 23 file comparisons.
We reused the pairs of unchanged records and reran the search.

[Plan](../experiments/1490-index-updates.md) and
[standalone client](index-updates/README.md).

## What can survive an edit?

A posting packs the file's position in the current array and the
anchor frame into four bytes. A file can keep every pair and still
change position. Inserting a file before the first existing file,
for example, increments every existing ID. Saving the old integer
would associate the frame with the wrong file.

The [prototype](index-updates/src/update.rs) takes the prepared index,
explicit removals and new or replacement peak records. It sorts file
keys and maps old IDs to their destinations. Replacing a record
discards its postings even if the key, size and timestamp match.
The caller has to know that the content changed.

1. Clear the previous scan policy. Generate pairs only for incoming
   records. Stable sorting by hash and destination ID preserves the
   generator's order within a file, including repeated frames.
2. Visit the old lists in order. Discard removed and replaced IDs.
   Compact the survivors and rewrite changed IDs. Since surviving
   keys keep their relative order, this leaves each list sorted by ID.
   Update every end offset as the compacted list closes.
3. Extend the posting vector and merge from the back. At each step
   the number of unplaced additions equals the distance between
   the next output position and the next unread survivor. We can
   always write the larger ID without destroying an unread posting.
   Once all additions are in place, the remaining prefix is final.
4. Rank all nonempty lists again.
   Discovery skips only lists strictly longer than the boundary.
   Refinement reads the raw lists, narrowing by ID above 64 postings.

For H possible hashes, L nonempty lists after the edit, P old postings,
D incoming postings and F total old and incoming files, the main costs
are O(F log F) for key mapping, pair generation on incoming records,
O(D log D) for sorting, O(H + P + D) for updating the vectors and
O(H + L log L) for ranking. A full query and regrouping follow.
The offset pass alone visits over two million slots on a small edit.

The only persistent search arrays are the ordinary four-byte offsets
(one per hash plus a sentinel) and four-byte postings. The offset
table gives constant-time slice access. The frame locates the hit and
the local ID supports per-file grouping and lookup. No per-posting
key or reverse map survives an update. During edits we also need the
file mapping, incoming hash and posting pairs (eight bytes per pair),
stable sort scratch and temporary points and pairs for an incoming
record. Growth can reallocate the posting vector. It keeps spare
capacity after removals. Ranking uses temporary 32-bit lengths.

## How much work remains?

For the first batch of copies, all 37,718 existing postings survived.
The earlier file keys moved later in ID order, so compaction changed
every ID. Merging then moved every survivor again. Replacing just
one file under its old key left all 56,474 surviving IDs unchanged
but still required 56,472 writes in compaction and 56,439 moves in
the merge. An ID that stays the same can still change array slot.

Across the [15 edits](../experiments/1492-index-work.md) we kept
695,592 of 912,042 target postings and wrote surviving postings
1,042,401 times. This trades pair generation for array work.
The comparison covers neither the cost of obtaining peaks nor
the time or memory an app would need on a large library.

## What should a caller keep?

The [search comparison](../experiments/1491-index-parity.md) counts
one observation per file in each state, including empty results.
Of 171 retained file checks, 137 returned nothing. The evidence
changed in 23 of the remaining 34.
Two changes even affected the hit count. Exact segment equality
matters when grouping copies. See the [earlier exchange](2026-12-27-old-evidence.md).
The experiment tested no selective invalidation rule. Keep the
whole-query search and regrouping as the reference.

These are dependent edits on three constructed inputs. They test
agreement with the current matcher, including any mistakes it makes.
They establish neither accuracy nor a speed advantage. The adapter
belongs only in scratch. The experiment consumes the old index and
does not protect a reader partway through an edit. Before choosing
an interface, test cancellation during updates and search, progress,
and bounds on memory and worker use across concurrent requests.
Check that a cancelled edit leaves the previous complete index usable.
