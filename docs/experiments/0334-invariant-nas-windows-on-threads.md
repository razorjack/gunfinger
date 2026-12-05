# 0334: the invariant engine's search with its windows on threads, at NAS scale

**Question** (brief 92, candidate (a): a refactor that changes no answer, checked by identical detections, not counted against the two changes). Version 0 searched a query's 10 s windows one after another on one thread. Run on threads, with the lines sorted back into the order (asset, window), does it give the same detections, and how much faster is it at NAS scale?
**Method.** The identity check at 262 tracks (brief 92, 13:39, 13:50, 14:19, and after each merge): the sweep of seed 2026 and the three scans with builds `s92-c`, `d`, `f` and `g` against session 89's reports (0301, 0302), timing fields left out (`work/s92/compare262.py`); with `s92-h` and `s92-final`, which merge master and so apply 0304's rule, the detections against session 89's and the whole reports against session 91's final build. At NAS scale: build `s92-h`, `invariant-nas scan stakka-skynet-knowledge` with `--jobs 1` in `work/s92/w1` (17:20-17:49) against 0331's run on 32 jobs (17:01-17:04). `--jobs` sets the threads of the index build, the analysis and the search alike. Times rough: the one-thread run shared the machine with session 93 and with 0332's and 0333's runs (it had 79% of a processor: 1,373 s of user and system time in 1,732 s), the 32-job run with session 93 (load 90-115). The query cost is 0330's (`cost`, one query at a time). Data: `data/0334-invariant-nas-windows-on-threads.json`. No acceptance rule is involved; the comparison is of whole reports.

| Stakka scan (56 min of mix), NAS index | 1 thread | 32 jobs (0331) | ratio |
|---|--:|--:|--:|
| Index build (hashing on threads, one sort) | 1,541 s | 141 s | 10.9 |
| Analysis of the mix | 17.0 s | 2.5 s | 6.7 |
| Search; per hour of mix | 144.7 s; 155 s | 22.9 s; 24.4 s | 6.3 |
| Wall; peak memory | 28:52; 5.22 GB | 3:28; 8.43 GB | |
| Detections; tracks; census; detections of files that do not play | 1,931 | 1,931 | identical |

- **The answers.** At 262 tracks, each of four builds gives session 89's sweep (720 queries) and scans (51, 19 and 18 detections) exactly: assets, times, speeds, windows, hits, confidence and order, ties included. The two merged builds give the same detections; only the confidence of five changes, by 0304's rule (35 and 39 hits in the sweep; 32, 22 and 21 in Nocny). At NAS scale, the scan on one thread and the scan on 32 jobs give the same report apart from three timing fields.
- **The time.** A mix's search splits into its 337 windows, and 32 jobs search it 6.3 times faster than one thread on this 16-core machine under load. A single 30 s query has only 3-4 windows, so running them on threads makes it about 2.1 times faster (search 1.47 s to 0.71 s; 0330). In a sweep the queries already run on threads (4.57 s per query with every thread busy).
- **The cost at NAS scale on one thread.** 155 s of search per hour of mix and 26 minutes of index build. On 32 jobs: 24 s and 141 s; the ladder takes about 24 s per hour of mix at NAS scale (roadmap, "Where search time goes").

**Conclusion.** The search with its windows on threads gives version 0's detections exactly, at 262 tracks on six builds and at NAS scale on one mix, and searches a mix 6.3 times faster on 32 jobs than on one thread. At NAS scale it brings version 0's search per hour of mix to the ladder's. Rests on seed 2026's sweep (80 draws of 79 distinct recordings) and 27 referenced tracks at 262 tracks, and on one mix (11 referenced tracks) at NAS scale; times rough on a shared machine.
