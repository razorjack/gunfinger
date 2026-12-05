# 0310: Panako's run of 0150 reproduced on the Linux machine, at the defaults

**Question.** Session 90 (`docs/brief-90.md`, step 3): before any tuning, does
Panako 2.1 at its defaults give 0150's seed 2026 counts here (339 of 540, 1 wrong)?

**Method.** Panako `f1248f7` (0150's commit), built with its own wrapper under
Temurin 11.0.33 (12 s); the jar's Linux x86-64 natives (lmdbjava's LMDB,
JGaborator) load. Smoke test: draw 000 at +3% gives no match, as on the Mac.
Launcher and configuration as 0150 (brief, D3). The library fingerprinted on
one processor; seed 2026's index from the cache, at 0150's 262 files and at
the harness's 265 (D1); the 720 renders, made here by FFmpeg 8.1.3 (their
receipts). `panako_compare.py summary` (A1-A11). 540 queries, 59 recordings.

| Seed 2026, defaults | -8 | -5 | -3 | -1 | 0 | +1 | +3 | +5 | +8 | All | In position | Wrong | S* |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 0150, the Mac, 262 | 28 | 33 | 34 | 42 | 53 | 39 | 38 | 43 | 29 | 339 | 336 | 1 | 13 |
| here, 262 | 31 | 29 | 34 | 43 | 53 | 38 | 35 | 43 | 30 | 336 | 334 | 2 | 13 |
| here, 265 | 30 | 30 | 32 | 43 | 54 | 38 | 34 | 44 | 28 | 333 | 332 | 2 | 13 |

Wrong: 0150's `018--8` (Phoenix as Kemal "Mechanizm", 12) and `038-+0` (SKC
"Recharger" (Black Sun Empire remix) as Aphrodite "Dark Dark Side", 6). So S* =
13, as 0150's, and every count is the same at S*; all 59 recordings recalled.

**Why they differ.** (1) The queries are other files, rendered by another
FFmpeg. (2) The index changes answers: the 262 and 265 runs differ by 3 files no
query or answer names, yet 7 queries are lost, 4 gained, and 240 right answers
change score. Repeats (0313) gave each run's set again, but one repeat on files
rendered again changed sets, cause unknown; a single run's recall is uncertain
by a few queries. 3 of 540 is within that: reproduced.

| Cost, defaults, one processor (1-minute load) | here | 0150, the Mac |
|---|---|---|
| Fingerprinting | 102,317 s of audio (256 files) in 1,140 s: 90 times real time (69-94 per file) | 58 |
| Store of the library | 19.0 min wall, 1,393 s user, 647 MB (load 0.6-1.6) | about 29 min |
| Index on disk | LMDB 194.1 MB, cache 110.6 MB; 3.48 M prints, 34 per s of audio | 237.5 MB, 107.6 MB |
| Sweep of 720 renders | 275 s wall, 304 s user, 26 s system, 520 MB (load 2.7-1.8); 8 processors: 45 s, 406 s, 653 MB (1.3-6.1) | 321 s wall |

**Conclusion.** Reproduced (333-336 against 339, S* = 13). Tuning (0311) runs at
265 files on 8 processors (the same answers as 1 processor in the check made).
