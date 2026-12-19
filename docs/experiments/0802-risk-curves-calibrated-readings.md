# 0802: the two engines at registered risk budgets, rules chosen on development recordings and read on others

**As registered in 0801** (commit `89d46fd`), scored once by `risk_curves.py score` (`work/s138/score.json`; the trial files of 2026-12-17 in `score-trial.json`). Saved reports only. Every query is a 30, 60 or 90 s excerpt or a generated brief play, searched at NAS scale; every arm was seen before at the own rules, so this reading is retrospective. **Sides**: development 9,629 queries of 2,328 families (96.97 h), test 9,777 of 2,379 (97.90 h); 2,924 queries whose audible partner fell on the other side belong to neither (blends and brief plays). Test present arm: 2,200 queries at 30 s (307 recordings), 482 at 60 s and 482 at 90 s (60 recordings, s127), 186 brief plays (31 recordings).

Rules chosen on the development side (ladder hits in 3 windows / R level, its k), achieved test-side risks per hour (related; other false), and R - L in points of exact recall on the test side [95% interval over families, the calibration repeated in each of 1,000 draws; no draw failed to meet any budget]:

| Budget (related / other per h) | Reading | Rules L / R (k) | Related L / R | Other L / R | Within tolerances | 30 s R - L | 60 s R - L |
|---|---|---|---|---|---|---|---|
| B1 0.5 / 0.05 | strict | 408 / 212 (+140) | 0.52 / 0.47 | 0 / 0 | yes | -18.1 [-22.6, -10.2] ladder | -18.7 [-25.2, -9.8] ladder |
| B1 | user's | 116 / 46 (-26) | 2.64 / 1.74 | 0.020 / 0.061 | no (other gap) | -11.8, no claim | 0.0, no claim |
| B2 1 / 0.1 | strict | 293 / 132 (+60) | 0.82 / 0.81 | 0.010 / 0.010 | yes | -17.0 [-21.6, -8.6] ladder | -10.2 [-16.1, -0.4] ladder |
| B2 | user's | 88 / 36 (-36) | 3.17 / 1.84 | 0.102 / 0.133 | yes | -12.3 [-15.1, -7.5] ladder | -0.6 [-4.4, +3.9] none |
| B3 2 / 0.2 | strict | 190 / 40 (-32) | 1.68 / 1.80 | 0.020 / 0.112 | yes | -5.5 [-12.0, -1.5] ladder | +5.2 [-3.8, +8.7] inconclusive |
| B3 | user's | 70 / 23 (-49) | 3.62 / 2.10 | 0.347 / 0.245 | no (ladder over 0.30, gap 0.102) | -11.0, no claim | -1.0, no claim |
| **B4 4 / 0.5** | **strict** | **75 / 17 (-55)** | **3.51 / 2.17** | **0.255 / 0.490** | **yes** | **-9.5 [-12.7, -5.8] ladder** | **-0.2 [-2.8, +4.7] none** |
| B4 | user's | 58 / 17 (-55) | 3.98 / 2.17 | 0.644 / 0.490 | yes | -10.9 [-13.4, -8.7] ladder | -1.7 [-3.4, +0.3] none |

"ladder": the ladder leads; "none": no difference (the whole interval within 5 points). **Own rules** (240 / 72), test side: related 1.18 / 1.35 per hour, other 0.010 / 0.020; exact recall 72.1% / 62.8% at 30 s, 85.3 / 84.4 at 60 s, 88.6 / 92.1 at 90 s, 69.4 / 63.4 on brief plays.

**Primary** (the strict reading at B4, the most lenient budget both meet): at 30 s the ladder 82.95% [79.3, 85.7] against R 73.41% [71.3, 75.6], **R - L = -9.5 [-12.7, -5.8] (210 of 2,200 queries): the ladder leads**; 326 queries answered by the ladder alone, 116 by R alone; family means 87.5 against 79.6. At 60 s 95.85 against 95.64, **-0.2 [-2.8, +4.7]: no difference** (8 and 7 alone). Achieved risks within the tolerances (related 3.51 and 2.17 per hour, intervals [2.30, 4.84] and [1.52, 2.89]; other 0.255 and 0.490, [0.010, 0.99] and [0.23, 0.88]). **Second reading** (the user's, B4): -10.9 [-13.4, -8.7] at 30 s, the ladder leads; -1.7 [-3.4, +0.3] at 60 s, no difference.
**Robustness.** With each test family left out, the primary at 30 s stays within -9.7 to -9.3; recalibrated with each of 875 development families that hold an event left out, the rules move within 70-76 (ladder) and 16-17 (R) and the difference within -9.9 to -9.5 (60 s: -0.6 to 0.0). The rules' own intervals over draws are wide (B4 strict: ladder 54-120, R 13-21; B3 strict: R 20-80). The exact-cluster-only share equals the one with same-title credits at every budget and length (no same-title credit decides a test query here).
**Per opportunity at B4 strict** (test): related substitutions on 284 (ladder) and 180 (R) of 517 eligible queries; other false names on 25 and 48 of 9,777 queries. Recording-file pairs: ladder (c) 3, (f) 61, (d1) 24, (d2) 18; R 3, 48, 15, 76. **Bounds**: with the unresolved counted as other false names, 3.64 (ladder) and 2.58 (R) per hour; verified relations alone 0.12 and 0.07.
**Trial reading**: the same rules and readings except B3 strict, where R's rule is 37: -5.0 at 30 s, +6.0 at 60 s, outside the tolerances (other gap). Risks and intervals move slightly elsewhere (B4 strict at 30 s: [-12.8, -5.8]).
**Limits.** Retrospective on seen arms; excerpts and generated plays, not real mixes; the 30 s pool mixes the panels' recipes (0803 reads it by condition); the rules sit far from the own rules at B3-B4 (R at k -32 to -55), where neither engine was tuned.
