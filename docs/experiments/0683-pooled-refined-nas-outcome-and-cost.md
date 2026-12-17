# 0683: refined pooled places at the collection's size, the outcome and the cost

**Question** (brief 126, steps 4 and 5). What does the pair cost beside R, and is it the next research front end, a front end for filtered material only, or finished?
**Method.** No new run: 0680 (rules, seen data), 0682 (the registered result), the three registered runs' logs (`work/s126/logs/panel-*.log`, `/usr/bin/time -v`; the runs shared the machine with sessions 125, 127 and 128 at load 30-60, so times are indicative) and 0654 (the analysis, a single-thread probe).

| Cost | R | P2 (the pair) | P3 (pooled-3) |
|---|---|---|---|
| Registered panel, 5,753 queries, 7 jobs: wall | 32:37 | 32:46 | 35:11 |
| CPU seconds, user + system | 12,122 | 12,544 (+3.5%) | 14,343 (+18%) |
| Mean seconds per query, present / absent arm | 1.93 / 1.74 | 1.93 / 1.89 | 2.14 / 2.14 |
| Peak memory | 10.73 GB | 10.65 GB | 10.72 GB |
| Index build (40,048 collection and 265 corpus files) | 186 s | 150 s | 139 s |
| NAS store, 40,666 records | 3.8 GB (`peaks-nas`) | 3.7 GB (one store for P2 and P3) | |
| Analysis of audio (0654, 60 s, one thread) | 0.23 s | 0.66-0.70 s (2.9-3.0 times) | the same as the pair |

- **Search and memory are R's.** Pooled-3's points leave the index and the postings a query reads about as large as R's; the per-query search time is within the shared machine's noise for the pair. P3 reads the refined records and rounds each place, and used 14% more processor time than the pair here; the cause is not measured. The cost the pair adds is the analysis: about three times version 0's per second of audio, paid once per library file (5.9 CPU seconds per file at 262 tracks, 0654) and once per query. A shorter frame for the upper octaves would cut it to the base's but changes 0.5% of points and needs its own screening (0654).
- **Where the gain is.** Of the pair's +150 present answers, +75 are under the high-pass (82 to 157 of 200), +74 spread over broadcast (+17), clipping (+20), both blends (+13, +16), noise (+7) and bass kill (+1), and +1 under key lock; clean plays are at the ceiling for all. Refinement adds +78 over pooled-3 alone on the same store (+27 high-pass, +16 broadcast, +12 clipping, +19 blends, +4 noise), so the two changes compose here as at 262 tracks (0651, 0652).
- **What the rule shows.** At R's operating point neither candidate names more related versions on the seen shared panels (0680), so the pair's gain here is not a lower threshold: its rule is R's, and the negative arms move by one pair each way. Under a hits-only rule the pooled front ends do name more relatives (0656); the T3 clause at R's point already names most of them.
- **Limits.** 30 s excerpts at one damaged speed (-3.31%, a half-bin speed, where refinement's gain is largest, 0651); one seed; 200 present clusters; 23 relatives (inconclusive arm); the seen pilot (session 121's recordings) showed +2 unresolved relative pairs at the same rule, so B4's margin is thin. No claim rests on full plays.

**Conclusion and recommendation.** The pair is the next research front end: on new recordings at the collection's size it met every registered bar against R under R's own rule, with +150 present answers (+75 under the high-pass, +74 under other damage, +1 under key lock), no new error on the absent arm and the same search time and memory. Its price is a three-times dearer analysis of audio and a store of its own (built, 3.7 GB). It is not a front end for filtered material only: B1's other damage holds with an interval well above 0. Pooled-3 alone is superseded by it. Nothing changes in the product or in either engine's defaults; whether the research base becomes R on the pair's points is the user's decision (decisions queue items 12 and 17).
