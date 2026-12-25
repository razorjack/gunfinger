# Window placement in longer blends

**The recount retained 631 of 691 second-search recoveries on the
same 117 recordings.** The control reproduced 94 of 96 (97.9%). In
the extension, 60 recoveries needed the second search and 29 other
plays passed only on recount. The net gap was 31 plays out of 5,616.
The [registered](../experiments/1080-mixing-conditions.md) robustness
test remains unresolved. Retention was 91.3% [88.3%, 93.9%] overall and
91.8% [88.3%, 95.0%] with 7 s fades (291 of 317). Both intervals include 90%.
[Run and results](../experiments/1081-mixing-results.md).

## Paired decisions at 240 hits

Each row includes all 117 targets. S is L+S, R is L2r. The four columns from
Both to Neither partition L misses. The denominator for retention is
Both plus S only. The Targets column counts distinct targets with a rescue.
The gap is R minus S in percentage points with a 95% target bootstrap
interval. Rows within each breakdown use the same targets.

| Condition | Plays | L | S | R | Both | S only | R only | Neither | Targets | Retained | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 5616 | 2402 | 3093 | 3062 | 631 | 60 | 29 | 2494 | 111 | 91.3% | −0.55 [−0.96, −0.16] |
| Both 7 s | 2808 | 700 | 1017 | 1011 | 291 | 26 | 20 | 1771 | 100 | 91.8% | −0.21 [−0.71, +0.28] |
| Cut | 1404 | 983 | 1162 | 1150 | 164 | 15 | 3 | 239 | 95 | 91.6% | −0.85 [−1.64, −0.14] |
| 3 s | 1404 | 719 | 914 | 901 | 176 | 19 | 6 | 484 | 102 | 90.3% | −0.93 [−1.71, −0.21] |
| 7 s | 1404 | 401 | 563 | 560 | 150 | 12 | 9 | 832 | 94 | 92.6% | −0.21 [−0.85, +0.43] |
| 7 s +6 dB | 1404 | 299 | 454 | 451 | 141 | 14 | 11 | 939 | 91 | 91.0% | −0.21 [−0.85, +0.43] |
| 15 s | 1872 | 207 | 405 | 399 | 184 | 14 | 8 | 1459 | 82 | 92.9% | −0.32 [−0.85, +0.21] |
| 20 s | 1872 | 804 | 1103 | 1097 | 276 | 23 | 17 | 752 | 98 | 92.3% | −0.32 [−1.12, +0.43] |
| 25 s | 1872 | 1391 | 1585 | 1566 | 171 | 23 | 4 | 283 | 91 | 88.1% | −1.01 [−1.92, −0.32] |
| Speed 0.97 | 1872 | 820 | 1038 | 1033 | 202 | 16 | 11 | 823 | 90 | 92.7% | −0.27 [−0.85, +0.32] |
| Speed 1 | 1872 | 797 | 1029 | 1002 | 203 | 29 | 2 | 841 | 90 | 87.5% | −1.44 [−2.35, −0.75] |
| Speed 1.03 | 1872 | 785 | 1026 | 1027 | 226 | 15 | 16 | 830 | 91 | 93.8% | +0.05 [−0.59, +0.69] |
| Phase [0,5) s | 2808 | 1152 | 1545 | 1529 | 355 | 38 | 22 | 1241 | 107 | 90.3% | −0.57 [−1.35, +0.14] |
| Phase [5,10) s | 2808 | 1250 | 1548 | 1533 | 276 | 22 | 7 | 1253 | 90 | 92.6% | −0.53 [−0.96, −0.14] |
| First context | 2808 | 1169 | 1520 | 1507 | 321 | 30 | 17 | 1271 | 107 | 91.5% | −0.46 [−0.96, +0.04] |
| Second context | 2808 | 1233 | 1573 | 1555 | 310 | 30 | 12 | 1223 | 106 | 91.2% | −0.64 [−1.14, −0.18] |

Overall, each rule found 115 targets at least once. Among 111
targets with a rescue, 106 had a shared recovery and 69 retained every
recovery. The 60 search-only plays involved 42 targets, the 29
recount-only plays 25. For the 7 s fades, 94 of 100 rescued targets
had a shared recovery and 78 kept all. The two directions of
disagreement involved 22 and 18 targets.

Absolute gaps were 0.55 points overall and 0.21 on the longer fades.
For the signed gap, extending fades from 3 to 7 s changed it by +0.71
points [−0.14, +1.57]. Raising the context by 6 dB changed it by 0.00
[−0.93, +0.85]. Moving from the first phase half to the second changed
it by +0.04 [−0.82, +0.93]. At normal speed the recount lost 29 and
added two. Speed varies with duration within target, so this row alone
cannot identify the cause.

## Where the opportunities occur

Each cell has 468 plays. Entries give the number found by S, followed
by shared recoveries over S recoveries and the number of rescued
targets in parentheses.

| Join | 15 s | 20 s | 25 s |
|---|---:|---:|---:|
| Cut | 289, 133/140 (82) | 424, 29/35 (19) | 449, 2/4 (2) |
| 3 s | 97, 43/49 (36) | 389, 130/136 (80) | 428, 3/10 (7) |
| 7 s | 16, 6/7 (6) | 178, 72/77 (54) | 369, 72/78 (62) |
| 7 s +6 dB | 3, 2/2 (2) | 112, 45/51 (38) | 339, 94/102 (81) |

With 7 s fades on 15 s plays, L found 10, S and R each found 19,
and 916 passed neither extension. Only nine entered the retention
denominator. For 25 s plays the same fades supplied 180 recoveries.
The pooled 7 s result mainly describes longer plays.

For 15 s cuts, L found 2 of 234 starts in the first phase half and
147 of 234 in the second. S found 142 and 147. Retention is undefined
in the second half because S recovered nothing there. This also applies
in that half to 25 s cuts and both 15 s long fades. By speed the other
empty duration-by-join cells were 25 s cuts at 0.97 and 1.03, 25 s
three-second fades at 0.97 and 15 s louder fades at 1.03.

## What survives on the first fit

No rescue had multiple measured first fits. We include all rescues,
even those without a usable vector. Both scoring methods agreed on
every play. The columns count plays, with distinct targets in parentheses.

| Population | Rescues | Measured | Full A | In label B | Frozen with losses | Strict C |
|---|---:|---:|---:|---:|---:|---:|
| All | 691 (111) | 682 (111) | 631 (106) | 622 (106) | 619 (106) | 366 (94) |
| Both 7 s | 317 (100) | 315 (100) | 291 (94) | 286 (94) | 284 (93) | 162 (62) |

Overall B retained 90.0% [86.9, 92.8] and C 53.0% [47.2, 58.9].
For both 7 s conditions B retained 90.2% [86.4, 93.7] and C 51.1%
[43.4, 58.6]. In the louder 15 s condition neither shared recovery
survived the in-label test. A successful full recount does not establish
that the play's own anchors suffice.

## Controls and sensitivity

Omitting each of 24 contexts in turn gave retention from 91.0% to
91.8% overall and 91.3% to 92.8% on 7 s fades. Signed gaps ranged
from −0.62 to −0.46 and −0.30 to −0.07 points respectively. All
denominators were nonzero. Each context occurred on 4 to 16 targets.

No other file passed on the present arm. No file passed in 5,616
omitted searches. No false events under IoU. The strongest observed
competitors in at least three windows were 161, 153 and 160 hits short
of 240 on the present arm for L, S and R, and 216, 206 and 216 short
on omission. Below the 40-entry export floor R includes native counts
but lacks shifted counts. There were no clamps. This small catalogue
offers little scope for confusing versions.

The highest absolute sample in the new renders was 0.900. Neither
side of any fade had zero energy. Median context relative to target
after the ramps, entry then exit, was −1.20 and +0.81 dB for 3 s,
−1.23 and +0.78 dB for 7 s, and +4.77 and +6.78 dB for louder 7 s.

## What varied together

The [registration](../experiments/1080-mixing-conditions.md) separates
the 702-query reproduction from 5,616 new plays. Only the latter enter
the robustness check. All comparisons reuse recordings. The music
comes from UnmixDB development excerpts, which may themselves contain
splices. The index contains the same 117 targets as in 0850. The other
24 recordings supply unindexed context. Each omitted search removes a
whole fold of targets and retains 93 or 94 files.

We use the same reference onset in all 48 queries per target. Each
duration gets one turntable speed per target. Randomising the starting
point of a cyclic rotation gives 39 targets per duration and speed.
All three speeds occur on every target, but changing duration within
a target changes speed too. At speed 1 there is an exact trial setting.
At 0.97 and 1.03 the nearest settings are 0.002 away. Pitch and tempo
move together. The background stays at native speed.

Each target gets two distinct contexts, each sampled once as 35 s of
continuous audio. We take 5 s before the play, continue the context
clock even while muted and keep 5 s after it. The original control uses
separate lead and tail positions and one phase per target. We compare
the new seven-second fades to the new three-second fades within blocks.
Differences from the reproduction combine timing, source draws, levels,
context and speed. These are conditions on seen excerpts. We cannot
infer recall on new music, a gain in real DJ tracklists or a reason
to change the default.

At each edge the gains change linearly inside the label. For a play of
15 s two 7 s fades leave 1 s at full level. Before the ramps we match
the context RMS over the two 7 s overlap regions together to the RMS
of the entire play. The louder condition multiplies context amplitude
by 10^(6/20), including both flanks. One common scale factor per target,
duration and context allows for that boost. RMS screens and nonzero
contributions establish signal energy. They cannot establish perceptual
audibility or simulate a DJ's choice of beats.

For each target we draw a position within one of 117 equal
strata spanning 5 s. Adding 5 or 10 s gives the two onsets. Moving
silence between the ends keeps the query length and musical samples
fixed within each pair. The earlier onset falls in the second half
of a grid window. Rerendering at a different onset can change analysis
frames and fits. Only the recount within a query fixes those fits.

## What counted

We use [0850](../experiments/0850-unmixdb-window-test-registration.md) credit.
Each policy needs 240 hits in at least three 10 s windows on one grid.
L uses the first search. L+S also accepts a second search offset by 5 s.
L2r instead moves the counting windows on the first search's retained
evidence. Events merge by file before credit. We use the search spans
for L and L+S and the extreme counted anchors on each passing grid for
L2r. The product keeps the original detection span. See the [method
notes](../publication/paper/methods.md) for band selection.

An exact-file event with positive overlap earns primary credit. The
second score needs best event IoU at least 0.30. At most one event
matches the label. A rescue requires an L miss and L+S credit under
that score. Retention divides rescues also credited by L2r by all
rescues, including any without a measured first fit. Net difference
is L2r minus L+S in percentage points over all plays in the row.
Opposite disagreements can cancel.

Following [1031](../experiments/1031-fixed-hit-results.md), we require
one first-search fit to fail at zero then pass at the shift with full
evidence (A), then with only anchors inside the inclusive label (B),
then with only the original in-label winners, losing none (C).
Each stage requires credit for the candidate and merged event.
Separately we allow losses on those frozen winners, with no additions.
Each vector position counts once even when coordinates repeat. A hit
timestamp in the label need not put the entire pair inside it.

We resample whole targets, pairing decisions and conditions in each
draw. Intervals describe sensitivity to the target sample conditional
on this design. Contexts recur across targets. Removing each context
in turn measures dependence on individual surroundings, without giving
an interval for a new population of backgrounds. The planned thresholds
are descriptive. The separate intervals have no multiplicity correction.

## Reading the intervals

We specified the decision before generating queries. In both the
entire extension and the two 7 s treatments together we require at
least 40 targets with second-search recoveries, a lower 95% retention
limit above 90% and a 95% interval for the paired difference strictly
inside ±2 percentage points. Any wrong file or interval wholly on the
failing side of a limit fails the check. Other outcomes are unresolved.
See the [checklist](../session-184-checklist.md) for the rationale,
zero denominators and follow-up checks.

A play can count once per policy. The same target can appear on both
sides of a disagreement across different renders. Bootstrap draws keep
all renders of each sampled target. We sum numerators and denominators
before dividing, so a target with more recoveries contributes more to
the retention estimate. A 100% sample share gives 100% in every
nonempty draw. Such a result cannot bound future losses.
