# 0028: Windows every 5 s counted on one search (`identify --overlapping-windows`)

## Status

Proposed, not decided (2026-12-20). Built in session 148 behind
`identify --overlapping-windows`, off by default, on the branch
`s148-window-vote` (made from `night-2026-12-19`, which holds ADR 0027's
unmerged `--shifted-windows`). An alternative to ADR 0027 for the same
question (decisions queue item 1); the two options exclude each other.
Without the option nothing changes (experiment 0901).

## Context

The default matcher calls a detection confident at 240 hits in 3
windows of 10 s of query time (`confidence::FITTED_RULE`); the windows
start at the query's start. A play of 15-25 s often holds the hits and
not the third window: 255 of the 264 short plays today's rule missed on
session 137's seen panel hold 240 hits (0790). ADR 0027 answers with a
second search whose windows start 5 s later. Session 137 replayed other
rules on the saved hits of one search and matched each to the second
grid's count of related versions on the shared panels (108 of 419
queries); counting the windows of both grids on one search's hits, 3 of
them and 200 distinct hits ("V3 at 200"), found 897 of 0712's 900 plays
against the second grid's 776 (0790), and 647 of 702 plays generated from
UnmixDB's open half against 559 (0851).

## Decision (proposed)

**One search, two grids of windows in the second pass.** The search is
today's: the first pass, its lines and chains on the first grid of 10 s
windows, the first suppression, the second pass at each candidate's
fitted speed, and the second suppression, which orders by the first
grid's hits. With `search::Options::overlapping_windows`, the second pass
(`refine::overlapping`) groups the candidate's hits within 24 frames of
its alignment, the hits today's count reads, twice: by the first grid's
windows (`floor((f + shift) / W)`) and by the windows half a window later
(`floor((f + shift + W/2) / W)`). In each window the densest run of
deviations within 2 frames counts when it holds 3 hits or more, as today.
`confidence::Overlapping` holds the counted windows of both grids and the
distinct hits of their runs (a hit both grids count is counted once).

**The rule.** `confidence::OVERLAPPING_RULE`: confident at 200 distinct
hits in 3 counted windows or more; possible at 60 hits of the first grid,
as today. Whenever `FITTED_RULE` passes this passes, because the first
grid's counted windows and hits are among those counted. The count is
taken only at the chain's speed without `speed_per_stretch` (the default
matcher's measurement); the harness refuses the option with any other.

**What the output says.** A detection's `windows`, `hits`, span, speed and
place in the track stay the first grid's; only its level can change.
`identify`'s JSON adds `overlapping: {windows, hits}` to each segment
(windows that overlap, so `windows` is not a count of 10 s stretches) and
names the rule in `search.confidence`, so a report saved with the other
setting is searched again. Plays, gaps (ADR 0023), repeats (ADR 0024) and
entries read the levels as before; `--under` (ADR 0025) searches under
confident plays with the default rule.

**Beside `--shifted-windows`.** The flags conflict: one question, two
methods with different thresholds and costs; combined they would be a
third rule never measured.

## What was measured (session 148)

To be filled from experiments 0901-0907.

## What is missing before a default could change

To be filled.

## Trying it

```sh
gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX.mp3 -f json > without.json
gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX.mp3 --overlapping-windows -f json > with.json
gunfinger show with.json
```
