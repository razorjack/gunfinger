# 0600: what each engine costs by stage on the development mixes, timed alone

**Question** (brief 118, step 1; no bar). Per hour of mix, what does the ladder's search cost at 262 tracks and at NAS scale, how much of it grows with the number of rungs, and what does the invariant pass (analysis, search, its index) cost beside it? Does the stop rule end the session?
**Method.** The three development mixes (seen; 10,148 s, 2.82 h), each process alone on CPUs 12-15 and 28-31 with 8 jobs (other sessions loaded CPUs 0-11 and 16-27, load 30-90; memory bus shared, so times are indicative). CPU = user + system from `/usr/bin/time -v`. Ladder: build `s114-final` (the full scan, `b1.sh`) and `s118-dev` (`b2.sh`: `--rung-schedule` with no rung in any window, which leaves loading the index and decoding, and with the rung at 1.0 alone); the all-rungs schedule gives the full scan's report byte for byte (smoke run). Invariant pass: version 1's dense query at quota 40 under the union over the ladder's range (`b1.sh`), and the same with `--stretches` selecting no window (`b3.sh`), so that the difference is the search's CPU. Sums of the three mixes; per mix in `work/s118/logs/`.

| Three mixes | Ladder, NAS | Ladder, 262 | Invariant pass, NAS | Invariant, 262 |
|---|--:|--:|--:|--:|
| Process CPU, s | 2,026.7 | 343.8 | 3,237.3 | 127.1 |
| Loading the index and decoding (no rung) | 51.5 | 28.1 | 2,630.5 (building its index, analysis, decoding) | - |
| **Search CPU, s** (per hour of mix) | **1,975.2 (701)** | 315.7 (112) | **606.8 (215)** | search wall 1.5 s |
| Search with one rung (1.0) | 30.7 | 4.2 | - | - |
| Per rung, s (linear in the rungs) | 24.0 | 3.85 | - | - |
| Analysis | inside the rungs | inside the rungs | wall 11.4 s; CPU at most 91 (8 threads) | wall 11.0 s |
| Index: building or loading, wall | load and decode 6.8-9.6 s per mix | 3.5-4.6 s | build 123-143 s per run (about 850 CPU s) | - |
| Peak resident memory | 4.8-5.2 GB | 0.15-0.20 GB | 10.2-10.9 GB | 0.23-0.24 GB |

- **What grows with the rungs.** The search with one rung costs 30.7 s of the 1,975.2 at NAS scale, so in a linear model 24.0 CPU s per rung for the three mixes and 6.7 s that do not grow (chaining, and the second pass of the few candidates one rung finds): 99.7% of the ladder's search goes with the number of rungs. The second pass is attributed to the rungs in this model, since the full ladder finds more candidates; it is not timed apart. At 262 tracks a rung costs 3.85 s, mostly its own analysis of the query (peak extraction at that speed), so at NAS scale about 16% of a rung's cost is analysis and 84% lookups and lines (by difference; the 262-track lookups are not zero, so 16% is an upper bound).
- **The invariant pass.** Its search costs 606.8 CPU s for the three mixes (171.8, 180.3, 254.7), 31% of the ladder's search; 8 times its search's wall time would have charged 703 s. Its analysis takes 11.4 s of wall time and at most 91 CPU s. Its index is built from the store on every run (126-143 s on 8 CPUs, about 850 CPU s, 10.2-10.9 GB resident), against 7-10 s to load the ladder's saved index and decode (4.8-5.2 GB). A saved invariant index does not exist; its loading time is therefore not measured.
- **The stop rule.** The schedule (margin 3, spread 3; 0601) chooses 37.9% of the window-rung pairs of the three mixes (9,580 of 27,634, 6,668 of 22,796, 15,298 of 32,882). At 24.0 s per rung for all windows, the restricted first pass would cost about 0.379 x 1,968.5 + 6.7 = 752 s; with the invariant search and analysis (at most 698 s) the cascade's search is about 1,450 s, **73%** of the ladder's 1,975 s before any fallback. That exceeds the session's budget of half (50%) and lies under the adviser's 75%.

**Conclusion.** The ladder's cost at NAS scale is almost all per rung (99.7%), so restricting rungs cuts it in proportion. But the invariant pass's search alone is 31% of the ladder's, and the schedule keeps 38% of the rungs, so the stop rule's estimate (73%) fails the 50% budget before the run. Brief D9 says what follows. Seen data; three mixes of 40 referenced tracks.
