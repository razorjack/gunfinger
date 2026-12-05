# 0365: the confirmation pass's cost, and the registration's outcome

**Question** (brief 94, step 4e; the outcome of R1-R5, registered in `93a43c3`). What does the pass add to the search's time per 30 s query and per hour of mix at 262 tracks and at NAS scale, and how many records does it read from the store at NAS scale? Which bars did the pass meet?
**Method.** Build `work/bin/s94-a` (`83645db`), alone on the Linux machine (Ryzen 9 5950X, 32 jobs; no other run, load under 3 at the start), `work/s94/cost.sh`: at 262 tracks `sweep --seed 2026` (each query analysed and searched on one thread, 32 at once) and `scan nocny-trans-vertical-2002-08-23`, A B B A (A version 0, B `--invariant-confirm --invariant-rule 585,580`); at NAS scale `invariant-nas cost --seed 2026 --queries 10` (90 queries one at a time, the search on one thread and on 32) and the Nocny scan, A then B. Times are the reports' search seconds (the pass is counted in them); the analysis is unchanged. Rests on the sweep's 79 recordings and one mix.

| Search time | Version 0 | With the pass | Added |
|---|--:|--:|--:|
| 262 tracks, 30 s query, 32 at once (A B B A) | 0.0225, 0.0224 s | 0.0234, 0.0237 s | 0.0011 s (5%; the slower B 5.5%) |
| 262 tracks, Nocny (67 min), whole mix on 32 jobs; per hour of mix | 0.184, 0.184 s; 0.165 s | 0.186, 0.187 s; 0.167 s | 0.003 s (2%) |
| NAS, 30 s query, one thread | 0.5716 s | 0.5728 s | 0.001 s (0.2%) |
| NAS, 30 s query, 32 jobs | 0.2535 s | 0.2547 s | 0.001 s (0.5%) |
| NAS, Nocny, 32 jobs; per hour of mix | 8.25 s; 7.41 s | 8.28 s; 7.43 s | 0.03 s (0.4%) |

- **Store reads at NAS scale**: one record per candidate asset per query, of about 93 KB: 1.1 per cost query (204 for its 180 searches), 1.9 per sweep query (1,335 for 720; 0362), 142-283 per development mix. The pass reuses the query's analysis (0.23 s of a 30 s query at 262 tracks, more than its search; at NAS scale 0.11 s against 0.57 s of search on one thread, and 1.05 s against 8.28 s for the Nocny mix).
- The pass is cheap because few detections reach 10 first-pass hits (1,964 checks in the NAS sweep's 720 queries, right answers included) and each costs five counts of a few hundred lookups among the query's points; the reports do not time the pass apart from the search.

**The registration's outcome.**

| Bar | Result | Experiment |
|---|---|---|
| R1: 0304's procedure gives a rule below the weakest right answer | holds: 585 against 768 | 0360 |
| R2: NAS sweep margin, remix aside, at least 3 | **fails: 2.68** (version 0 1.09, ladder 7.0) | 0362 |
| R3: no answer of version 0's lost (sweeps, development mixes, both sizes) | holds: 0 lost, 2 gained | 0360-0362 |
| R4: related versions confident at most 149 of 419 | holds: 94 | 0364 |
| R5: no confident wrong answer on an unrelated recording | holds | 0360-0364 |

**Conclusion.** The pass costs about 5% of the search or less at either size (means of A and B) and a few record reads per query at NAS scale. It failed its registration on R2 alone (with D8's possible tier), by related recordings that confirm their shared passages; by the house rule its code left the tree (`7f161e5`; the code is in `83645db`). Adopting it would have meant a detection reporting confirmed points, eligible points and its decoys' chance count, a rule of 585 points in 3 windows with a possible tier at 580, and no change of tier; what this session's data suggest instead (a share of 0.5 or more, 0364; 2 windows suffice, 0363) needs a registration of its own.
