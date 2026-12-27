# 1492. Which work did we avoid?

Recount [1491](1491-index-parity.md) under [1490](1490-index-updates.md).
Three generated queries from three families. No new input.

Across 15 edits, 171 of 255 target file instances kept their pairs.
Only 84 generated pairs again or for the first time, including 64
one-pair additions. Of 912,042 target postings, 695,592 survived
and 216,450 were new. Edits removed 216,450. The client renumbered
497,803 of the survivors. Compaction wrote 695,426 survivors and
backwards merging moved 346,975, counting second moves again. Vector
growth initialised 216,450 slots before insertion. Capacity grew
on three edits. The two update passes wrote 31,457,280 and 16,554,748
end offsets respectively. Ranking inspected all 31,457,280 lengths
again and sorted 676,995 nonzero lengths across edits.

The 8,388,612-byte offsets and four bytes per posting totalled
8,538,708–8,765,232 bytes for 37,524–94,155 postings. That is
93.09–227.55 logical bytes per posting on these tiny indexes.
The posting allocation reached 94,155 slots, with up to 225,776
spare bytes after edits. Incoming pairs occupied at most 452,384
allocated bytes. Ranking used up to 53,150 lengths (212,600 logical
bytes). These figures exclude file metadata, hashing temporaries,
sort scratch and allocator overhead. See [storage and complexity](../research/2026-12-28-index-updates.md#what-can-survive-an-edit).

Each run made 36 paired-arm searches and five extra queries observing
the isolated hash, 47,232,000 samples in total. With one search worker,
the first capture took 94.20 s and 52,760 KiB peak RSS, the repeat
98.37 s and 52,496 KiB. These include generation, both index paths,
checks and output on a shared host. Both captures and both audits
matched byte for byte. No benchmark or inference about accuracy.
