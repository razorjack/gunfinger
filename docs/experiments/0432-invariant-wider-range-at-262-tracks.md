# 0432: the search over 0.80-1.30 at 262 tracks, inside and outside the old range, with the cost beside the ladder's

**Question** (brief 100, registration R1, R3 and R4 at 262 tracks; 0431). With `--invariant-speeds 0.80..1.30`, is anything lost inside 0.92-1.08, are plays past 8% found without a wrong answer, and what does the search cost beside the ladder's for the same range?
**Method.** Build `s100-b` (`992b819`), FFmpeg 9.0.2, `work/s100/w262`, panels `work/s100/panels/`, 12 jobs (`work/s100/q262.sh`). Version 1 under 50 hits in 3 windows, quota 40 under 100. R1: seeds 2026-2029 (sweep speeds) and seed 2026 at half-bin speeds and under key lock, 4,080 queries per profile (**195 distinct recordings**, 163 indexed), against session 96's and 98's reports of the same code (`work/s96/p-v1`, `work/s98/p-quota-40`). R3: fresh seed 2037, `--speeds wide` (turntable) and `wide-key-lock`, -20, -15, -10, +10, +15, +20, +25, +30%, 640 queries each (**80 distinct recordings**, 60 indexed). The ladder (both ladders, its own rule) on the same queries with `--extra-rungs 55` (0.70-1.30, 151 rungs per ladder; the harness's extra rungs are symmetric). R4: `query-cost --seed 2026 --queries 10` (90 queries of 30 s, one at a time, one thread), A B B A. Scoring `work/s100/scripts/registered.py`, `cost_table.py`.

**R1, inside: holds for both profiles.** Version 1: 3,050 of the 3,060 indexed queries right without the option and the same 3,050 with it, none lost or gained; no confident detection of another recording with or without. Quota 40: 3,060 of 3,060 with and without; none other.

**R3, past 8%: holds for both profiles** (right of 60 indexed queries per speed; no held-out query confident, no confident detection of another recording in any run):

| Speed | -20% | -15% | -10% | +10% | +15% | +20% | +25% | +30% | all of 480 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Turntable: version 1 (median hits on the right recording, all 60 queries) | 46 (74) | 56 | 59 | 60 | 60 | 59 | 60 | 50 (76) | 450 |
| quota 40 | 49 | 59 | 60 | 60 | 60 | 60 | 59 | 44 | 451 |
| ladder at 0.70-1.30 | 60 | 60 | 60 | 60 | 60 | 60 | 60 | 60 | 480 |
| Key lock: version 1 (the same) | 38 (59) | 47 | 60 | 59 | 58 | 55 | 51 | 46 (84) | 414 |
| quota 40 | 39 | 53 | 60 | 60 | 59 | 58 | 53 | 48 | 430 |
| ladder at 0.70-1.30 | 19 | 47 | 56 | 60 | 60 | 56 | 50 | 38 | 386 |

- O2 (at least 240 of 480 per playback) and O3 (at least 54 of 60 at -10% and +10%) hold: version 1 59 and 60 (turntable), 60 and 59 (key lock); quota 40 60 and 60 both. Without the option version 1 answers none of the 960 (its strongest right detection 46 hits, turntable).
- The misses gather at -20% and +30%, where 0430 left 0.18-0.26 of the native hits; the median hits on the right recording over all 60 queries there are 59-84 (78-91.5 for the confident right answers alone) against the rule's 50. Key lock loses more on the slow side than the turntable (38 against 46 at -20%), which 0430 did not predict: there key lock kept a larger share of the hits at 0.80.
- The ladder with 55 extra rungs finds every turntable query (median right hits 948-1,032) but fewer key-locked ones than quota 40 (386 against 430; at -20% 19 against 39, at +30% 38 against 48).

**R4 at 262 tracks** (indicative: session 101 and the NAS queue shared the machine). Search per query, mean of A and A', B and B': version 1 0.0378 s without, 0.0457 s with (1.21 times); quota 40 0.0538 s and 0.0941 s (1.75 times); the analysis takes 0.16-0.22 s and decoding about 0.24 s, the same work in both (mean analysis 0.211 and 0.190 s for version 1, 0.179 and 0.188 s for quota 40, under shared load). The ladder searches a query in 0.634 s on 82 rungs and 2.415 s on 302 (3.81 times, 8.0 ms per rung); for exactly 0.80-1.30, 252 rungs, that is about 2.0 s at 302 rungs' 8.0 ms per rung (computed). With the option, version 1 takes 0.24 s per query for analysis and search (plus about 0.24 s of decoding); the ladder's search over the same range alone takes about 2 s.

**Conclusion.** At 262 tracks the wider search keeps every answer inside the old range and adds 450 (turntable) and 414 (key lock) right answers of 480 past it for version 1, 451 and 430 for quota 40, with no wrong answer, for 1.2-1.75 times a search that is a fifth to a third of the query's analysis and search time. The ladder reaches the same range by trying 3 times the rungs; it is stronger on turntable plays and weaker under key lock. Limits: one fresh seed of 80 recordings for R3; 30 s excerpts; one key-lock algorithm (`atempo`).
