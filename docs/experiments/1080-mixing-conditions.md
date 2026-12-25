# 1080. Does the recount retain second-search gains under longer blends?

Register before searching. [Commands and recovery](../session-184-checklist.md).
First require 1062 offline (044/222/281, seeds 2410/2411, 843 digests,
34 checks). Recheck both scores through the new scorer, including
463/559/563, 94/2/6/137, A/B/C 94/94/48 and 94 frozen with loss allowed.

Generate 5,616 new plays in mixing_conditions.py. All 117 sorted targets ×
15/20/25 s × two distinct unindexed contexts × four joins × two phases.
One source start per target (18403, 27–61 units of 9,991 samples at
44.1 kHz). Rotate speeds 0.97/1/1.03 across durations, shuffled starting
speed (18404, 39 per cell). Speed and length coupled within target.
Context permutation and start draws (1840500 + target index from zero).
First two passing within 16 tries each. Require native RMS ≥ .003 in
each 5 s flank and adjacent 3 s inside each edge. Use continuous context.
Scale pooled 7 s edge RMS to whole-play RMS before linear ramps.
Cut, 3 s fade, 7 s fade, 7 s with context +6 dB, both edges inside label.
Common peak bound .901 within block. Save weighted overlap levels.
Prefix silence from shuffled strata over [0,5) s (18401, jitter 18402)
and again 5 s later. Pad end to 10 s total silence. Check identical music,
samples, folds, labels, first reports, confidence and native replay.

Search as 1062, same six indexes. mixing_score.py applies 0850 exact
positive overlap and separately best IoU ≥ .30. At 240 hits in ≥3 bins,
compare L, L+S and L2r. Partition L misses as 1011. Denominator all
L misses credited by L+S. Count shared recoveries, successive same-fit
1030 A/B/C and separately frozen with losses. Unmeasured fits cannot
supply witnesses. Count clamps under 40 as unavailable. Stop on higher
clamp, short input, failed checks or missing data. No tuning or exclusions.

Primary any-overlap retention and L2r minus L+S points, overall and
pooled 7 s. Robust only if both 95% intervals in both populations clear
90% retention and lie inside ±2 points respectively, with no wrong file.
Fail on any wrong file or interval wholly beyond a limit, else unresolved.
Require ≥40 rescued targets in each for robustness even at 100% (else
unresolved absent failure). Bootstrap 10,000 whole-target draws
(18406, sorted, replacement), ratio of sums, trim floor(2.5%) each tail.
Count and omit zero denominators, null above 1% empty. Omit contexts one
at a time. Report paired changes across fades, gain and phase, margins,
distinct targets and errors. No real-mix, new music or default inference.
