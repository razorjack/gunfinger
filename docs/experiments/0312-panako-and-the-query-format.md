# 0312: Panako and the query's format: encoding, speed, a 4 ms delay

**Question.** Session 90 (`docs/brief-90.md`, step 5): session 24b's setup
checks lost a match at 128 kbit/s MP3 and after a 4 ms delay (0150). Is the
sweep's format responsible for Panako's misses, or the speed?

**Pre-registration** (brief, "The formats", committed with 0311's):
seed 2026's 540 indexed queries rendered again with FFmpeg 9.0.2 as
`render::render_excerpt` makes them, in four forms: W (lossless WAV), M192
and M128 (MP3 at 192 and 128 kbit/s), WD (W delayed by 4 ms); and S, the
sweep's own renders. Each against seed 2026's index at the defaults and at
0311's T; recall per speed with every printed answer and at the frozen S*
(13 for the defaults, S*_T for T). Encoding: W against M128 and M192; speed:
W at +-8% against W at 0%; delay: WD against W; FFmpeg's version: M128
against S. Decides nothing.

**Result.** Pending.
