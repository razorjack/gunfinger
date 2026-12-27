# How much evidence does a third window add?

All three surviving new wrong names at the second phase used **three
hits from three anchors in two frames**. One correct music call that
the frame check removed also used three hits from three anchors, but
all in **one frame**. Both patterns used two target peaks and three
anchor frequency levels. This is a comparison of mechanisms across
different material. The studies do not establish that counting frames
adds discrimination once the hit count and window coverage are known.

[Protocol](../experiments/1370-window-diversity.md), [output repair](../experiments/1371-diversity-count.md),
[synthetic results](../experiments/1372-diversity-errors.md),
[music results](../experiments/1373-diversity-music.md), [window counts](2026-12-27-window-diversity.csv) and
[first-window comparisons](2026-12-27-first-windows.csv). These are retrospective
measurements on the historical matcher `lines-chains-v2`. No new rule.

## A window can decide a grid without deciding a file

A posting entry links a query pair to a reference file and time.
The same query anchor can supply two pairs. Different anchors can
share a target or the same analysis frame. Within a fit we know
the query point indices. A posting does not identify a reference
peak pair. None of these counts measures statistical independence.

We held the fit and reported segments fixed. In each ten-second window
keep the first longest run within two frames of residual spread,
with at least three entries. A grid passes at 240 hits in at least
three windows. Default uses the original grid. Shifted also checks
the grid offset by five seconds on the same fit. Never add hits across
grids. Deleting a winning run decides the file only if it breaks the
last passing grid across all segments for that file on this placement.
This definition keeps the other grid fixed even if it shares hits.
The [two-frame check](../experiments/1300-frame-support.md) instead
deletes **every** one-frame winning run on each grid, without replacement.

In the passing windows studied on the synthetic cues and 1080, every
entry represented a different ordered query pair within its own run.
Counting distinct pairs therefore changed nothing there. A pair can
still contribute on both grids. Target reuse below counts pairs beyond
the first per target, even when the anchors are different.

## Why three new wrong names survived

The short cues have 15 seconds of signal. On the side that produced
every wrong name, three seconds unique to the source A precede 12
shared with two other files. The first window can contain mostly
unique signal while its last analysis frame extends into the copy.
The opportunity to name a copy depends on the window boundary and
frame timing ([1212](../experiments/1212-cue-placement-results.md),
[1221](../experiments/1221-boundary-results.md)). Failure to link
lines can also prevent a fit altogether ([1271](../experiments/1271-chain-results.md)).
Restoring a compatible pair of lines recovered correct names and
admitted new errors ([1282](../experiments/1282-compatible-errors.md)).

Each row below covers one set of wrong file assertions with A indexed
under shifted. Count the two placements separately, with 576 partial
placements per phase from 24 reused families. Each error had exactly
one passing segment, one passing grid and three qualifying windows.
Compare two deletions on the same fits. The first removes anchors
whose central analysis frame crosses the known splice and reselects
the winning runs. The second requires two anchor frames per run.

| Extra samples | Selection | Wrong files | Lost under both | Crossing only | Two-frame only | Neither |
|---|---|---:|---:|---:|---:|---:|
| 0 | Ordinary | 43 | 27 | 14 | 2 | 0 |
| 0 | Added by compatible selection | 7 | 7 | 0 | 0 | 0 |
| 64 | Ordinary | 39 | 24 | 9 | 6 | 0 |
| 64 | Added by compatible selection | 9 | 6 | 3 | 0 | 0 |

At zero, all seven new first runs used two anchors in one crossing
frame. Four used three pairs with two targets, two used three pairs
with three targets and one used four pairs with four targets. None
repeated the two-by-two pairing in 1221. At +64 six new runs again
used one frame. In the other three, two hits came from a crossing
frame and one from a frame wholly before the copy
([1292](../experiments/1292-splice-comparisons.md)). The starts were
768 samples apart at 8 kHz. The two-frame check kept all three hits.
Removing crossing anchors left just one, below the three-hit minimum.
The nine additions at +64 came from different cue pairs than the seven
at zero. Changing phase did not turn the same seven errors into three.

The three survivors came from two cue pairs in **one family**, also
responsible for all nine surviving ordinary errors at +64. At zero,
12 of the 14 surviving ordinary errors came from one family and two
from another. The ordinary errors lost only to the two-frame check
used an internal frame whose interpolated anchor times fell before
the boundary ([1293](../experiments/1293-splice-survivors.md)).
The first frame alone cannot establish which samples produced a peak.

Omitting A kept the same added errors and survivors. It added three
ordinary errors at +64, all removed by the two-frame check. Default
on its own lost 17 of 25 ordinary errors at zero and 23 of 26 at +64
with A. It lost one of one and five of eight new errors respectively.
The same three additions survived. With A they were co-reports,
without A substitutions. The two-frame check kept every correct A
assertion, including the 59 and 63 shifted gains. Removing crossing
anchors instead lost two shifted A assertions in each phase
([1294](../experiments/1294-splice-source.md)).

## The first windows have no common hit counts

For each error use the first of the three qualifying windows. Compare
only with correct A assertions on the same side, phase, command and
selection, also requiring one passing grid with three windows.
Include co-reports. Compare ordinary errors to ordinary A and new
errors to all A under compatible selection. The
[first-window CSV](2026-12-27-first-windows.csv) gives these exact
groups under both commands. The source rows paired with new errors
include prior and added calls. Medians below describe the first
window, with the full hit range in parentheses.

| Phase | Shifted group | Assertions | Hits | Frames | Anchors | Targets | Anchor levels |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | Ordinary errors | 43 | 4 (3–4) | 1 | 2 | 3 | 2 |
| 0 | Ordinary A | 181 | 66 (17–143) | 36 | 42 | 42 | 31 |
| 0 | New errors | 7 | 3 (3–4) | 1 | 2 | 2 | 2 |
| 0 | Compatible selection A | 240 | 65 (17–143) | 35 | 42 | 42 | 31 |
| +64 | Ordinary errors | 39 | 3 (3–4) | 1 | 2 | 3 | 2 |
| +64 | Ordinary A | 264 | 76 (24–154) | 37 | 45 | 46 | 32 |
| +64 | New errors | 9 | 4 (3–4) | 1 | 2 | 4 | 2 |
| +64 | Compatible selection A | 264 | 76 (24–154) | 37 | 45 | 46 | 32 |

The largest error frame count was two. The smallest A count was
11 at zero and 14 at +64. The same ordering held on the same query
where available (31/43, 6/7, 39/39 and 8/9 errors in table order).
But raw hits already separated every comparison. There were **zero**
controls for any error after requiring equal window hits, even before
matching placement and total support. Default also had zero. The
registered incremental comparison is undefined. Perfect ordering on
the unmatched sample cannot resolve it.

Choosing the weakest window by hits instead changes the comparison.
A could have as few as three hits there. Matching hits, grid, relative
window positions, exposure and total support gave just one ordinary
error at zero with two A controls under each command. A tied the error
on frame count once and had fewer frames once.
Counting the tie as half gives concordance 0.25. The value ranged from
0 to 0.5 after deleting a family
from both roles. One deletion left no comparisons. No new error or
+64 error matched. The [grouped support requirements](../session-215-checklist.md#registered-analysis)
failed. All comparisons condition on discovery and confidence. They
exclude misses, including cues with no chain.

## Which correct music calls needed one frame?

The 1080 study varied duration, speed, join, surrounding music and
placement on 117 targets in 24 reused contexts. All 5,616 omissions
were blank. Every ordinary shifted success named only the right file.
The 1300 traces record anchor times and deviations. We used those
to check every fit and replayed the 3,062 successful blends plus
eight compatible additions to recover query point indices and hashes.
Every header, detection and raw vector matched after removing the
extra fields. No peak count comes from timestamps alone.

| Ordinary selection | Files | Passing segments | Passing grids | Windows | Decisive | One frame | Grids lost | Files lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Default | 2,402 | 2,403 | 2,403 | 7,476 | 6,478 | 15 | 10 | 10 |
| Shifted | 3,062 | 3,063 | 4,812 | 14,973 | 3,942 | 30 | 20 | 7 |

Of the 30 affected shifted grids, ten still passed. Thirteen files
survived on the other grid. No other segment rescued a loss. Each
of the seven lost calls on five targets lost its first window,
four original and three additional. Those windows held 30 hits in
all, 3–8 per window from 2–5 anchors and 2–5 targets. Five hits had
anchor levels 50–99 and 25 had levels ≥100. Each window had 2–5
levels. Only two of these seven windows had at most one second of
nominal play inside them, out of 99 such decisive windows. The other
two windows per lost file kept 323–486 hits. On default eight first
and two last windows failed, leaving 303–718 hits. Four files failed
under both commands ([1304](../experiments/1304-frame-windows.md)).
Deleting one target left five to seven losses on shifted and eight
to ten on default. The compatible additions all survived.

Among shifted passing windows 514 had equal longest runs. In 273
the choices differed in frame count. On default the counts were 245
and 126. Choosing the most or least frames among ties per window
changed no file's survival on music or synthetic cues.

## Sparse support and the five-second move

Pair the two starts of each of the 2,808 blends. Relative to Default,
Recount (shifted) completed 611 pairs and reached 49 previously missed
blends once ([1361](../experiments/1361-placement-results.md)).
Each of these 660 credits used three windows on the additional grid.
The table describes the window with fewest hits, taking the first
on ties. Columns after targets are medians, except the last two counts.

| Added credit | Plays | Targets | Hits | Frames | Anchors | Targets of pairs | Levels | Frame span (samples) | Largest frame share | 3–4 hits | One frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Completed pair | 611 | 105 | 28 | 13 | 21 | 20 | 15 | 15,972 | 19.5% | 33 | 2 |
| Newly reached | 49 | 38 | 6 | 5 | 6 | 6 | 4 | 10,032 | 29.4% | 20 | 1 |

A descriptive breakdown after scoring found 3–4 hits on 20/49 first
credits (17 targets) and 33/611 completions (26 targets). Deleting
one whole target gave ranges of 38.3–42.6% and 5.1–5.5% respectively.
The groups differ in difficulty by design. One frame supplied only
three of the 660 credits, all at the later start. The two lost
completions lasted 15 and 20 seconds. The lost first credit lasted
15 seconds. Its three pairs used three anchors and two targets.

Pairing the **seven** losses after scoring shows why removing a
completion need not leave one start intact. Both partners of the two
lost completions also depended on a single frame. Two more blends
lost their only Default credit and one lost its only Recount gain.
The number reached twice fell from 1,467 to 1,465 and the number
reached at least once from 1,595 to 1,590. These counts apply the
historical check to each original fit. They do not predict a refit.

## Limits and figure keys

The [version comparison](2026-12-27-window-repeat.md) and the paired
records agree on all Default and Recount names, positive overlap and
IoU ≥0.30 credits on the extension. First-search lists changed on
157 of the 3,062 shifted successes, including 22 completions and three
first credits. Each of these 25 gains had a change in hit times or
deviations for a uniquely paired detection in the query. A changed
list can include a weak detection. One of the seven losses had a
changed list. We did not measure the v3 two-frame losses or diversity.
Keep the [1080](../experiments/1080-mixing-conditions.md) retention
conclusion unresolved.

No distinguishable music errors occurred here. On the separate
[1173 challenge](../experiments/1305-frame-copies.md) with 60 reused
targets, each of ten catalogues used the same 240 heavy blends.
Only four source calls on shifted and two on default per source
catalogue. No partial-copy errors. Full copies reproduced the played
samples and gave four and two co-reports respectively, or substitutions
on omission. No window dropped. On identical synthetic cues report
compatible assertions only, including 769 and 601 ordinary shifted
assertions with A per 288 placements at zero and +64. No unique
origin can be inferred. No natural-version cases were examined.
There is no estimate of separation or safety on naturally related music.

In the [window counts](2026-12-27-window-diversity.csv), synthetic cohorts give
command, phase, source present or missing, role and prior or new call.
These broader source rows include **both** partial cue sides. Use
the separate first-window comparisons for the table above.
`private` denotes the synthetic unshared control. Optional `lost` and
`kept` refer to two-frame survival. Music cohorts give command and
ordinary successes, their Default or gain subsets, losses or compatible
additions (`pair`). Numbers after a gain group are seconds. Rows overlap.
`n` counts windows. `first` and `weak` take one window per sole passing
three-window grid. `short` restricts decisive windows to ≤1 second of
label overlap. Empty subsets have no row. `different_frames` counts
ties with differing frame counts. The three frequency columns count
entries below level 50, 50–99 and ≥100 using the high eight bits of
the pair hash. Levels above the knee have relative spacing. These
are quantized levels. Exact bins cannot be read from them. Span is the range of frame
starts at 8 kHz. Frame HHI sums squared entry shares by anchor frame.
Medians are taken separately for each column.
