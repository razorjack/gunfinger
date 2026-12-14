# 0503: the joint rule on fresh panels

**Question** (brief 107, step 4). Does the rule registered in 0502 (the ladder alone confident, or (B) an invariant detection of 10 hits or more with 576 ladder pairs or more at its alignment, 3 windows of 20 or more) meet bars J1-J5 on panels drawn after it?
**Method.** Build `s107-b` (`ea5c9ec`); `work/s107/fresh262.sh`, `freshnas-q.sh`, `freshnas-lad2.sh`; each run once, from 06:07, at nice 15 from 06:18 with at most two runs at once (brief D10). The ladder alone (default) and version 1 with `--invariant-speeds 0.80..1.30 --ladder-count` on the same panels. Scored by `work/s107/scripts/joint.py` (the bars) and `separation.py` (classes by `work/s96/classes.py`, unchanged; the ladder's report of the same panel as witness). Rests on **134 files (131 recording clusters)** in the sweeps (80 files per seed), **99 files (94 clusters)** in the mixes' 153 indexed plays (127 files over all 192 plays) and **50 files** in `robust`; all fresh. In mixes and `robust` a B detection of another recording would be classed by record only (the scorer passes no ladder witness there); none occurred.

| Panel | Queries | Ladder alone | Invariant alone (50 in 3) | Pair (A or B) | B where the ladder is not confident | Strongest (ii), pairs | Strongest (iii) | Count; search, s per query |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 262, sweep 2090 inside | 540 | 540 | 536 | 540 | 0 | none | 3 | 0.039; 0.075 |
| 262, sweep 2091 inside | 540 | 540 | 539 | 540 | 0 | none | 7 | 0.061; 0.107 |
| 262, 2090 wide (turntable) | 480 | 0 | 452 | **475** | 475 | none | 2 | 0.037; 0.059 |
| 262, 2091 wide | 480 | 0 | 454 | **475** | 475 | none | 0 | 0.059; 0.084 |
| 262, mixes 2092 (whole plays) | 153 | 146 | 136 | 146 | 0 | none | 16 | |
| 262, `robust` 2093 | 2,600 | 1,875 | 1,952 | **2,131** | 256 | none | 4 (a blend's partner: 464) | |
| NAS, sweep 2090 inside | 540 | 540 | 536 | 540 | 0 | 361 (3), The Nine's Evol Intent VIP | 28 | 0.199; 7.48 |
| NAS, 2091 wide | 480 | 20 | 460 | **476** | 456 | 221 (3), the same VIP | 86 | 0.188; 7.90 |

"Pair (A or B)": indexed queries (sweeps, `robust`) or whole plays of indexed tracks (mixes) with a confident right detection. "Strongest": the ladder count of the strongest invariant detection of the class, confident or not; at 262 tracks no detection fell in class (ii).

**The bars, each held.**
- **J1** (no confident class (iii) detection, no wrong entry): held on all eight panels, with "wrong entry" as the registration defines it for mixes and `robust`. The sweep scorer's own count of wrong answers is 9 on NAS seed 2090: they are the VIP detections below, class (ii) by verdict, so J2 counts them. The strongest class (iii) count is 86 pairs, 0.15 of L; in `robust` the partner of a blend, which the scorer does not count as wrong, reaches 464.
- **J2** (class (ii) no more often than the ladder alone): held. At NAS scale on seed 2090 the ladder alone is confident on The Nine's Evol Intent VIP (verdict `different`) on all nine speeds of The Nine's held-out query (276-372 hits), and the pair is confident on the same nine through clause (A); clause B adds none (the VIP's count is 268-361, against 576). The invariant engine alone is confident on it on those nine and on The Nine's query at -10% and +10% on seed 2091 (181 and 207 pairs).
- **J3** (right answers at least the better engine's): held on every panel; the pair equals the ladder inside the range and in the mixes, and exceeds the invariant engine past 8% and in `robust`.
- **J4** (each wide panel at least 10 of 480 over the invariant engine alone): held, +23 and +21 at 262 tracks and +16 at NAS scale. One NAS query that the invariant engine answers alone is missed by the pair.
- **J5** (count no slower than the invariant search per sweep query): held, 0.037-0.061 s against 0.059-0.107 s at 262 tracks and 0.19-0.20 s against 7.5-7.9 s at NAS scale (load 50-65, nice 15).

- **Where B adds** in `robust` (256 queries over the ladder): 237 of 240 at ±10-16% of speed and 19 under the pitch ride of 2% (pair 43 of 80, the invariant engine alone 80). The invariant engine alone answers more than the pair under the pitch ride, loud noise (9 against 0 at 0 dB) and blends (at -6 dB, 63-66 against 58-60; at 0 dB 28 against 22); B adds nothing under damage, where the count stays low.
- **Cost.** Per NAS query the count adds about 2.5% to the invariant engine's search and analysis (0.19-0.20 s against 7.8-8.3 s); at 262 tracks, where the search is short, it is 0.52-0.71 of the search and 0.12-0.13 of search and analysis together. Each NAS invariant run took 19 minutes of wall time at a peak of 6.1-6.2 GiB (the ladder's 10-13 minutes at 4.5-4.6 GiB). The count reads the ladder's store but no index, so a pair needs both stores in memory or on disk, and the invariant engine's search.

**Conclusion.** The rule registered in 0502 meets J1-J5 on every fresh panel. Its gain is the invariant engine's reach past 8% of speed with the ladder's evidence as the condition: 475 of 480 at 262 tracks and 476 at NAS scale, against the invariant engine's own rule at 452-460. In the inside sweeps and the mixes the pair answers what the ladder answers (in `robust` B adds 19 under the pitch ride of 2%), and it makes no related recording confident that the ladder does not already make confident.
