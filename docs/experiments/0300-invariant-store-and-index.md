# 0300: the invariant engine's store and index of the 265-file library

**Question** (brief 89, registered in `7b1f079`; descriptive, no bar). What do version 0's store and index of the corpus library cost and hold: build time, event points and postings per second of audio, bytes per posting, how full the buckets are, and each octave's share?
**Method.** Build `work/bin/s89-c` (commit `1ab9596`: Q 51.4, tile ±11 steps, after experiment 0299), FFmpeg 9.0.2, the Linux machine (32 threads), with nothing else running (load 2.4 before). `gunfinger-eval --work work/s89/w invariant-store` into an empty `work/invariant/peaks-262/` (the store's name is historical: the library holds 265 files, as the ladder's store does), then `invariant-stats`. Logs `work/s89/logs/4b-*.log`; data `data/0300-invariant-index-stats.json`. The ladder's figures are today's, from `fullest` on `work/peaks`.

| | Invariant, version 0 | Ladder |
|---|--:|--:|
| Files; audio | 265; 106,496 s (29.6 h) | the same |
| Store: points; per second of audio; record bytes | 5,266,788 event points; 49.5; 26.4 MB | peaks; 19.9 MB |
| Store build, 32 threads | 48.1 s wall; 1,113 s user and 190 s system CPU (82 times real time per thread, decoding included) | not measured today |
| Postings; per second of audio | 2,114,792; 19.86 | 7,927,686; 74.4 |
| Index bytes; per posting with the table | 19.0 MB; 8.99 (8 a posting, 2.1 MB of offsets) | - |
| Index build, one thread | 4.8 s | - |
| Buckets (lists) in use | 81,393 of 524,288 (15.5%) | 605,333 lists |
| Postings per bucket in use: mean; median; 99th percentile; largest | 26.0; 7; 271; 3,008 | mean 13.1 |
| Share of postings in the fullest 1% | 49.2% (of all buckets, 5,242) | 16.3% (of lists in use, 6,029) |
| Postings a lookup of one of the index's own hashes reads (its bucket, ratio within ±2) | 55.9 | - |

| Octave from | 110 Hz | 220 Hz | 440 Hz | 880 Hz | 1,760 Hz |
|---|--:|--:|--:|--:|--:|
| Event points % | 12.9 | 17.8 | 21.2 | 22.7 | 25.4 |
| Triplets after the quota % (by the anchor) | 19.3 | 21.6 | 19.2 | 22.9 | 16.9 |

- **Density.** 49.5 event points per second over the whole library, as the tile was calibrated on 12 files (48.5), and 19.86 postings per second: the quota of 20 binds in nearly every second, so the index holds a little over a quarter of the ladder's postings.
- **Octaves.** The triplets are spread nearly evenly: the two lowest octaves hold 30.7% of the event points and 40.9% of the triplets. The ranking by level (the two loudest partners, the quota by summed energy) leans towards the low octaves and does not let them take over; the top octave has the most points and the fewest triplets. Experiment 0299 has the same picture on 24 excerpts.
- **Buckets.** The 19 bits above the ratio reach 15.5% of their values. Part is by construction: of the eight values of each order field two cannot occur (an order of three numbers has six cases), and the interval fields limit each other (`|f3 - f2|` is at most `|f3 - f1| + |f2 - f1|`, each partner within 63 bins of the anchor). The rest is the music: half of all postings sit in 1% of the buckets, and the largest bucket holds 3,008 postings. The hash carries far fewer than 25 bits of information.
- **Lookups.** A query hash of this library reads 56 postings on average at 29.6 hours of audio, and a query makes 20 lookups per second. Both the postings read and the chance hits per asset and window grow in proportion to the library (an inference: at the NAS collection's 40,666 records, about 150 times as many, some 8,600 postings per lookup). Version 0's filter of "at least 3 hits of an asset in a window" will not hold there, and the fullest buckets will need the treatment the ladder gives its fullest lists (ADR 0014).

**Conclusion.** The store and index are small and quick at this size: 248 bytes of record and 179 bytes of index per second of audio, 82 times real time per thread to decode and analyse. The quota fixes the posting rate, the octaves share the triplets, and the hash's weak point is its spread: a sixth of the buckets in use and half the postings in 1% of them. Limits: one library of 265 files; no saved index format; the ladder's build time was not measured beside it.
