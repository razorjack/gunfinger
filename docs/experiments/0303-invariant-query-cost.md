# 0303: what a query costs under the invariant engine, beside the ladder

**Question** (brief 89, registered in `7b1f079`). How long do the analysis and the search of a query take under version 0 of the invariant engine (ADR 0026), beside the ladder's search of the same audio?
**Method.** Build `work/bin/s89-c` (commit `1ab9596`), FFmpeg 9.0.2, the Linux machine (Ryzen 5950X). `gunfinger-eval --work work/s89/w --engine ENGINE query-cost --seed 2026 --queries 10`: the first 10 indexed excerpts of the sweep's panel at its nine speeds, 90 queries of 30 s (MP3, 128 kbit/s), searched one at a time on one thread against the sweep's index (212 files; the held-out ones left out); decoding is timed apart. The invariant engine's time splits into analysis (the transform and the event points) and search (hashing, lookups, lines, chains). The ladder (default matcher, both ladders, 82 rungs) analyses the query again on every rung, so it has one time. Each engine twice. **Rough:** other work shared the machine (load 4-8 of 32 threads; session 90's runs among it), so the times are upper bounds by a small margin; the two runs agree to 8%. The mixes' times are those of experiment 0302's scans. Data: `data/0303-query-cost.json`.

| 30 s query, one thread, mean of 90 | Invariant, run 1 | run 2 | Ladder, run 1 | run 2 |
|---|--:|--:|--:|--:|
| Analysis | 0.1186 s | 0.1183 s | within the search | |
| Search | 0.0126 s | 0.0125 s | 0.480 s | 0.519 s |
| Total: median; slowest | 0.128; 0.161 s | 0.127; 0.166 s | 0.477; 0.513 s | 0.528; 0.580 s |
| Decoding, apart | 0.123 s | 0.124 s | 0.120 s | 0.133 s |

| Whole mix (0302; rough) | Stakka, 56:10 | 2003, 46:10 | Nocny, 1:06:48 |
|---|--:|--:|--:|
| Invariant: analysis on 32 threads; search on one | 0.9 s; 2.2 s | 0.8 s; 1.3 s | 1.2 s; 1.0 s |
| Ladder: decoding and search on 32 threads | 7.1 s | 5.3 s | 7.4 s |

- **A query.** 0.131 s under the invariant engine against 0.48-0.52 s under the ladder: 3.7 to 4.0 times less, at this library size. Nine tenths of the invariant engine's time is the analysis: 4.0 ms per second of audio (250 times real time on one thread), one FFT of 4,096 samples and the kernels' products at each of 125 steps a second. It is done once, whatever the speeds searched and for turntable and key lock together; the ladder's 16-17 ms per second of audio go into 82 analyses.
- **The search** takes 0.0126 s for a 30 s query (599 fingerprints, 21 µs each) at 212 indexed files. In the mixes it costs 13 to 34 µs per fingerprint, the most on the Stakka mix, whose plays give the most hits: every window's hits of an asset are tried at 41 slopes, so a strong match costs more than a miss. On one thread it took 1.0-2.2 s per mix, more than the analysis on 32.
- **With the library** (inferences, not measured). The analysis does not depend on the library. The lookups read postings in proportion to it (0300: 56 per lookup here, about 8,600 at the NAS collection's size), and the hits to align grow with them, so the search, a tenth of the time here, would dominate there: 0.0125 s times 150 is 1.9 s per 30 s query if nothing else changes, against 24 s per hour-long mix for the ladder at NAS scale (the roadmap's figure, 0.2 s per 30 s). The cost at scale is the open question, and it is the search's.

**Conclusion.** At 212 indexed files the invariant engine answers a 30 s query in 0.13 s on one thread, a quarter of the ladder's time, because it analyses the query once. Its search is cheap here and is the part that grows with the library; its alignment by 41 slopes and its lookups are single-threaded and unoptimised. Limits: rough times on a shared machine; one library size; no measurement at NAS scale; the ladder's figure covers both of its ladders.
