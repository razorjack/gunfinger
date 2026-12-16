# 0582: pooling across a break and the second grid on 423 new recordings at NAS scale

**Question** (brief 116, step 5). On recordings never used as queries, what does each variant registered in D10 answer by kind of break, against U at quota 40 (the intended base), version 1 and the ladder, and which files of other recordings does it name?
**Method.** Panel `work/s116/panels/s116r-panel-seed-2160.json` (seed 2160, `exposed-116.json`; 12 conditions at -3%): **423 recordings in 423 clusters** (100 present, 300 absent, 23 relatives), 5,076 queries, registered and committed before any search (`50eaeb6`, `639c919`). Build `s116-b` (`912a13f`), each system once (`work/s116/panel.sh`, logs ending `exit 0`): quota 40 (62 min in its log, 73 with the wait for a slot) and version 1 (35 min), both under the union with `--chain-windows`, `--break-lines` and `--second-grid`; the ladder's default matcher on the present arm's 1,200 queries (its first start failed when the NAS share was briefly down; started again, 21 min). `breaks.py score` and `trace` (reviewed, D11); `work/s116/score-q40.*`, `score-v1.*`, `trace-q40.*`.

| Present arm (100 queries each) | U (q40) | U+pool | U+grid2 | ladder | v1: U; U+pool; U+grid2 |
|---|--:|--:|--:|--:|--:|
| control | 99 | 99 | 100 | 100 | 100; 100; 100 |
| needle skip +2 s at 15 s | 0 | **95** | 0 | 25 | 0; 91; 0 |
| skip +2 s at 9 s | 38 | 38 | **99** | 100 | 31; 31; 98 |
| skip +2 s at 21 s | 7 | 7 | **99** | 100 | 5; 5; 98 |
| skip -2 s at 12 s | 0 | 33 | **89** | 47 | 0; 27; 86 |
| skip -2 s at 18 s | 0 | 58 | **80** | 40 | 0; 48; 67 |
| cue +16 beats at 12 s (5.5 s) | 1 | 32 | **89** | 77 | 0; 24; 86 |
| cue +64 beats at 15 s (22 s) | 0 | **94** | 1 | 35 | 0; 88; 0 |
| cue -32 beats at 18 s (11 s) | 3 | 5 | **75** | 60 | 1; 7; 68 |
| loop of 8 beats twice at 15 s | 3 | **77** | 7 | 73 | 4; 80; 10 |
| cut to another record at 15 s | 0 | 0 | 0 | 0 | 0; 0; 0 |
| beatmatched blend -6 dB | 84 | 84 | 85 | 80 | 89; 89; 91 |

- **Paired, quota 40.** U+pool gains 95, 94, 74, 58, 33, 31 and 2 queries on the breaks above and loses none, each gain in a different cluster per condition; U+grid2 gains 92, 89, 88, 80, 72 and 61 on those breaks, 4 on the loop, 1 on the long cue jump, 1 on control and 1 on the blend, losing none. Against the ladder, U+pool leads on the midpoint skip (+72, -2), the 64-beat cue jump (+62, -3) and the skip back at 18 s (+40, -22); the ladder leads on the skips at 9 and 21 s (93 and 62 queries U+pool lacks), the cue jumps of 16 and -32 beats and the skip back at 12 s; on the loop U+pool answers 23 the ladder misses and the ladder 19.
- **What stops pooling** (quota 40, the played file): at the midpoint both sides keep two windows in 96 of 100 queries and 95 pass; away from it one side has a single window or none (skips forward: 99 and 100 of 100; skip back at 12 s: 63), and slopes more than 0.004 apart stop 12 per backward skip; the cue jump back of 32 beats replays reference the first side holds and fails the side test after the discount (59).
- **Other recordings.** The absent arm (300 recordings, 3,600 queries) holds no confident detection of any file under U, U+pool or U+grid2, at either quota. On the relatives arm both variants name group (d) files: at quota 40, U+pool 37 query-file pairs and U+grid2 66 that U does not make, all of files U names on the same recording's control (other uploads, edits and remasters: Mercury Switch, Eyes Turn Black, Lost Days, Low Rider's mix and edit; 11 recording-file pairs for U+pool, 14 for both variants) except one for U+grid2, on the control and the skip at 21 s: "Chase & Status - Music Club (Vinyl Version)" against "02-Chase & Status-Music club.m4a". Version 1 alike (41 and 69 pairs), with one new file for U+grid2 on a control, "Astral Vibes (Alphabet Zoo Mix)" against its "Zoostrumental"; group (c) only on files U names on the control. The null of trace: no file new to its recording reaches the total test by pooling at quota 40.
- **Cost.** The second grid searched 3.56 s per query against 3.68 s for the first at quota 40, 1.74 against 1.81 s at version 1 (one query per thread, shared machine). Pooling reads lines the first search fits already.

**Conclusion.** Both variants recover most breaks on new recordings and lose nothing; they are complementary. Pooling passes the ladder at the midpoint, on the long cue jump and the skip back at 18 s; the moved grid comes within one query of the ladder on the skips near either end and passes it on the short jumps. Pooling makes no wrong file new to its recording; the moved grid makes one per configuration, on intact plays of the relatives arm. Rests on 100 present clusters for the gains, 323 for the errors; one seed, one speed, 30 s excerpts.
