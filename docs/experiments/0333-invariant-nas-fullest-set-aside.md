# 0333: the fullest 1% of buckets set aside (`--set-aside-fullest 1`) at NAS scale

**Question** (brief 92, "The changes registered (14:25)", commit `819d671`, before any scored run at NAS scale). The fullest 1% of the buckets in use hold 47% of the postings (0330). If lookups skip those buckets, does the search get faster while the answers stay? Registered failure, if any holds: the mean search time per 30 s query (one at a time, one thread, `invariant-nas cost`) falls by less than 30%; **an indexed query or a referenced track that version 0 answered is not answered**; a confident wrong detection or wrong entry appears that version 0 did not have; **the weakest right answer at any speed holds less than 50% of version 0's hits on the same query.** Expected: postings per lookup and search time fall by a third to a half.
**Method.** As 0331 (build `s92-h`, `work/s92/w`, the sweep of seed 2026, three scans, `cost --seed 2026 --queries 10`), with `--set-aside-fullest 1`: a bucket is skipped when it holds more postings than the cut the ladder's rule gives for the fullest 1% of the buckets in use (34,075 postings in the sweep's index). Run after 0332, as registered; on its own, not combined. **Acceptance: experiment 0304's rule** (40 hits in 3 windows). Comparison: `work/s92/eval_change.py`. Data: `data/0333-invariant-nas-fullest-1-*.json`.

| | version 0 (0331) | fullest 1% set aside |
|---|--:|--:|
| Hits per fingerprint: indexed; held out (the census) | 5,709; 5,003 | 1,498; 1,556 |
| Pairs of an asset and a window with 3 hits or more, held out | 92.9% | 73.2% |
| Sweep: indexed queries answered; held-out queries with a confident detection | 540; 7 (the remix) | **538**; 7 (the same) |
| Right answers' hits against version 0's, same query: median; least | 1; 1 | 0.75; **0.37** |
| Weakest right answer (3 windows); strongest other: remix aside, 2 windows; 3 windows | 47; 43; 28 | 33 (not confident); 29; 13 |
| Scans: tracks; wrong entries; weakest right answer | 40 of 40; 0; 619, 391, 54 | **39** of 40; 0; 459, 313, 50 |
| Scans: strongest detection of a file that does not play; detections per mix | 30, 23, 35; 1,931, 955, 1,138 | 14, 23, 13; 81, 137, 92 |
| Search per 30 s query, one thread; with the query's windows on threads | 1.47 s; 0.71 s | 0.29 s; 0.13 s |
| Search per scan, 32 threads; index build | 16.8-22.9 s; 136-156 s | 2.2-2.4 s; 81-92 s |

- **The time.** The search on one thread falls by 80%. The machine was less loaded during this cost run (load 28-53 against 70-100), and the analysis, which the change does not touch, also took about half as long (0.16 s against 0.30 s); measured against the analysis, the search still falls by about 63%. The time criterion is met either way.
- **What is lost.** Two indexed queries at +8%, Cause 4 Concern's Synergy and Abduction, keep a right detection in 3 windows at 33 and 39 hits (47 each in version 0), below the rule's 40. Nocny's track 12, The Kraft's Stab 2 Def, falls from 157 hits in 14 windows to 33 in 6, below the rule. The median right answer loses a quarter of its hits, and the worst loses 63% (Aquasky's Spectre at +8%, 206 to 77; in the scans Klute's We R The Ones VIP, 452 to 140): the right answers' hits lie in the common buckets as much as the chance hits do, and some tracks more.
- **What is gained.** Chance hits fall by 69-74%, other detections by 90% (3,531 to 344 in the sweep) and by 86-96% per mix, and the strongest detection in each mix of a file that does not play falls to 13-23 hits. The margin does not widen: the weakest right answer falls with the chance (33 against 29 in hits, against 47 against 43 in 0331).

**Conclusion.** The change fails two registered criteria: it loses 2 indexed queries and 1 referenced track, and one right answer keeps 37% of its hits. It meets the time criterion (search 80% faster on one thread, about 63% after the load is allowed for) and adds no wrong answer. Setting aside the fullest buckets removes right and chance hits alike, so it buys time but not a margin. No third arm ran: the registration allowed one only if a change passed. Rests on the 60 indexed and 20 held-out recordings of seed 2026 and the 40 referenced tracks of three mixes; one seed; times rough.
