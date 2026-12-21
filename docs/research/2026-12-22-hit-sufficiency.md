# Previously counted hits and pooling on one fit

## For session 178

> Searching again recovered 96 of the 239 missed plays. Shifting the
> ten-second windows by five seconds and recounting the first search's
> hits recovered 94 of those plays and six others. In a separate
> retrospective check we kept only entries
> counted on the original grid whose anchors fell inside the play. Those
> entries sufficed for all 94 even though regrouping discarded some on
> 46 plays. All three policies found at least one render of the same
> 114 of 117 recordings.

[1070](../experiments/1070-hit-sufficiency.md) registered these checks
on saved development evidence after the fourth draft. [Commands and
revisions](../session-177-checklist.md). Both panels use generated plays
at speed 0.97. No new retrieval, listening, calibration or validation.

## Public rescues

[0850](../experiments/0850-unmixdb-window-test-registration.md) defines
the generated public comparison. L needs 240 hits in three original bins.
S adds a second search at +5 s. R (L2r) adds a +5 s recount on the first
fits. Each union accepts either complete decision. In each row of 117
queries, the four columns after R partition L misses. Both overlap scores
agree. C and the new check are subsets of Both.

| Play | L | S | R | Both | S only | R only | Neither | Strict C | Loss allowed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 s cut | 53 | 90 | 91 | 37 | 0 | 1 | 26 | 18 | 37 |
| 15 s fade | 20 | 36 | 37 | 14 | 2 | 3 | 78 | 6 | 14 |
| 20 s cut | 103 | 107 | 108 | 4 | 0 | 1 | 9 | 2 | 4 |
| 20 s fade | 67 | 103 | 104 | 36 | 0 | 1 | 13 | 20 | 36 |
| 25 s cut | 114 | 114 | 114 | 0 | 0 | 0 | 3 | 0 | 0 |
| 25 s fade | 106 | 109 | 109 | 3 | 0 | 0 | 8 | 2 | 3 |
| Plays | 463 | 559 | 563 | 94 | 2 | 6 | 137 | 48 | 94 |
| Targets | 114 | 114 | 114 | 63 | 2 | 4 | 78 | 38 | 63 |

Targets can recur across columns. The 25 s cut rescue fraction is
undefined. Of 14,040 labelled seconds, L, S and R cover 9,349.47,
10,872.21 and 10,916.83 respectively. Events extend 73.10, 78.40
and 77.94 seconds outside. R uses first-to-last selected anchors on
each passing grid. The CLI keeps the original span. Neither comparison
counts new names in a mix. False events and omitted-fold names were zero.

[1011](../experiments/1011-public-rescue-results.md) paired the gains.
On 61 of 63 targets with S rescues, R kept every rescue (descriptive
95% Wilson interval 89.1–99.1%). The two losses were on different
targets. For the play-weighted share 94/96, resampling 97 targets with
misses gives 94.7–100%. The chance of omitting both loss targets is
(95/97)^97, about 13%. The upper endpoint is unsurprising. The six
renders share music and phase, and 24 surroundings recur. The lower
endpoint offers no guarantee elsewhere.

Individual placement is a separate existence test. Of 239 L misses,
the same 165 pass somewhere with full or in-label hits ([1031](../experiments/1031-fixed-hit-results.md)).
They include all 94 + 2 + 6 fixed gains and 63 missed by both. The
remaining 74 include four without a retained target and four without a
measured vector. Having 240 hits in too few windows at zero (166 misses)
is a different condition. No label was available to either search.

## What sufficed

[1030](../experiments/1030-fixed-hit-replay.md) required A (full list)
then B (inclusive in-label anchors) on the same fit, both 94/96. C
regrouped the in-label IDs from the original full winners and required
all to survive. Its 48/96 interval of 39.6–60.2% over 117 targets leaves
a majority unresolved. [1071](../experiments/1071-frozen-entries.md)
separately allows losses. All 96 had one measured first target fit.
Both full and restricted counts failed at zero. At +5 s all reached
240, but the two search-only fades lacked three qualifying bins. All
94 numerical successes emitted spans, passed individually and retained
credit after merging, by positive overlap and IoU ≥ 0.30. Three bins on
one grid span over 10 s between extreme anchors, enough inside a label
of at most 25 s. This reasoning requires the restricted span.

As in the [1031 method](2026-12-21-fixed-hit-replay.md), keep each
saved vector position distinct, including repeated coordinates. Bin
nominal frames by floor((q + 312.5)/625), keeping both end fragments.
Adding 625 frames preserved selection. Among 46 successes with losses
(38 targets), only the middle of three occupied shifted bins lost IDs,
1–12 per play. It mixed two adjacent original bands spanning more than
two residual frames together. All occupied bins had at least three
entries. The first maximum won 13 ties.

Of the 94, A selected exactly the original in-label winners on 33 and
exactly the full original winners on 38, including those 33. All were
strict successes. In the 46 loss cases A contained the surviving subset
on 45 and equalled it on 19. B contained it on 45 and equalled it on 21.
Neither restored any discarded ID. Sufficiency therefore does not imply
actual selection. An in-label anchor does not put the entire pair,
analysis window or alignment inside the label.


## Containment on one retained fit

[0790](../experiments/0790-window-rules-registration.md) and
[`Candidate.strengths`](../../scripts/analysis/window_rules.py)
use the same reachable vector on both grids. Each bin chooses its first
largest residual band of width at most two frames. Three entries qualify
a bin. V3 sums qualifying bin counts from the two grids and takes the
union of their winning vector indices. One index may support both bins
but contributes once to the hit threshold. No competition across grids.

W2 requires at least two qualifying original bins and H counted entries.
With three bins V3 already passes. With two, one has at least ceil(H/2)
compatible winners. Each original bin meets at most two shifted bins,
including at truncated ends. At H = 240 one shifted bin therefore contains
at least 60 compatible entries. Its winner has at least that many even
if another band wins a tie. This supplies the third bin. The union keeps
every original winner. For integer H ≥ 9 the same argument gives at least
three together. At H = 8 put two compatible entries in each half of two
nonadjacent original bins. All four shifted groups fall short. This also
refutes the implication for smaller positive thresholds.

L2r passes if either grid independently supplies three bins and H, so
implies V3 for any common positive H. Neither converse holds. Put 120
compatible entries just before 5 s and 120 at 5 s. One original and two
shifted bins suffice for V3. W2 and L2r both fail. At unequal thresholds
two original bins with 187 entries in total and no others can pass W187
but fail V200.

Existence over fits preserves inclusion for accepted files and over
credited files for private plays. The pooled span contains each passing
W2 or L2r span, so per-file merging preserves positive overlap. Extending
a span can reduce IoU below 0.30. The
[public scorer](../../scripts/analysis/unmixdb_window_score.py) merges
touching spans too. With one labelled event it credits the best IoU.
The proof gives no guarantees after changing fits, removing candidates,
choosing another span or changing later searches in gaps (ADR 0028).

## Paired plays

[1072](../experiments/1072-paired-pooling.md) checks containment on
694 measured public and 9,318 measured private first fits, then on
accepted query-file sets. No violations at 240. The following counts
are plays (distinct targets), under both public scores and, privately,
both original and exact-cluster credit. Private credit accepts any
qualifying fit of a credited file anywhere in the query, excluding
absent and control queries from recall as in [0794](../experiments/0794-window-rules-fresh-registered.md).

| Plays | W/V | W | V | Both | W only | V only | Neither |
|---|---|---:|---:|---:|---:|---:|---:|
| Public 702 | 240/240 | 629 (114) | 630 (114) | 629 (114) | 0 | 1 (1) | 72 (27) |
| | 187/200 | 650 (116) | 647 (115) | 647 (115) | 3 (3) | 0 | 52 (18) |
| Private 4,000 | 240/240 | 3,643 (400) | 3,647 (400) | 3,643 (400) | 0 | 4 (4) | 353 (291) |
| | 187/200 | 3,792 (400) | 3,772 (400) | 3,770 (400) | 22 (22) | 2 (2) | 206 (178) |
| Private 5,600 | 240/240 | 5,243 (400) | 5,247 (400) | 5,243 (400) | 0 | 4 (4) | 353 (291) |
| | 187/200 | 5,392 (400) | 5,372 (400) | 5,370 (400) | 22 (22) | 2 (2) | 206 (178) |

Each duration and join has one play per target (117 or 400). The cells
give **both / W only / V only**. All others missed both.

| Duration | 240/240 cut | 240/240 fade | 187/200 cut | 187/200 fade |
|---|---:|---:|---:|---:|
| Public 15 | 102/0/0 | 90/0/0 | 106/0/0 | 97/2/0 |
| Public 20 | 108/0/1 | 106/0/0 | 109/0/0 | 107/0/0 |
| Public 25 | 114/0/0 | 109/0/0 | 115/1/0 | 113/0/0 |
| Private 11 | 375/0/3 | 109/0/0 | 388/2/0 | 201/19/2 |
| Private 15 | 396/0/0 | 368/0/1 | 399/0/0 | 384/1/0 |
| Private 20 | 400/0/0 | 397/0/0 | 400/0/0 | 398/0/0 |
| Private 22.1 | 400/0/0 | 398/0/0 | 400/0/0 | 400/0/0 |
| Private 25, 30 and 44.1 each | 400/0/0 | 400/0/0 | 400/0/0 | 400/0/0 |

> At 240 hits pooling added one public play and four private plays over
> two windows without losing any. All four private additions came from
> the 246 default misses below 240 hits on the original grid. Two windows
> already recovered all 1,225 that reached 240 in too few windows.
> At the separately calibrated thresholds the rules disagreed in both
> directions privately, mostly on 11 s fades.

These are descriptive pairs. The four additions are 0.10 percentage
points on the 4,000. They provide little evidence for equivalence or
superiority elsewhere. The registered comparison of S240 and V200
changes both rule and threshold.

## Corrections for the fourth draft

- Table 5 mixes shifted at 198 (108 calibration queries) with shifted
  at 240 (106 calibration queries, 175 wrong pairs). Mark S240's 179
  historical. [1042](../experiments/1042-scoring-results.md) and its
  [audit](2026-12-21-scoring-audit.md) give 204 wrong pairs at W240
  and V242 with fallback. V200 and W187 retained these and added 54
  and 77, affecting 218 and 241 results in total. Added files can
  accompany correct files. On 230 target-present 10 s results each had one
  wrong-only result. V200 and W187 named the target and at least one
  wrong file on 14 and 18 results respectively.
  The two newly wrong 10 s cuts tested W240 and V242 with fallback.
  Remove the attribution to the hits-only ablation. No new passage audit.
- Use the [current recipe](../publication/unmixdb-window-test.md),
  Python 3.11 or newer. [1062](../experiments/1062-public-repeat-results.md)
  covers the 34 recorded checks on local archives. The separate kit's
  40 checks do not cover these later replays. D21–22 still apply.
