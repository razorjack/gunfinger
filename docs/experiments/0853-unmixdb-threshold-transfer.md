# 0853: UnmixDB's open half at 0741's operating points, by effect (threshold transfer)

**Question** (brief 141, step 3; the points fixed in 0850 and by 0741). On UnmixDB's generated mixes, R (the invariant engine's research base: quota 40 under A40 or T3-36) found 2,795 of 3,542 audible whole plays against the ladder's 2,368 at the engines' own rules (0705). How do the two compare when each is set at the thresholds 0741 matched in related versions named on the shared panels?
**This is threshold transfer, not a comparison at equal risk.** 0741 matched the thresholds on our private collection's related versions. UnmixDB's catalogue has almost no related versions (0403 found one possible pair by one artist), so its rate of related versions named cannot be measured, and nothing here shows that the two engines run at equal risk on this dataset.
**Material and method.** No search: 0705's saved reports of the 1,212 open mixes (sets 044, 222 and 281; sets 123, 230 and 275 untouched): the ladder's `external-mixes` report (every detection, any level) and quota 40's report with its chains (`work/s128/unmix/`, SHA-256 in 0705). `scripts/analysis/unmixdb_transfer.py` (`work/s141/transfer.json`) applies (i) the ladder at 131 hits in 3 windows against R at its rule, and (ii) the ladder at 240 against R at k +21 (A101 or T3-93 raw hits). A play is found when a passing detection of its file overlaps it; plays are 0705's 3,542 audible whole plays of 117 recordings (63 clipped and 31 silent plays apart). The script stops unless the engines' own rules give 0705's counts; they do (2,368 and 2,795). Intervals: R minus the ladder in points, 95%, 10,000 resamplings of the 117 recordings (seed 2410). The variants repeat each playlist 12 ways, so plays are paired across variants, not independent.

| Effect (audible plays) | Ladder 240 | Ladder 131 | R rule | R k +21 | (i) R - L131 | (ii) R k+21 - L240 |
|---|--:|--:|--:|--:|---|---|
| none (909) | 806 | 848 | 852 | 850 | +0.44 [-0.55, +1.58] | +4.84 [+1.74, +8.49] |
| bass (909) | 682 | 792 | 810 | 789 | +1.98 [-1.39, +5.84] | +11.77 [+5.91, +18.22] |
| compressor (815) | 748 | 772 | 765 | 761 | -0.86 [-1.97, +0.12] | +1.60 [-0.13, +3.60] |
| distortion (909) | 132 | 397 | 368 | 272 | -3.19 [-10.70, +4.29] | +15.40 [+7.64, +23.17] |
| **all (3,542)** | **2,368** | **2,809** | **2,795** | **2,672** | **-0.40 [-2.65, +1.90]** | **+8.58 [+5.25, +12.17]** |

- **Point (i)**, the ladder lowered to 131: the two find nearly the same number of plays (2,809 against 2,795; only the ladder 167, only R 153), and no effect's interval excludes zero. R's lead at the engines' own rules (+12.06 points [+8.84, +15.52]) disappears, as it did on 30 s excerpts of our collection (0741: +10.9 to -2.2).
- **Point (ii)**, R raised to k +21: R keeps a lead of 8.6 points (388 plays only R, 84 only the ladder), largest under distortion (+15.4) and bass (+11.8), small and inconclusive under the compressor.
- **No wrong entry** at any of the four settings in 1,212 mixes; the ladder at 131 finds a play of every one of the 117 recordings, at 240 of 116.

**Conclusion.** On public generated mixes the same pattern as on our collection appears when 0741's thresholds are carried over: the ladder lowered to R's cost on the private shared panels (131 hits) and R are level (-0.40 points); R raised to the ladder's cost on those panels (k +21) keeps +8.58 points, most of it in distortion and bass. Because UnmixDB cannot measure related versions, these are readings at transferred thresholds, not comparisons at equal risk. Limits: seen data (0401-0403, 0705), 117 recordings in 303 playlist positions, each rendered 12 ways; plays of about 40 s with fades; electronic music other than drum & bass.
