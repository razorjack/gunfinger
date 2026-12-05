# 0330: the invariant engine's store and index at the NAS collection's size

**Question** (brief 92, registered in `56f853d`; descriptive, no bar). What do version 0's store and index cost and hold at 40,688 files (4,261 hours), and what does a lookup read there: buckets, postings per lookup, the chance hits per asset and window, the time per query?
**Method.** Store: `invariant-store --sources-from ~/.local/share/gunfinger/nas-dnb-peaks` into `work/invariant/peaks-nas/` (build `s92-b`, FFmpeg 9.0.2, 32 jobs at `nice -n 10`; two runs, the first stopped from outside at 21,262 records and resumed). Index and runs: build `s92-h` (the merge `42ebf4c`), `invariant-nas` in `work/s92/w`: `stats` on the whole index (the corpus's 265 records and the collection's 40,666 less the 243 copies corpus files stand for), the census of the sweep of seed 2026 (0331's run), and `cost --seed 2026 --queries 10`. **All times are rough**: session 91's runs (load 50-140) shared the store's first run, session 93's (load 70-110) everything from 16:00. Data: `data/0330-invariant-nas-index-stats.json`, `data/0330-invariant-nas-query-cost.json`, the census in `data/0331-invariant-nas-sweep-seed-2026.json`.

| | NAS scale (40,688 files) | 262 tracks (0300, 265 files) |
|---|--:|--:|
| Store: records; failures; size | 40,666 (every ladder source); 0; 3.8 GB | 265; 0; 26.4 MB |
| Store build | 1:44:46 for 21,262 + 1:18:40 for 19,404 records, shared; second run 95,000 s of CPU, about 75 times real time per thread by the records' share of the audio (0300: 82) | 48 s |
| Event points; per second of audio | 748,537,460; 48.8 | 5,266,788; 49.5 |
| Postings; per second; bytes per posting with the table | 302,620,412; 19.7; 8.01 (2.42 GB) | 2,114,792; 19.9; 8.99 |
| Index build (32 threads hashing, one sorting); peak memory of the run | 141 s; 5.3 GB | 4.8 s; 0.1 GB |
| Buckets in use | 97,128 of 524,288 (18.5%) | 81,393 (15.5%) |
| Postings per bucket in use: mean; median; 99th pct; largest | 3,116; 643; 34,140; 362,740 | 26.0; 7; 271; 3,008 |
| Share of postings in the fullest 1% of buckets | 47.0% | 49.2% |
| Postings a lookup reads: the index's own hashes; real queries (indexed; held out) | 6,423; 5,709; 5,003 | 55.9 |

- **The hash at scale.** 144 times the audio fills 19% more buckets and keeps the shape of 0300: half the postings in 1% of the buckets, the largest bucket 120 times larger. The bytes per posting fall to 8.01 as the offsets table (2 MB) is spread over more postings. The ladder's saved NAS index is 4.6 GB.
- **Postings per lookup.** 6,423 for the index's own hashes, a little under 0300's linear inference (8,600): the music's commonest hashes grow less than in proportion. A real 30 s query of the panel reads 5,709 postings per lookup (held out 5,003), so a 30 s query makes about 3.4 million hits and an hour of mix 340-480 million (the scans' census).
- **The chance level.** On the 180 held-out queries (20 recordings at nine speeds; nothing of them is indexed), 21.3 million pairs of an asset and a 10 s window have hits: mean 25.4 hits, median 15, 99th percentile 159, 99.9th 351, largest 2,927; **92.9% have 3 hits or more**, so version 0's first filter ("3 hits of an asset in a window") passes nearly every pair, as session 89 inferred. The indexed queries' census is the same (93.0%; median 16). What separates a play from chance at this size is the alignment (offset within 4 steps, span, shift) and the chains, not the count of hits (0331).
- **Cost of a query** (90 queries of 30 s, one at a time; load 70-100): analysis 0.30 s on one thread; search 1.47 s on one thread, 0.71 s with the query's 3-4 windows on threads (median total 0.94 s, slowest 1.84 s). At 212 indexed files the search took 0.0126 s (0303): 116 times longer for 191 times the assets. Per hour of mix, the scans' search on 32 threads: 19.5-24.4 s (0331), against the ladder's 24 s per hour at NAS scale (roadmap). Session 89's inference of 1.9 s per 30 s query holds within a quarter.

**Conclusion.** Version 0's store and index scale without a limit reached: 302.6 million postings at 8 bytes each in 2.42 GB, a build of 141 s, no field near its width (40,688 of 65,536 assets; postings far below 2^32). A lookup reads about 6,000 postings, and 93% of an asset's windows hold 3 chance hits or more, so the first filter no longer filters; the search costs about 1.5 s per 30 s query on one thread. Rests on the whole collection (index) and on the sweep's 80 recordings (census). Limits: rough times on a shared machine; one collection.
