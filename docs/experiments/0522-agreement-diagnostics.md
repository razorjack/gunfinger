# 0522: where the invariant engine's gains lie, and whether any timing statistic separates related recordings (seen, no bar)

**Question** (brief 110, step 5; G failed in 0521, so step 4 was not run). (a) On UnmixDB's open half, what share of version 1's gains over the ladder lies where the ladder already holds a detection below confidence (here: with 60 hits or more, G's floor; a weaker one counts as none), and how much audio would a second search limited to such stretches cover? (b) On the controls, does the two engines' disagreement in position or speed separate right files from related ones?
**Method.** `scripts/analysis/agreement.py schedule` (a; reviewed, brief D6) on the reports of 0520; (b) the spread each command of 0521 prints, over every pair of one file's detections that meets G0's hit conditions and shares query time: the larger of the two ends' position differences and the speeds' relative difference. Seen data throughout: UnmixDB's **117 distinct recordings**; the controls of 0521.

**(a) The schedule.** I's gains over the ladder are the whole plays version 1 (50 hits in 3 windows, over 0.80..1.30) finds and the ladder does not: 539. Each is classed by the stretch covering most of its strongest qualifying detection's span: "unsure" (a ladder detection of any file with 60 hits or more, below confidence, outside the confident stretches), "sure" (a confident ladder detection of any file) or neither.

| Stretches | Gains (of 539) whose span they cover most | Gains whose whole span lies inside them, padded 10 s | Audio seconds, padded and merged (of 126,395) |
|---|--:|--:|--:|
| unsure | 478 (88.7%) | 478 | 32,198 (25.5%) |
| neither | 61 (11.3%) | 62 | 60,334 (47.7%) |
| sure | 0 | | |

A second search that ran only over the unsure stretches, with a 10 s pad for the window holding each edge, would cover a quarter of the audio and hold the span of 89% of the gains. This estimates audio coverage, not the runtime or recall of a restricted search: the span is that of a detection from the full search, a search limited to the stretch may cut a chain at the pad, and neither is measured. Counting ladder detections below 60 hits as unsure as well would move some gains and audio from "neither" to "unsure"; the script does not report that reading.

**(b) Disagreement on right and related files** (pairs; median and 90th percentile of the position difference, s; median and 90th percentile of the relative speed difference).

| Control | Right files (a) | Related (c) |
|---|---|---|
| NAS sweep 2031 | 1,452; 0.009, 0.012; 0.005%, 0.016% | 9 (VIP); 0.013, 0.016; 0.027%, 0.044% |
| NAS sweep 2026 | 1,354; 0.009, 0.012; 0.005%, 0.015% | 7 (Cool Rock remix); 0.003, 0.005; 0.003%, 0.006% |
| Shared panel 1 | 453; 0.001, 0.157; 0.001%, 0.013% | 773; 0.007, 0.020; 0.003%, 0.026% |
| Shared panel 2 | 431; 0.006, 0.076; 0.003%, 0.011% | 266; 0.014, 22.2; 0.020%, 0.190% |
| UnmixDB (no related file indexed) | 2,778; 0.002, 0.011; 0.004%, 0.020% | none |

- **None of the measured timing statistics separates them.** Related versions agree with the played recording's alignment as closely as right files do: the Cool Rock remix within 0.008 s, the VIP within 0.017 s, panel 1's related files closer at the 90th percentile than its right files. The speed difference of related pairs is somewhat larger at the median on three controls, but the ranges overlap entirely (related pairs from 0.000%, right pairs up to 0.2-1.4%). Large position differences occur for both (up to 137.9 s for right pairs and 66.8 s for related pairs), where one engine aligns a repeated section or the ladder's rung differs from the fitted speed.
- **What the two engines share.** Each estimates the same alignment from the same audio; when a related file holds that audio, both find it there. Agreement checks that the two estimators work, not which recording the audio comes from.

**Conclusion.** (a) Most of what version 1 adds on UnmixDB lies where the ladder is already unsure (89% of the gains in 25% of the audio, with the 60-hit floor), so a scheduled second search is a plausible way to price the invariant engine, but it does not by itself decide a title. (b) On these controls the two engines do not supply independent evidence on the question that matters: related recordings pass the position and speed tests that right files pass. This does not exclude a timing statistic not measured here.
