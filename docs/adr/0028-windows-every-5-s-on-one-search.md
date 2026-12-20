# 0028: Rules of one search for short plays (`identify --window-rule`)

## Status

Proposed, not decided (2026-12-20). Built in session 148 behind
`identify --window-rule shifted|two-windows|overlapping`, off by
default, on the branch `s148-window-vote` (made from
`night-2026-12-19`, which holds ADR 0027's unmerged
`--shifted-windows`). An alternative to ADR 0027's second search for
the same question (decisions queue item 1); the two options exclude each
other. Without the option nothing changes (experiment 0901). Session
148 recommends `shifted` (0909): ADR 0027's decision on one search.

## Context

The default matcher calls a detection confident at 240 hits in 3
windows of 10 s of query time (`confidence::FITTED_RULE`); the windows
start at the query's start. A play of 15-25 s often holds the hits and
not the third window: 1,225 of the 1,582 plays today's rule misses on
session 137's fresh panel hold 240 hits in fewer than 3 windows (0794).
ADR 0027 answers with a second search whose windows start 5 s later,
and confident detections of either search are merged. Session 137
replayed other rules on the saved hits of one search (0790-0795) and
found that 98.5% of the second grid's rescues come from its second
decision on the first search's unchanged hits, not from the second
search's own evidence.

## Decision (proposed)

**One search, two grids of windows in the second pass.** The search is
today's: the first pass, its lines and chains on the first grid of 10 s
windows, the first suppression, the second pass at each candidate's
fitted speed, and the second suppression, which orders by the first
grid's hits. With `search::Options::window_rule`, the second pass
(`refine::overlapping`) groups the candidate's hits within 24 frames of
its alignment, the hits today's count reads, by the first grid's
windows (`floor((f + shift) / W)`) and by the windows half a window
later (`floor((f + shift + W/2) / W)`). In each window the densest run
of deviations within 2 frames counts when it holds 3 hits or more, as
today. `confidence::Overlapping` holds the second grid's counted
windows and hits alone, and both grids' windows with their distinct hits
(a hit both grids count is counted once). Every value of the option
computes all of them; the value chooses the rule
(`confidence::WindowRule`):

- **`shifted`** (session 137's L2r at 240): confident at 240 hits in 3
  windows of the first grid, or 240 hits in 3 windows of the grid 5 s
  later. This is `--shifted-windows`' decision read on the first
  search's hits, without its second search and without merging two
  searches' detections.
- **`two-windows`** (W2 at 240): 240 first-grid hits in 2 windows.
- **`overlapping`** (V3 at 242): 242 distinct hits in 3 windows of both
  grids, or today's 240 hits in 3 first-grid windows.

The possible tier stays 60 hits of the first grid. Whenever
`FITTED_RULE` passes, each rule passes. The count is taken only at the
chain's speed without `speed_per_stretch` (the default matcher's
measurement); the harness refuses the option with any other.

**What the output says.** A detection's `windows`, `hits`, span, speed
and place in the track stay the first grid's; only its level can
change. `identify`'s JSON adds `overlapping: {windows, hits,
shifted_windows, shifted_hits}` to each segment and names the rule in
`search.confidence`, so a report saved with another setting is searched
again. Plays, gaps (ADR 0023), repeats (ADR 0024) and entries read the
levels as before; `--under` (ADR 0025) searches under confident plays
with the default rule.

## What was measured (session 148)

- **Off is inert** (0901): byte-identical JSON, tracklists and tables on
  the three development mixes at 262 tracks against the build before the
  change, and both regressions `--strict`.
- **The product's count is the replay's** (0902, 0906): on 0712's 2,100
  queries the product's V3 count gives session 137's replay play for
  play (897 of 900); on 242 control queries of the strangers every file's
  strength under every rule equals the replay's at 40 hits or more
  (below that the saved evidence keeps no hits).
- **Strangers** (0903, 0906): V3 at 200, session 137's matched rule,
  names a file beyond today's rule on 6 of 3,000 absent recordings (two
  apparently unrelated); none of the three rules here does (V3 at 242 by
  its choice of threshold).
- **Shared material at every grid offset** (0905; 142's test, seen, 262
  tracks): `shifted` passes 0831's bars on both panels, 175 wrong
  result-file pairs against today's 169 and the second grid's 179, and
  414 true plays against 388 and 415. `two-windows` and `overlapping`
  give identical counts: 204 wrong pairs, 4 passages newly wrong (10 s
  cuts of two Fire remixes), N1 and N3 fail.
- **Plays** (0906, 0908; saved evidence): on 0712's 900 seen plays
  `shifted` 778, the second grid 776, the other two 891; on session
  137's 4,000 fresh plays of 11-25 s, 2,897, 2,894 and 3,643/3,642.
- **Cost** (0907): the count adds no measurable search time at NAS
  scale (1.00-1.01 times today's on Stakka, decoding included); the
  second grid's search takes 1.66-1.76 times (1.76-1.79 without
  decoding). With `shifted` the three development mixes keep
  every confident play at 262 tracks and at NAS scale and gain none.

## What is missing before a default could change

Session 151 (0920-0923) registered `shifted` on a fresh NAS panel of
absent recordings: on 3,000 recordings new to the ledger it names no
file of another recording beyond today's rule (95% bound 0.10% of
recordings; the second search names 2), and `--window-rule
shifted-240` decides as the replay on 217 queries drawn from them
(156 control excerpts, 61 blends; 0922). An observed count on one
panel: it bounds `shifted`'s rate, not its difference from the second
search. Overlapping
windows at 242 name one file beyond today's rule there, a remaster of
the played track. What follows is unchanged by it except that the
fresh panel's absent arm now exists; its present arm (plays) and every
shared-passage test on new material do not.

Session 153 (0940-0942) registered a present arm of plays: 1,400
recordings new to the ledger, each with a related version in the index
by name, one random passage each played for 10, 15 and 20 s at a
continuous phase, searched with the recording indexed and left out.
`shifted` finds 2,623 of 4,200 plays, the second search 2,624; no rule
makes a play newly wrong with the recording indexed; `shifted` names a
VIP on one 20 s play where the second search does not (on both arms).
This draw did not reach the shared-passage comparison: a relative is
named on only 6 of the 1,400 recordings and the readings' additions
fall below the registered floor, so they were not tested. The
shared-passage leg still needs passages known to be shared
(the validation halves, or a panel built from measured shared passages
that handles the engine judging itself).

The same as ADR 0027's list, for `shifted` in place of the second
search: the shared panels' validation halves (unsearched), 0285's
perturbations near the threshold, a fresh NAS panel registered for
`shifted` itself (session 137's fresh panel registered V3 at 200 only),
real mixes with short plays, both regressions with the option on, and
the user's decision. `two-windows` and `overlapping` find a quarter more
of the fresh short plays but would need a rule that keeps related versions out of
10 s passages; nothing here tests one.

A higher threshold for two windows (session 155, 0960-0962,
exploratory, replayed from saved evidence): "`shifted`, or H
first-grid hits in 2 windows" meets 0831's bars on the development
halves from H = 380 and there finds 252 of session 153's 1,400 plays of
10 s (two windows at 240: 1,134; `shifted`: 0). The value is fitted on
the seen passages (20 hits over their strongest wrong version), and the
wrong versions' hits on 10 s shared passages (299-360) overlap those of
true 10 s plays (median 306), so on these observed first-grid counts no single cutoff separates them; the bars hold from 361, just above the strongest wrong version (360).
Missing for it: a registered reading on the validation halves, best
taken beside `shifted`'s in the same run, since the fresh panels have
been read at this H.

## Trying it

```sh
gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX.mp3 -f json > without.json
gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX.mp3 --window-rule shifted -f json > with.json
gunfinger show with.json
```
