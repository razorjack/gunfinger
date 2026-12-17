# Session 134 brief: what the ladder's second grid costs, and whether a lower threshold buys the same plays

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine").
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here).
3. This file and `docs/session-134-checklist.md` (progress).
4. Experiments 0710-0713 (session 129) and 0740-0743 (session 132),
   `scripts/analysis/short_plays.py` and `equal_cost.py`.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 134: what the ladder's second grid costs, and whether a lower threshold buys the same plays

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 134. Branch `s134-second-grid-cost`, made from `s129-second-grid-both` (session 129: 0710-0713, design note 39). Merge `s132-equal-cost` (session 132: 0740-0743, `scripts/analysis/equal_cost.py`) into your branch first. Experiments 0760-0769. Design-note section 44 (43 is session 133's). No new recordings are drawn: everything here is seen material or saved reports, and the record says so.
- Yours: one new scorer, `scripts/analysis/grid_cost.py`, with tests. No change to either engine. Session 133 is merging the night's other branches now; leave its branch alone and keep your edits to shared documents small.
- Time: start about 07:00, a short session; registered by about 07:40, runs ended by about 08:40, WORK-DONE by 09:10. If time runs short, drop step 4 first, then the pieces of step 3. Check `uptime`: if the load is above 40, use at most 4 jobs.

#### Why

Session 129 gave both engines a second grid of 10 s windows moved by 5 s. On new recordings it added 141 of 900 plays of 15 to 25 s to the ladder and 136 to the invariant engine R, with no play lost and no new stranger (0712). Its limits name what is missing: the shared-material panels were not searched, so nobody knows how many more related versions the grid names. Session 132 showed the same night that a comparison at each system's own rule can mislead: R's lead on 30 s excerpts went away when the ladder was lowered to R's count of related versions. The grid needs the same test. It is a candidate for the product's open decision on short plays (queue item 1), and the cheaper alternative is a lower threshold (queue item 20), which costs no second search.

#### Steps

1. The cost: search the shared panels' development halves (the same 419 queries, played file left out, 262 tracks; the validation halves stay unsearched) with the ladder's second grid, and R's if it is cheap. Count the queries on which a related version is named with and without the grid, by family, and name each pair the grid adds. Show that the first grid's results are unchanged against the saved reports.
2. Register before reading any answer count at a matched rule: L+2 at its own rule (240 in 3 windows, either grid) against the ladder without a grid lowered to the same count of related versions, H*; and L+2 raised to the count the plain ladder has at 240. The primary reading: the 900 brief plays of 0712, paired, interval over recordings; beside it the split by length and by cut or faded edge. State beforehand what result would favour the grid and what would favour the lower threshold. If saved detections do not reach low enough for a fair H*, say so and leave the point out, or rerun that arm only if it takes under 30 minutes.
3. Strangers: the same rules on 0712's absent and relatives arms, and the lowered ladder's known unrelated recording at 155 hits (0742) as the reference. Which of the two ways to find short plays keeps the better distance from strangers? Beside it, session 130's pieces of the three real mixes at 15, 20, 25 (if cut) and 30 s, as seen material, if their renders still exist (`work/s130/`; session 133 may be about to delete renders: check first and copy what you need into `work/s134/`).
4. If time allows: the union "L+2 or B(15)" and "L+2 raised" as curves of brief plays against related versions named, so nobody has to trust one point.
5. The outcome for queue item 1 and item 20 together: the grid, a lower threshold, B(15) or nothing, each with its gain on brief plays, its related versions, its strangers and its search time. Recommend plainly, change nothing; write the protocol for the last registered step the product would need before a default could change.

The reviewer should look for: H* chosen after seeing answers, detections cut off above the rule being tested, the two grids' hits added together where the rule allows either grid only, families counted as independent queries, and a claim about real mixes that rests on cut-out pieces.

Your final message: the grid's cost in related versions, the matched comparison, the strangers, and the recommendation on items 1 and 20.

## State at the start (07:00)

- Branch `s134-second-grid-cost` from `s129-second-grid-both` at
  `2552279`; `s132-equal-cost` (`4a74be5`, its WORK-DONE) merged in
  `d745c0f` (conflicts in CLAUDE.md, the design note, roadmap, session
  notes and status: both sides kept, in session order). Session 129 has
  no WORK-DONE yet; its branch is merged again when it appears.
- Load 75 at 06:55, 11 at 07:00 (other sessions finishing).
- Saved data: the ladder's first grid on the shared panels is session
  91's (`work/s91/w`, renders deleted); R's is session 105's
  (`work/s105/p-q40`, with chains and the renders, whose render keys
  equal session 91's). Session 129's panel (`work/s129/panel/`) holds
  both engines' first and second grids for 0712's 2,100 queries.
  Session 130's pieces are cut in memory from the development mixes
  (`work/s130/plan/mix-pieces-seed-2300.json`); nothing to copy.

## Plan (times indicative)

- 07:00-07:45: harness options (below), runs of step 1 started; the
  scorer `grid_cost.py` with tests; review 1 (code, scorer,
  registration); registration 0760 committed.
- 07:45-08:40: step 1 (cost) read when the runs end; step 2 scored once;
  step 3 (strangers; the pieces run at NAS scale); step 4 if time
  allows.
- 08:40-09:10: experiments 0761-0764, the numbers review, documents,
  WORK-DONE.

## Decisions

- **D1 (harness, minimal, opt-in).** The second grids existed only for
  NAS-scale panels. `shared` now takes `--ladder-second-grid` (the
  ladder, downmix front end; `ladder_grid::record`, unchanged format)
  and, under `--engine invariant`, `--break-lines --second-grid`
  (session 116's sink, unchanged); `invariant-nas pieces
  --ladder-index` takes `--ladder-second-grid`. `shared --only-index
  NAME` searches one of its three indexes, so only the 419 queries with
  the played file left out are searched (the other indexes are not part
  of the cost). Reports keep the first grid; no engine changes.
- **D2 (first grid check).** The runs search the first grid again with
  the current code; the scorer requires every first-grid detection of
  the new reports to equal the saved ones (session 91's ladder, session
  105's R) in file, hits, windows and level, query by query, and stops
  otherwise.
- **D3 (roles of second-grid files).** The ladder's grid lines carry
  file paths without roles. The scorer derives roles as the harness
  does (`shared.rs`, `recording`: the duplicate cluster of the played
  and related file plus the scenario's listed files, clusters
  `work/s91/w/reports/library-other/duplicate-clusters.json`) and
  checks the derivation against every first-grid detection's role in
  the report.
- **D4 (builds).** `s134-a` (shared options) runs step 1; `s134-b` adds
  the pieces option only and runs step 3's pieces. Both from the same
  uncommitted tree, committed after review 1; SHA-256 in the notes.
- **D5 (jobs).** Load fell to 11 at 07:00: two runs of 8 jobs each
  (ladder and R), `nice -n 15`, at 262 tracks (no NAS slot).

- **D6 (review 1).** Codex `gpt-6.2-sol` (high) of the harness diff:
  no defect in the runs as made. Taken: `--only-index` names checked
  by the parser; `shared` with either sink refused without
  `--only-index` (lines are labelled by render, not index); an
  `--only-index` that no scenario has is an error; doc comments; a
  test of the accepted and refused combinations. These change no
  search: `s134-a`'s runs stand.
- **D7 (step 1 result, 07:07).** Both first grids reproduced. L+2
  names 109 of 419 (+4), R+2 197 (+16). H* = 187 names 107: the
  ladder's curve steps from 111 (186) to 107 (187), so no ladder rule
  names 109; the rule naming no more is taken (0740's convention), and
  the lenient end of the spread (179) is read beside. Matched rules and
  the reading registered in 0760 before any answer count was read.
- **D8 (step 3's pieces).** Session 130's plan cut to 10, 15, 20 and
  30 s (`work/s134/pieces/mix-pieces-seed-2300-short.json`, 1,324
  pieces, the same ids and places); the ladder with its second grid at
  NAS scale (`work/s134/pieces.sh`, one slot, 8 jobs, build `s134-b`).
  R is not run again there (no second grid for R in `pieces`).

- **D9 (review 2).** Codex `gpt-6.2-sol` (high) of the scorer and
  0760: no defect in the primary comparison; it replayed the cost byte
  for byte and checked the derived roles. Taken before the commit: every
  added query-file pair listed (5 for the ladder on 5 queries, 26 for R
  on 21; the cost's SHA-256 re-pinned, the matched rules unchanged); the
  pieces read through `mix_pieces.load_report` and checked with their
  spans; R+2's curve starts where its second grid's 40-hit floor allows
  (k -32); the order in which strangers and search time decide when the
  reading is not "favours" written into 0760; controls and pieces for
  every system read.

- **D10 (results, 07:20-07:30).** Scored once (`work/s134/score.sh`):
  primary +15.6 [+13.3, +17.8], favours the grid (0761); strangers and
  pieces 0762; outcome 0763. Review 3 (Codex `gpt-6.2-sol`, high)
  checked the numbers: the primary recomputed exactly; ten findings of
  wording and secondary counts, all taken (session notes, "Session
  134").

## Running now

Nothing (07:35); WORK-DONE written.


- 07:00-07:06 `work/s134/shared.sh ladder 8` and `shared.sh r 8`:
  done (exit 0); logs `work/s134/logs/`, lines `work/s134/lines/`,
  reports `work/s134/w/reports/`.
- 07:29-07:34 `work/s134/final.sh`: the 262-track regression with
  `s134-c` under the shared lock, every report equal apart from timing; log
  `work/s134/logs/final-regress-262.log`.
- 07:04-07:17 `work/s134/pieces.sh` (done, exit 0), log
  `work/s134/logs/pieces-ladder.log`, lines
  `work/s134/lines/ladder-pieces.jsonl`, report under
  `work/s134/pieces/reports/`.
