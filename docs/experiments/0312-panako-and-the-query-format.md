# 0312: Panako and the query's format: encoding, speed, a 4 ms delay

**Question.** Session 90 (`docs/brief-90.md`, step 5): 0150's checks lost a match at 128
kbit/s MP3 and after a 4 ms delay. Is the sweep's format behind Panako's misses, or speed?

**Pre-registration** (brief, "The formats", committed with 0311's): seed 2026's 540
indexed queries (59 recordings) rendered again with FFmpeg 9.0.2 as
`render::render_excerpt` makes them: W (lossless WAV), M192 and M128 (MP3 at 192 and 128
kbit/s), WD (W delayed 4 ms); S, the sweep's own renders. Each against seed 2026's index
at the defaults and at 0311's T, recall at the frozen S* (13; S*_T = 12). Decides nothing.

**Checks.** WD is W moved by 176 samples (3.99 ms). M128 decodes to S's samples for all
540 queries (only MP3 tags differ): M128 against S shows the batch's effect (0313).

| Recalled per speed, -8 ... +8 | -8 | -5 | -3 | -1 | 0 | +1 | +3 | +5 | +8 | All | Wrong, every answer |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Defaults, W | 33 | 33 | 37 | 52 | 54 | 46 | 38 | 46 | 34 | 373 | 2 |
| Defaults, M192 | 31 | 31 | 34 | 46 | 53 | 39 | 38 | 48 | 37 | 357 | 1 |
| Defaults, M128 | 31 | 29 | 34 | 43 | 53 | 38 | 35 | 43 | 30 | 336 | 2 |
| Defaults, S | 30 | 30 | 32 | 43 | 54 | 38 | 34 | 44 | 28 | 333 | 2 |
| Defaults, WD | 31 | 32 | 38 | 43 | 56 | 46 | 36 | 47 | 28 | 357 | 3 |
| T, W | 36 | 37 | 40 | 49 | 55 | 47 | 46 | 49 | 37 | 396 | 35 |
| T, M192 | 37 | 35 | 39 | 47 | 50 | 40 | 44 | 48 | 38 | 378 | 26 |
| T, M128 | 35 | 40 | 37 | 50 | 51 | 40 | 47 | 43 | 34 | 377 | 22 |
| T, S | 36 | 38 | 36 | 49 | 53 | 42 | 46 | 44 | 34 | 378 | 32 |
| T, WD | 36 | 41 | 41 | 47 | 56 | 49 | 39 | 45 | 40 | 394 | 39 |

No wrong answer at the frozen S* in any row; all 59 recordings recalled in each. Every
printed answer, T: W 399, M192 381, M128 380, WD 396 (defaults: as at 13).

**Reading.** The encoding costs some: lossless against 128 kbit/s is 373 against 336 at
the defaults and 396 against 377 at T; 192 kbit/s lies between. The speed costs most:
lossless at T recalls 55 of 60 at 0% and 36-37 at +-8%, so 139 of its 144 misses are off
speed. A 4 ms delay costs 16 queries at the defaults and 2 at T (the batch alone moves 3,
0313). So session 24b's lost matches at 128 kbit/s and at 4 ms are consistent with single
queries near the acceptance's edge, not with a general loss.

**Conclusion.** Lossless recovers 37 of M128's 204 misses at the defaults and 19 of 163 at
T; 167 and 144 queries are missed with no encoding, almost all off speed. The format
explains a fifth of the misses at most; the speed explains most of the rest.
