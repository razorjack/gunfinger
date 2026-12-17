# Session 129 brief: a second grid of windows for short plays, given to both engines, on new recordings

Written on 2026-12-17 at 04:30, so the plan survives context compaction.
Work autonomously and never stop to ask. Where a decision is needed, take
the conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md` (its first part).
3. This file and `docs/session-129-checklist.md` (progress).
4. Experiments 0700-0705 (session 128), 0582-0583 (the second grid's
   failed registration), 0136-0142 and 0146-0148 (B(15)); decisions
   queue item 1.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 129: a second grid of windows, given to both engines, on new recordings

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 129. Branch `s129-second-grid-both`, made from `s128-first-loss` at `886d5fd` (session 128 is finished; its 0700-0705 are your starting point). Fresh seeds 2290-2299. Experiments 0710-0719. Design-note section 39. Ledger `exposed-129.json` (the shares of sessions 125 and 128, which drew no panel of new recordings).
- Yours: the second grid in the harness for both engines, `crates/gunfinger-eval/src/grid.rs`, `scripts/analysis/short_plays.py`. Sessions 125 (`ladder_lines.rs`, `scan.rs`, `shared.rs`, `commands.rs`) and 127 (`nas_panel.rs`, `robust.rs`, `nas_panel.py`) are not merged yet: keep edits there small. `gunfinger-core` should not need a change.
- Time: start about 04:20; registered by about 05:30, runs ended by about 07:15, WORK-DONE by about 08:00. At most 8 jobs and one NAS-scale run at a time; session 126 has priority.

#### Why

Both engines search fixed windows of 10 s and ask for three. A play of 15 to 25 s reaches a third window only at some phases: on seen recordings phase alone costs R 85 of 480 queries at 20 s and the ladder 46 (0703), and on generated mixes with fades R plus a second grid moved by 5 s turned a deficit of 8 short plays into a lead of 2 (0704). The ladder was never given the second grid, and a one-sided comparison misled us last night (pooling, 0663). The grid has failed one registration before (0582, 0583), on one new relative that shares the played file's title; that bar was one-sided and is no precedent against a new registration with a wider null, but it names the risk: a moved grid also gives relatives and strangers a second chance.

It matters beyond this engine: the product's rule for short plays is an open decision (queue item 1, the minimum span B(15); experiments 0136-0142, 0146-0148). A second grid is another answer to the same question. Read item 1 and those experiments' conclusions before designing.

#### Steps

1. Give the ladder a second grid in the harness, opt-in: the same search, its windows moved by 5 s, accepted under its own unchanged rule, either grid sufficing. Its present results stay identical with the option off. If it can be had without a change of the core by moving the query (5 s of silence in front, positions corrected), do that and show that a silent lead changes nothing else.
2. On seen data: how strong do strangers and relatives get on either grid, for both engines, at NAS scale (the maximum of two chances; compare with the single grid's null), and whether B(15) and the second grid accept the same plays. Derive no new threshold: each engine keeps its rule.
3. Register, then run once at NAS scale on new recordings, identical renders for both engines: present recordings as brief plays of 15, 20 and 25 s at random phases, in two surroundings: hard cuts and faded edges between other recordings that are not indexed (silence alone is too easy); a null of absent recordings and of relatives with intact 30 s plays and brief ones; about 4,000 queries per engine. If brief plays between other recordings need much new code, use the panel's `brief<n>s` and say what it leaves out.
4. Bars, for each engine separately: a gain stated in advance from step 2, none lost; no confident stranger on the absent arm; unresolved recording-file pairs new to the recording counted in both directions and named, at most 2 net; documented relatives at most +2. Then the comparison: ladder against R, each with and without the grid, and which part of R's earlier lead or deficit is the grid's.
5. The three development mixes at NAS scale with both engines and the second grid (seen): what it adds, right and wrong, and its cost in search work.
6. The outcome: for queue item 1, whether a second grid is a better answer to short plays than B(15), what it costs (a second search, about double), and what the product would need; for the invariant engine, whether short plays remain a weakness once both have it.

The reviewer should look for: the ladder's default results changed, one engine's null given less freedom, phases or fades known to the rule, plays counted twice over the two grids, and a relative counted as a stranger or the reverse.

Your final message: the null on two grids, the bars, the table by length and surroundings for both engines, the development mixes, and the recommendation on item 1.

## The state at the start (04:15)

- Branch `s129-second-grid-both` at `886d5fd` (session 128's last
  commit), clean. Sessions 125-127 run beside this one; session 126 has
  priority on the machine (load 30-47 at the start).
- R is quota 40 (`--invariant-variant query-dense+quota-40`) under A40
  or T3-36 (`--invariant-rule a40-or-t3-36`), without pooling. Its second
  grid exists since session 116: `--break-lines PATH --second-grid`
  searches the same fingerprints on windows moved 5 s earlier
  (`invariant::search_traced_on_grid`) and writes that search's
  detections. The ladder has no second grid.
- Session 128 measured the phase on seen recordings at 262 tracks with
  hard cuts (0703) and R+grid2 on generated mixes with fades (0704).
  `grid` runs only on the 262-track library; the NAS panel
  (`invariant-nas panel`) runs both engines at NAS scale but its
  `brief<n>s` plays sit in silence and stop at 20 s.

## Plan, with times (written at 04:30)

| Step | What | Planned end |
|---|---|--:|
| Code | the ladder's second grid (`ladder_grid.rs`, a silent lead); plays between left-out recordings (`amid<n>s-cut`, `amid<n>s-fade`); draw and scorer in `short_plays.py`; review | 05:10 |
| Pilot | seed 2290, seen recordings: both engines on both grids, the 10 s lead's check; step 2's null strengths and B(15) | 05:20 |
| Registration | 0710: panel (seed 2291), bars and gains from the pilot, committed before any scored search | 05:40 |
| Runs | renders, R, the ladder (one NAS slot at a time); the development mixes (step 5) after them | 07:30 |
| Write-up | experiments 0711 and on, design note section 39, roadmap, notes, status, queue item 1; numbers review | 08:30 |
| End | fmt, clippy, tests of `gunfinger-eval`; `regress listening-2026-12-15-linux --strict`; `WORK-DONE` | 09:00 |

## Decisions

- **D1, the ladder's second grid by a silent lead (04:20).** The core's
  ladder search anchors its 10 s windows at query time 0
  (`search/lines.rs`), so 5 s of silence in front of the query moves its
  windows 5 s earlier on the music, as the invariant engine's second grid
  (`SECOND_GRID_SECONDS`, windows moved 5 s earlier) does: no change of
  `gunfinger-core`. `--ladder-second-grid PATH` (`ladder_grid.rs`) runs,
  in `invariant-nas panel --ladder-index` only, `Matching::search` a
  second time on the led samples and writes both searches' detections
  with their levels and spans (the second's moved back by the lead).
  Reports and detections stay the first grid's. The peak floor is
  absolute (-10 dB), so silence adds no peaks and moves none; the frame
  step (128 samples at 8 kHz) divides 10 s but not 5 s, so the second
  grid's frames also fall half a step later, as any query's phase does.
  The control for the silence: a lead of a whole window
  (`--ladder-grid-lead 10`) puts the windows back where the first grid
  has them (the frame phase can still differ on rungs other than 1, D5);
  on the pilot's control and `amid20s-cut` queries its detections are
  compared with the first grid's (files, levels, hits).
  The development mixes' ladder scans take the same lead as a padded
  audio file (step 5), with no code.
- **D2, plays between recordings the index leaves out (04:25).** New
  panel conditions `amid<n>s-cut` and `amid<n>s-fade` (`nas_panel.rs`,
  a small addition to session 127's file): the partner, a recording left
  out of the index, from its start for 5 s plus an offset uniform under
  one window (`brief_offset`, from the panel's seed and the excerpt, so
  one phase per excerpt shared by its lengths and surroundings), the play
  of n s at the panel's speed, then the partner from 20 s after its start
  for 5 s. `fade`: linear crossfades of 3 s inside the play's first and
  last 3 s (the play is at full level for n - 6 s; the partner runs 3 s
  longer on each side). The draw (`short_plays.py draw`, on
  `nas_panel.draw`) makes each present excerpt's partner an excerpt of
  the absent arm (seeded order); absent and relatives excerpts keep the
  draw's partners of their own arm, so every surrounding is left out.
  Conditions: control (intact 30 s), `amid15s`, `amid20s`, `amid25s`,
  each cut and faded; one speed, -3% (as sessions 116 and 119).
  Silence alone would be too easy; one partner supplies both sides
  (two passages 20 s apart), not two recordings: one field of the panel
  format, said in the results.
- **D3, the scoring (04:30).** `short_plays.py panel`: four systems on
  the same renders, L (the ladder's own rule, 240 hits in 3 windows),
  L+2 (L or a confident detection of the ladder's second grid), R (from
  the chains, A40 or T3-36), R+2 (R or a second-grid detection passing
  A40 or T3-36). A query of the present arm is right when a confident
  detection is of the played cluster or a same-title credit; every
  confident detection is grouped by `nas_panel.group_of`, the
  surroundings as the partner (its documented relatives are group (c)
  through the partner). A play counts once over two grids (any
  detection on either). Error pairs: recording-file (the excerpt's
  cluster and the file) and query-file. Removal is checked on every
  detection of both engines on both grids. B(15) beside L+2: the
  ladder's first grid, 240 hits over a query span of 15 s or more
  (`grid.rs`'s span rule; not the variant build's supported time).
- **D4, the pilot (04:24).** Seed 2290 from the plain ledger (seen
  clusters only): 24 present, 36 absent, 12 relatives, 504 queries per
  engine, renders kept. Build `s129-pilot` (the code under review; the
  pilot is development and is rerun if the review changes what it
  measures).
- **D5, review 1 (04:35).** Codex `gpt-6.2-sol` (high) read the code
  and the scripts. Taken: B2 is the absolute count of confident group
  (d) recording-file pairs on the absent arm under the engine with its
  second grid (the pairs the grid adds are written beside), as the
  session's file says "no confident stranger"; the scorer checks every
  detection of both engines on both grids against every cluster the
  panel leaves out; R's report must carry quota 40's exact configuration
  text; `amid<n>s-fade` needs at least 7 s; the strength tables give
  groups (b), (c), (d) and the partner, with each engine's rule; the
  option's help says the search times include both searches. Not
  changed, written down instead: R's second grid is written from 40 raw
  hits (20 scaled) up (`break_lines`), so the strength tables cut R's
  first grid at the same floor and compare both grids from there (below
  half of either clause's threshold; no confident count depends on it).
  The 10 s lead restores the ladder's window places but, on rungs other
  than 1, not its exact frame phase (resampled lead lengths are not
  whole hops), so the 10 s check is a control that can differ a little,
  and the 5 s grid is a moved grid plus a change of frame phase, as any
  real query's phase is. The ladder's report does not record a matcher
  other than its name: the run scripts are registered with their
  SHA-256, which fixes the settings.
- **D6, step 5 without a new manifest (04:35).** The ladder's `scan`
  gets `--scan-lead SECONDS` (`ladder_grid.rs`, a few lines in
  `scan.rs`, session 125's file): the decoded mix is searched after the
  silence and every detection is moved back by the lead before plays
  are grouped and the tracklist scored. R's development scans: session
  116 scanned the three mixes at NAS scale with quota 40, chains and the
  second grid (`work/s116/dev`); they are rerun with this session's
  build, so that both engines are measured by one commit. Review 2
  (Codex `gpt-6.2-sol`, high) reads this and review 1's fixes.
- **D7, no unexposed relatives; a seen relatives arm; the panel's size
  (04:35, before any scored search).** Tonight's shares keep connected
  relatives in one share, and this session's ledger (`exposed-129.json`)
  leaves no unexposed cluster with a relative: a draw of seed 2291 finds
  0 for the relatives arm. As the adviser asks for an underfilled arm,
  the shortfall is declared here, before search. The null of relatives
  is drawn instead from seen clusters (`short_plays.py draw
  --seen-relatives 30 --seen-ledger` the plain ledger, `--seen-seed
  2292`, `--seen-avoid` the pilot's panel): 30 seen recordings with
  their documented relatives kept in the index, marked `seen` in the
  panel file and reported apart. None is a cluster reserved for another
  session tonight (checked). The present and absent arms are new
  recordings. Size: 150 present, 120 absent, 30 seen relatives, 7
  conditions at -3%, 2,100 queries per engine, about half the session
  file's 4,000: on the loaded machine one NAS slot at a time gives the
  ladder about 1 s per 30 s query and search, so two grids of 2,100
  queries take about 80 minutes for the ladder and 35 for R, which with
  the waits for a slot (all four were held by sessions 125-127 at 04:30)
  fills the time to about 07:30; 4,000 would not end before the night
  does.
- **D8, review 2 (04:36).** Codex `gpt-6.2-sol` (high) read review 1's
  fixes and `--scan-lead`. Taken: the lead is padded in whole samples
  and spans and the scan's duration are moved back by that padded
  length; a led scan's report records `lead_seconds`, and `dev` refuses
  a plain scan with a lead or a led scan without 5 s; `dev` credits an
  entry by its file or recording cluster against the files any scan
  credits to a line (the led scan's harness credit included), and
  merges overlapping uncredited entries of one file over the grids;
  the joins are an enum (`Join::Cut`, `Join::Fade`); the help and D1
  call the 10 s lead a control. Written down instead: the reports do
  not record every search setting (pitch limits, a `--ladder` choice):
  the registered run scripts and their SHA-256 fix them; the ladder's
  scan times decoding with its search and R's break line its search
  alone, so the step 5 table gives each engine's second grid against
  its own first grid, not the two engines against each other. None of
  these changes alters what the pilot's build measures (a 5 s lead is a
  whole number of samples; the renders are the same).
- **D5, review 1 (04:35).** Codex `gpt-6.2-sol` (high) read the code
  and the scripts. Taken: B2 is the absolute count of confident group
  (d) recording-file pairs on the absent arm under the engine with its
  second grid (the pairs the grid adds are written beside), as the
  session's file says "no confident stranger"; the scorer checks every
  detection of both engines on both grids against every cluster the
  panel leaves out; R's report must carry quota 40's exact configuration
  text; `amid<n>s-fade` needs at least 7 s; the strength tables give
  groups (b), (c), (d) and the partner, with each engine's rule; the
  option's help says the search times include both searches. Not
  changed, written down instead: R's second grid is written from 40 raw
  hits (20 scaled) up (`break_lines`), so the strength tables cut R's
  first grid at the same floor and compare both grids from there (below
  half of either clause's threshold; no confident count depends on it).
  The 10 s lead restores the ladder's window places but, on rungs other
  than 1, not its exact frame phase (resampled lead lengths are not
  whole hops), so the 10 s check is a control that can differ a little,
  and the 5 s grid is a moved grid plus a change of frame phase, as any
  real query's phase is. The ladder's report does not record a matcher
  other than its name: the run scripts are registered with their
  SHA-256, which fixes the settings.
- **D6, step 5 without a new manifest (04:35).** The ladder's `scan`
  gets `--scan-lead SECONDS` (`ladder_grid.rs`, a few lines in
  `scan.rs`, session 125's file): the decoded mix is searched after the
  silence and every detection is moved back by the lead before plays
  are grouped and the tracklist scored. R's development scans: session
  116 scanned the three mixes at NAS scale with quota 40, chains and the
  second grid (`work/s116/dev`); they are rerun with this session's
  build, so that both engines are measured by one commit. Review 2
  (Codex `gpt-6.2-sol`, high) reads this and review 1's fixes.
- **D7, no unexposed relatives; a seen relatives arm; the panel's size
  (04:35, before any scored search).** Tonight's shares keep connected
  relatives in one share, and this session's ledger (`exposed-129.json`)
  leaves no unexposed cluster with a relative: a draw of seed 2291 finds
  0 for the relatives arm. As the adviser asks for an underfilled arm,
  the shortfall is declared here, before search. The null of relatives
  is drawn instead from seen clusters (`short_plays.py draw
  --seen-relatives 30 --seen-ledger` the plain ledger, `--seen-seed
  2292`, `--seen-avoid` the pilot's panel): 30 seen recordings with
  their documented relatives kept in the index, marked `seen` in the
  panel file and reported apart. None is a cluster reserved for another
  session tonight (checked). The present and absent arms are new
  recordings. Size: 150 present, 120 absent, 30 seen relatives, 7
  conditions at -3%, 2,100 queries per engine, about half the session
  file's 4,000: on the loaded machine one NAS slot at a time gives the
  ladder about 1 s per 30 s query and search, so two grids of 2,100
  queries take about 80 minutes for the ladder and 35 for R, which with
  the waits for a slot (all four were held by sessions 125-127 at 04:30)
  fills the time to about 07:30; 4,000 would not end before the night
  does.
- **D8, review 2 (04:36).** Codex `gpt-6.2-sol` (high) read review 1's
  fixes and `--scan-lead`. Taken: the lead is padded in whole samples
  and spans and the scan's duration are moved back by that padded
  length; a led scan's report records `lead_seconds`, and `dev` refuses
  a plain scan with a lead or a led scan without 5 s; `dev` credits an
  entry by its file or recording cluster against the files any scan
  credits to a line (the led scan's harness credit included), and
  merges overlapping uncredited entries of one file over the grids;
  the joins are an enum (`Join::Cut`, `Join::Fade`); the help and D1
  call the 10 s lead a control. Written down instead: the reports do
  not record every search setting (pitch limits, a `--ladder` choice):
  the registered run scripts and their SHA-256 fix them; the ladder's
  scan times decoding with its search and R's break line its search
  alone, so the step 5 table gives each engine's second grid against
  its own first grid, not the two engines against each other. None of
  these changes alters what the pilot's build measures (a 5 s lead is a
  whole number of samples; the renders are the same).
- **Running now (04:40).** tmux `s129-pilot` (`work/s129/pilot.sh`:
  renders done; R, the ladder with its second grid, the ladder with a
  10 s lead on two conditions, each waiting for a NAS slot; logs
  `work/s129/logs/pilot-*.log`, queue `work/s129/logs/queue.log`).
  Review 2 (Codex) of review 1's fixes and `--scan-lead` is running.
  Nothing is committed yet; the code is in the worktree.
- **D9, the registration (05:00).** From the pilot (0710): B1's numbers
  are half the pilot's gain rates scaled to the panel's 900 brief plays
  (ladder 65, R 71); B2 counts the absent arm's group (d) pairs the
  second grid adds, not all of them, because both engines already name
  an undocumented copy of an absent recording on its intact play (the
  absolute count is reported beside). The panel (seed 2291) was drawn
  at 04:50 before any search of it. Registration 0711 is committed
  before `panel.sh` starts.
- **D10, the numbers review (07:05).** Codex `gpt-6.2-sol` (high)
  recomputed every score from the saved reports and traces, checked
  the five registered digests and that `ae0c79f` (05:00:58) preceded
  the scored search (05:07:10). Every finding taken: distinct
  recordings for the pilot's gains (14, 16) and for 0712's one-sided
  comparison (88, 30); the added (d) pairs described as unresolved
  pairs with measured shared material, their query counts (3 and 1)
  apart from all added query-file pairs (6 and 9); the files behind the
  relatives arm's maxima; B(15)'s definition here (240 hits over a 15 s
  query span) and its 20 s difference (7 faded plays); "no stranger"
  as no confident group (d) detection on the absent arm; R's lead in
  0704 tied to its own data; the frame phase as plausible; the
  headroom of 0713 scoped to the referenced lines. In 0711, after the
  runs, only a description changed: the relatives arm's "documented"
  relatives are "known" ones (a verdict or measured shared material);
  no bar or number changed.
- **Done (07:10).** Every run ended with exit 0; the documents and the
  numbers review are committed; `WORK-DONE` holds the branch's head.
