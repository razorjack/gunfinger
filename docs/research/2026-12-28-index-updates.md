# Updating the packed index after a library edit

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

1. Generate pairs only for incoming records. Stable sorting by hash
   and destination ID preserves the generator's order within a file,
   including repeated frames.
2. Visit the old lists in order. Discard removed and replaced IDs.
   Compact the survivors and rewrite changed IDs. Since surviving
   keys keep their relative order, this leaves each list sorted by ID.
   Update every end offset as the compacted list closes.
3. Extend the posting vector and merge from the back. At each step
   the number of unplaced additions equals the distance between
   the next output position and the next unread survivor. We can
   always write the larger ID without destroying an unread posting.
   Once all additions are in place, the remaining prefix is final.
4. Reset the old skip policy and rank all nonempty lists again.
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
