# 0691: R's lead over the ladder at 30 and 60 s: it survives on noise alone

**Question** (registered in 0690). At 60 s, on how many of the held ride, clipping, the equal-level blend and noise at 0 dB does R (quota 40 under A40 or T3-36) answer at least 10 points more than the ladder, paired, with the interval above 0?
**Method.** As registered: panel seed 2270 (120 new present recordings at -3%), renders made once before any search (`work/s127/logs/render.log`, 22:33 wall) and their digests recorded; build `s127-reg` (`4e4f6c3`); R with `--lengths 30,60` (21:52 wall, 10.8 GB) and then the ladder (46:14 wall, 5.1 GB), 03:21-04:30, both exit 0; shared machine, times indicative. Scored by `work/s127/score.sh` (`longer_plays.py score`, `work/s127/score-panel.json`, `.txt`): digests checked, both engines on the same 2,160 queries.

| Condition (120 each) | 30 s R | 30 s L | R only / L only | 60 s R | 60 s L | R only / L only | 60 s, points [95%] |
|---|--:|--:|--:|--:|--:|--:|--:|
| control | 120 | 120 | 0 / 0 | 120 | 120 | 0 / 0 | 0 |
| ride, held | 120 | 36 | 84 / 0 | 120 | 120 | 0 / 0 | 0 [0, 0] |
| ride, throughout | 120 | 34 | 86 / 0 | 120 | 120 | 0 / 0 | 0 |
| clipping 12 dB | 83 | 78 | 16 / 11 | 114 | 115 | 4 / 5 | -0.8 [-5.8, +4.2] |
| blend 0 dB | 47 | 35 | 19 / 7 | 76 | 81 | 13 / 18 | -4.2 [-13.3, +5.0] |
| blend -6 dB | 108 | 97 | 17 / 6 | 120 | 120 | 0 / 0 | 0 |
| noise 0 dB | 18 | 0 | 18 / 0 | 44 | 9 | 36 / 1 | **+29.2 [+20.8, +37.5]** |
| high-pass 1 kHz | 58 | 120 | 0 / 62 | 101 | 120 | 0 / 19 | -15.8 [-22.5, -10.0] |
| broadcast | 65 | 101 | 2 / 38 | 104 | 119 | 0 / 15 | -12.5 [-18.3, -6.7] |

- **Primary: 1 of 4** (noise). The held ride 0, clipping -0.8, the equal-level blend -4.2: none reaches +10.
- **Over length, paired** (30 to 60 s, the same recordings): neither engine loses a recording on any condition. The ladder gains 84 and 86 on the two rides, 46 and 23 on the blends, 37 on clipping, 18 on broadcast and 9 on noise; R gains 43 on high-pass, 39 on broadcast, 31 on clipping, 29 and 12 on the blends and 26 on noise. The 60 s play holds the 30 s play's audio, so every gain comes from more audio around it.
- At 30 s this panel repeats 0613's picture with other recordings and renders: ride +84 -0 (0613: +102 -0), clipping +16 -11, blend 0 dB +19 -7, blend -6 dB +17 -6, noise +18 -0, high-pass +0 -62, broadcast +2 -38.
- Each result rests on 120 distinct recordings, one per cluster. The noise gains at 60 s are 36 recordings (R only) against 1.
- **Errors:** no confident group (c) or (d) detection by either engine at 30 or 60 s. No excerpt's partner is title-linked to it. The proposed verdict lines of 2026-12-17 change no outcome.

**Conclusion.** As registered for one condition: the lead survives on noise at 0 dB only, where R answers 44 of 120 at 60 s against the ladder's 9. On plays of 60 s the ladder answers every ride, and clipping and the blends are level or the ladder's. R's lead on these conditions at 30 s is a product of the excerpt's length. Step 5 (the continuation test) is not run (brief 127, D10). Limits: one speed, generated damage on single recordings, not mixes.
