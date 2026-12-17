# Session 136 brief: the ladder's second grid of windows in the product's code, opt-in

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md`.
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here).
3. This file and `docs/session-136-checklist.md` (progress).
4. Experiments 0710-0713 and 0760-0763 (sessions 129 and 134).
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 136: the second grid in the product's code, opt-in, on a branch that stays unmerged

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 136. Branch `s136-product-second-grid`, made from `s134-second-grid-cost` (sessions 129, 132 and 134: 0710-0713, 0740-0743, 0760-0763; design notes 39, 42, 44). Experiments 0780-0789. Design-note section: none; write an ADR draft instead, `docs/adr/0027-a-second-grid-of-windows.md`, with the status "proposed, not decided".
- **This branch is not merged tonight.** Whether the product gets the option is the user's decision (`docs/decisions-queue.md`, item 1). You prepare the code and the evidence so that the user can try it and decide. Do not edit the decisions queue's item 1 or the roadmap; put what they should say into your final message.
- Yours: `crates/gunfinger-core` (search, plays, confidence as needed) and `crates/gunfinger`, the matching tests and user documentation of the option. Sessions 133 (merging) and 135 (strangers, up to 20 jobs) run beside you: use at most 8 jobs and one NAS slot.
- Time: start about 07:45. Code reviewed by about 09:00, WORK-DONE by 10:00 at the latest. Session 133's final regressions may hold `work/regress.lock`; plan around that. If time runs short, leave out step 4, then the Nocny Trans mix of step 3.

#### Why

A play needs three windows of 10 s to be confident, and a play of 15 to 25 s reaches a third one only at some phases of the fixed windows. A second set of windows moved by 5 s, under the unchanged rule, found 141 of 900 brief plays more on new recordings with nothing lost and no stranger (0712), at 4 related queries of 419, where a lower threshold matched under that cost found 1 (0761, 0763). In the harness the second set is made by putting 5 s of silence in front of the query and searching it again. 0763 proposes the last steps before a default could change; the first is product code that is opt-in and changes nothing while it is off.

#### Steps

1. Design, in your brief, before code: where the second grid belongs (the windows' start in the search, or a led query); whether peaks must be computed twice (the led harness query shifts the analysis frames: 0710 found weak detections moving for that reason; a grid moved by whole frames over the same peaks avoids that and costs no second spectrogram); how detections of the two grids of one file and speed become one play (by file and overlapping span, never adding hits); what suppression, repeats, gaps (ADR 0023 and 0024), the quiet second track (ADR 0025), confidence levels and JSON reports do with it; what the report records of the option. Choose the smallest version that is right.
2. Implement it as an option of `identify` (and of the library call), off by default, with a plain name that says what it does. With the option off every output is byte-identical apart from timing. Tests: a brief play that only the moved windows complete is found; a play found by both is reported once, with one start and end; a long play's span does not shrink; hits of the two grids are never added.
3. Evidence, small and seen: the three development mixes with the option on and off (what changes in tracklist, levels, gaps and time); 0712's brief plays through the product's path or a faithful equivalent, against the harness's second grid (777 of 900), to show that the product's version earns the same gain; search time and memory on and off, alternating runs.
4. If time allows: both regressions with the option off, `--strict`, under the lock; and the fresh panel's registration of 0763 step 2(b), written but not run. The shared panels' validation halves stay unsearched.
5. The ADR draft: the context, the choice, what it costs, what was measured, what is still missing before a default could change, and the command with which the user can try it on one of their own mixes. Session 133 or a later one merges after the user's decision.

The reviewer should look for: any change of output with the option off, hits added over the grids, one play reported twice or split, spans and timecodes shifted by the offset, gap estimates double counting, and a threshold changed on the way.

Your final message: the option, what it changes on the three mixes, the gain on brief plays in the product's path, the cost in time and memory, and what is still missing.

## State at the start (07:36)

- Branch `s136-product-second-grid` at `085aaee` (session 134's
  WORK-DONE), which holds sessions 129, 132 and 134. Clean tree.
- The harness makes the second grid by searching each query again after
  5 s of silence (`crates/gunfinger-eval/src/ladder_grid.rs`); the
  product has no second grid. 0712: the harness's grid gave the ladder
  777 of 900 brief plays against 636 without it.

## Plan (times indicative)

- 07:45-08:00 design (below); 08:00-08:45 code and tests; 08:45-09:05
  review (Codex `gpt-6.2-sol`, high), fixes, commit, builds.
- 09:05-09:50 evidence: the three development mixes, on and off, at NAS
  scale (`identify --store-only`); 0712's brief plays with the product's
  grid in the harness (render again from seed 2291, brief-play arms
  only if the harness allows); time and memory on and off, alternating.
- 09:50-10:00 ADR draft 0027, experiments 0780-, notes, status,
  WORK-DONE. Step 4 (regressions with the option off, the registration
  of 0763 step 2(b)) only if time is left.

## Design (step 1, before code)

**Where the second grid belongs.** In the search: the windows' start,
not a led query. `lines::in_windows` puts an anchor in window
`floor(query frame / window frames)` and `refine::hits_near` counts
the second pass's hits per window the same way. A grid shifted by half
a window puts an anchor in `floor((query frame + W/2) / W)`: window 0
covers the query's first 5 s, window k covers `[kW - W/2, kW + W/2)`.
The first pass's peaks do not change, because the STFT frames stay
where they are on every rung (`rung.points_in` and the key-locked
analysis take absolute frame ranges). The second pass analyses each
candidate's span again, from its first hit less 10 s; that span and the
fitted speed come from the candidate's chain, which can differ between
the grids, as the harness's led search's did. The harness's 5 s of silence (40,000 samples,
312.5 hops) moves the analysis frames by half a hop on rung 1 and by
other fractions on the resampled rungs; 0710 saw weak detections move
for that reason. The shift is applied to the window index only, so it
needs no whole number of frames: W/2 = 312.5 frames, exactly 5 s.
With the first grid the shift is 0.0, and `x + 0.0 == x` for every
finite x, so the first grid's arithmetic is unchanged.

Peaks are still computed twice: the second grid is a second search
(first pass and second pass) of the same samples, with the same STFT
frames. Sharing one analysis between both grids would need the first
pass's blocks of 12 windows to cover both grids' windows, a larger
change to `lines::in_blocks`; the smallest right version is the second
search, which costs what the harness's second search costs (about
double the search, 0713). Sharing the analysis is left as an
optimisation for the ADR.

**One play from two grids.** The two searches each return detections
under the unchanged rule (240 hits in 3 windows for the default
matcher). They become one list before plays are grouped, so the plays,
gaps, repeats and `--under` steps see one set of detections. The first
grid's plays (its detections at least possible, grouped as `plays::group`
groups them, segments up to 90 s apart) decide (`search::merged_grids`):

1. A second-grid detection that is not confident is dropped (their
   possible tier was not measured on two grids).
2. A confident one within 90 s of a confident first-grid play of its
   asset, the reach at which it would join that play, is dropped: that
   play stays as the first grid found it (segments, span, evidence).
3. Otherwise it is added, and every first-grid play of its asset within
   that reach (none confident) gives up its detections.

So every play of the merged list holds one grid's detections: hits of
the two grids are never added, even in a play's total for display. A
play the first grid makes confident is unchanged, and the option changes
a report only where the second grid makes a play confident that the
first did not. The added detections keep the second search's own
suppression, so both sides of a pitch ride on the second grid stay
(ADR 0021). Weak first-grid detections, which no play holds, are kept.
A second-grid detection is in the query's own time: no offset is added
or removed anywhere.

(Version 1 of the rule, before review 1, compared detections instead of
plays; review 1 showed that it could join hits of both grids in one play,
extend a confident play by a disjoint second-grid segment within 90 s,
and drop one side of a pitch ride found only on the second grid.)

**Suppression, repeats, gaps, `--under`, levels, reports.** Suppression
within each grid is unchanged; across grids it is rule 2. Gaps (ADR
0023) are the stretches no confident play covers, computed from the
report's plays: a newly confident brief play shortens a gap or splits
it, and the gap's repeats (ADR 0024) are computed on the new gaps from
the samples, once; nothing is counted twice. `--under` (ADR 0025)
searches under every confident play of the report, a newly confident
one included, with its own single-grid search (the second grid is not
applied under a play; said in the ADR). Confidence levels and their
thresholds are unchanged. The JSON report records the option in its
search settings as `second_grid` (absent without the option, so a
report without it is byte-identical); a saved report made with another
setting is searched again by `--save-dir`, as for `--under`. Segments do
not record their grid (the smallest version; a run without the option
shows what it added).

**Name.** `gunfinger identify --shifted-windows`: "also search with
the 10 s windows shifted by 5 s". The library call:
`search::search_both_grids_with_progress`; `search::Options::grid`
(`Grid::First`, the default, or `Grid::Second`) and
`search::merged_grids` for callers that search the grids themselves.
The harness gets `--ladder-grid-shifted` beside `--ladder-second-grid`
(the product's grid instead of the 5 s lead), for step 3.

## Decisions

- D1 (07:50). The second grid is a shift of the window index, not a
  led query; the result is therefore not the harness's grid, and step 3
  measures the product's version on 0712's brief plays.
- D2 (07:50). Only confident second-grid detections enter a report
  (rule above). 0712 measured confident plays only; possible plays on two
  grids were not measured, and adding them would change the possible
  tier's null.
- D3 (07:50). The NAS-scale runs of `identify` use `--store-only` and
  `XDG_CACHE_HOME` under `work/s136/`, so the user's cached saved index
  is neither read nor written.

- D4 (08:00). The second grid's shift is applied in the first pass
  (`lines::in_blocks`, `in_windows`) and in the second pass's count per
  window (`refine::hits_near`, and `per_stretch`, an opt-in of the
  harness), through `Options::grid`; the off path adds 0.0.
- D6 (08:05). Review 1 (Codex `gpt-6.2-sol`, high): the merge works on
  the first grid's plays (above); the harness's shifted mode writes only
  what the merge adds, refuses a search over the gaps and an explicit
  lead; the help text names no gain from the harness's experiment;
  tests check that every merged play holds one grid's detections.
- D7 (08:05). Review 2 (Codex `gpt-6.2-sol`, high) found the revised
  merge sound (no chain of plays joins the grids; whole possible plays
  are removed). Its findings, taken: the harness refuses
  `--ladder-grid-shifted` with a search over the gaps or a lead before
  any search; `shifted_grid.py` checks both grid files' modes, stops when
  the first grids name other files, and lists the queries and
  recording-file pairs only one grid names over all queries. Not taken:
  a test that `Grid::First` adds no shift inside the passes (the
  byte-identical outputs of the start build and this build are that
  test, 0780).
- D5 (08:00). Step 3's comparison with 0712 renders session 129's
  registered panel again (seed 2291, the same file, `work/s129/panels/`)
  into `work/s136/panel/` and searches it with the ladder and
  `--ladder-second-grid --ladder-grid-shifted`; R's 0712 data are not
  needed. This is seen material now (0712 scored it); no bar, no
  registration: the question is whether the product's grid reproduces
  the harness's gain, query by query.

## Running now

- Renders of the panel done (`work/s136/panel/nas-panel/`, 07:52).
- The 262-track runs of the pre-review build done (`work/s136/dev262/`;
  off equals the start build apart from stderr's timing lines; on changes
  no tracklist). To be run again with the committed build.
- Review 2 (Codex, the revised merge) and the tests of the changed crates
  running (08:00). Next: commit, build `s136-a`, then
  `work/s136/nasdev.sh work/bin/s136-a/gunfinger` and the panel's ladder
  run with `--ladder-second-grid ... --ladder-grid-shifted`.
