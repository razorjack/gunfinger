# 0360: the confirmation pass's rule, from the calibration set

**Question** (brief 94, R0-R1 registered in `93a43c3` before any scored run). With each detection's evidence the event points the query confirms at its alignment less its decoys' chance count (the confirmation pass, `--invariant-confirm`), what rule does experiment 0304's procedure derive, and how far apart do right answers and false candidates lie?
**Method.** Build `work/bin/s94-a` (commit `83645db`), FFmpeg 9.0.2, store `work/invariant/peaks-262`. `work/s94/protocol.sh` (session 93's protocol script with `--invariant-confirm`) in `work/s94/p/cal`: Stakka's leave-outs 3 and 11 (seed 2026), the Stakka scan, sweep seed 2026, `calibrate --engine invariant --invariant-confirm`, the rule by `invariant_protocol.py --derive-rule` (possible = confident - 5, session 93's form). Version 0 beside it: session 93's reports of the same renders (`work/s93/p-v0`). **84 distinct recordings**, as 0304. Data: `data/0360-confirmed-calibration.txt`; `work/s94/compare.py`.

| | Version 0 (0304) | Confirmation pass |
|---|--:|--:|
| Weakest identifying (sweep, 3 windows) | 47 hits (Cause 4 Concern - Synergy, +8%) | 768 points (Apollo Creed, -3%) |
| Median right answer, sweep 2026 | 249 hits | 1,201 points |
| Strongest false candidate (all 2 windows) | 20 (Stakka's Clockwork remix under the original) | 291 (the same) |
| Strongest false without a documented relation | 16 (Siren Bass naming Fixation) | 48 (Siren Bass naming Acid Life, same artist and year) |
| Margin: weakest identifying over strongest false | 2.35 | 2.64 |
| The same, the documented relation aside (the rest have no documented relation; not shown unrelated) | 2.94 | 16.0 |
| Rule (0304's procedure) | 40 in 3 windows, possible 35 | **585 in 3 windows, possible 580** (R1's text would give possible 100; brief D8) |
| Weakest identifying over the rule | 1.18 | 1.31 |

- **R1 holds**: twice the strongest false (582, rounded to 585) lies below the weakest identifying (768). Under the rule the calibration set gives 540 of 540 sweep answers, Stakka 11/11, leave-outs 8/11 and 0/11, no wrong answer, no held-out query confident: the same answers as version 0.
- The pass multiplies a right answer's evidence about five times (median confirmed evidence over first-pass hits 4.9 on the sweep's own-file detections), but a remix that shares a passage with the played record confirms that passage's points: Stakka's Clockwork remix rises from 20 hits to 291 points, and the procedure doubles it. The rule is then set by shared material, not by chance: without it the set separates by a factor of 16 from candidates with no documented relation.
- On the sweep's own-file detections (540), the share of eligible points confirmed has median 0.83 (least 0.67), and their decoys' chance share median 0.020, close to the 1.6% the design estimated from event-point density.

**Conclusion.** The confirmed count separates right answers from false candidates without a documented relation by 16 times on the calibration set, against 2.9 for hits, but against a remix sharing audio the margin moves only from 2.35 to 2.64, and 0304's procedure, which doubles the strongest false candidate whatever it is, sets a rule (585) that sits 1.31 times below the weakest right answer. Limits: 84 recordings; one documented relation sets the rule.
