# Session 131 brief: the new front end on every test of the night

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here).
3. This file and `docs/session-131-checklist.md` (progress).
4. Experiments 0681-0683 (the pair's registration and result), session
   127's 0690-0692 (branch `s127-longer-plays`;
   `work/s127/FIRST-RESULT.md`), session 130's 0720 (branch
   `s130-seconds-of-real-mix`) and session 128's 0705 (branch
   `s128-first-loss`).
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 131: the new front end on every test of the night

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 131. Branch `s131-pair-everywhere`, made from `s126-refined-pooled-nas` at `7962f5f` (session 126 is finished). Experiments 0730-0739. Design-note section 41. No new recordings, no fresh seeds needed (2310-2319 are free if you need one).
- Yours: small scoring scripts only. The other sessions' scorers and builds do the work: session 127's build for its panel (it plays excerpts of 30, 60 and 90 s) and session 130's for its pieces, both under `work/bin/`; their code is on branches `s127-longer-plays` and `s130-seconds-of-real-mix`, not merged yet. No change to either engine.
- Time: start about 05:30; WORK-DONE by about 08:30. One NAS-scale run at a time, at most 12 jobs (session 126 has finished, its priority is yours).

#### Why

Session 126 registered **P2, the pair: refined places on pooled-3, quota 40, R's own rule A40 or T3-36** (`--invariant-variant refined+query-dense+quota-40 --invariant-front-end pooled-3`, store `work/invariant/peaks-nas-pooled-3-refined`), and it met every bar: 1,854 against R's 1,704 of 2,200 present queries on new recordings (+160 -10), the high-pass 157 against 82 of 200, no more errors (0680-0683). All of that is 30 s excerpts. Session 127 found the same night that R's lead over the ladder on 30 s excerpts is gone at 60 s except under heavy noise (`/home/razorjack/Projects/opensource/gunfinger/work/s127/FIRST-RESULT.md`). So the question is whether P2 changes that picture, or only the 30 s one. The ladder has been searched on all the material below, so P2 is one run each. P2 was frozen before any of it was looked at with P2: that makes this a fair test of a frozen system, on recordings other systems have seen. Register it as that.

#### Steps

1. Registration first, committed before any run: the system, the material, the primary reading: session 127's panel at 60 s, the six conditions ride (held), clipping, blend at 0 dB, noise at 0 dB, high-pass and broadcast, P2 against the ladder, paired, interval over clusters. State what you will conclude if P2 leads by 10 points on two or more, on one, on none; and separately whether it closes R's deficits on high-pass (101 against 120) and broadcast (104 against 119).
2. Session 127's panel with P2 at 30, 60 and 90 s and on its absent arm, with its own renders (never rendered again; its brief's "Running now" gives the state). If its 90 s or absent runs are still going, do the 30 and 60 s first.
3. Session 130's pieces of the three development mixes with P2, when its own runs have ended: the share of 30 s pieces answered, the curve over length, the errors, beside R and the ladder.
4. The three development mixes whole at NAS scale; the generated mixes of seeds 2272, 2273, 2274 (session 127) and 2283 (session 128) at 262 tracks: plays, short plays, seconds covered, wrong entries.
5. UnmixDB's open half with P2 (a store of its 141 excerpts is small; read `docs/brief-97.md` first; sets 123, 230 and 275 are never opened), beside 0705's R and ladder (branch `s128-first-loss`).
6. One table over everything: P2, R, the ladder; plays or queries answered, errors, search cost. Then the judgment: does the front end change what the invariant engine is good for? What would be the strongest fair claim, and what still speaks against it?

The reviewer should look for: material P2's rule was derived on counted as a test, a different render or index for P2, R's and the ladder's numbers copied from the wrong build, and a 30 s result told as a result about plays.

Your final message: the primary answer, the one table, the errors, and the judgment.

## The state at the start (05:30)

- Branch `s131-pair-everywhere` from `s126-refined-pooled-nas` at
  `7962f5f`; its crates equal master's `e278355`. No crate changes in
  this session.
- Builds used (no new build): `work/bin/s127-reg` (commit `4e4f6c3`,
  SHA-256 `f940406d...`, panels with `--lengths`) for the panel, the
  scans, the generated mixes and UnmixDB; `work/bin/s130-a` (commit
  `a826fc5`, SHA-256 `0f0d5ad9...`, `invariant-nas pieces`) for the
  pieces. Both differ from `e278355` in harness files only
  (`nas_panel.rs`, `robust.rs`, `invariant_scale.rs`; `pieces.rs`,
  `invariant_scale.rs`, `main.rs`), so both search with the engine code
  that session 126's build `s126-a` searched with.
- P2: `--invariant-variant refined+query-dense+quota-40
  --invariant-front-end pooled-3 --invariant-rule a40-or-t3-36`, stores
  `work/invariant/peaks-nas-pooled-3-refined` and
  `work/invariant/peaks-262-pooled-3-refined` (both read only). R:
  `--invariant-variant query-dense+quota-40 --invariant-rule
  a40-or-t3-36` on `peaks-nas` and `peaks-262`. The ladder: default
  matcher, `--ladder-index work/indexes/library-nas-dnb-peaks.index`.
- Session 127: its panel's R and ladder runs at 30 and 60 s and R at 90 s
  ended; the ladder at 90 s runs (05:30). Session 130: R's pieces ended,
  the ladder's run, then version 1's if before 06:45.
- Load near 28 at 05:30.

## The plan (indicative times; the machine is shared)

1. 05:30-06:10: brief, checklist, registration 0730, committed.
2. 06:10-07:45, one NAS slot at a time, 8 jobs: P2 on session 127's
   panel at 30 and 60 s, then at 90 s (present and absent arms); P2 on
   session 130's pieces once its runs have ended; the three development
   mixes at NAS scale by P2, R and the ladder. Beside them at 262 tracks,
   4 jobs: P2 on the mixes of seeds 2272, 2273, 2274 and 2283, then
   UnmixDB's open half (P2's store of its 141 excerpts first).
3. 06:15-07:00: the scorer `scripts/analysis/pair_everywhere.py`, one
   review (Codex `gpt-6.2-sol`, high), commit; no P2 number is read
   before that commit.
4. 07:45-08:30: score once, experiments 0731-0735, documents, numbers
   review, WORK-DONE.

## Decisions

- **D1 (the scorer after the registration).** The session file asks
  for the registration before any run; the common rules also ask for
  the scoring program before any scored query is searched. To fit the
  night, the runs start after the registration's commit and the scorer
  is written, reviewed and committed while they run, before any P2
  report or chain is opened or scored. The registration fixes every
  reading, the comparison, the bootstrap and the session 127, 128 and
  130 scorer functions it reuses, so the scorer adds no choice. P2's
  searches are frozen code (no change since session 126), so a scorer
  defect cannot change a search.
- **D2 (renders).** No render is made again. Session 127's panel renders
  and the generated mixes of sessions 127 and 128 are copied with
  `cp --reflink=always` (btrfs, copy-on-write) into `work/s131/`, so
  that no run of this session writes another session's directory, and
  every render's SHA-256 is checked against session 127's
  `render-digests.json` (the panel) or against the source copy (the
  mixes) by the scorer. Session 130's pieces are cut from the decoded
  mixes at each run; its scorer checks each piece's digest between
  systems.
- **D3 (rules per run).** As the earlier runs of each material: P2 on
  the panel, the pieces and the NAS scans under `--invariant-rule
  a40-or-t3-36` directly (the reports' own `confident`); on the
  generated mixes and UnmixDB under `a58-or-t3-44` with
  `--chain-windows`, read as A40 or T3-36 from the chains, as sessions
  127 and 128 read R there.
- **D4 (R and the ladder at NAS scale on the development mixes).** No
  saved scan of R under A40 or T3-36 at NAS scale exists with a
  tonight's build, so R and the ladder are scanned again with
  `s127-reg`, beside P2.
- **D5 (where the scorer runs).** `pair_everywhere.py` imports the
  scorers of sessions 127, 128 and 130, which are not on this branch.
  `work/s131/assemble.sh` builds `work/s131/scorers/` as the merged tree
  will hold it: this branch's `scripts/analysis`, with the files those
  sessions changed or added at `03870d1`, `a269081` and `886d5fd`, and
  the frozen `docs/pair-verdicts.txt` and `docs/same-titles.txt`
  (digests in `work/s131/scorer-digests.txt`). The script imports them
  inside its subcommands, so this branch's tests pass alone. Smoke check
  on seen numbers before the review: `mixes` on session 127's R and
  ladder of seed 2272 gives its 93 and 93 plays and 18,991.2 and
  19,665.4 s again.
- **D7 (review 1, Codex `gpt-6.2-sol`, high).** Eight findings,
  taken as follows before the scorer's commit and before any P2 report
  was opened. (1) The generated mixes 2272, 2273, 2274 and 2283 hold 3,
  1, 1 and 5 indexed plays of recordings that the shared development
  panels query, on which P2's rule was derived (0680): the registered
  totals stand, and the mixes are reported as new renders of partly seen
  recordings; the panel of seed 2270 has none. (2) The pieces' `primary`
  is now P2 - ladder; R - ladder is kept as `R primary (0720)`. (3) A
  wrong entry in a generated mix is one that overlaps no indexed play of
  its cluster; seconds are summed at full precision. (4) The panel's
  final score needs every query of the panel and a non-empty check
  against session 127's score (`--partial` for an interim one); the
  length changes keep both systems of each pair. (5) UnmixDB checks the
  ladder slot's engine, every report's plays against the truth
  (`unmixdb_tables.plays_of`) and one chain line per mix. (6) Each panel
  query must have searched the render its key names; the generated
  mixes' render directories must be non-empty and below the prefixes the
  chains name. (7) The panel requires equal index audits for the three
  systems and the frozen judgment files by digest; the mixes require the
  seed and quota 40 for R and P2; the scans require the three sets and
  one report per system. Binding saved reports to run logs and build
  digests is done in the notes, not in code. (8) Session 128's timing of
  R on seed 2283 includes the second grid, so it is not used as R's
  cost.
- **D8 (review 2, Codex `gpt-6.2-sol`, high; all taken).** The numbers
  review reproduced all 18 score files byte for byte. Its corrections
  were to the write-up: the real mixes and the generated mixes are both
  partly seen at the level of recordings (the generated mixes hold 4, 2,
  2 and 7 such plays counting the panels' blend source); UnmixDB's
  queries are whole mixes of 51-198 s holding 40 s excerpts; the
  high-pass result is the registered closure criterion, still 2 short;
  the errors are stated by category; 809 is the count of indexed plays;
  memory is peak resident set size; the CPU ratio is scoped to the runs
  measured; the copied renders are kept for reruns.
- **D6 (slots).** At 05:35 all four NAS slots were held by other
  sessions; the panel run waits in the queue.

## Running now

- 05:35: tmux `s131-nasq` runs `work/s131/nas.sh` (panel 30-60 s, 90 s, the scans, then the pieces after session 130's "runs done"; log `work/s131/logs/queue.log`, one log per step). tmux `s131-smallq` runs `work/s131/small.sh` (mixes, then UnmixDB). Both skip a step whose log ends in `exit 0`.
- 05:45: the scorer's review runs (Codex `gpt-6.2-sol`, high).
- 06:05: scorer committed (`571ce19`, at 05:46). Generated mixes scored
  (`work/s131/score-mixes.sh`, `work/s131/score/mixes-*`). The panel's
  30 and 60 s run ended at 06:04 and is scored as an interim reading
  (`work/s131/score-panel.sh`, `--partial`, `work/s131/score/panel-30-60.txt`):
  the primary cells are complete there. The 90 s run is queued, UnmixDB
  runs; then the scans and the pieces (`nas.sh`). Final panel score with
  `score-panel.sh` once the 90 s reports of all three exist.
- 07:10: every run ended with exit 0 (`work/s131/logs/queue.log`) and
  each material is scored once (`work/s131/score/`); experiments
  0731-0735 and the documents are written. Next: the numbers review,
  then WORK-DONE.
- 07:30: the numbers review taken (D8); final commit and
  `work/s131/WORK-DONE`. Nothing runs.
