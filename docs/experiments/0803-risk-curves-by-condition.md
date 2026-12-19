# 0803: the risk curves on the test side, and the ranking by condition at equal risk

**From the score of 0802** (`work/s138/score.json`); the curves are `docs/experiments/data/0803-risk-curves.json` (both sides' risks per hour, pooled and by arm, and test-side recall by length, at every sampled threshold; every registered budget with its rules, risks, intervals and the recall of every length and condition). Saved reports only; retrospective.

**The curves' shapes** (test side, per hour; exact recall at 30 / 60 s):

| Ladder H | Related | Other | 30 s | 60 s | | R level (k) | Related | Other | 30 s | 60 s |
|---|---|---|---|---|---|---|---|---|---|---|
| 600 | 0.18 | 0 | 49.5 | 67.6 | | 300 (+228) | 0.21 | 0 | 39.1 | 51.2 |
| 400 | 0.53 | 0 | 63.1 | 79.5 | | 212 (+140) | 0.47 | 0 | 44.6 | 60.8 |
| 240 (own) | 1.18 | 0.010 | 72.1 | 85.3 | | 72 (own) | 1.35 | 0.020 | 62.8 | 84.4 |
| 130 | 2.37 | 0.020 | 78.8 | 90.9 | | 40 (-32) | 1.80 | 0.112 | 69.2 | 93.0 |
| 100 | 2.90 | 0.041 | 81.2 | 92.7 | | 30 (-42) | 1.91 | 0.184 | 70.7 | 94.8 |
| 60 | 3.91 | 0.592 | 84.3 | 96.9 | | 20 (-52) | 2.13 | 0.337 | 73.0 | 95.6 |
| 20 | 5.63 | 7.40 | 87.3 | 98.3 | | 12 (-60) | 2.24 | 0.940 | 74.0 | 96.1 |

On the relatives arms (a relative indexed, the played recording left out) the ladder names a relative on 25% of queries at 240, 48% at 130 and 85% at 20; R on 28% at its rule and at most 43% at the lowest level read. R's related risk flattens below its rule while its other false names rise (0.94 per hour at level 12); the ladder's other false names stay near zero down to about 100 hits and rise steeply below 60. Brief plays do not move with R's threshold (63.4% from level 12 to 132) and barely with the ladder's (69.9% from 20 to 180 hits): their losses are not threshold losses (0761).

**By condition at 30 s** (test; R - L in points at the own rules, then at the primary B4 strict, with the B4 interval and reading; at B4 every reading passes the tolerances):
- *R ahead at the own rules and still at B4*: pitch ride +69.6 to **+39.1 [+28.3, +52.8], R leads**; ride throughout +66.7 to **+35.0 [+23.2, +55.4], R leads**; noise at 0 dB +16.0 to +19.6 [-1.4, +39.5], inconclusive.
- *R ahead at the own rules, not at equal risk*: clipping +9.5 to **-8.2 [-12.4, -2.9], the ladder leads**; blends at -6 dB +5.7 and +6.0, equal-level blend +8.6, to -5.7, -6.0 and -7.1, each inconclusive.
- *The ladder ahead at both*: broadcast -33.3 to -10.9 [-16.7, -5.8]; high-pass -51.8 to -13.2 [-18.9, -8.9]; and the six break conditions of s119 (skips, cues, a loop, a needle skip), -33 to -64 at every rule, which no threshold moves.
- *Level*: control, key-lock +5%, bass kill (100% both).
- At 60 s (s127, 60 recordings), at B4: no difference in six conditions; the equal-level blend -16.1 [-32.0, -3.2], the ladder leads; noise +8.3 [-7.9, +42.9] and high-pass -1.7 [-5.5, 0.0], inconclusive. At 90 s: no difference in seven; the equal-level blend -6.5 [-19.2, +3.2] and noise +10.0 [-4.8, +30.4], inconclusive. Brief plays: -6.5 [-10.2, -2.4], the ladder leads (15 s faded plays -16.1).
**The 30 s primary rests on the mix of recipes** (post hoc, point estimates, not registered): without the six break conditions (1,664 queries) R - L is +1.9 at the own rules and +1.7 at B4 strict (-0.1 at B4 for the user's reading); with them, -9.4 and -9.6.
**Does the ranking at the own rules hold at equal risk?** On this pool the own rules are near equal risk already (related 1.18 against 1.35 per hour, other 0.010 against 0.020), and the ladder's 30 s lead there (-9.4) holds at B4 (-9.6) and grows at B1-B2 (-17 to -18), where R must rise far above its own rule. At 60 s the engines are level at the own rules (-0.8) and at B4 (-0.2), and the ladder leads at B1-B2. The conditions where R led at the own rules split: the rides keep a large lead at equal risk; clipping turns to the ladder; the blends become inconclusive.
**Limits.** Seen arms; one condition recipe per panel, weighted by how the panels were drawn; 60 and 90 s rest on one panel of 60 test recordings.
