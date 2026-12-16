# 0662: the same pooling for both engines, breaks placed at random: the registered result

**Question** (brief 124, step 3; registered in 0661). With each engine scored with and without the same pooling across one break, on breaks at random places, how much of the gain is the pooling's and how much the engine's, and do the ladder's bars M1-M4 hold?
**Method.** As registered: renders made before any search (1,344, build `s124-a`, 08:24-08:30); `work/s124/panel.sh` searched them once with build `s124-a` from 09:03 (after `bb6fe7a`): quota 40 under A40 or T3-36 with `--pool-breaks` (23:35 wall), then the ladder with `--ladder-lines` (24:36), logs ending `exit 0`; shared machine, times indicative. Scored by `work/s124/score.sh` (`matched_pooling.py score`; `work/s124/score-panel.json`, `.txt`). The scorer gained a report of where the invariant engine's pooling stops after the registration (no bar reads it). 224 recordings in 224 clusters: 100 present, 100 absent, 24 relatives.

| Present arm, drawn breaks, both speeds | queries | L | L+pool | I | I+pool |
|---|--:|--:|--:|--:|--:|
| cut at 4-9 s | 80 | 80 | 80 | 72 | 72 |
| 9-13 s | 76 | 50 | 62 | 5 | 12 |
| 13-17 s | 74 | 32 | **70** | 0 | **64** |
| 17-21 s | 66 | 41 | 48 | 1 | 13 |
| 21-26 s | 104 | 104 | 104 | 84 | 84 |
| needle skip 2 s (-3%; +3%) | 200 | 158 (80; 78) | 182 (92; 90) | 92 (45; 47) | 136 (67; 69) |
| cue jump 4-64 beats (-3%; +3%) | 200 | 149 (75; 74) | 182 (90; 92) | 70 (34; 36) | 109 (53; 56) |
| **both breaks** | 400 | **307** | **364** | **162** | **245** |
| control (both speeds) | 200 | 200 | 200 | 200 | 200 |

- **Paired** (present arm). L+pool against L: +57, -0, in 36 clusters (skips +24 in 17, cue jumps +33 in 21). I+pool against I: +83, -0, in 45 clusters. I against L: +2, -147 (68 clusters behind). I+pool against L: +48, -110. I+pool against L+pool: +6 (5 clusters), -125 (68 clusters).
- **The split** of I+pool - L on the breaks (-62): pooling on the ladder +57 and the engine with pooling -119; or the engine without pooling -145 and pooling on the invariant engine +83. At the places where pooling works (13-17 s), the ladder with pooling answers 70 of 74 and the invariant engine with pooling 64.
- **Where pooling stops** on the played file, on the misses: for the ladder (36 of 400), no eligible pair of segments in 33 (30 at 9-13 and 17-21 s, 3 at 13-17 s), the side test in 2 and slopes in 1; for the invariant engine (155), no pair in 141, slopes in 9, the side test in 4, the jump in 1, and 28 of its misses lie at 4-9 or 21-26 s, where the ladder answers every query without pooling.
- **Other recordings.** No system names a file of group (c) or (d) on the present or absent arm (200 recordings; on the 600 absent-arm queries no confident file of any group). Relatives arm (24 recordings, 144 queries): queries naming a group (d) file L 51, L+pool 57, I 36, I+pool 42 (and 2 more naming group (c) for I and I+pool: 38 and 44 with either); query-file pairs 63, 73, 49 and 59; recording-file pairs 17, 17, 19 and 19 in 13, 13, 14 and 14 recordings. Pooling adds 10 query-file pairs on each engine, the same files on both: DJ Nut Nut - Special Dedication named as two other uploads of it (skip and cue jump), John B - Vampire Eyes as another upload; each is a file its base names on the same recording's control, so no recording-file pair is new. Between the pooled systems on the relatives arm: I+pool names 3 recording-file pairs L+pool does not (Andy C - Roll On, another release's copy; The Time Stretchers - Ideal Mystery against OMR - Bad Vibes; Mobb Deep vs Urban Takeover - Cool Rock Shook Ones against Aphrodite - Cool Rock Stuff), L+pool 1 that I+pool does not (Gremlinz & Rumbleton - Jaro 88' against its Gremlinz VIP); all are in each engine's base.

| Bar (0661) | Value | |
|---|---|---|
| M1 L+pool gains on the drawn breaks, at least 30 | 57 | holds |
| M2 no query lost | 0 | holds |
| M3 no absent-arm recording-file pair new by pooling | 0 | holds |
| M4 no relatives-arm group (d) recording-file pair new by pooling | 0 | holds |

**Conclusion.** The ladder's pooling holds every registered bar: 57 more right of 400 randomly placed breaks (307 to 364) in 36 clusters, nothing lost, no new file on any arm. With the same pooling for both, the invariant engine trails the ladder at every place of the cut (245 against 364); its lead at the midpoint in 0613 (146 against 55) was the pooling's. Limits: one panel of 100 present recordings, 24 relatives, two speeds, 30 s excerpts.
