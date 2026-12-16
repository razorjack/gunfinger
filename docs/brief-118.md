# Session 118 brief: the invariant engine first, the ladder where and how it says

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions:
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (untracked; not copied here).
3. This file, and `docs/session-118-checklist.md` (progress).
4. The adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`,
   "118. Predict ladder work" and its last section.
5. "Running now" at the end of this file.

## The session's file (verbatim)


Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

- NN is 118. Branch `s118-invariant-first`. Fresh seeds 2180-2189. Experiments 0600-0609. Design-note section 28.
- Yours: a new harness path (an option of `scan`, `external-mixes` and the NAS commands, beside session 84's `--gap-rungs` and session 113's `--stretches`), and the per-window choice of rungs it needs in the ladder's search, opt-in. Sessions 115 to 117 own the invariant engine's event points, chains, rule and hash.
- CPUs 12-15 and 28-31 are yours alone for timed runs (pin them there; nothing else runs there). Everything else you run goes on the shared CPUs like the other sessions' work.
- Time: start about 02:55. WORK-DONE by about 06:45.

## Why

So far the second engine was tried behind the ladder (0550-0555). The costs point the other way. The ladder analyses a query again on each of 82 rungs (41 speeds, turntable and key lock); the invariant engine analyses it once and, since session 111, searches a 30 s query against the NAS collection in about 0.6 s on one thread (0534). On ordinary mixes it names almost everything the ladder names, with the file, the time and the speed to within a rung or two. Run first, it can tell the ladder which rungs matter in each window. The ladder then searches the whole library on those few rungs under its own rule (240 hits in 3 windows), and all its rungs only in the windows where the invariant engine names nothing. The acceptance rule stays the ladder's and the cost could fall several times. Whether the answers stay the ladder's too is to be shown: fewer rungs change which lines compete, not only the final test. This would be the first use of the engine that a product could take without trusting its titles.

## Steps

1. Baselines, timed alone on your CPUs: CPU seconds per hour of mix by stage for `identify`'s search path and for the harness's ladder scan at 262 tracks and NAS scale (peak extraction per rung, lookups, lines, chains, the verifying passes if any), and for the invariant engine (analysis, search). Check the hope above before building on it: what share of the ladder's time goes with the number of rungs? What does the second index cost in memory and in loading?
   The earlier time of the invariant search was measured on a shared machine: measure, do not scale it. Report building or loading the invariant index apart (0562: 154 s to build against 7 s to read the ladder's), as a cold single-mix time and as a warm throughput.
   Stop rule: if the invariant pass plus the ladder's restricted first pass already exceed the CPU budget below before the fallback and the fits are added, write that up and stop.
2. Seen data, no code in the search yet: from saved invariant and ladder reports of the three development mixes, generated mixes and UnmixDB's open half, for every confident ladder detection, is there an invariant line or detection in the same windows whose speed is within k rungs and whose playback agrees, for k = 0, 1, 2, 3, and at what hit count? Count per window, not only per play. Use the ladder's full traces: removing a rung can change which line wins a chain even where the right rung stays, so count for every confident file the chain lines a schedule would keep, and the chains lost whole, secondary files under a confident play and two records at different speeds above all. This gives the rung choice (the line's own speed error, the fitted chain's, both playbacks when the line does not separate them) and the recall ceiling before anything is built.
   The adviser's schedule to start from: in each window with a counted line of a detection, the nearest rung and 3 either side, on both ladders (at most 14 of 82 rungs per speed); all rungs elsewhere and one window into the covered stretch at either edge; and when the restricted search does not confirm a file the invariant engine proposed, the missing rungs there too.
3. Build it opt-in: per 10 s window a set of rungs for the ladder; a window with no invariant evidence above a floor gets all rungs. Where every rung is chosen the results must equal the full ladder's byte for byte. Decide what happens to windows between named ones and at transitions, where two records play at two speeds (both sets), and write it down.
4. Register and run: the development mixes at both sizes (seen, named), fresh generated mixes, UnmixDB's open half if time allows, and single queries of new recordings at NAS scale under control and damage. Bars: confident answers kept against the full ladder (say at least 99.5% of plays and of seconds, with each loss traced), no confident answer the full ladder does not give unless explained, and total CPU, analysis and both searches included, at most half the ladder's on the development mixes at NAS scale (the adviser would accept 75%; say which holds). Timed A B B A on your CPUs.
5. The union as a by-product, reported apart: plays the invariant engine answers confidently under the union rule and the ladder, at all rungs, does not, at no further search cost.
6. Say what a product would need: the second store and index (bytes per hour of audio, load time), the fallback's worst case on a mix neither engine knows, and an ADR sketch for the user (the sketch goes into the decisions queue, not into `docs/adr/`).

The reviewer should look for: time left out of one side (loading, analysis, the invariant index, the fallback), rungs chosen with knowledge of the truth, results that differ from the full ladder where all rungs are chosen, and the timed runs sharing their CPUs.

Your final message: the cost table by stage for both, the recall ceiling by k, each bar and its number, every lost or added confident answer, and your recommendation.

## State at the start

- Branch `s118-invariant-first` from master at `afc29e8`. Master's code
  under `crates/` and `scripts/` equals `814b2f9`, built as
  `work/bin/s114-final/` (digest in `work/s114/build-final.txt`), so
  step 1's baselines run on that build before this session's own build
  exists.
- The ladder searches a query on 82 rungs (41 turntable speeds 0.92 to
  1.08, 0.004 apart, and 41 key-locked tempos), a block of 12 windows of
  10 s at a time on every rung; each window's lines of all rungs are
  merged (`distinct`) before chaining, then each candidate is measured
  again at its fitted speed in every list (`refine`, the second pass),
  then two suppressions (`search.rs`, `search/lines.rs`).
- Session 113 ran the invariant engine behind the ladder (0550-0555);
  0554: on the three development mixes at NAS scale the full invariant
  search added no play to the ladder's. 0534: version 1's search of a
  30 s query at NAS scale 0.595 s median on one thread (quota 40:
  1.326 s), shared machine.
- The ladder's NAS scans of the three development mixes in session 110
  took 499-819 s of user time each with 8 jobs (shared machine; logs in
  `work/s110/logs/`).

## The adviser

The adviser would drop this session first: a successful 118 saves work
on the ladder's answers but adds none. The orchestrating thread kept it;
its purpose is cost. Where this session follows the adviser: the
schedule (nearest rung and 3 either side on both ladders, all rungs
elsewhere and one window into the covered stretch at either edge, and
the missing rungs where a proposed file is not confirmed), the replay of
a mask before the rungs are merged (the decisions themselves, not only
the final test), the stop rule, and reporting the index's building or
loading apart. Where it differs is written as a decision below.

## Plan (times approximate)

- 02:45-03:30 step 1's baselines start on build `s114-final`, timed alone
  on CPUs 12-15 and 28-31 (`work/s118/b1.sh`): the invariant pass and
  the full ladder on the three development mixes at NAS scale and at 262
  tracks. Meanwhile: brief, checklist, the code (step 3).
- 03:30-04:00 step 2 from the reports of step 1 (seen): the recall
  ceiling by k. Review of the code (Codex `gpt-6.2-sol`, high).
- 04:00-04:15 fixes, commit, build `s118-a`; byte identity where every
  rung is chosen; the registration committed.
- 04:15-05:30 step 4's timed runs A B B A on the development mixes at
  NAS scale; the 262-track runs; fresh generated mixes (seed 2180) on
  the shared CPUs.
- 05:30-06:45 step 5 and 6, experiments, documents, the numbers review,
  WORK-DONE.

## Decisions

- **D1 (02:50) The schedule comes from a file.** The invariant pass runs
  as its own command (`invariant-nas scan`, `scan --engine invariant` or
  `mixes`, with `--chain-windows`); `scripts/analysis/rung_schedule.py
  make` turns its confident detections into a schedule; the ladder's
  `scan`, `mixes` and `external-mixes` read it with `--rung-schedule
  PATH` (beside `--gap-rungs` and `--stretches`). One process holding
  both NAS indexes would need both in memory (5 GB and 10 GB); a product
  would, and the cost table adds the two passes. The schedule script
  reads the invariant report and its chain lines only: no truth, no
  ladder result. The invariant pass is version 1's dense query at quota
  40 under the union (`--invariant-variant query-dense+quota-40
  --invariant-rule a58-or-t3-44`), over the ladder's range only (the
  ladder cannot use a rung outside it).
- **D2 (02:55) Rungs from each detection's speed, both ladders.** The
  chain-lines file records each window's hits but not its line's slope,
  so each confident detection's speed (the chain's) stands for all its
  windows; the nearest rung and 3 either side (k = 3, the adviser's
  1.2%), on the turntable and the key-locked ladder alike (at most 14
  of 82; the invariant engine's pitch classification near 1.0 is not
  trusted). A detection whose rungs all fall outside the ladder counts
  no window.
- **D3 (03:00) Windows.** A window is restricted only if a confident
  detection counts it (at least a quarter of the quota in hits, the
  union's `Counted`) and both its neighbours are counted too, so every
  window no detection counts, and the first and last window of every run
  of counted windows, are searched on every rung (the adviser's edge).
  A restricted window takes the union of the rungs of every detection
  with a counted window within 3 windows of it (the spread): at a
  transition both records' rungs. Windows between named ones that no
  detection counts are searched on every rung, and so are their
  neighbours.
- **D4 (03:00) The spread was chosen on seen data.** Step 2's ceiling
  on the three development mixes at NAS scale (seen; session 110's
  ladder scans, this session's invariant pass) lost windows at
  transitions, where the ladder sees an incoming track a window or two
  before the invariant engine counts it: 98.8%, 93.3% and 97.7% of the
  ladder's confident windows kept at k = 3 without a spread, 99.8%,
  98.2% and 99.6% with a spread of 3. The spread of 3 is fixed here,
  before any registered run; the fresh generated mixes test it.
- **D5 (03:00) The fallback.** Each confident detection with counted
  windows is a proposal (its file and those windows). After the
  scheduled search, a proposal without a confident detection of the same
  file overlapping its windows has those windows searched again on every
  rung; their lines replace the first search's there, and chaining and
  the second pass run again (`search::search_scheduled`): the result is
  that of one search with every rung chosen in those windows (a test
  checks it). Charged: every rung of those windows, the first search's
  rungs there included, and the second chaining and second pass. (Only
  windows inside the query and not already searched on every rung are
  searched again.)
- **D6 (03:00) Step 2's census of chain lines is replaced by the
  replay.** The adviser's cheap rejection test counts the first-pass
  chain lines a schedule keeps; the harness here masks the rungs before
  the merge, so the decisions themselves are compared with the full
  ladder's, which is what the census predicts. Step 2 keeps the ceiling
  per window and per play from the reports.
- **D7 (03:05) CPU accounting.** Process CPU (user and system, from
  `/usr/bin/time -v`) of each ladder arm on the reserved CPUs with 8
  jobs; the loading of the index and the decoding are measured by an
  arm with no rung chosen anywhere and taken out of both sides for the
  primary ratio (search only), and reported with them as well. The
  invariant pass's search runs on 8 threads inside a process that also
  builds its index, so its search CPU is bounded above by 8 times its
  search's wall time; the bar uses that bound (the invariant side is
  charged at most), its analysis at its measured seconds, and the
  index's building or loading apart.
- **D8 (03:35, written after the commit) Review 1** (Codex `gpt-6.2-sol`, high; no fallback
  needed) of the core mask, the harness option and the schedule script,
  before the code's commit: six findings, all taken. (1) A proposal was
  confirmed by a confident detection anywhere between its first and last
  window; it now needs one that shares time with one of its windows (and
  the window's end no longer overflows). (2) A mixes report was joined to
  chain lines by mix name alone; each mix's detections must now equal
  its chain lines' (`external-mixes`, whose audio may be named otherwise,
  is not scheduled tonight). (3) `ceiling` let a fitted speed past 1.08
  alias a key-locked rung; fixed, and its docstring says that a
  detection's windows are those its span touches. (4) `one-rung` failed
  on mixes; fixed. D7 already takes loading and decoding from the arm
  with no rung, not from `one-rung`; the invariant analysis may run on
  several threads, so its CPU is bounded like its search's (8 times the
  wall time), and its search CPU is measured as the process CPU less
  that of a run searching no window (`b3.sh`). (5) A first-pass test now
  compares a masked search's lines with the whole search's lines of the
  chosen windows and rungs across block edges (blocks of 1, 2 and 4
  windows) with key-locked rungs sharing a hop. (6) Two comments fixed.
- **D9 (03:30) The stop rule fails the 50% budget; the run goes on for
  the 75% budget only.** 0600's estimate of the cascade's search before
  any fallback is 73% of the ladder's (quota 40), above the session's
  budget of half. That bar is recorded as failed by the stop rule. The
  session's file names the adviser's 75% beside it and asks which holds,
  and the estimate lies under it, so the registered run goes on once,
  with 75% as the only cost bar left and recall as before. Version 1
  (quota 20) under the union, which the common rules keep beside the
  base, is added as a secondary arm: its search is cheaper (0534), so it
  is the one arm that could approach half.
- **D10 (03:30) No run of new recordings at NAS scale.** The panel
  command's ladder search (`invariant-nas panel --ladder-index`) goes
  through `Matching::search` without a label; wiring the schedule into
  it would be a further change to a file another session may touch.
  Single 30 s queries also leave the ladder little to save: of a query's
  3 or 4 windows, D3 restricts at most the inner ones of a counted run,
  one or two, and the edges take every rung. Not run; said in the
  outcome.
- **D11 (03:50, written after the commit) Review 2** (Codex `gpt-6.2-sol`, high; no fallback) of
  `compare`, `cost` and the registration, before their commit: four bugs
  and four risks, all taken. R1 now counts plays (one file's
  overlapping confident detections joined, each scheduled play matched
  to one full play) as the session's file asks, with detections beside;
  the cluster file's `duplicates` key is read (it was silently ignored);
  the two reports must have searched the same audio; R1 is decided
  before rounding and every uncovered stretch is listed; the invariant
  analysis is taken from `--search-work` (fingerprints included); the
  ratio with loading is labelled an estimate, and the measured cold
  workflow (both processes whole) is reported beside; R2 says how an
  addition is classed; R1 and R2 also bind the 262-track mixes (B); the
  outcome records R3 (75%) apart from the session's 50%.
- **D12 (04:15) The variant leaves the tree.** R3 failed (0603, 0605),
  so by tonight's rules the schedule leaves the tree before the merge:
  `search::RungMask` and `search::search_scheduled`, the mask in
  `search/lines.rs`, `--rung-schedule` and `--rung-work`
  (`rung_schedule.rs`) and `scripts/analysis/rung_schedule.py` with its
  test. They are in `bb5ae19` (the code of `aea206c`, the build
  `s118-a` of every registered run, and the scorers). Session 119 needs
  no option of this session, since nothing passed. The branch's code
  under `crates/` and `scripts/` equals master's (`afc29e8`), so the
  ladder's regression is not rerun; the tests of both crates passed on
  the code under test (`work/s118/logs/tests-1.log`).
- **D13 (04:15) UnmixDB's open half is not run.** It had no bar, the
  outcome is decided by R3 on run A, and with the invariant engine's
  539 plays the ladder misses there (0522, version 1 over 0.80..1.30;
  how many the quota-40 pass over the ladder's range would propose was
  not counted) the fallback would likely search many windows again on
  every rung; it would add cost, not decide anything.
- **D14 (04:40) Review 3, the numbers check** (Codex `gpt-6.2-sol`,
  high; no fallback): the registered verdicts reproduce (R1, R2 held on
  A, B, C; R3 failed at 75.78% by the registered charge). Corrections
  taken in 0600, 0601, 0603-0605 and the summaries: rounding (2,026.6;
  254.6; 30,177.4 and 70.0 s; B's 9,867.3 and 0.8 s), memory from the
  full runs (5.1-5.2 and 10.5-10.9 GB), the analysis timer with the
  fingerprints (11.7 s; stop estimate 73.55%, the same decision), the
  per-rung share stated as a linear model's and the stage split as an
  inference, the work with the second searches (38.5%), the file and
  cluster counts of C, the fallback's proposals described as staying
  below confidence, the 262-track saving as small and on shared CPUs,
  storage in decimal GB (4.0, 3.1, 4.6), the worst case as a
  projection. The registration (0602) is left as committed; two gaps
  against it are recorded here: the schedule's making was timed once by
  hand (0.09 s wall), since the queued timing failed on a wrong path;
  and the confidence rule it names as 240 hits in 3 windows is 200 for
  a detection without the second pass, as `compare` applied it.

## Running now (04:15)

Nothing. Every run finished (`work/s118/logs/queue.log`).
