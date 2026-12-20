# 0027: A second grid of windows (`identify --shifted-windows`)

## Status

Superseded by ADR 0028 (2026-12-20). The user decided that
`identify --window-rule shifted` (ADR 0028), which makes this ADR's
decision on the first search's hits without a second search, is the
product's option for short plays, and that `--shifted-windows` leaves
the product (decisions queue, "Decided", 2026-12-20). Session 156
removed it: the option, the product's two-grid search
(`search::search_both_grids_with_progress`,
`search::search_each_grid_with_progress`, `search::both_grids_design`),
its branch in `identify --playback gaps`, and session 139's shared first
pass for two grids (`Search::first_passes`, `lines::on_ladder` with an
array of shifts). Master at `bba93940` holds the last implementation of
all of it; each experiment names the builds it ran (0810-0812, for
example, `ce14e84` and `38a7a7f7`; brief 156, D3-D6).

What stays in the tree, for the harness's experiments: `search::Grid`
with `Grid::Second`, `search::merged_grids`, and the harness's
`--ladder-second-grid`, `--ladder-grid-shifted` and `--ladder-evidence`
(brief 156, D5). A JSON report saved with the removed option still
records `search.second_grid`; the product reads that field so that
`--save-dir` searches such a recording again.

The rest of this record is the proposal as it was built and measured
(sessions 136, 139 and 142), kept unchanged apart from "Trying it".

## Context

The default matcher calls a detection confident at 240 hits in 3
windows of 10 s of query time (`confidence::FITTED_RULE`). The windows
start at the query's start. A play of 15-25 s covers a third window
only at some phases of that fixed grid, so the same play is identified
or missed by where it falls (experiments 0020, 0703). Session 129 gave
the harness a second grid: each query searched again after 5 s of
silence, so that its windows fall 5 s earlier on the music, under the
unchanged rule (`--ladder-second-grid`). On new recordings at NAS scale
it found 141 of 900 generated brief plays more, 777 against 636, with
none lost and no confident file named on the absent arm (0712).
Session 134 measured its cost on the shared-material panels: 4 more of
419 queries name a related version, where a lower threshold matched to
that cost finds 1 brief play more (0761, 0763). Experiment 0763
proposed product code, opt-in and inert while off, as the first of the
last steps before a default could change.

## Decision (proposed)

**The second grid is a shift of the window index, not a led query.**
`search::Options::grid` is `Grid::First` (the default; windows start at
the query's start) or `Grid::Second` (windows start half a window
earlier, so that their edges fall at the first grid's window centres).
The first pass puts an anchor at query frame `f` in window
`floor((f + shift) / W)` (`lines::in_windows`, `in_blocks`), and the second
pass counts its hits per window the same way (`refine::hits_near`). The
first grid's shift is 0.0, and adding 0.0 leaves every frame as it is.
The first pass's STFT frames do not move, so its peaks are the first
grid's; the harness's 5 s of silence (312.5 hops) moved them by half a
hop on rung 1 and by other fractions on the resampled rungs, which moved
weak detections (0710). The second pass analyses each candidate's span
again, as on the first grid; the span and the fitted speed follow the
candidate's chain, which can differ between grids.

**Two searches, one list.** `search::search_both_grids_with_progress`
runs the search on each grid under the unchanged rule and merges the
two lists with `search::merged_grids`, before plays are grouped. The
first grid's plays (`plays::group`) decide:

1. A second-grid detection that is not confident is dropped: the
   possible tier was calibrated on one grid only.
2. A confident one within 90 s (`plays::MAX_GAP_SECONDS`) of a
   confident first-grid play of its file is dropped: that play stays as
   the first grid found it.
3. Otherwise it is added, and every first-grid play of its file within
   90 s gives up its detections (none of them is confident).

Every play of the merged list therefore holds one grid's detections, so
the hits of the two grids are never added, not even in a play's total
for display; a play the first grid makes confident keeps its segments,
span and evidence; and the option changes a report only where the
second grid makes a play confident that the first did not. Detections
of the second grid are in the query's own time: no offset is added or
removed.

**Gaps, repeats, `--under`, reports.** Gaps (ADR 0023) are the
stretches no confident play covers, taken from the merged plays; a newly
confident brief play shortens or splits a gap, and each gap's repeats
(ADR 0024) are matched once, on the gaps as they are. `--under` (ADR
0025) searches under every confident play, a new one included, with the
first grid only. The JSON report records the option in
`search.second_grid` (`second-grid-v1 shift=5s add=confident
same-speed=0.006`), absent without it; a report saved with the other
setting is searched again by `--save-dir`. Segments do not record their
grid: a run without the option shows what it added.

## Cost

**One first pass for both grids** (session 139, experiments 0810-0812).
The grids differ only in where the windows that group the hits begin, so
the search's first pass is shared: each block of 12 windows is analysed
once on each rung (STFT and peaks) over the frames both grids' windows
need (half a window more at the block's start), each pair hash is
looked up once, and its postings are kept for each grid's window in that
grid's own buffers (`lines::on_ladder` with two shifts,
`Search::first_passes`). Each grid's lines are made, chained, measured
again in the second pass and suppressed as if it were searched alone,
and `merged_grids` is unchanged, so every report is byte-identical to
the two separate searches' on everything checked (0811). The default search is the same code
with one grid.

**What it costs now** (0812; one seen mix, Stakka, 56:09, `--jobs 4`,
saved indexes, runs alternated on a machine shared with other
sessions, so indicative): with 262 tracks the search takes 1.11 times as long with the option as without
it (2.01 before the sharing); with the NAS collection (40,666 records)
1.80 times (2.00 before), about 50 s more per hour of mix at 4 jobs
(60 s before). A second series under about three times the load
repeated the 262-track result (1.14 against 2.15) and drifted at NAS
scale by more than the change (1.87 against 1.91). Peak memory rises by about 0.1 GiB at NAS scale (each worker
keeps a second set of window buffers); the two grids' second passes
still run one after the other.

**Where the rest goes, and what a later attempt would need** (0810).
With 262 tracks the STFT is 89% of a search and is now shared. At NAS
scale 77% of a search is making the lines of each window, and about
half of the whole search is taking the window's hits (about 1.8
million per window and rung on average) off the posting lists and
grouping them by file. Each grid still does that for every hit. A further saving would group the hits once by the intersections of
the two grids' windows (5 s each) and let each grid's window read the
two intersections it spans, which keeps the hits' order and so the
lines; the pre-filter and the clusters would stay per grid. That is a
new structure of the search's inner loop (grouped hits kept across
windows for every part of the files), and was left out.

## What was measured (session 136)

- **Off is inert** (0780): `identify` without the option gives
  byte-identical JSON, tracklists and tables to the build before the
  change on the three development mixes at 262 tracks, and
  `regress listening-2026-12-15-linux --strict` gives reports equal to
  its baseline's apart from timing.
- **On, the development mixes** (0780, 0782): at 262 tracks and at NAS
  scale the reports equal those without the option apart from the
  `second_grid` setting: the same plays, levels, gaps and gap repeats.
  On these mixes every referenced line is already found (0713), and the
  option adds no confident play.
- **On, 0712's brief plays** (0781, seen): the product's grid finds 776
  of 900 against the harness's 777 and the plain ladder's 636: 140 plays
  more on 95 recordings, none lost; the first grid reproduced 0712 on
  all 2,100 queries. The one play only the harness finds reaches 250
  hits on the harness's moved analysis frames. Group (d) recording-file
  pairs are the harness grid's 14 (the ladder alone 13); nothing is
  named on the absent arm.
- **Cost** (0780-0782, a shared machine, before session 139 shared
  the first pass): the search takes 1.7-2.1
  times as long (the means of each mix's runs; at NAS scale 28-32 s more
  per hour of mix); peak memory rises by at most 0.04 GiB at NAS scale.

## What was measured (session 142)

Registered in experiment 0831 before any shifted search; seen material,
262 tracks.

- **Shared material at every grid offset** (0830, 0832): session 29's
  test rebuilt (`shared --silence-offsets`; today's rule reproduces
  0148, 169 wrong answers against 168). On the first shared panel the
  option adds 10 wrong result-file pairs over 1,120 results (169 to
  179; results with a wrong file 149 to 159), all related versions in
  passages today's rule already gets wrong at other offsets (Fire's two
  remixes and Time Is Broken where a 20 s passage starts on a window
  border, Time Is Broken at one more offset with the played recording
  left out, Ignorance at one more offset); no new
  passage, file or recording pair, no unrelated file; the second panel
  stays at 0. By 0831's bars, no worse than today's rule over a uniform
  start. An outside adviser's arithmetic predicted 182. On the same
  queries the option finds the played recording in 47 more results and
  loses none, and its
  answers hardly depend on where the passage starts.
- **Stability** (0833): on 0285's grid (16 plays of 8 recordings, 640
  queries of 10-25 s), adding 399 unrelated records to the index (212 to 611) changes
  no confident answer with or without the option, and removing 100 of
  them again changes none either (0 flips of 640 in each comparison).
  The 81 plays only the option decides hold 357 hits or more on the
  second grid, far from the rule, so the test is weak at the threshold.
- **The outcome** (0834): by 0831's rule, merge opt-in, off by default;
  no default or threshold changes.

## What is missing before a default could change

The shared panels' validation halves were not searched (0763 step
2(a)): session 142's test used the development halves, so a confirming
run on the validation halves is still possible. The draft registration
of a fresh NAS panel is experiment 0783 (written, not run). Still to do
from 0763's protocol: (c) 0285's perturbation panel near the threshold
(session 142's grid had no play decided within 115 hits of 240, so it
did not test that), (b) a fresh NAS panel of 12-25 s plays at four
speeds with cuts and crossfades of 3 and 8 s, (d) real mixes with short
plays the engines now miss, if the user has roles for any; the shared
test and the perturbations at NAS scale (session 142 ran them at 262
tracks); then both regressions with the option on and off, and the
user's decision. Session 151 (0921) measured the second grid's risk on
3,000 new absent recordings: it names a file of another recording
beyond today's rule on 2 (a remaster and an edit of the played
tracks, by name), where ADR 0028's `shifted` names none (95% bound
0.10% of recordings).

## Trying it

The option ran until `bba93940`. To repeat a measurement of it, build
that commit; the decision it made is available in the product as
`identify --window-rule shifted` (ADR 0028).
