# 0311: Panako tuned on one sweep seed, confirmed on the others

**Question.** Session 90 (`docs/brief-90.md`; ADR 0026): with Panako 2.1's settings chosen on
sweep seed 2026 and frozen, how much of 0150's gap to Gunfinger was settings? **Registered**
(`d5f0a14`): seed 2026 only (212 of 265 files; A1-A11); most recalled at its own S* (1 + the
highest wrong score) wins, ties to the smaller change; group A (matching), then B
(extraction), one key at a time, then combinations.

**Tuning** (seed 2026, of 540 at the run's own S*; defaults 333 at 13). A1:
`PANAKO_QUERY_RANGE` 1, 3, 4, 6: 319, 331, 336, 223; `PANAKO_HIT_PART_DIVIDER` 3, 10:
356, 288; `PANAKO_MIN_SEC_WITH_MATCH=0`: 356; `PANAKO_MIN_MATCH_DURATION=1`: 336;
`PANAKO_MIN_HITS_UNFILTERED=5` with `_FILTERED=2`: 333 (33 wrong, S* 6). A2 from the divider
at 3: + share 0: 371; + duration 1: 371 (dropped); + range 4: **378 at S* = 12**. B on that
(prints of 206 files; default 2.82 M): `PANAKO_TIME_MAX_FILTER_SIZE=15` 281 (13.9 M, 2,387
wrong, S* 218); `=10` no print at all; `PANAKO_FREQ_MAX_FILTER_SIZE=51` 368 (33.6 M, S* 29);
`PANAKO_TRANSF_TIME_RESOLUTION=64` 247 (5.8 M, S* 75). No B2. **T** (`89e4599`): divider 3, share 0, range 4, default extraction, S*_T = 12.

| Panel (recordings) | Defaults | Defaults, S* = 13 | T, S*_T = 12 | Gunfinger |
|---|---|---|---|---|
| Seed 2026, tuning (59) | 333, 2 wrong | 333, 0 | 378, 0 | 540, 0 |
| Seed 2027 (57) | 311, 5 wrong | 311, 0 | 338, **1 wrong** | 540, 0 |
| Seed 2028 (59) | 278, 3 wrong | 278, 0 | 317, **1 wrong** | 540, 0 |
| Seed 2029, added after the registration (D10; 60) | 349, 6 wrong | 349, 0 | 388, **5 wrong** | 540, 0 |
| Development mixes, 27 tracks: stakka, razorjack, nocny | 11, 7, 8; 1 wrong | 11, 7, 8; 0 | 11, 7, 7; 1 wrong | 11, 7, 9; 0 |
| Generated mixes, 154 indexed plays (107) | 138, 0 | 136, 0 | 142, 0 | 146, 0 |
| their first 12 mixes, 115 plays (0150: 105, 104) | 104 | 102 | 105 | 107 |

T, every printed answer: 382, 343, 320, 395 recalled, 32, 55, 62, 71 wrong; 5 wrong in the
mixes; 144 plays. In position at S*_T: 355, 320, 299, 368. Wrong at S*_T: 2027's `047-+5`
(Synthesis VIP as Muffler "Bleak", 12), 2028's held-out `069--5` (the same VIP as K-Sta &
Paul B "Come Closer", 12), 2029's five (13-15, unrelated titles); nocny's Anthrax, its own
recording 11 s past track 9's window. T loses nocny's Slipstream. `data/0311-0313-*`. Cost
of T, seed 2026 on one processor (rough): 483 s wall, 406 s user, 912 MB (defaults 275 s,
304 s, 508 MB; 0310).

**Conclusion.** Settings explain little of the gap: on the registered unseen seeds T recalls
27 and 39 more (58% to 63%, 52% to 59%), 12% and 15% of the gap to Gunfinger's 540 (2029:
39, 20%), and 4 of 16 missed plays; the development mixes gain nothing. S* chosen on one
seed lets 1, 1 and 5 wrong answers through on the others. Denser extraction adds wrong
answers faster than right ones (0312, 0313).
