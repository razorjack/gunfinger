# 0312: Panako and the query's format: encoding, speed, a 4 ms delay

**Question.** Session 90 (`docs/brief-90.md`, step 5): 0150's checks lost a match at 128
kbit/s MP3 and after a 4 ms delay. Is the sweep's format behind Panako's misses, or speed?

**Registered** with 0311's: seed 2026's 540 indexed queries (59 recordings) rendered again
with FFmpeg 9.0.2 as `render::render_excerpt` makes them: W (lossless WAV), M192 and M128
(MP3 at 192 and 128 kbit/s), WD (W delayed 4 ms); S, the sweep's own renders. Each at the
defaults and at 0311's tuned settings, recall at the frozen threshold (13; T: 12). Decides nothing.

**Checks.** WD is W moved by 176 samples (3.99 ms). M128 decodes to S's samples for all
540 queries (only MP3 tags differ). The renders were deleted after T's runs and made again
for T' (D11); the defaults' M128 run on them printed the answers of the 720-render sweep.

| Recalled per speed, -8 ... +8 | -8 | -5 | -3 | -1 | 0 | +1 | +3 | +5 | +8 | All | Wrong, every answer |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Defaults, W | 33 | 33 | 37 | 52 | 54 | 46 | 38 | 46 | 34 | 373 | 2 |
| Defaults, M192 | 31 | 31 | 34 | 46 | 53 | 39 | 38 | 48 | 37 | 357 | 1 |
| Defaults, M128 | 31 | 29 | 34 | 43 | 53 | 38 | 35 | 43 | 30 | 336 | 2 |
| Defaults, S | 30 | 30 | 32 | 43 | 54 | 38 | 34 | 44 | 28 | 333 | 2 |
| Defaults, WD | 31 | 32 | 38 | 43 | 56 | 46 | 36 | 47 | 28 | 357 | 3 |
| T', W | 38 | 40 | 40 | 51 | 55 | 47 | 42 | 46 | 36 | 395 | 15 |
| T', M192 | 36 | 35 | 37 | 47 | 53 | 41 | 41 | 48 | 41 | 379 | 18 |
| T', M128 | 38 | 39 | 37 | 46 | 56 | 40 | 41 | 45 | 32 | 374 | 12 |
| T', S | 38 | 37 | 37 | 47 | 55 | 40 | 40 | 45 | 32 | 371 | 18 |
| T', WD | 38 | 36 | 43 | 45 | 55 | 47 | 43 | 47 | 39 | 393 | 25 |

At the frozen threshold one wrong answer remains, in T''s W (score 14); every row recalls all
59 recordings. T at 12: W 396, M192 378, M128 377, S 378, WD 394, none wrong.

**Reading** (net changes in recall; single runs vary by a few queries, 0313). Lossless
against 128 kbit/s: +37 at the defaults, +21 at T', +19 at T; 192 kbit/s lies between. The
4 ms delay: -16 at the defaults, -2 at T' and at T. Speed: lossless at T' recalls 55 of 60
at 0% and 38 and 36 at -8% and +8%, so 140 of its 145 misses are at other speeds than 0%.
M128 against S, the same samples: +3 at the defaults and T', -1 at T: run-to-run variation.

**Conclusion.** Lossless queries add 37, 21 and 19 recalls; most misses remain with no
encoding (167 at the defaults, 145 at T'). Every form recalls most at 0% and least at -8, -5
or +8%. 0150's lost matches at 128 kbit/s and 4 ms fit single queries near the acceptance's
edge. These runs show how recall varies with format and speed, not why.
