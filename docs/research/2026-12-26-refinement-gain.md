# Which faded plays did refinement gain recover?

**Ten more of 936 mixed plays crossed the existing confidence rule.**
The improvement came from five of the 117 targets, and 908 plays
still failed. On seven of the ten gains the ordinary fit already had
enough hits but reached only two windows. On the other three the fit
already reached three windows but fell short of 240 hits.

[Registration](../experiments/1140-refinement-gain.md),
[protocol](2026-12-26-refinement-protocol.md),
[result](../experiments/1141-refinement-results.md) and
[checks](../session-191-checklist.md). We compared two refinements of
the same chains on generated 15 s plays. Only the second used +6 dB
on the floating-point query. Ordinary replay matched every native
detection. Every attempt used the same file, sample bounds, pivot,
speed and playback mode under both treatments.

## Credit with and without interference

Each target contributed two contexts and two onset phases to each
condition. Both mixed levels use 7 s ramps at both ends, leaving
1 s at full level. The louder condition raises the background by
6 dB before mixing. Refinement gain then raises the entire waveform
equally. Isolation keeps the same target ramps and gain with silence
elsewhere. The cut retains both outer flanks.

L+S requires the correct file and positive overlap with the play.
One detection on either native grid must reach 240 hits in at least
three windows. Entries below are plays with distinct targets in
parentheses. There were no lost credits in any row. The IoU ≥ .30
comparison gave the same decisions.

| Condition | Ordinary | With gain | Gained | Net percentage points, 95% interval |
|---|---:|---:|---:|---:|
| Cut, 468 | 216 (64) | 250 (71) | 34 (19) | +7.26 [4.06, 11.11] |
| Ramped isolation, 468 | 73 (25) | 132 (39) | 59 (27) | +12.61 [8.12, 17.52] |
| Baseline context, 468 | 10 (5) | 17 (8) | 7 (4) | +1.50 [0.21, 3.21] |
| Louder context, 468 | 8 (4) | 11 (6) | 3 (2) | +0.64 [0, 1.71] |
| Both mixed levels, 936 | 18 (6) | 28 (8) | 10 (5) | +1.07 [0.21, 2.14] |

The pooled mixed result meets both registered requirements. Matched
endpoints increased and the lower paired limit for credit exceeds zero.
The lower limit reaches zero for the louder context alone. Leaving
out each context in turn gives +0.56 to +1.14 points for pooled credit.
The five targets gained 1, 2, 2, 2 and 3 plays. Only two additional
targets received any mixed credit.

The following diagnostic counts use the same decisions before and
after gain. Shifted evaluates the first search on either placement
with the first search's native spans (ADR 0028). Its spans can differ
from a reconstruction using only the shifted hits.

| Condition | First grid | Second grid | Shifted |
|---|---:|---:|---:|
| Cut | 111 to 129 | 105 to 121 | 216 to 249 |
| Ramped isolation | 36 to 64 | 37 to 68 | 75 to 133 |
| Baseline context | 5 to 9 | 5 to 8 | 10 to 16 |
| Louder context | 4 to 6 | 4 to 5 | 7 to 11 |
| Both mixed levels | 9 to 15 | 9 to 13 | 17 to 27 |

## From endpoints to pairs

The first pass reached refinement for the target on 733 of the
936 mixed plays. We compared all 1,046 target attempts across both
grids, 937 turntable and 109 key-locked. The same part of a recording
can contribute to multiple attempts. Within one attempt, count each
in-play peak belonging to a native in-play pair once as an endpoint.
A nearby query peak within one frame and one bin can be coincidental.
The known map is used only for diagnosis after the searches.

| Mixed comparison | Opportunities | Ordinary matches | Gained | Lost | Matches with gain |
|---|---:|---:|---:|---:|---:|
| All in-play peaks | 449,259 | 189,985 | 22,932 | 0 | 212,917 |
| Distinct pair endpoints | 447,243 | 189,080 | 22,863 | 0 | 211,943 |
| Pairs with both ends | 871,813 | 267,302 | 40,706 | 0 | 308,008 |
| Still paired | 871,813 | 216,998 | 33,067 | 3,728 | 246,337 |
| Still paired and equal hash | 871,813 | 156,456 | 22,840 | 2,568 | 176,728 |

Across the attempted crops the number of query points rose from
648,482 to 745,066. The gain admitted more points, including possible
competitors for the two places in each anchor's target zone. The
paired counts show losses even with no lost endpoint. Across the
936 plays, 648 gained matched endpoints and 563 gained equal-hash
pairs on balance. Equal-hash counts declined on 92 and were unchanged
on 281. This proximity test
does not measure posting multiplicity or the winning offset band.

| Condition | Endpoint gains / losses | Net endpoints per play, 95% interval |
|---|---:|---:|
| Cut | 35,267 / 0 | +75.36 [61.41, 90.19] |
| Ramped isolation | 47,060 / 0 | +100.56 [87.57, 113.62] |
| Baseline context | 14,081 / 0 | +30.09 [24.71, 35.59] |
| Louder context | 8,782 / 0 | +18.76 [15.01, 22.86] |
| Both mixed levels | 22,863 / 0 | +24.43 [19.97, 29.09] |

Each speed covers 39 different targets with 312 mixed plays.
Speed comparisons therefore include differences in music.

| Speed | Ordinary to gain | Net points, 95% interval | Net endpoints per play, 95% interval |
|---|---:|---:|---:|
| 0.97 | 6 to 8 | +0.64 [0, 1.92] | +17.45 [12.65, 22.69] |
| 1 | 4 to 4 | 0 [0, 0] | +21.13 [14.91, 27.77] |
| 1.03 | 8 to 16 | +2.56 [0.32, 5.45] | +34.70 [24.73, 45.42] |

## Where the decisions changed

A descriptive check of the saved traces matched each newly passing
fit by grid, target, playback and exact fitted speed to one ordinary
fit and one attempt. All ten used turntable playback. Each gained
22–55 matched endpoints and a net 8–71 equal-hash pairs. For seven,
244–410 hits in two windows became 265–421 hits in three. The other
three rose from 179–201 hits to 246–269, remaining in three windows.
The comparison cannot establish which individual new peak caused a
decision.

Of the 908 remaining mixed misses, 203 never reached target refinement.
Among the rest, 582 had neither a target fit with 240 hits nor one
with three windows after gain. Another 101 had enough hits but lacked
windows, 18 had the windows but lacked hits, and four reached the two
minima on separate fits. These counts include any retained target fit
regardless of alignment. No new credit can come from refinement alone
when discovery provides no attempt.

## Competitors and limits

No wrong file, omitted name or false event occurred in either arm.
Across all 1,872 plays the other files supplied 31 refinement attempts
with targets present and 48 with targets omitted. Count competitors
once per query and other file with a retained fit. The maxima below
are other-file hit counts across both native grids, ordinary then
gained. Zero means no eligible detection. The pre-suppression column
uses fits alone. Native output can also keep unrefined chains below
ten hits, explaining the nine in the first row.

| Index | Competitors | Three windows before suppression | Three windows in output | Any window count in output |
|---|---:|---:|---:|---:|
| Present | 26 to 26 | 0 to 0 | 9 to 9 | 55 to 57 |
| Target fold omitted | 40 to 39 | 21 to 21 | 21 to 21 | 27 to 30 |

The first-search shifted rule reached at most 20 hits on a negative
with three windows. The small library has 117 files, 93 or 94 on
omission. The contexts are unindexed. These negatives have little
power against shared passages in related versions.

The 117 new target offsets shared a mean 31.33% of their native spans
with the earlier designs. Five had no overlap. The 234 context draws
used different assignments for each target from its earlier ones,
but just 24 sources. A mean 97.27% of each 25 s block overlapped older
blocks and 98.03% overlapped other blocks within this draw. These
figures include the centre of each block where the context is silent.
The paired intervals resample targets, preserving dependent plays
within target. They cannot correct for repeated backgrounds. No
recording is new.

Summing worker elapsed time over both grids and index arms gives
25.13 s for ordinary refinement and 24.04 s with gain. Scaling each
query once took another 0.20 s in total. The largest scaled absolute
sample was 1.835. No clipping or integer conversion followed. The
fixed order and shared machine preclude a speed claim. The 21 min
6 s total also includes generation, historical checks, repeated
discovery, diagnostics and scoring.

Keep this result on development material. The next test needs separate
authorisation and independent related-version examples across offsets.
Apply the same frozen comparison with the played version present and
omitted. Count every newly named version and lost credit. The full
staged regressions, validation holds and decisions D1, D2, D5 and D11
stand. No product change follows from this study.
