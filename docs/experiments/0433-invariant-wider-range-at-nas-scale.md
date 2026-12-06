# 0433: the search over 0.80-1.30 at NAS scale: inside the old range, the null, past 8%, and the cost

**Question** (brief 100, registration R1, R2, R3 and R4 at NAS scale; 0431). At the size of the other library (40,666 invariant records), does `--invariant-speeds 0.80..1.30` lose or add anything inside 0.92-1.08, raise the strongest detection without a known relation, find plays past 8%, and at what search time?
**Method.** Build `s100-b` (`992b819`), `invariant-nas` by the padding protocol (`work/s100/qnas.sh`, 12 jobs, one NAS index at a time beside the 262 queue and session 101). Version 1 under 50 hits in 3 windows, quota 40 under 128. R1, R2: seen seeds 2031 and 2035 (1,440 queries; 79 and 80 distinct recordings), against session 96's and 98's reports of the same code, session 96's classes unchanged with the ladder's NAS reports of the same seeds as witnesses (`registered.py r1`, `r2`). R3: fresh seed 2037 as in 0432 (**80 distinct recordings**), each confident detection of another recording classed by record only (no ladder report at these speeds; class iii is then conservative). R4: `invariant-nas cost --seed 2031` (90 queries, one at a time), A then B per profile; B2 and A2 of version 1 cut for the time box (brief D7, D8). Times are indicative: the machine was shared.

| | version 1 | quota 40 |
|---|--:|--:|
| R1a: indexed right without; with (2031 + 2035) | 1,072; 1,072 | 1,079; 1,079 |
| R1b: new confident detection of another recording | 0 | **1** (fails) |
| R2: confident class (iii) with the option | 0 | 0 |
| R2: strongest class (iii) without; with | 77; 77 | 105; 105 |
| R2: per-query difference, median; 99th percentile (largest) | 0; 7 (11) | 0; 8 (23) |
| R3 turntable, right of 480: -20, -15, -10, +10, +15, +20, +25, +30% | 455: 47, 57, 59, 60, 60, 60, 60, 52 | 417: 37, 59, 60, 60, 60, 60, 52, 29 |
| R3 key lock, right of 480 | 417: 39, 48, 60, 59, 58, 55, 51, 47 | 374: 26, 46, 59, 60, 57, 51, 42, 33 |
| R3: confident class (iii); confident class (ii) | 0; 9 | 0; 6 |
| R4: search per query, one thread, without; with | 2.06 s; 2.97 s (1.44 times) | 4.19 s; 7.97 s (**1.90 times**, fails) |

- **The one new detection (R1b, quota 40, seed 2031).** The Nine's Evol Intent VIP (class ii, verdict `different`) on The Nine at -8%: 128 hits with the option against 118 without, exactly the NAS rule. On that query the VIP's line runs 0.4% slower than the played file's at every speed; at -8% it lies past the ladder's slowest slope, and the search finds it at -8.37% with 118 hits without the option and at -8.39% with 128 with it, when the grid holds slopes past -8%. At the other eight speeds it is confident with and without the option (133-225 hits).
- **The null.** Neither profile's strongest detection without a known relation moves (77 and 105 hits in 2 windows, both Bad Company's Bullet Time (Maldini VIP) [CUT] on a query of The Nine, a pair session 98 listed for listening); per query the difference has a median of 0 and stays within -12 to +23 hits. On seed 2037's queries past 8% the strongest class (iii) is 28 hits in 2 windows for version 1 and 34 in 2 windows for quota 40.
- **Past 8%.** Every confident detection of another recording is The Nine's Evol Intent VIP on The Nine's held-out query (9 of its 16 queries for version 1, at -15 to +20%; 6 for quota 40, at -15 to +15%), as on in-range seeds (0393, 0413). At NAS scale version 1 answers as many as at 262 tracks (455 and 417 against 450 and 414); quota 40 loses at the ends under its NAS rule (128 against 100), most at -20% and +30%.

**Conclusion.** At NAS scale version 1 meets R1, R2, R3 and C1 (1.44 times against a bar of 1.5, one A B pair); quota 40 meets R2 and R3 and fails C1 (1.90 times) and R1b, the latter by one detection of a known related recording whose alignment lies 0.4% past the old range's end, which the wider search reaches by design. No detection without a known relation became confident anywhere. Limits: two seen seeds and one fresh seed, 79-80 recordings each; class (iii) on seed 2037 without the ladder's witness.
