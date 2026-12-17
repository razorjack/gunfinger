# 0694: windows each engine needs on a 60 s play, and the noise level where R's lead begins (descriptive)

**Question** (the orchestrating thread's request of 2026-12-17, 04:35, after 0691; brief 127, D12; no registration, no bar). (1) Between 30 and 60 s, how many 10 s windows of a play does each engine need per condition? (2) At which noise level does R's lead over the ladder begin?
**Method.** Build `s127-reg`, after the registered runs, one NAS-scale run at a time (shared machine, times indicative). (1) The ladder's default matcher again on the registered 60 s renders of five conditions with `--ladder-lines` (05:52-06:09, 17:24 wall, exit 0), and R's saved chain windows of 0691's run. `longer_plays.py windows`: the fewest leading windows of the play after which the rule passes on the right file's evidence in those windows alone; R: its chain's hits per window under A40 or T3-36; the ladder: the strongest first-pass line per window under 240 hits in 3 windows (a proxy: no chaining or second pass). Output `work/s127/windows-60.json`. The play's first three windows are its first 30 s, not 0691's centred 30 s play. (2) A panel of the same 120 present recordings (`work/s127/panels/s127-noise-levels-seed-2270.json`, SHA-256 `2dcd8113...`): each recording's registered 60 s source audio under pink noise at +6, +3, 0 and -3 dB set over the 60 s play; R (5:00 wall) and the ladder (11:54), exit 0; scored by `longer_plays.py score` (`work/s127/score-noise-levels.json`).

| 60 s play, 120 each | Engine | 3 windows | 4 | 5 | 6 | never | Right in 0691 |
|---|---|--:|--:|--:|--:|--:|--:|
| control | R; ladder | 120; 120 | 0; 0 | 0; 0 | 0; 0 | 0; 0 | 120; 120 |
| ride, held | R; ladder | 120; 120 | 0; 0 | 0; 0 | 0; 0 | 0; 0 | 120; 120 |
| clipping 12 dB | R; ladder | 83; 40 | 14; 31 | 12; 20 | 5; 12 | 6; 17 | 114; 115 |
| blend 0 dB | R; ladder | 46; 17 | 10; 8 | 10; 10 | 10; 13 | 44; 72 | 76; 81 |
| noise 0 dB | R; ladder | 16; 0 | 14; 0 | 8; 0 | 6; 0 | 76; 120 | 44; 9 |

- R's proxy agrees with R's answer on all 600 plays. The ladder's proxy agrees on 546: it misses 12 of the ladder's clipping answers, 33 of the blend's and all 9 of noise's, which its chains and second pass reach. So the ladder's counts are upper bounds on the windows it needs.
- The held ride's first 15 s are steady, so the ladder answers every ride play within its first three windows; the 30 s plays of 0691 ride throughout.
- Under clipping R passes within 3 windows on 83 plays, the ladder's proxy on 40; by 6 windows both answer about 115 (0691). Under the blend at 0 dB the order is the same, and at 6 windows the ladder answers more (81 against 76).

| Noise over 60 s (120 each) | R | Ladder | R only / ladder only | Points [95%] |
|---|--:|--:|--:|--:|
| +6 dB | 114 | 108 | 8 / 2 | +5.0 [0.0, +10.0] |
| +3 dB | 101 | 62 | 42 / 3 | +32.5 [+23.3, +41.7] |
| 0 dB | 52 | 8 | 44 / 0 | +36.7 [+28.3, +45.0] |
| -3 dB | 12 | 0 | 12 / 0 | +10.0 [+5.0, +15.8] |

- In the registered 0 dB panel the plays' own ratios (the noise set over 90 s, read from the control renders by `longer_plays.py noise`, `work/s127/noise-30-60.json`) lie within 0.5 dB of 0 for 155 of 240 plays, too narrow for a curve; hence the panel of levels.
- No group (c) or (d) detection by either engine at any noise level.

**Conclusion.** R needs fewer windows than the ladder under clipping and the equal-level blend, but within six windows of a play the ladder reaches as many answers. Under noise R's lead begins between +6 and +3 dB of signal over noise: at +6 dB both answer nearly every play, at +3 dB the ladder loses half and R a sixth, and at -3 dB both fail on most. Descriptive, on the same 120 recordings as 0691 (seen since); the ladder's windows are a proxy.
