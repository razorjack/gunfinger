# 0731: the pair on session 127's longer plays: at 60 s it leads the ladder under noise only, and closes the high-pass deficit

**Question** (0730, primary). At 60 s, on how many of six conditions does P2 answer at least 10 points more than the ladder, with the interval's lower end above 0? Does it close R's deficits under the high-pass and broadcast?
**Method.** Session 127's panel `s127-panel-seed-2270` (120 new recordings on the present arm, 60 on the absent arm, one per cluster, -3%), P2 run once with build `s127-reg` on reflink copies of session 127's renders (`work/s131/nas.sh`; 30 and 60 s 05:43-06:04, 90 s 06:04-06:24). R and the ladder are session 127's reports of the same build. `pair_everywhere.py panel` (commit `571ce19`; `work/s131/score-panel.sh`, output `work/s131/score/panel.txt`, `.json`): all 3,780 queries of each system, 7,560 render files checked against `work/s127/render-digests.json`, equal index audits (40,620 files, 68 left out), frozen judgment files by digest; R's and the ladder's cells equal `work/s127/score-panel.json` on all 36 cells it holds. The proposed lines of 2026-12-17 change no outcome.

| Present, 120 each | 30 s P2 / R / L | 60 s P2 / R / L | P2 - L at 60 s [95%] | P2 - R at 60 s (+ -) | 90 s P2 / R / L |
|---|--:|--:|--:|--:|--:|
| control | 120 / 120 / 120 | 120 / 120 / 120 | 0 | 0 | 120 / 120 / 120 |
| ride, held | 120 / 120 / 36 | 120 / 120 / 120 | 0.0 [0, 0] | 0 | 120 / 120 / 120 |
| ride, throughout | 120 / 120 / 34 | 120 / 120 / 120 | 0.0 | 0 | 120 / 120 / 120 |
| clipping 12 dB | 86 / 83 / 78 | 116 / 114 / 115 | +0.8 [-2.5, +4.2] | +3 -1 | 119 / 118 / 120 |
| blend 0 dB | 48 / 47 / 35 | 80 / 76 / 81 | -0.8 [-9.2, +7.5] | +6 -2 | 99 / 93 / 102 |
| blend -6 dB | 109 / 108 / 97 | 120 / 120 / 120 | 0.0 | 0 | 120 / 120 / 120 |
| noise 0 dB | 21 / 18 / 0 | 49 / 44 / 9 | **+33.3 [+25.0, +41.7]** | +6 -1 | 76 / 75 / 27 |
| high-pass 1 kHz | 97 / 58 / 120 | 118 / 101 / 120 | -1.7 [-4.2, 0.0] | +17 -0 | 119 / 116 / 120 |
| broadcast | 71 / 65 / 101 | 108 / 104 / 119 | -9.2 [-15.0, -4.2] | +5 -1 | 116 / 114 / 119 |
| **all nine, of 1,080** | **792 / 739 / 621** | **951 / 919 / 924** | | | **1,009 / 996 / 968** |

- **Primary answer (registered): 1 of 6** (noise at 0 dB). Registered conclusion for one condition, noise: **the front end does not change the 60 s picture**; it is R's own answer (0691).
- **Deficits.** High-pass: **closed** by the registered criterion (the interval's upper end reaches 0), though P2 still answers 2 fewer than the ladder (118 against 120, interval [-4.2, 0.0]; 119 against 120 at 90 s; P2 gains 17 recordings over R and loses none). Broadcast: **unchanged** (108 against 119, interval [-15.0, -4.2]; P2 - R +3.3 [-0.8, +7.5], short of 5 points with the lower end above 0). At 90 s P2 is within 3 recordings of the ladder on every condition but noise, where it leads by +50 -1.
- **Over length** (paired per recording): no system loses a recording from 30 to 60 s; from 60 to 90 s P2 and R each lose 1 noise recording, the ladder none. P2's gains from 30 to 60 s are smaller than R's under the high-pass (21 against 43) because it answers more at 30 s.
- **Errors.** No group (c) or (d) detection by any system on the present arm at 30 or 60 s or on the absent arm (60 recordings, 90 s). At 90 s on the present arm, P2 and R name the same unresolved pair, **Andy Skopes - Jah Jah Man** played, **Jah Jah Man VIP** named (another upload; no record or verdict), P2 on 4 queries (control, both rides, clipping; at most 121 hits), R on 3; the ladder never names it. P2 adds no recording-file pair against R and drops none.
- **Cost** (indicative, a shared machine at load 28-37, 8 jobs): P2 7,957 CPU s for 2,160 queries at 30 and 60 s and 9,497 s for 1,620 at 90 s; R 7,359 and 9,386 s; the ladder 19,580 and 28,437 s. Peak resident set size P2 10.1 GiB, R 10.3-10.5 GiB, the ladder 4.8-5.1 GiB.

**Conclusion.** On plays of a minute the pair leads the ladder under heavy noise alone, like R; under the high-pass it now answers as the ladder does, under broadcast it remains behind. Its gain over R at 60 s (+37 -5 recordings over the nine conditions, 1,080 plays) is concentrated in the high-pass. At 30 s its leads under clipping (+6.7) and the -6 dB blend are point estimates; clipping's interval spans 0. Limits: excerpts of 30, 60 and 90 s cut from one render, one speed, 120 new recordings (the absent arm 60); synthetic damage.
