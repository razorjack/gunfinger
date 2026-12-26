# Why short blended plays lose evidence

**The fades alone cost more plays than the overlapping music in the
registered comparison.** On the 916 misses, removing competing music
inside the play recovered 224. Removing the fades from an isolated
target recovered 346. These effects have different starting signals.
They do not partition the misses. Even knowing the file, speed and
time map, the mixed signal supplied enough in-label evidence on the
two grids for just nine of the 916.

[Registration](../experiments/1110-blend-diagnosis.md),
[protocol](2026-12-26-blend-protocol.md),
[result](../experiments/1111-blend-results.md) and
[checks](../session-188-checklist.md). Both [1081](../experiments/1081-mixing-results.md)
scores reproduced, including the omitted folds. Every generated mixture
matched the saved WAV digest. All 936 heavy mixtures reproduced both
searches and the first-fit recount decisions. No exclusions.

## What changed on the same play

These are 117 development targets with two contexts, two onset phases
and two context levels. Each target contributes eight rows. The
15 s label contains a 7 s entry ramp, 1 s at full level and a 7 s exit
ramp. L found 10 of 936, L+S 19 on eight targets and L2r 19 on nine.
The two extensions found 20 in union. The 916 selected misses exclude
all 20 and still include every target. Gains and losses below compare
each L+S search with ordinary L+S on the mixture. Parentheses give
distinct targets. Each search still needs 240 hits in at least three
10 s windows on one grid and positive overlap with the label.

| Input or change | Found of 916 | Found of 936 | Gained / lost of 936 | Net points of 936, 95% interval |
|---|---:|---:|---:|---:|
| Original | 0 | 19 (8) | 0 / 0 | 0 |
| Restore skipped lists | 0 | 18 (8) | 0 / 1 | −0.11 [−0.32, 0] |
| Insert true speed if absent | 8 (4) | 25 (11) | 9 / 3 | +0.64 [−0.21, 1.92] |
| Remove only competing samples inside label | 224 (39) | 244 (40) | 225 / 0 | +24.04 [17.41, 30.98] |
| Also taper outside edges | 224 (39) | 244 (40) | 225 / 0 | +24.04 [17.41, 30.98] |
| Ramped target alone | 222 (38) | 238 (38) | 223 / 4 | +23.40 [16.67, 30.34] |
| Flat target alone | 568 (85) | 586 (85) | 569 / 2 | +60.58 [52.78, 68.27] |

Holding target gain and padding fixed, removing the ramps in isolation
gained 346 and lost zero on the misses, +37.77 points [30.48, 45.14].
Across all 936 it gained 348 and lost zero, +37.18 [29.91, 44.44].
Removing just the overlap on the misses gained 24.45 points [17.69,
31.57]. Keeping the flanks but fading them out over the adjacent
250 ms gave exactly the same credited rows. Omitting each of 24
contexts in turn gave gains from 22.81 to 25.69 points on the misses.

The hypothesis required both differences below to be positive with
positive lower limits. Both boundary treatments gave the same result.

| Gain from removing overlap minus | 916 misses | All 936 |
|---|---:|---:|
| Gain from supplying the true map in the mixture | +23.47 [16.95, 30.32] | +24.04 [17.52, 30.77] |
| Gain from removing ramps in isolation | −13.32 [−25.05, −1.43] | −13.14 [−24.68, −1.50] |

The second interval lies below zero, contradicting the hypothesis.
Omitting each context in turn preserved both directions on the misses.
The difference against the true map ranged from +22.18 to +24.65
points and the difference against ramp removal from −15.44 to −11.49.
Across all 936 the ranges were +22.82 to +25.23 and −15.27 to −11.34.

All intervals resample whole targets 10,000 times with paired rows
and use ratios of sums. Selection on joint failure precludes losses
against the original search. The unconditional column retains them.
The 7 s isolated controls coincide across the two levels, so they
are reused within each target. Neither the repeated controls nor the
contexts shared across targets are independent recordings.

## Where the searches stopped

Either grid can supply a witness. A first-pass line needs three hits
in one window. Chains require two linked lines, with at least ten hits
in total to attempt refinement. A compatible fit overlaps the label
and starts within 24 reference frames of the generated map.
The following rows partition the 916 misses by the first missing
observation. Remaining columns count overlapping subsets of each row.
Raw hits use the separate true-map measurement below.

| First missing observation or compatible fit shortfall | Plays (targets) | Raw below 240 | Raw span ≤10 s | True map passes | Remove overlap | Flat alone |
|---|---:|---:|---:|---:|---:|---:|
| No target line | 10 (3) | 10 | 10 | 0 | 0 | 0 |
| Line but no retained target chain | 191 (57) | 191 | 178 | 0 | 9 | 42 |
| Retained chain below ten hits | 7 (4) | 7 | 5 | 0 | 0 | 4 |
| Fitted result but none compatible | 47 (22) | 45 | 36 | 0 | 9 | 27 |
| Short of hits and windows | 547 (101) | 496 | 359 | 1 | 139 | 381 |
| Short of windows alone | 90 (28) | 2 | 18 | 4 | 51 | 90 |
| Short of hits alone | 24 (9) | 17 | 3 | 4 | 16 | 24 |
| Total | 916 (117) | 768 | 609 | 9 | 224 | 568 |

The target produced lines on 906 plays, a retained chain on 715 and
a refinement attempt on 708. All 708 had a retained fit. Two windows
on one grid had lines compatible at their centres on 737 plays.
On 661 the search kept a chain with two such lines and at least ten
hits. Exactly those 661 had compatible fits (106 targets). A target
file alone is a poor proxy for alignment. The other 47 fitted cases
are unresolved as evidence for this passage. The trace cannot separate
failure to link from losing a chain to suppression. Nor does a surviving
fit account for every attempted refinement.

The maximum counted hits per play had median 132 among the 661, taking
both searches and the first-search recount on compatible fits. No case
met the two minima separately on different witnesses without also
meeting both on one. No target passed numerically without credit on
these misses. A saved vector was available on 625 plays (101 targets).
Of 661 with compatible fits, 57 lacked any target vector. Conversely
21 plays with a vector lacked a compatible fit. The export floor is
40 collected entries. There were no clamps.

### From peaks to hits at the generated map

At the exact turntable speed we paired reference peaks to query peaks
by proximity, then checked whether both ends of a native pair remained,
the same partner was still chosen and the hash was identical. These
are percentages of **431,404 reference peak occurrences** or **840,800
reference pair occurrences** across the 916 rows. Positions repeat
across phases, contexts and gains. Proximity within one frame and one
bin can match a competitor by accident.

| Signal | Peak matched | Both ends | Still paired | Same hash | Median raw hits | Median counted | Median raw span | Passes (targets) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Flat alone | 71.7% | 62.2% | 54.9% | 47.7% | 438 | 434.5 | 14.57 s | 620 (90) |
| Ramped alone | 48.9% | 39.7% | 35.2% | 30.3% | 253 | 251.5 | 13.39 s | 252 (42) |
| Mixture | 32.3% | 22.8% | 18.7% | 14.6% | 110 | 109 | 8.87 s | 9 (6) |

Most lost pairs already lack a matched endpoint. The absolute peak
floor and competition within the local maximum neighbourhood can both
remove peaks. These controls do not isolate the floor from changes
in local maxima, pairing, interpolation or the waveform itself.

The last four columns use actual matching postings, independent of
the proximity test. Give the probe the target, exact turntable speed,
intercept and label. Analyse from the query origin, take in-label
anchors with postings within 24 frames of truth, and apply the same
two-frame band and window minima. A pair's second point can lie
outside. All lists participate. Counting just raw entries within one
frame instead gave a median of 109 in the mixture. An oracle success
can include chance hits. It bypasses retrieval and changes analysis
origin relative to some cropped fits. Across 936 it passed on 19,
exchanging ten gains for ten losses against L+S. It is not a ceiling
on search recall.

On 768 of 916 plays (110 targets) even the full raw vector held fewer
than 240 hits. On 609 (103 targets) it spanned at most 10 s, including
four empty vectors. Both applied to 582 (99 targets). This rules out
every placement on 795 vectors (113 targets). Of the remaining 121,
80 passed somewhere (27 targets), including the nine fixed successes.
Against the two fixed placements this adds 71 on 25 targets.
The 41 remaining vectors had enough raw hits and span but still
failed the band and window test over all placements.

## Timing, speed and the first pass

Every 15 s label had positive duration in three bins on exactly one
of the two grids. The original grid allowed this for 468 of 936,
including 458 misses. A label spans more time than its surviving
anchors. On saved fits of either search restricted to in-label anchors,
two of the misses passed on a fixed grid. This diagnostic can recount
the second search on the first grid too, and clipping can change the
winning band. Trying every placement added 48 on 18 targets (5.24%
[2.83, 7.93] of 916). It added 55 on 20 targets across all 936,
beyond 15 fixed witnesses. The two placement checks use different
vectors. Of the 48 additional saved-fit witnesses on the misses,
43 on 17 targets also belong to the 71 additional true-map witnesses.
The original search had no access to the best shift for each play.

Moving the audio itself 5 s later changes the STFT phase as well as
window placement. Each of 468 pairs contains the same musical samples.
On moving from onset phase [5,10) to [0,5), L gained zero and lost
ten (−2.14 points [−3.85, −0.85]). L+S gained one and lost two
(−0.21 [−0.85, 0.43]). L2r gained two and lost three (−0.21
[−1.07, 0.64]). In contrast, L2r at a given onset fixes the
first-search fits. It recovered nine L misses across 936, eight
also recovered by L+S. The new isolated flat, isolated ramp and
outside-only signals on the 916 rows gave 554, 230 and 232 numerical
first-search passes respectively on either grid. These counts omit
the shifted span test and stay outside the primary contrasts.

The ladder is exact at 1. At 0.97 and 1.03 the two nearest rungs
are 0.002 away. Comparing hash survival on those rungs still uses
the generated map to locate postings. Take the larger value per
metric, without adding rungs. The middle columns are medians, first
raw entries within reach before and after the first-pass set-aside,
then hits counted on the better grid using all lists. The final
column repeats the complete L+S search with the missing rung inserted.

| Speed | Misses (targets) | Nearest raw | Scanned | Counted | True speed counted | True map passes | Inserted rung passes |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.97 | 305 (39) | 69 | 59 | 67 | 74 | 3 | 1 |
| 1 | 306 (39) | 115.5 | 94 | 115.5 | 115.5 | 0 | 0 |
| 1.03 | 305 (39) | 93 | 83 | 92 | 127 | 6 | 7 |
| All | 916 (117) | 92 | 78 | 91.5 | 109 | 9 | 8 |

Selecting the compatible fit with most native hits across both playback
modes gave a median absolute time-scale error of 0.00167 over 661 plays.
The selected fit was key-locked on 88 plays, all generated at speed 1.
Selecting only among compatible turntable fits gave a median absolute
speed error of 0.00121 over the 577 plays with such a fit.

Six of eight insertion gains also passed at the true map. Restoring
skipped postings for discovery recovered no miss. The filter matters to some decisions ([1091](../experiments/1091-threshold-stability-results.md)).
The normal refinement already uses all lists. A better fit or a
different filter cannot restore a peak that was never selected at
that speed and analysis origin.

## Longer plays and lighter fades

Each row has 468 plays on the same 117 targets. The next three columns
after L2r give **true-map passes** on flat, ramped and mixed signals.
Dominance is median time in quarter seconds with higher target than
context RMS. The last column is median first-to-last raw anchor span
at truth in the mixture. Neither is perceptual duration.

| Play | Join | L | L+S | L2r | Flat | Ramp | Mix | Dominance (s) | Span (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 s | Cut | 149 | 289 | 285 | 318 | 318 | 314 | 15 | 14.52 |
| 15 s | 3 s | 48 | 97 | 95 | 318 | 219 | 94 | 12 | 12.00 |
| 15 s | 7 s | 9 | 16 | 16 | 318 | 134 | 19 | 8.25 | 9.65 |
| 15 s | 7 s +6 dB | 1 | 3 | 3 | 318 | 134 | 0 | 6 | 7.91 |
| 20 s | Cut | 389 | 424 | 418 | 432 | 432 | 431 | 20 | 19.55 |
| 20 s | 3 s | 253 | 389 | 385 | 432 | 418 | 398 | 17 | 17.15 |
| 20 s | 7 s | 101 | 178 | 180 | 432 | 395 | 209 | 13.25 | 14.84 |
| 20 s | 7 s +6 dB | 61 | 112 | 114 | 432 | 395 | 133 | 11 | 13.19 |
| 25 s | Cut | 445 | 449 | 447 | 450 | 450 | 450 | 25 | 24.53 |
| 25 s | 3 s | 418 | 428 | 421 | 450 | 443 | 438 | 22 | 22.12 |
| 25 s | 7 s | 291 | 369 | 364 | 450 | 427 | 389 | 18.125 | 19.86 |
| 25 s | 7 s +6 dB | 237 | 339 | 334 | 450 | 427 | 364 | 16 | 18.39 |

Longer plays with the same ramps have 6 or 11 s at full level. Speed
rotates with duration within target. The duration comparison therefore
includes changes of speed, target material and context ending. Context
gain is paired within a duration. At 15 s the louder context reduced
the median true-map hit count from 129 to 97 and eliminated all 19
true-map passes. L+S still found three in that arm.

## Limits and a candidate experiment

No other file was named in any new search and no file in any fold
omission. Across both native grids and the first-fit recount the
strongest other file with three windows reached 53 hits in the
unfiltered search, present and omitted. At the supplied map no other
file reached more than 126 raw hits across all probes. This last
check forces competitors to use the target's timing. The catalogue
contains only 117 files, 93 or 94 on omission. These controls have
little power against related versions. The target starts and contexts
are reused. No result estimates recall or risk on new music or real mixes.

The counterfactuals overlap. Of 916, 222 passed all three L+S controls
(flat alone, ramped alone, outside-only), two passed flat and outside-only,
344 passed only flat, and 348 passed none. Among the 348, none passed
with an inserted rung, restored lists, the true map on fixed grids or
a new placement on saved fits. Combining the true map with free
placement supplied two witnesses on two targets among those 348.
The other 346 remain unresolved by these comparisons. Separately,
226 of the 916 flat controls had fewer than 240 raw entries at the
true map.

**Next test the absolute peak floor during refinement.** The 346
plays lost by ramping in isolation form a different group. All passed
the flat search. Of these, 291 on 59 targets still had compatible
fits in the mixture. This makes a candidate-local test feasible. It does
not establish that changing gain will separate interfering music.

In a separate registration, keep discovery, reference peaks and indexes,
candidate spans and speeds fixed. Compare ordinary refinement with a
single +6 dB gain applied to the floating-point query before peak picking
in refinement, without clipping. Replace that pass for comparison.
Do not union the two outputs. Keep the same neighbourhood, fan-out,
two-frame band and 240 in three windows. With one constant gain, local
ordering should largely persist while weaker maxima can clear the floor.
Additional peaks can also displace existing partners.

Use new source positions and contexts, cuts and ramped isolation as
controls. Require more recovered endpoints **and** a positive lower
paired target interval for net L+S credit on mixed 15 s long fades.
Stop if gains disappear with competition or come only from changing
the analysis origin. Count newly wrong files and lost correct plays
separately. Reject any newly wrong version, omitted or unrelated name,
or decline in cut credit. Before considering a product change require
separate authorisation for related-version development tests across
offsets and the full staged regressions. Keep validation closed.

Wider fan-out rewarded shared material in [0208](../experiments/0208-query-fan-outs.md).
A better short-chain fit raised the strongest false count in 0286.
Shorter support rules admitted related versions in 0148 and 0905.
The contexts here are unindexed, so the exact stem removal cannot
stand in for ADR 0025. Another transfer reduced masking gains in
0257, masking promoted a relative in 0258 and a mistaken foreground
failed in 0284. Keep D1, D2, D5 and D11 unchanged.
