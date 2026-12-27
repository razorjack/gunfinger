# Does moving the music five seconds change the answer?

On 2,808 generated blends the original decision changed **690 times
(24.6%)** when we moved the same music five seconds later. Each change
was between the right file and a blank. Searching on both grids reduced
that count to **71 (2.5%)**. Counting on both grids after a single search
reduced it to **128 (4.6%)**. The recount found 13 more blends at least
once than searching twice, but 44 fewer at both starts.

These are paired development results for the corrected matcher
(`lines-chains-v3`). [1360](../experiments/1360-placement-stability.md)
registered this analysis **after** the earlier scores and the Default
and Recount disagreements in [1316](../experiments/1316-anchor-intervals.md)
were known. [1361](../experiments/1361-placement-results.md) and the
[checks](../session-214-checklist.md) give the replay record.
The [figure table](2026-12-27-placement-stability.csv) uses one row per
condition and policy. Plot twice, early only, late only and neither
on a common denominator. Once and either are sums, not extra segments.
Conditions overlap. Only sum rows within one partition.

## The paired answers

The unit is one blend at two starts, with 24 blends per target.
Earlier and later refer to clock time. At each start **Default**
uses one search. **Search union** accepts that search or a fresh
search on the shifted grid. **Recount union** accepts either grid
on fits retained from the first search. Each grid must independently
reach 240 hits across at least three qualifying ten-second windows.
We use the study events before product grouping.

| Policy | Both starts | Earlier only | Later only | Neither | Once | At least once | Credited starts / 5,616 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Default | 856 | 394 | 296 | 1,262 | 690 | 1,546 | 2,402 |
| Search union | 1,511 | 37 | 34 | 1,226 | 71 | 1,582 | 3,093 |
| Recount union | 1,467 | 66 | 62 | 1,213 | 128 | 1,595 | 3,062 |

Default lost 394 correct answers and gained 296 on delay. The
corresponding losses and gains were 37 and 34 for Search, 66 and 62
for Recount. Across 117 targets, 110, 49 and 71 respectively had
at least one such change. All three reached 115 targets at least once.
Both-start success rose from 30.5% to 53.8% with Search or 52.2% with
Recount. Agreement on two blanks contributes nothing to that measure.

We credited positive overlap of the labelled interval by the exact file.
Within each file we merged touching or overlapping events. Crediting
only the single best event with intersection over union (IoU) at least
0.30 gave the same decisions and transitions throughout. Naming the file
anywhere and naming only that file also agreed at every start. No
co-reports, substitutions, other files or false events. Thus “neither”
counts two blanks and each one-sided cell counts one blank. All 5,616
matched omissions per policy were blank in both versions. Removing the
target's fold leaves just 93 or 94 indexed files. The 24 surrounding
tracks never enter the index.

## Which pairs changed policy outcome?

Read each row as a transition from the left policy to the right.
The last four columns give the ending state. This includes all zeros.

| Change | Starting state | Neither | Early only | Late only | Twice |
|---|---|---:|---:|---:|---:|
| Default to Search | Neither | 1,226 | 13 | 23 | 0 |
| | Early only | 0 | 24 | 0 | 370 |
| | Late only | 0 | 0 | 11 | 285 |
| | Twice | 0 | 0 | 0 | 856 |
| Default to Recount | Neither | 1,213 | 15 | 34 | 0 |
| | Early only | 0 | 51 | 0 | 343 |
| | Late only | 0 | 0 | 28 | 268 |
| | Twice | 0 | 0 | 0 | 856 |
| Search to Recount | Neither | 1,202 | 6 | 18 | 0 |
| | Early only | 4 | 29 | 0 | 4 |
| | Late only | 7 | 0 | 26 | 1 |
| | Twice | 0 | 31 | 18 | 1,462 |

Of **660 extra Recount credits**, 343 supplied the later success and
268 the earlier one on pairs Default already found once. The remaining
15 earlier and 34 later credits reached previously missed blends.
In general, moving from neither to twice contributes to both “more
twice” and “more ever”. The observed zero in that cell makes 611 and
49 disjoint here. Recount left 79 one-sided pairs and introduced 49,
giving 128. Search completed 655 pairs, left 35 one-sided and added 36.

Holding the start fixed, Search gained 298 early and 393 late over
Default. Recount gained 283 and 377. Neither lost a credit. Changing
from Search to Recount gained 7 and lost 22 early, gained 22 and lost
38 late. Of the 29 gains, five completed a pair and 24 reached a new
blend. Of the 60 losses, 49 broke a pair and 11 lost the blend entirely.
No pair switched from one side alone to the other. The 631 shared
recoveries out of 691 Search gains still answer the original question.
The registered retention intervals overall and on both long fades still
cross 90% ([1081](../experiments/1081-mixing-results.md),
[1353](../experiments/1353-window-extension.md)).

## How much follows from the shift?

At exactly half a ten-second period the two grids exchange positions
relative to the music. A target lasting 15 s intersects three original
windows at the earlier starts here and two at the later starts. The
shifted grid reverses that. No label starts exactly on a half-period
boundary. A third qualifying window can still use hits outside the
label. Default found three later 15 s plays, all also found earlier.

If the decisions simply exchanged with the grids, each union would
find all 1,546 blends reached by Default **twice**, leaving 1,262
double misses. This reference copies a success from either render
to both. It uses both known answers and is not an available rule for a
single query. The following comparison counts gains and losses of
individual starts against that reference for unions. For the standalone
shifted components the reference is Default at the opposite start.

| Decision | Earlier gains | Earlier losses | Later gains | Later losses |
|---|---:|---:|---:|---:|
| Second search alone | 38 | 20 | 39 | 44 |
| Shifted recount alone | 48 | 36 | 56 | 62 |
| Search union | 13 | 11 | 23 | 24 |
| Recount union | 15 | 28 | 34 | 51 |

The fresh second search differed from opposite-start Default on 141
starts, the shifted count on 202. Keeping Default masked some of these
differences. Five seconds at 8 kHz is 40,000 samples, or 312½ nominal
128-sample hops. A fresh placement can change frame alignment, discovery,
fits and hits. A recount holds those fits and hit lists fixed **within
one render** only. The saved decisions cannot assign these disagreements
to a particular stage. See the separate [timing](../experiments/1253-period-timing.md)
and [short-cue](../experiments/1262-short-fits.md) tests.

### Same number of successes, different allocation

Even gains distributed without regard to the opposite start could
complete some pairs. Keep Default fixed and redistribute exactly the
observed early gains uniformly among early misses in each cell. Do the
same independently for late gains. A one-sided pair completes with
the missing side's gain probability. A double miss completes with
the product. Empty pools contribute zero. The [calculation](../session-214-checklist.md#registered-comparisons)
also gives the smallest and largest possible counts at those margins.

| What stays fixed within each cell | Union | Minimum twice | Expected twice | Observed twice | Maximum twice |
|---|---|---:|---:|---:|---:|
| Duration, speed, join | Search | 1,081 | 1,222.8 | 1,511 | 1,526 |
| | Recount | 1,057 | 1,202.8 | 1,467 | 1,492 |
| Target, duration, join | Search | 1,388 | 1,449.5 | 1,511 | 1,511 |
| | Recount | 1,368 | 1,418.0 | 1,467 | 1,468 |

Each of the first 36 cells contains 78 pairs on 39 targets. The
second comparison keeps speed and target difficulty together and
allows exchange only between two contexts. Many choices are then
forced. Recount exceeds the first expectation by 264.2 pairs but
the second by just 49. Search reaches the second maximum. At fixed
total credits, every additional pair completed above expectation
also means one fewer distinct blend reached. These are arithmetic
benchmarks. Neither random allocation nor identical translated evidence
describes the actual search. Complementary window positions alone
could favour one-sided misses. This does not establish stability
at other offsets or superiority on independent music.

## Short plays, fades and speed

Each entry gives **twice / once / neither**. Once counts identification
changes. Each row includes 117 targets, and each target contributes the
same number of pairs within a row. The [CSV](2026-12-27-placement-stability.csv)
splits once by direction and gives all intersections of the factors.

| Condition | Pairs | Default | Search union | Recount union |
|---|---:|---|---|---|
| 15 s | 936 | 3 / 201 / 732 | 194 / 17 / 725 | 183 / 33 / 720 |
| 20 s | 936 | 257 / 290 / 389 | 535 / 33 / 368 | 521 / 55 / 360 |
| 25 s | 936 | 596 / 199 / 141 | 782 / 21 / 133 | 763 / 40 / 133 |
| Cut | 702 | 398 / 187 / 117 | 572 / 18 / 112 | 561 / 28 / 113 |
| 3 s fade | 702 | 265 / 189 / 248 | 445 / 24 / 233 | 431 / 39 / 232 |
| 7 s fade | 702 | 121 / 159 / 422 | 273 / 17 / 412 | 265 / 30 / 407 |
| 7 s fade, context +6 dB | 702 | 72 / 155 / 475 | 221 / 12 / 469 | 210 / 31 / 461 |
| 0.97× | 936 | 301 / 218 / 417 | 508 / 22 / 406 | 496 / 41 / 399 |
| 1.00× | 936 | 284 / 229 / 423 | 498 / 33 / 405 | 473 / 56 / 407 |
| 1.03× | 936 | 271 / 243 / 422 | 505 / 16 / 415 | 498 / 31 / 407 |

A low change count can mean almost every answer is blank. On the
234 louder 15 s blends, each union found one twice and one once,
missing 232 twice. Across the 468 **15 s blends with 7 s fades** at
both context levels, Search found eight twice and three once. Recount
found seven twice and five once. Each union therefore credited just
19 of 936 starts in this group. Default lost 201 and gained
none across all 15 s pairs, but lost 34 and gained 165 at 25 s.
Within a target, speed rotates with duration. Speed comparisons
cannot isolate speed from duration on the same music. Join treatments
share the target and surrounding passage within each duration and slot.

## How much depends on the recordings?

We drew 117 whole targets with replacement 10,000 times, preserving
the two contexts, both starts and every treatment for each. The central
95% ranges of counts for twice, once and either, out of 2,808, are

| Policy | Twice | Once | Either |
|---|---:|---:|---:|
| Default | 791–922 | 630–749 | 1,441–1,649 |
| Search union | 1,403–1,616 | 53–90 | 1,480–1,682 |
| Recount union | 1,358–1,573 | 103–154 | 1,489–1,698 |

Below, subtract the first policy from the second within each target.
The sign counts are targets with negative, zero and positive change.
The last four columns are **percentage points of pairs**. Each
deletion range uses the remaining denominator. Dropping any 12 targets
leaves 2,520 pairs. For each of 24 contexts we also dropped every
target that used it, including its plays with the other context.
Each context occurred on 4 to 16 targets, leaving 2,424 to 2,712 pairs.

| Change | Outcome | Targets − / 0 / + | Change | Target 95% | Drop any 12 targets | Drop a context's targets |
|---|---|---|---:|---:|---:|---:|
| Default to Search | Twice | 0 / 9 / 108 | +23.33 | 21.15 to 25.46 | 21.15 to 25.83 | 22.42 to 23.89 |
| | Once | 107 / 7 / 3 | −22.04 | −24.43 to −19.69 | −24.68 to −19.76 | −22.70 to −20.99 |
| | Either | 0 / 89 / 28 | +1.28 | 0.85 to 1.75 | 0.63 to 1.43 | 1.16 to 1.43 |
| Default to Recount | Twice | 0 / 12 / 105 | +21.76 | 19.59 to 24.00 | 19.48 to 24.25 | 20.83 to 22.34 |
| | Once | 103 / 12 / 2 | −20.01 | −22.33 to −17.77 | −22.42 to −17.66 | −20.59 to −18.93 |
| | Either | 0 / 79 / 38 | +1.75 | 1.25 to 2.24 | 1.03 to 1.94 | 1.64 to 1.90 |
| Search to Recount | Twice | 34 / 80 / 3 | −1.57 | −2.24 to −0.96 | −1.87 to −0.75 | −1.73 to −1.32 |
| | Once | 7 / 66 / 44 | +2.03 | 1.32 to 2.78 | 1.11 to 2.58 | 1.67 to 2.22 |
| | Either | 10 / 84 / 23 | +0.46 | 0.04 to 0.89 | 0.00 to 0.95 | 0.35 to 0.60 |

Recount's 13-blend advantage over Search in reaching a blend at all
can vanish on removing 12 targets. Its deficit in twice-correct pairs
persists through either deletion check. These bounds describe this
design only. Target draws hold observed contexts fixed and cannot
model dependence between targets sharing one. Deletions measure
influence. Neither gives simultaneous coverage or population guarantees.

No target or context had a wrong name. For scale, zero affected blocks
would give a one-sided 95% upper limit of 2.53% for 117 independent,
equal-risk targets or 11.73% for 24 independent, equal-risk contexts
using 1 − 0.05^(1/n). These hypothetical limits concern **any error
in a block**. Reuse across the two groupings and the small index
preclude a safety claim or a per-query bound on new material.

## What we verified

[Generation](../../scripts/analysis/mixing_conditions.py) makes one
clip for each target, duration, context slot and join, including a
five-second musical flank on each side. It moves 220,500 samples of
silence from tail to head at 44.1 kHz. A query lasts the target length
plus 20 s. The label starts between 5 and 10 s, then between 10 and
15 s. Sorting by phase would reverse the order. The original
[design check](../../scripts/analysis/mixing_score.py) checked the
WAV digests, zero padding and byte equality of the unpadded samples.
The repeated generation matched all design digests including those
render hashes ([1354](../experiments/1354-window-verification.md)).
This analysis checked the schedule, source offsets, positions, gains,
levels, fixed fields, sample timing, truth, reports and saved evidence.
Padded-file hashes differ by construction. We cannot directly recheck
waveform equality, decoding or sample padding from the retained files.

**Historical replay.** Independently scoring `lines-chains-v2` gave
856 / 394 / 296 / 1,262 for Default, 1,511 / 37 / 34 / 1,226 for Search
and 1,467 / 66 / 62 / 1,213 for Recount in the first table's order.
All three principal file sets and both credits agree individually with
v3. The same transition tables, conditions, bounds and intervals apply.
The standalone second search gave 855 / 315 / 389 / 1,249 in v2 and
856 / 314 / 389 / 1,249 in v3. Its later losses against opposite-start
Default were 45 in v2 and 44 in v3. The added credit already passed
Default. The shifted count alone gave 861 / 303 / 383 / 1,261 in both.
Equal principal answers do not imply equal fits, spans or hit selections.
Keep the [version-specific repeat](2026-12-27-window-repeat.md) for
strict retention and the 702 control plays. Those plays have one
placement per condition and supply no pairs here.
