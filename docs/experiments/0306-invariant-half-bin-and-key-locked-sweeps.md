# 0306: the sweep at half-bin speeds and under key lock, both engines

**Question** (brief 91, steps 3b and 3c). At the six turntable speeds that move the invariant engine's spectrum by an odd number of half bins (±0.5, ±3.5, ±7.5 bins), where experiment 0299 kept a third fewer hashes than at whole bins, does any query fall below the rule of 0304? And under key lock (tempo without pitch), which the invariant engine answers from the same single analysis while the ladder needs its key-locked rungs, how do the two compare?
**Method.** Build `work/bin/s91-b` (commit `fc4d25f`), FFmpeg 9.0.2, `work/s91/w`. Seed 2026's sweep panel (60 indexed, 20 held-out excerpts of 30 s, MP3 128 kbit/s; **79 distinct recordings**): `sweep --seed 2026 --speeds half-bin` (-6.97, -3.31, -0.48, +0.48, +3.43, +7.49%) and `--speeds key-lock` (the sweep's nine tempos, `atempo`, renders under `sweep/seed-2026/key-lock/`), each with `--engine invariant` and for the ladder (default matcher, both ladders). Rule: 40 hits in 3 windows. Whole-bin medians from seed 2026's sweep (0301, 0304). Data: `data/0306-invariant-half-bin-and-key-lock.json`.

| Turntable, half-bin | -6.97% | -3.31% | -0.48% | +0.48% | +3.43% | +7.49% | all |
|---|--:|--:|--:|--:|--:|--:|--:|
| Invariant: right of 60 | 60 | 58 | 60 | 60 | 59 | 59 | 356 of 360 |
| median; least hits of right answers | 156; 57 | 179; 89 | 226; 91 | 223; 68 | 184; 37 | 156; 34 | |
| median at the nearest whole-bin speeds (0301) | 163-190 | 247-312 | 312-360 | 313-360 | 243-265 | 222-243 | |
| Ladder: right of 60; median hits | 60; 1,046 | 60; 1,067 | 60; 1,079 | 60; 1,099 | 60; 1,096 | 60; 1,054 | 360 of 360 |

| Key lock, tempo | -8% | -5% | -3% | -1% | 0 | +1% | +3% | +5% | +8% | all |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Invariant: right of 60 | 59 | 59 | 59 | 60 | 60 | 60 | 60 | 60 | 60 | 537 of 540 |
| median hits (turntable, 0301) | 128 (163) | 169 (190) | 204 (247) | 257 (312) | 352 (360) | 264 (313) | 230 (265) | 183 (243) | 156 (222) | |
| Ladder, both ladders: right; median hits (turntable) | 60; 479 (1,051) | 60; 566 (1,072) | 60; 681 | 60; 876 | 60; 1,075 | 60; 911 | 60; 751 | 60; 678 | 60; 620 (1,074) | 540 of 540 |

- **Half-bin speeds.** Medians fall to 0.57-0.76 times those of the neighbouring sweep speeds (at -6.97%, 0.82-0.96 of -8% and -5%, which themselves lie 0.66 and 0.33 bins off a whole bin), not to the half that 0299's lossless hashes suggested (28-35% against 52-54% meeting). Four of 360 queries miss: two below the hits (Cause 4 Concern - Abduction at +7.49%, 34 hits in 3 windows) or the windows (Abduction at +3.43%, 37 hits in 2), and two in 2 windows with ample hits (Decoder - Dead Fall at -3.31%, 163; the Stakka remix of Clockwork, 102). No wrong answer, no held-out query confident; strongest other 20 hits in 2 windows (Siren Bass naming Fixation at +0.48%, the pair of 0304).
- **Speed between rungs.** On three recordings (Skynet & Stakka - Decoy, SKC & Cord - Swarm, SKC - Recharger's Black Sun Empire remix) every half-bin answer is off by 0.15-0.18 points, in the same direction at every speed (max errors 0.165 against 0.03 at whole bins). The half-bin speeds sit between the ladder's rungs, which the engine tries as slopes; the cause (a chain whose lines all keep one rung) is an inference.
- **Key lock.** The invariant engine keeps 0.70-0.98 of its turntable median at the same tempo (0.78 at -8%, 0.70 at +8%); the ladder's key-locked rungs keep 0.46 and 0.58 at -8% and +8% (its weakest answer, 240 hits at -8%, sits exactly on its rule). Three of 540 invariant queries miss, all with 2 windows (Subwave - Digital Symphony at -3%, 107 hits; Spinor - Mutant Storm at -5%, 112; Abduction at -8%, 30). No wrong answer for either engine; the invariant engine's strongest other 14 hits, the ladder's 95 (the Clockwork remix).

**Conclusion.** The half-bin loss is real but smaller than predicted: a third of the hits, 356 of 360 found, and the misses are one quiet recording's count (Abduction, which also misses under key lock) and lost third windows, as in 0305. Key lock costs the invariant engine relatively less than the ladder (at ±8%, 0.70-0.78 of its turntable hits against 0.46-0.58), and it needs no second ladder; its absolute counts stay a quarter or less of the ladder's. Limits: 79 recordings, one seed; 30 s excerpts, where a lost third window is an excerpt effect; `atempo` is one key-lock algorithm.
