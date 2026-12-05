# 0311: Panako tuned on one sweep seed, confirmed on the others

**Question.** Session 90 (`docs/brief-90.md`; ADR 0026): with Panako 2.1's settings chosen on
sweep seed 2026 and frozen, how much of 0150's gap to Gunfinger was settings? **Registered**
(`d5f0a14`): seed 2026 only (A1-A11); most recalled at its own S* (1 + the highest wrong score)
wins, ties to the smaller change; group A (matching), then B (extraction; it fingerprinted seed
2026's 212 inputs, 206 stored, not all 265), one key at a time, then combinations.

**Tuning** (seed 2026, of 540 at the run's own S*; defaults 333 at 13). A1:
`PANAKO_QUERY_RANGE` 1, 3, 4, 6: 319, 331, 336, 338; `PANAKO_HIT_PART_DIVIDER` 3, 10: 356,
288; `PANAKO_MIN_SEC_WITH_MATCH=0`: 356; `PANAKO_MIN_MATCH_DURATION=1`: 336;
`PANAKO_MIN_HITS_UNFILTERED=5` with `_FILTERED=2`: 333. A2 from the divider at 3: + share 0:
**371 at S* = 13**; + range 6: 368; + duration 1: 371 (neither kept). B on that (prints of the
206 files; default 2.82 M): `PANAKO_TIME_MAX_FILTER_SIZE=15` 288 (13.9 M, S* 131); `=10` no
print; `PANAKO_FREQ_MAX_FILTER_SIZE=51` 350 (33.0 M, S* 39); `PANAKO_TRANSF_TIME_RESOLUTION=64`
211 (5.8 M, S* 83). **T'**: divider 3, share 0, default extraction, S* = 13 (`4654ad2`).

**A scoring error, corrected (D11).** A1.4 was first scored while still writing (223), so A2
first added range 4: T = T' + range 4, 378 at S* = 12, frozen (`89e4599`) and confirmed. The
review found it; the registered path was followed and group B run again. T is shown beside.

| Panel (recordings) | Defaults | Defaults, S* = 13 | T', S* = 13 | T, S* = 12 | Gunfinger |
|---|---|---|---|---|---|
| Seed 2026, tuning (59) | 333, 2 wrong | 333, 0 | 371, 0 | 378, 0 | 540, 0 |
| Seed 2027 (57) | 311, 5 wrong | 311, 0 | 319, 0 | 338, 1 | 540, 0 |
| Seed 2028 (59) | 278, 3 wrong | 278, 0 | 296, 0 | 317, 1 | 540, 0 |
| Seed 2029, added (D10; 60) | 349, 6 wrong | 349, 0 | 370, **1** | 388, 5 | 540, 0 |
| Development mixes, 27 tracks | 26, 1 wrong | 26, 0 | 25, **1** | 25, 1 | 27, 0 |
| Generated mixes, 154 plays (107) | 138, 0 | 136, 0 | 138, 0 | 142, 0 | 146, 0 |

Counts at the threshold each heading names ("Defaults": every printed answer). First 12 mixes (0150: 105, 104 at 13): 104, 102, 102, 105, and 107.
T' wrong at 13: 2029's `042-+5` (Aphrodite "Defjammer" as "Wikki Wikki Plate", 14); nocny's
Anthrax, its own recording 11 s past track 9's window. T' and T lose nocny's Slipstream. Data:
`data/0311-0313-panako-tuned.json`; T's cost: brief.

**Conclusion.** Settings explain little of the gap: on the unseen seeds T' recalls 8, 18 and 21
more than the defaults (3-11% of the gap to Gunfinger's 540) and 2 more generated-mix plays at
the same threshold; the development mixes gain nothing. Runs vary by a few queries (0313).
The threshold chosen on one seed let 1 wrong answer through on 2029 (T: 1, 1, 5). Settings
storing more prints raised the strongest wrong score more than the recall.
