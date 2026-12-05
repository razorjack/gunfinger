# 0335: both engines at NAS scale, the closing table of session 92

**Question** (brief 92, step 4; no bar). Side by side, at the NAS collection's size, what do the ladder and the invariant engine (version 0 and the two registered changes) answer, at what margin and at what cost?
**Method.** No new run. The ladder: `session-78-linux-nas`'s sweep of seed 2026 and three scans (default matcher), its saved index and its store. The invariant engine: 0330-0334, build `s92-h`; the sweep's index holds 40,563 assets and the scans' 40,688, as the ladder's. Acceptance for the invariant engine: **experiment 0304's rule** (40 hits on one chain in 3 windows); the ladder's own rule for the ladder. "Other" is any detection of another recording on an indexed query and any detection on a held-out one; the remix is the held-out Cool Rock Stuff found in Cool Rock Shook Ones, which both engines name confidently on the same seven queries. Times rough: each run shared the machine (sessions 91 and 93, or the other variant runs).

| At NAS scale | Ladder | Invariant v0 | `--pitch tied` | `--set-aside-fullest 1` |
|---|--:|--:|--:|--:|
| Sweep: indexed queries answered (of 540); wrong answers | 540; 7 (remix) | 540; 7 (remix) | 540; 7 | **538**; 7 |
| Right answers' hits: median at 0%; weakest; weakest confident | 1,096; 704; 704 | 357; 47; 47 | 357; 47; 47 | 263; 33; 48 |
| Other detections over 720 queries | 31,459 | 3,531 | 753 | 344 |
| Strongest other: all; remix aside | 282; 100 | 85; 43 | 84; 43 | 58; 29 |
| Weakest right ÷ strongest other, remix aside | 7.0 | 1.09 | 1.09 | 1.14 (confident: 1.66) |
| Scans: tracks (of 40); wrong entries | 40; 0 | 40; 0 | 40; 0 | **39**; 0 |
| Scans: weakest right answer (Stakka, 2003-03-29, Nocny) | 1,764, 3,164, 386 | 619, 391, 54 | 619, 388, 53 | 459, 313, 50 |
| Scans: strongest file that does not play | 94, 146, 197 | 30, 23, 35 | 30, 23, 32 | 14, 23, 13 |
| Scans: detections per mix | 4,254, 4,997, 4,162 | 1,931, 955, 1,138 | 269, 188, 303 | 81, 137, 92 |
| Search per hour of mix, 32 jobs | about 24 s (roadmap, an earlier measurement) | 19.5-24.4 s | 10.6-14.3 s | 2.0-3.1 s |
| Search per 30 s query, one thread | | 1.47 s | | 0.29 s |
| Store (files' bytes); index in memory | 2.87 GB; 4.58 GB saved | 3.76 GB; 2.42 GB, built in 136-156 s | same | same (built in 81-92 s, lighter load) |

- **Both engines answer everything at this size** (version 0 and the ladder: 540 of 540 queries, 40 of 40 tracks, no wrong answer but the remix both name). Each query's detection of its own file keeps exactly its hits from 262 tracks; on 14 queries another rip in the collection scores a little higher.
- **The margin is the difference.** The ladder's weakest right answer holds 7 times the hits of its strongest other detection in the sweep and 2-22 times in the scans; version 0's holds 1.09 times in the sweep and 1.5-21 times in the scans (Nocny: 54 against 35). Version 0 counts about a third of the ladder's hits on a right answer at 0% (medians 357 and 1,096; 23% at the median over all 540 queries), while each of its lookups reads about 6,000 postings at this size and 93% of the (asset, window) pairs a query touches hold 3 chance hits or more (0330). Its weakest right answers and its strongest other detections therefore meet near 40-50 hits, where 0304's rule draws its line.
- **Neither change widens the sweep's margin much.** The tied pitch removes four in five chance detections, but the strongest other detections are related recordings and stay. Setting aside the fullest buckets makes the search five to ten times faster and removes chance hits faster than right ones on the whole, but the weakest right answers lose the most and 3 answers are lost; the ratio rises to 1.14 (1.66 among confident answers), and in the Nocny scan to 3.8.
- **Cost.** At 32 jobs version 0 searches an hour of mix in about the ladder's time, from a smaller index (2.42 GB against the ladder's 4.58 GB saved index), with a store about a third larger (3.76 GB against 2.87 GB).

**Conclusion.** At the NAS collection's size, version 0 matches the ladder in what it answers and in search time, and falls short of it in margin: its weakest right answers (47 in the sweep, 54 in a mix) sit just above its strongest other detections (43 and 35), where the ladder keeps a factor of 7 in the sweep and 2-22 in the scans. Neither registered change widens that margin enough to pass its registration. Rests on 80 sweep draws of 79 distinct recordings (60 indexed, 20 held out; one seed) and 40 referenced tracks of three mixes.
