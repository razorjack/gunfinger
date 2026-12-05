# 0310: Panako's run of 0150 reproduced on the Linux machine, at the defaults

**Question.** Session 90 (`docs/brief-90.md`, step 3): before any tuning,
does Panako 2.1 at its defaults give 0150's seed 2026 counts here (339 of
540 recalled, 1 wrong answer)?

**Method.** Panako `f1248f7` (0150's commit), built with its own wrapper
(Gradle 7.2) under Temurin 11.0.33 in 12 s; the jar's own Linux x86-64
natives (lmdbjava's LMDB, JGaborator) load, so no LMDB build. Smoke test:
3 files stored, draw 000's render at +3% gives no match, as on the Mac.
Configuration and launcher as 0150 (brief, D3). The library fingerprinted
on one processor; seed 2026's index from the cache of prints, at 0150's
262 files and at the 265 the harness indexes here (D1; 209 and 212
indexed); the 720 renders of `work/sweep/seed-2026/`, which were made here
by FFmpeg 8.1.3 (their receipts), not the Mac's. `panako_compare.py
summary` (A1-A11; per-run S*). 540 indexed queries from 59 recordings.

| Seed 2026, defaults | -8 | -5 | -3 | -1 | 0 | +1 | +3 | +5 | +8 | All | In position | Wrong | S* |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 0150, the Mac, 262 | 28 | 33 | 34 | 42 | 53 | 39 | 38 | 43 | 29 | 339 | 336 | 1 | 13 |
| here, 262 | 31 | 29 | 34 | 43 | 53 | 38 | 35 | 43 | 30 | 336 | 334 | 2 | 13 |
| here, 265 | 30 | 30 | 32 | 43 | 54 | 38 | 34 | 44 | 28 | 333 | 332 | 2 | 13 |

The wrong answers: 0150's (`018--8`, Phoenix answered as Kemal "Mechanizm",
score 12) and a new one, `038-+0` (SKC "Recharger" (Black Sun Empire
remix) answered as Aphrodite "Dark Dark Side", score 6). So S* = 13, as
0150's; every count above is the same at S*. The recalled queries cover
all 59 recordings at some speed.

**Why the counts differ.** (1) The queries are other files: rendered again
here by another FFmpeg. (2) Panako's answer for a reference depends on what
else is indexed. The 262 and 265 indexes differ by 3 files that no query
names and no answer names, yet 7 queries are lost and 4 gained, and 240 of
the right answers found by both runs change score (draw 000 at 0%: no match
at 262, score 507 at 265). Runs are deterministic for a given index (the
1- and 8-processor sweeps print identical answers). A difference of 3 of
540 is within what 3 unrelated files cause, so the run is reproduced.

| Cost, defaults, one processor | here (load 0.4-1.6) | 0150, the Mac |
|---|---|---|
| Fingerprinting | 102,317 s of audio (256 files) in 1,140 s: 90 times real time (69-94 per file) | 58 |
| Store of the library | 19.0 min wall, 1,393 s user, 632 MB | about 29 min |
| Index on disk | LMDB 194.1 MB, cache 110.6 MB; 3.48 M prints, 34 per s of audio | 237.5 MB, 107.6 MB |
| Sweep of 720 renders | 275 s wall, 304 s user, 26 s system, 508 MB (8 processors: 45 s wall, 406 s user, 638 MB) | 321 s wall |

**Conclusion.** Reproduced: 333-336 of 540 against 339, S* = 13 again. The
tuning (0311) runs at 265 files on 8 processors, whose answers equal one
processor's.
