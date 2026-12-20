# 0028: Rules of one search for short plays (`identify --window-rule shifted`)

## Status

Accepted on 2026-12-20 as an option, off by default: `identify
--window-rule shifted`. The user decided (decisions queue, "Decided",
2026-12-20) that `shifted` is the product's option for short plays and
takes the place of ADR 0027's `--shifted-windows`, which ADR 0027 records
as superseded; that the value `overlapping` is removed; and that
`two-windows` is not offered until a threshold above 240 has passed a
registered test (below, "Future work"). The default rule does not
change. Session 156 carried this out: the product's `--window-rule`
takes `shifted` only, and a removed value or `--shifted-windows` fails
as clap's unknown argument or invalid value. The harness keeps
`--window-rule overlapping-200|overlapping-242|two-windows-240|shifted-240`
for the experiments that measured them (0901-0909, 0920-0923,
0940-0941; brief 156, D5).

Built in session 148 behind `identify --window-rule
shifted|two-windows|overlapping`, off by default, on the branch
`s148-window-vote`; without the option nothing changes (experiment
0901).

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

## Decision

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
(`confidence::WindowRule`). The product offers `shifted` only; the other
two are the harness's:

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

The registered evidence for `shifted` on material no session had seen
is on absent recordings and on plays of recordings with a relative
indexed: on 3,000 new absent recordings it names no file of another
recording beyond today's rule (0921; 95% bound 0.10% of recordings),
and on 1,400 new recordings with a relative it finds 2,623 of 4,200
plays (the second search 2,624) and makes no play newly wrong with the
recording indexed (0941). On the samples checked, the product's counts
equal the replay's from 40 hits up, and every confident decision agrees
(0922, 0941). Its shared-passage evidence is the
development halves only (0905, seen), and its plays are generated, not
played in real mixes. Before a default could change:

- **Shared passages on unseen material.** The shared panels' validation
  halves (unsearched), or a panel built from measured shared passages
  that handles the engine judging itself. Session 153's draw could not
  test this: a relative is named on only 6 of its 1,400 recordings, and
  the readings' additions fell below the registered floor (0941).
- **Real mixes with short plays.** On the three development mixes
  `shifted` keeps every confident play and adds none at 262 tracks and at
  NAS scale (0907; at NAS scale also with `--playback gaps`, against
  `--playback both`, 0950), and these mixes cannot
  show more: every referenced line there is found already (0713). A mix
  with short plays today's rule misses has not been searched.
- Also from ADR 0027's list: 0285's perturbations near the threshold (no
  play of session 142's grid was decided within 115 hits of 240), both
  regressions with the option on, and the user's decision.

Details of the earlier steps. Session 151 (0920-0923) registered the
absent arm: an observed count on one panel, which bounds `shifted`'s
rate, not its difference from the second search; overlapping windows
at 242 named one file beyond today's rule there, a remaster of the
played track. Session 153 (0940-0942) registered the present arm:
`shifted` names a VIP on one 20 s play where the second search does not
(on both arms). `two-windows` and `overlapping` find about a quarter
more of session 137's fresh short plays than `shifted` (0908) and half
as many again of session 153's (3,918 against 2,623, 0941), but would
need a rule that keeps related versions out of 10 s passages; nothing
here tests one.

## Future work: a two-window clause

`shifted` found none of session 153's 1,400 plays of 10 s (0941). A
clause of 2 windows at a higher threshold could (session 155,
0960-0962, exploratory, replayed from saved evidence): "`shifted`, or H
first-grid hits in 2 windows" meets 0831's bars on the development
halves from H = 380 and there finds 252 of session 153's 1,400 plays of
10 s (two windows at 240: 1,134). The value is fitted on the seen
passages (20 hits over their strongest wrong version), and the wrong
versions' hits on 10 s shared passages (299-360) overlap those of true
10 s plays (median 306), so on these observed first-grid counts no
single cutoff separates them; the bars hold from 361, just above the
strongest wrong version (360). The fresh panels have been read at this
H, so a registered test needs the validation halves (best read beside
`shifted`'s in the same run) or a new panel of measured shared
passages. By the user's decision, a two-window value is offered only
after such a test passes.

## Trying it

```sh
gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX.mp3 -f json > without.json
gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX.mp3 --window-rule shifted -f json > with.json
gunfinger show with.json
```
