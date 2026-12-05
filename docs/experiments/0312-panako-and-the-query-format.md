# 0312: Panako and the query's format: encoding, speed, a 4 ms delay

**Question.** Session 90 (brief, step 5): 0150's checks lost a match at 128 kbit/s MP3 and
after a 4 ms delay. Is the sweep's format behind Panako's misses, or speed? **Registered** with 0311's: seed 2026's 540 indexed queries (59 recordings) rendered again
with FFmpeg 9.0.2 as `render::render_excerpt` makes them: W (lossless WAV), M192 and M128
(MP3 at 192 and 128 kbit/s), WD (W delayed 4 ms); S, the sweep's own renders. Each at the
defaults and at 0311's tuned settings, recall at the frozen threshold (13; T: 12). Decides nothing.

**Checks.** WD is W moved by 176 samples (3.99 ms). M128 decodes to S's samples for all
540 queries (only MP3 tags differ). Renders deleted after T's runs were made again for T'
(D11); on them the defaults' M128 printed 333 (the row shows the 12:09 run's 336; 0313).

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

At the frozen threshold one wrong answer remains (T''s W, score 14); all 59 recordings in each
row. Every printed answer: defaults as at 13; T' W 400, M192 384, M128 380, S 377, WD 400.
T at 12: W 396, M192 378, M128 377, S 378, WD 394, none wrong.

**Reading** (net changes; single runs vary by a few queries, 0313). Lossless
against 128 kbit/s: +37 at the defaults, +21 at T', +19 at T; 192 kbit/s lies between. The
4 ms delay: -16 at the defaults, -2 at T' and at T. Speed: lossless at T' recalls 55 of 60
at 0% and 38 and 36 at -8% and +8%, so 140 of its 145 misses are at other speeds than 0%.
M128 against S, the same samples: +3 at the defaults and T', -1 at T: run-to-run variation.

**Conclusion.** Lossless adds 37, 21 and 19 recalls; most misses remain with no encoding
(167 at the defaults, 145 at T'). Every form recalls most at 0% and least at -8, -5
or +8%. 0150's lost matches at 128 kbit/s and after 4 ms were both of draw 000 at 0%, which
scores 507 in one answer set and gets no match in the other (0313): run-to-run variation,
not a weak match. These runs show how recall varies with format and speed, not why.
