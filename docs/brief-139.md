# Session 139 brief: the shifted windows at less than a second search

Written on 2026-12-19, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md`.
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`
   (not copied here).
3. This file and `docs/session-139-checklist.md` (progress).
4. ADR 0027 and experiments 0780-0783 (session 136).
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 139 (product): the shifted windows at less than a second search

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session.

- NN is 139. Branch `s139-shifted-windows-cost`, made from `base-2026-12-19`, which holds session 136's `identify --shifted-windows` (ADR 0027, proposed; experiments 0780-0783; notes "Session 136"). Experiments 0810-0819. Add your documents to CLAUDE.md's item 10.
- Yours: `crates/gunfinger-core/src/search.rs` and `search/`, `crates/gunfinger/`, ADR 0027's "Cost" section. Session 137 works in `crates/gunfinger-eval` and `scripts/analysis/`; keep edits there to what your checks need.
- CPU: 4 threads until 00:15, then 8, for builds, tests and runs together. One NAS slot. Time: start about 22:45; WORK-DONE by about 01:45.

#### Why

`identify --shifted-windows` finds short plays the fixed windows miss (776 of 900 generated plays of 15 to 25 s against 636; 0781) and costs a second search of the whole recording: 2.0 times the search time at the collection's size, 28-32 s more per hour of mix (0782). Both searches analyse the same audio and look up the same hashes; only the windows that group the hits differ. ADR 0027's "Cost" names the saving and left it out of the smallest version. If the user turns the option on for every mix, this cost is what they pay each time.

#### Steps

1. Read the search's first and second pass and write into your brief, before any code, where the two grids' work is the same (spectrogram per rung and block, peaks, lookups) and where it differs (windows, lines, chains, the second pass's spans), with a measured share of the search time for each part on one development mix, so the possible saving is known before it is attempted.
2. Share what is the same. The bar is exact: with the option on, every report is byte-identical to the base's with the option on (the three development mixes at 262 tracks and at the collection's size; 0712's panel through `--ladder-grid-shifted` as `work/s136/panel.sh` ran it, if its renders can be made again within your time, else a registered subset of it); with the option off, byte-identical to the base's with the option off. No threshold, window length or merge rule changes.
3. Measure: search time and peak memory, off, on before and on after, alternating runs with a fixed `--jobs`, CPU seconds beside wall time (the machine is shared tonight, so say what else ran). Report the ratio on to off.
4. Stop rule: if the measured share that can be shared is under about 15% of the second search, or sharing needs a restructuring that risks the default path, do not force it. Record the measurement, leave the code as it was, and say what a later attempt would need. A measured "not worth it" is a result.
5. If step 2 succeeded with time left: `gunfinger-eval regress listening-2026-12-15-linux --strict` and, through the slot script, `listening-2026-12-15-linux-nas --strict`, under the lock; the option's text in `--help`, the man page and the README checked against what it now costs; ADR 0027's "Cost" rewritten with the numbers.

The reviewer should look for: any difference in output with the option off or on, a merge rule changed on the way, hits of the two grids added, state shared between the grids that one of them mutates, and timings taken without alternation.

Your final message: where the time goes, what is shared now, the ratio before and after, the identity checks, and whether you recommend the option as it stands.

## State at the start

- Branch `s139-shifted-windows-cost` at `ce14e84` (`base-2026-12-19`:
  master with `s136-product-second-grid` merged in). `git status` clean.
- Start build: `work/bin/s139-start/` (built from `ce14e84` in this
  worktree's `target/`).
- 22:42 at the start. CPU: 4 threads until 00:15, then 8; one NAS slot.
- No `perf` or `valgrind` on the machine: the stage shares are measured
  with a scratch build that counts each stage's time (not committed).

## Step 1: where the two grids' work is the same, measured before any code

**Measurement.** A scratch build of `ce14e84` with time counters per
stage (`work/s139/probe.patch` and `probe2.patch`, never committed;
each counter sums `Instant` intervals over the worker threads, so its
seconds are thread seconds) identified Stakka (56:09) with `--jobs 4`,
off and on, at 262 tracks and at NAS scale (`--store-only`, 40,666
records; saved indexes in `work/s139/cache`). Logs
`work/s139/logs/probe*.log`. The machine was shared with tonight's other
sessions, so the seconds are indicative; the shares agree between runs.

| Stage, one grid (thread s) | 262 tracks | NAS scale |
|---|--:|--:|
| STFT and peaks per rung and block (`Query::points_near`) | 41.2 (89%) | 40.6 (19%) |
| Hashing and looking up (`for_each_pair`, `scanned_postings`) | 0.9 (2%) | 1.2 (0.5%) |
| Lines per window (`WindowHits::lines`) | 2.1 (5%) | 163.1 (77%) |
| of which (second run, counters in the loop: lines 2.3 and 182) taking the hits off the lists / grouping by asset / the rest | 0.6 / 0.9 / 0.8 | 25.5 / 93.5 / 63 |
| Chains and the first suppression | 0.0 | 0.1 |
| Second pass (`refine`; its own STFT 1.9 and 6.0) | 2.0 (4%) | 7.3 (3%) |
| Search, wall (4 jobs) | 11.6 s | 53.3 s |

At NAS scale one window of one rung holds about 1.8 million hits
(24.8 billion in the search); taking them off the lists and grouping
them by asset is about half of the search.
With the option on, the search took 22.9 s and 115.9 s (2.0 and 2.2
times).

**The same on both grids.** The STFT frames, peaks, pair hashes and
posting lists of every rung are identical: the grid moves only the edges
of the windows that group the hits (ADR 0027). These stages are 91% of
a grid's work at 262 tracks and 20% at NAS scale.

**Different.** Which hits a window holds, so `WindowHits::lines`
(taking, grouping, the pre-filter, the clusters); the lines' merge per
block (`distinct`), chains and the first suppression; the second pass,
whose candidates follow each grid's chains (their fitted speed and span
differ), 3-4%; the merge of the two lists (negligible).

**Choice (A).** One first pass for both grids: each block and rung is
analysed once over the frames both grids' windows need (half a window
more at the block's start, about 4% of a block), each pair hash looked
up once, and its postings kept for each grid's window in that grid's own
`WindowHits`, whose lines are made exactly as now. Chains, the second
pass and suppression then run per grid as before, and `merged_grids`
is unchanged. Expected: at 262 tracks the second grid costs about a
tenth of a search, at NAS scale about four fifths (above the stop rule's
15%: the shareable part is 20% of the second search there).

**Not chosen tonight (B).** At NAS scale the rest of the saving is in
grouping the hits: each grid groups every hit of every window again. Kept
by the intersections of the two grids' windows (5 s each), the hits
would be grouped once and each grid's window would read the two
intersections it spans (in lookup order, so in the same order as now);
the pre-filter and the clusters stay per grid. That would share another
119 of the 163 thread seconds, but it changes the inner loop of the
search into a new structure (grouped hits kept across windows for every
part of the assets), more than tonight's time allows with its review
and identity checks. The design note is written here for a later
session.

## Plan with times

- 23:00-23:45 code A, tests; 23:45-00:15 review (Codex `gpt-6.2-sol`,
  high), fixes, commit, build `s139-a`.
- 00:15-01:00 identity checks (dev mixes off and on, 262 and NAS; 0712's
  panel subset), timing runs in alternation, 8 threads after 00:15.
- 01:00-01:45 regressions under the lock, ADR's "Cost", experiments,
  notes, numbers review, WORK-DONE.

## Decisions and review

- D1 (23:00): choice A as above, written with a const number of grids
  (`lines::on_ladder::<GRIDS>`, `Search::first_passes`), so that the
  default search is the same code with one grid and the two grids'
  results are destructured without a fallback.
- D2: the harness's `--ladder-grid-shifted` runs two separate searches
  (`matching.rs::search_on_second_grid`), so it does not exercise the
  shared pass. The identity check on 0712's panel therefore goes through
  the product's path: `gunfinger identify --shifted-windows --store-only`
  on a registered subset of the panel's renders (below), start build
  against the new build, JSON byte for byte. The full store is indexed
  (the panel's absent arm is not left out), which is irrelevant to an
  identity check and is said so.
- Review (Codex `gpt-6.2-sol`, high) of the code: no output or merge
  defect found; the wider point range, the block count, the per-grid
  window state, `Phases` and the key-locked cache were argued sound.
  Taken: the line test now includes adjacent key-locked rungs of one
  hop (the shared analysis cache); the end-to-end test indexes the brief
  and the long play in different files, so the brief play's second-grid
  detection must survive the merge; `on_grid`'s comment says why it
  exists. Not changed: with the option on, progress now counts the one
  shared first pass (0-100%) and then both second passes run (3-4% of
  the time), where before it counted two first passes (0-50%, 50-100%).
- Pre-review check during development (seen): the three development
  mixes at 262 tracks, off and on, start build against the pre-review
  build: 6 of 6 JSON reports byte-identical (`work/s139/pre262/`).

## Registration of the checks and timings (before any of them runs)

Builds: `s139-start` (`ce14e84`, the base) and `s139-a` (`38a7a7f`, the
shared first pass). Every comparison is the start build against
`s139-a` on the same inputs and settings; the bar is byte identity of
standard output (or of each saved report), no tolerance.

- I1, 262 tracks: the three development mixes, `identify -f json`,
  `-f tracklist`, `-f human`, off and on (18 pairs of files).
- I2, NAS scale (`--config nas-dnb.toml --store-only`, saved index in
  `work/s139/cache`): the three development mixes, `-f json`, off and on
  (6 pairs; Stakka's come from the timing runs T2).
- I3, brief plays at NAS scale: of session 129's registered panel (seed
  2291, 300 excerpts in 7 conditions, rendered again by
  `work/s139/render.sh` as session 136 rendered them), the queries of
  every excerpt whose number is a multiple of 4 in all 7 conditions (525)
  and the 146 queries in which session 136's grid file
  (`work/s136/panel/lines/ladder-grid.jsonl`) lists a second-grid
  addition (100 of them not already in the first set): 625 queries,
  `identify --shifted-windows --store-only --save-dir`, one call per
  condition, both builds. Then, if time allows, the same 625 off.
- I4: `regress listening-2026-12-15-linux --strict` and
  `listening-2026-12-15-linux-nas --strict` with `s139-a` (the harness
  searches one grid), under `work/regress.lock`.
- T1, 262 tracks, and T2, NAS scale: Stakka, `--jobs 4`, `--verbose -f
  json`, in the order start off, start on, a on, a off, a off, a on,
  start on, start off. Measured: search time (the time `--verbose`
  reports less decoding), user plus system CPU seconds and peak memory
  (`/usr/bin/time -v`). Reported: the mean ratio on to off per build,
  and what else ran on the machine. No bar: the result is the measured
  ratio.
- Stop rule as the session file states it; already passed on the step
  1 measurement (20% of the second search shareable at NAS scale).

- D3 (23:48): I3's first start failed at once (`-f json` refuses several
  recordings in one call); it now prints tracklists to its log while
  `--save-dir` keeps each JSON report, which is what I3 compares. The
  failure released the waiting regression early: `regress-262` started
  at 23:48 with 8 jobs, before 00:15, and was stopped after about a
  minute; its log is in `work/s139/logs/failed/`, nothing of it is used,
  and the regressions now take 4 or 8 jobs by the clock.
- Results so far: I1 18 of 18 files identical; I2 and T2 10 of 10
  reports identical (both builds, all runs of a setting). T1 and T2 in
  0812.

## Running now

- Done: renders (23:05-23:11), `checks.sh` (I1, T1, T2, I2; 23:11-23:48).
- 23:49 `work/s139/i3.sh` (tmux `s139-i3`), then `work/s139/regress.sh`
  (tmux `s139-regress`), then `work/s139/t3.sh` (tmux `s139-t3`). Logs
  in `work/s139/logs/` (`queue.log` lists starts and ends); comparisons
  by `work/s139/compare.sh`, timings by `work/s139/timing.py`.

## Registration added after T2 (before T3 runs)

- T2 gave the new build 2.7% more search time than the start build with
  the option off (means of two runs each, 58.1 s against 56.6 s), while
  the machine's load rose during the sequence. T3, to tell the two
  apart: the option off only, Stakka at NAS scale, `--jobs 4`, start a a
  start start a a start (`work/s139/t3.sh`, after the regressions).
  Reported as measured, beside the load; no bar.

## Registration added at 00:05 (T4 replaces T3, before either runs)

- The orchestrating thread freed the machine at 00:05 (10 threads for
  this session from then, one NAS slot, the end time unchanged) and
  asked for the final before/after ratio again in one alternating
  series under the new load. T1 and T2 (23:22-23:37) ran under the
  earlier load (other sessions and desktop use, load average 10-15);
  they stay in 0812 and are labelled so.
- T4, after I3 and before the regressions (`work/s139/t4.sh`): Stakka
  at 262 tracks, then at NAS scale, `--jobs 4`, start off, start on, a
  on, a off, a off, a on, start on, start off; the same measures as T1
  and T2 (`work/s139/timing.py t4`). It also answers T3's question (the
  two builds off, alternated), so T3 is not run. T4's ratios are the
  final ones; no bar.
- The regressions (I4) now wait for T4 and take 8 jobs.

## Registration added at 01:11 (T5, before it runs)

- In T1, T2 and T4 the new build used 1-6% more CPU than the start
  build with the option off, though both builds' off runs sit
  symmetrically in each series. T5: the option off only, Stakka at 262
  tracks, `--jobs 2` (beside the NAS regression's 8), start a a start
  three times (`work/s139/t5.sh`), the same measures. No bar; reported
  as measured.
- T4 ran under a load average of 35-42 on 32 hardware threads (the
  freed machine taken up by other sessions); its NAS-scale series
  drifted (start off 102.1 s first, 85.4 s last) by more than the
  saving it was to measure.
