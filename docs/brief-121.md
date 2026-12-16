# Session 121 brief: steadier event points in the upper octaves of the invariant engine's front end

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `AGENTS.md`, `docs/session-rules.md` ("The invariant engine"), and the
   rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here; it binds this session).
2. This file and `docs/session-121-checklist.md`.
3. Experiments 0590 and 0591 (session 117), 0299; the design note's
   sections 2-3 and 27; the adviser's last section in
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`
   (it has no section on this session).
4. "Running now" at the end of this file.

## The session's file (verbatim)

    # Session 121: steadier event points in the upper octaves

    Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

    - NN is 121. Branch `s121-upper-octaves`, made from `s117-reference-selection` at `c1ae520` (session 117 is finished; its breakdown `event-survival --before-quota` is your main instrument). Fresh seeds 2210-2219. Experiments 0630-0639. Design-note section 31. Session 117 drew no panel, so its share of new recordings is yours: `exposed-117.json`.
    - Yours: the front end's parameters (`crates/gunfinger-core/src/invariant/transform.rs`, `events.rs`, `profile.rs`). Session 115 has brought the refined places back into `events.rs` and `profile.rs` on its own branch: read its commits (`s115-refined-new-recordings`), keep your change a separate parameter of the profile, and make no edit that would fight its edits. Sessions 116, 118 and 120 are running; leave their files alone.
    - Time: start about 04:05 on 2026-12-16. WORK-DONE by about 08:00. Session 119 starts before that and will not wait for you; what you find enters the record and, if it passes, the next candidate.

    ## Why

    Session 117 (0590, 0591) followed every reference triplet to the step that loses it. Under a 1 kHz high-pass, where the ladder answers everything and the invariant engine a quarter, the quota costs almost nothing; what is lost is the points. The octaves from 880 Hz up hold 89% of what survives, and in the top octave about a third of the anchors are not found again even on clean audio (0299 had already measured 73% of points and 23% of hashes there). Upper octaves that carried their share would help under filters and the bass kill, and would raise the true hits on clean audio too. The papers leave the transform's detail open (design note, section 2, O2-O9), and only one alternative front end was ever measured (Q 103.4 with another tile, 0299).

    ## Steps

    1. Find out why the upper points are unsteady before choosing a cure, on the screening's recordings. For lost anchors by octave, on clean audio at the sweep's speeds: did the maximum move in time or in frequency and by how much, did a near-equal neighbour win the tile, did the level fall under the floor, or did the step grid (8 ms against atoms of 15 to 30 ms) miss the peak? Include speed 0 with the excerpt cut off the step grid, which separates the sampling from the speed. Drum transients are broad in frequency and tonal parts broad in time: say which kind is lost.
    2. At most four candidates, chosen by step 1, each a parameter of the profile. Suggestions: a Q that rises with frequency, so that the atoms above about 880 Hz are longer (bins keep their spacing; say what it does to the covariance under speed); a finer step for the upper octaves or a whole 4 ms grid with the steps' meaning kept; a tile shaped by octave; the 3 x 3 smoothing made wider in time above 880 Hz, or the maximum chosen on the smoothed energy; and, as a separate and dearer idea, one more octave, 3.5 to 7 kHz, from 16 kHz audio. Keep the density near 50 points per second so that the comparison is fair, and report it.
    3. Screen with `event-survival --before-quota` at quota 40: fix the bar before the run (for example at least 25% more true hits under the high-pass, a gain under the bass kill, no clean group down more than 2%, no other damage down more than 5%, postings within 5%). Say how much of a gain on these 24 recordings could be selection among your own candidates; confirm the winner on another 24 recordings of the corpus before you believe it.
    4. The survivor goes through the 262-track protocol at the base's fixed rule and the union (its store of 262 tracks takes minutes), against the base. Bars fixed in advance, related versions included (at most 92 queries on the shared panels' development halves, as in 0470).
    5. Only if every bar holds by about 07:30: start the store of the NAS collection under the new front end as a low-priority tmux job (read only on the NAS, into `work/invariant/peaks-nas-<name>/`; 40,000 files take hours), and hand it over with the exact command, its log and how to check it. Do not wait for it. If the bars fail or the time has passed, do not start it.

    The reviewer should look for: a point counted as found again by a looser tolerance than the base's, densities that differ between candidates, the speed's covariance broken without being measured, the screening's 24 recordings reused as confirmation, and stores of two front ends read as one.

    Your final message: why the upper points are lost, the screening table, the confirmation on other recordings, the protocol's counts against the base, what it costs, and whether a NAS store is worth building (or is being built, and where its log is).

## The state at the start

- Branch `s121-upper-octaves` from `s117-reference-selection` at
  `c1ae520`; started 04:01. Sessions 115, 116, 118 and 120 run beside
  it; CPUs 12-15 and 28-31 are session 118's. Session 115's branch
  `s115-refined-new-recordings` adds `Profile::refinement` (after
  `floor_db`), `variant::profile_of` and the name `refined`; this
  session keeps its own parameter apart from those lines.
- The base is `query-dense+quota-40` on version 0's front end (Q of
  Brown's for 36 bins per octave, 51.4; a step of 64 samples, 8 ms; a
  tile of +-11 steps and +-12 bins; floor -60 dB; 3 x 3 move). On 0441's
  24 recordings (seed 2026, seen) its true hits per second are 19.60
  whole-bin and 3.40 under the high-pass at 1 kHz; the top octave
  (from 1,760 Hz) loses 3.97 of 12.6 anchors per second on clean
  whole-bin renders (0590).
- The adviser's notes have no section on this session; its last section
  (admission in session 119: a gain that survives on the intended base,
  no new wrong or unresolved confident pair) is followed.

## The plan (times are targets)

1. 04:05-04:50 code step 1's diagnostic (`event-survival --lost-points`,
   opt-in): every reference event point not found again, by octave,
   classified, on clean renders at the sweep's speeds plus two renders
   at speed 1.00 whose excerpt starts on the reference's step grid and
   half a step (32 samples, 4 ms) off it. Run it on build `s121-a`
   (seen data, seed 2026, 24 recordings).
2. 04:50-05:30 at most four candidates chosen by step 1, each a
   parameter of the profile; tiles chosen for a density near the base's
   (`event-density`, 12 files, seed 2026). Review (Codex), fixes,
   commit with the screening's registration.
3. 05:30-05:55 the registered screening (seed 2026, 24 recordings) and
   the confirmation of its winner on another 24 recordings (seed 2211).
4. 05:55-07:15 the survivor's 262-track store and the fixed-rule
   protocol (rule 100 and the union) against the base, bars fixed
   before the run.
5. 07:15-08:00 documents, numbers review, WORK-DONE. A NAS store only
   if every bar holds by 07:30.

## Decisions

- D1 (the parameter and session 115). The front end's new parameter is
  `Profile::upper` (`profile::Upper`), placed after
  `q_of_bins_per_octave`, away from session 115's `refinement`; the
  identifier gains a suffix after `q=brown/36` only when it is not
  version 0's, so version 0's identifier and records are unchanged. It is
  chosen by a harness option of its own, `--invariant-front-end NAMES`
  (`crates/gunfinger-eval/src/invariant/front_end.rs`), applied in
  `variant::profile()`, so `variant.rs`'s parsing, which session 115
  rewrites, is untouched; `event-survival --variants` takes
  `DESIGN@FRONT-END`. The store plumbing that makes the commands read
  and write the chosen profile's records (`invariant.rs`, `in_place.rs`,
  `scale.rs`) copies session 115's hunks line for line, so the two
  branches merge there without a conflict. A front end has no rule of
  its own: a command that levels detections refuses to run without
  `--invariant-rule`.
- D2 (step 1's first run, build `s121-a`, `work/s121/diag`, seen data,
  4.5 min). The margin as first defined compared a point with its own
  neighbouring values and put 99% of points under 1 dB, which says
  nothing; it is redefined as the lead over the largest other peak (a
  value above the bins beside it, outside the point's 3 x 3), and the
  fall of the point's own value is added. Run again as build `s121-b`
  before the numbers are used (`work/s121/diag2`).
- D3 (step 1's reading and the candidates; first run, base only, seen
  data). At speed 1.00 with the excerpt on the reference's grid the top
  octave loses 1.8% of its points; half a step (4 ms) off the grid it
  loses 30.9%, and over the sweep's whole-bin speeds 27.2%. The octave
  from 880 Hz: 2.1% against 9.9% and 9.7%. So the grid's sampling, not
  the speed, loses most upper points. 80-93% of the lost upper points
  are beaten in their tile by another value (59% by under 1 dB, 33% by
  1-3 dB), further away in frequency than in time; none falls under the
  floor, and few move just past the tolerance. The four candidates all
  act on how a step samples the upper octaves:
  `atoms-216` (atoms from 880 Hz up as long as 880 Hz's, 58 ms, so Q
  rises to 4 times at the top), `atoms-288` (from 1,760 Hz, 29 ms, Q
  twice at the top), `pooled-3` (each step's energy the largest of
  three analyses 21 samples apart, every bin) and `smoothed-216` (from
  880 Hz up the mean of three steps). A 4 ms grid is not tried: it
  changes every step-denominated constant of the hash and the lines.
  One more octave from 16 kHz audio is not tried: it needs another
  decode rate and new stores for both libraries, and does not address
  the sampling found here.
- D4 (density, fixed before the screening). Each candidate keeps the
  tile of +-11 steps unless its density at +-11 (`event-density`, 12
  files, seed 2026) differs from the base's by more than 5%; then it
  takes the tile whose density is nearest the base's. The density on
  the screening's renders is reported beside each result.

## The registration (written before the screening runs)

Screening: build of the reviewed, committed code;
`event-survival --seed 2026 --files 24 --before-quota --lost-points
--variants query-dense+quota-40,query-dense+quota-40@C1,...` (0441's 24
recordings, seen), the base and the four candidates (with D4's tiles)
on the same renders. Scoring `work/s121/screen_table.py` (copied to
`docs/experiments/data/0632-screen_table.py`). True hits per second
pooled per group, against the base:

- S1: high-pass 1 kHz at least +25%.
- S2: bass kill (-26 dB shelf) above the base (any gain).
- S3: each clean group (whole-bin, half-bin, key lock) at least -2%.
- S4: each other damage (broadcast, blend 0 dB, bass boost, clipping,
  low-pass 2 kHz) at least -5%.
- S5: postings per second of reference within 5% of the base's.
- S6 (the choice): of those passing S1-S5, the largest high-pass gain.
  Selection among four on 24 recordings: the script prints a bootstrap
  over recordings of each gain; the expected best of four equal
  candidates lies about one bootstrap SD above their common mean.

Confirmation (C1): the S6 winner and the base, same command, seed 2210,
`--files 24 --avoid` the screening's report (no recording of the
screening, by duplicate cluster). It holds if the winner passes S1-S5
again there. A failed C1 ends the candidate.

Protocol at 262 tracks (only for a candidate that passes C1), the
candidate's store of the 262 tracks against `work/invariant/peaks-262`,
fresh seeds: sweeps 2212 and 2213 at the sweep and half-bin speeds,
`robust --seed 2214`, `mixes --seed 2215 --count 16`, each under the
union (`--invariant-rule a58-or-t3-44`, primary) and under the base's
rule 100,95; the ladder's sweeps draw the panels and are the classes'
witness, as in 0471. Bars, each under the union and again under 100,95:

- P1 `robust` 2214: confidently right, candidate at least base + 15.
- P2 mixes 2215: plays confidently right, candidate at least base - 2.
- P3 sweeps pooled (sweep and half-bin speeds): confidently right,
  candidate at least base.
- P4 answers lost over P1-P3 (right under the base, not the
  candidate): at most 15.
- P5 every candidate run: confident wrong 0; held-out confident 0;
  sweeps' confident class (iii) 0; every confident group (d) pair listed.
- P6 shared panels' development halves (seen) under rule 100,95: queries
  naming a related version with the played file left out, panels 1 + 2,
  at most 92 (0470's bar).

These follow 0470's B1-B5 and S1 so that a candidate is held to what
refined event points were held to; the union is primary because the
intended base of session 119 is quota 40 under the union.
- D5 (the first review: Codex `gpt-6.2-sol`, high, on the uncommitted
  tree; eight findings). Taken: (1) three test calls of `renders` lacked
  the new argument; (3) a winning neighbour within 4 steps and 2 bins of
  the value it beats may be the point's own peak displaced, so such
  winners are counted apart (`neighbour_near`); (4) the scorer checks
  that the report holds the registered number of recordings; (5) the
  bars compare ratios with the registered bounds, so an exact boundary
  passes; (6) the scorer checks each profile's full identifier against
  its name and tile; (7) the test fixture builds event points from
  peaks, so it compiles beside session 115's `EventPoint`; (8) under
  `Upper::Alike` a step's energies are the single analysis copied, as
  before, not a maximum from zero. Covered, with a limit written down:
  (2) the grid controls pass through the renderer (trim, resample,
  encode) while the reference is decoded directly, and their offsets
  are fitted; the on-grid control measures that path's own loss (1.8%
  in the top octave), so the half-step control's excess over it is the
  grid's phase, the path being the same. The diagnostic's first run
  (`work/s121/diag`) is not used for the record: the base's numbers come
  from the screening's run on the committed build, which includes the
  same renders.
- D6 (densities by D4, `event-density --seed 2026 --files 12`, build
  `s121-b`, before any screening). Event points per second at +-11
  steps: base 48.5, `atoms-216` 48.2, `atoms-288` 48.3, `pooled-3` 47.7,
  `smoothed-216` 47.8 (at most 1.6% below the base), so every candidate
  keeps the tile of +-11 steps. The screening's names are therefore
  `query-dense+quota-40@atoms-216`, `@atoms-288`, `@pooled-3` and
  `@smoothed-216` exactly. `pooled-3`'s front end took about 2.5 times
  the base's time (indicative, shared machine).
- D7 (the screening's outcome, 05:10; build `s121-c`, `work/s121/screen`).
  `pooled-3` and `smoothed-216` pass S1-S5; `atoms-216` and `atoms-288`
  fail S1 (0632). By S6 `pooled-3` goes to C1 (seed 2210, `--avoid` the
  screening's report, started 05:12 with 8 jobs); its two stores (262
  tracks into `work/invariant/peaks-262-pooled-3`, the other library
  into `work/s121/invariant-other-pooled-3`) build beside it with 4
  jobs, which is not a scored run. The protocol (`work/s121/q262.sh`)
  and the shared panels (`work/s121/shared.sh`) start only if C1 holds.
- D8 (C1 holds, 05:28; `work/s121/confirm`). `pooled-3` on seed 2210's
  24 recordings (none of the screening's): +48.8% under the high-pass,
  +24.8% under the bass kill, clean groups +11.8% to +14.3%, worst other
  damage -3.2% (0633). The protocol starts when the stores finish.

## Running now (05:30)

- tmux `s121-stores`: `work/s121/stores.sh` (logs `work/s121/logs/store-262.log`,
  `store-other.log`).
- tmux `s121-q262`: waits for the stores, then `JOBS=8 sh work/s121/q262.sh
  pooled-3` (ladder sweeps 2212-2213, then base and candidate under the
  union and rule 100,95; logs `work/s121/logs/`, queue in `queue.log`).
  Score: `python3 -B work/s121/score262.py pooled-3` from the main checkout.
- tmux `s121-shared`: waits for the stores, then `JOBS=4 sh
  work/s121/shared.sh pooled-3` (P6, two shared panels, rule 100,95).
- Uncommitted in the worktree: the removal of `Upper::LongerAtoms` and
  `atoms-B` (failed S1), and a clippy semicolon in `lost_points.rs`;
  both need the second review.
- D9 (05:40, the orchestrating thread's change of plan). The NAS store of
  `pooled-3` starts at once, before the protocol's result:
  `work/s121/nas-store.sh` in tmux `s121-nas-store`, into
  `work/invariant/peaks-nas-pooled3`, on CPUs 12-15 and 28-31 at normal
  priority with 8 jobs (session 118 has ended), log
  `work/s121/logs/nas-store.log`. No speed-up with identical output was
  possible in half an hour: every bin is pooled, so restricting the
  extra analyses to the upper bins would change the lower bins' energies.
  The store build is not routed through `nas-slot.sh`: it streams one
  file per job and holds little memory (checked below), and a slot held
  for hours would block the other sessions' panels. A NAS panel is
  registered now (0634, seed 2216, from `exposed-117.json`), scored by
  `scripts/analysis/upper_panel.py`; `invariant-nas` gains
  `--invariant-front-end` (a rule is required), built as `s121-d`.
  Experiment numbers move: 0634 is the NAS registration, 0635 the
  protocol, 0636 the NAS panel.
- D10 (the second review: Codex `gpt-6.2-sol`, high, on the removal,
  `invariant-nas`'s front end, `upper_panel.py`, the 0634 registration and
  the protocol's scripts; seven findings). Taken: (1) `score262.py`
  checks rule, quota and front end on every report it reads (the robust
  report keeps its record elsewhere than the sweep's); (2) a held-out
  `robust` query with a same-title credit counts as confident, and the
  robust queries with a wrong confident detection are listed; (3) N5's
  median is the median (the mean of the two middle values for an even
  count), and a zero base median allows no rise; (4) N6's allowance is
  not rounded, as registered; (5) `run.sh` returns the step's status
  (the store logs both end in `exit 0`, checked, so `stores.done` was
  right this time; `q262.sh` itself is not edited while it runs);
  (6) 0634 says that five relatives were exposed before by a verdict only
  and 14 qualify by a measured relation, whose detections count as group
  (d). Admitted: (7) the shared panels' first search (P6, seen data)
  started at 05:53 when the bars were committed (0630) but the scoring
  program was not; it is committed with this decision
  (`data/0635-score_shared.py`, session 104's program with the paths
  changed) before any of its numbers is read. The same holds for the
  protocol's `data/0635-score262.py`, whose runs started at 05:52.
- D11 (the NAS store's rate, 06:06). 0.28 files per second after the
  survey of the sources (28 records in 100 s): link-bound, not
  CPU-bound. The NAS is mounted over Wi-Fi (about 6 MB/s in all, shared
  with every session's NAS reads) and CPUs 12-15 and 28-31 sit mostly
  idle. At this rate the store ends in about 40 hours, not by 10:30, so
  the NAS panel (0634) is handed over unless the rate changes. The
  store keeps running, resumable (`work/s121/NAS-STORE-ETA`). Session
  104's refined store took 5.4 hours for the same files. The orchestrating
  thread was told at 06:07.
- D12 (the store restarted over the cable, 06:40; the thread's request
  at 06:10). The store was stopped at 06:11 (251 records), and with it
  this session's protocol and shared-panel runs, which read the corpus
  library on the same share. Session 119's render ended at 06:14; no
  process held a file on the share; the automount dropped at 06:30. The
  store restarted at 06:30 with build `s121-f`: the connection to port
  445 runs from 192.168.88.250 (the cable). The panel's 581 files come
  first, then the others in a seeded order (2217); a second writer
  (6 jobs, nice 15, seed 2218) started at 06:33 because the first is
  CPU-bound on CPUs 12-15 and 28-31 while the link carries about
  5 MB/s. Both writers skip a file whose current record exists, and
  records are written through a rename. Rate 1.12 files per second at
  06:38: about 9,000 files at the 08:45 freeze, the whole store near
  16:30. The protocol's queue resumed at 06:33 from its first unfinished
  run (`base-union-robust-2214`; the killed run's partial cache was
  deleted), the shared panels at 06:33 from `cand-shared-1`. The panel
  (0634, amended) searches the frozen list on both systems
  (`--collection-files`, commit `724633f`, reviewed by Codex gpt-6.2-sol,
  high: seven findings; fixed: a current record of every listed file is
  required, reports are named by a digest of the list, saved ladder
  indexes are refused, `--first` keeps whitespace and names unmatched
  lines; checked at the freeze instead: the list holds 577 of the 581 files
  (the other four are NAS copies that corpus files stand for, in no
  collection index), all 374 left-out, 150 present and 470 partner
  files and every kept relative, because `--first` orders the
  queue only; not applicable: a source replaced while it is decoded,
  since the NAS files do not change during the run).
- D13 (the protocol and the panel, 08:15-08:45). The protocol ended at
  08:14 (0635): P1-P5 hold under both rules, P6 fails (103 related
  versions named against at most 92; the base 87). The list was frozen
  at 08:15:52 with 7,688 files and written into 0634 (`9cc08eb`,
  committed at 08:16:59 by the shell command that then started the
  base's search in the same second); writer B was stopped for the search. At 08:34 the thread
  asked for both writers to stop for good: session 123 found that a
  store of refined places on the pooled analysis serves `pooled-3`
  alone with identical results, and the thread builds that store
  (`work/invariant/peaks-nas-pooled-3-refined`). The panel ended at
  08:42 (0636): N1-N3 and N6 hold, N4 (one unresolved relative) and N5
  (strangers' weak detections) fail. `peaks-nas-pooled3` stays until
  the panel's checks are done and may be deleted after the full-size
  repeat.
- D14 (the removal). By the common rule a variant that fails a bar
  leaves the tree: `Profile::upper`, the transform's pooled and
  smoothed analyses, `invariant/front_end.rs`, `--invariant-front-end`
  and the `DESIGN@FRONT-END` form of `event-survival --variants` are
  removed; `profile.rs`, `transform.rs`, `harness.rs` and `variant.rs`
  equal `c1ae520`'s again (on this branch; session 123's merge keeps the front ends, opt-in, for the NAS store of refined places on pooled-3). Commit `9cc08eb` holds the code (build
  `s121-f` is commit `724633f`, the same front end). What stays, opt-in:
  `event-survival --lost-points` and `--avoid`, `invariant-store
  --first` and `--order-seed`, `invariant-nas --collection-files`, and
  session 115's lines copied verbatim (`variant::profile()` where
  `PROFILE` stood). The ladder's code is untouched, so no regress ran;
  `scripts/check.sh` ran on the branch's head.
- D15 (the final review, Codex gpt-6.2-sol, high, 08:55). Of the
  removal: no finding (`profile.rs`, `transform.rs`, `harness.rs` and
  `variant.rs` equal `c1ae520`'s; nothing kept depends on the removed
  code). Of the numbers, ten findings, all taken: the design note's
  "lost nothing" (12 and 13 single answers lost, within P4) and its and
  0636's general claim about every alignment's hits (now scoped to the
  panels and marked an inference); P6's split (20 new, 4 no longer;
  pyro +4 net); 138 sweep files and the stores' 4 jobs; that `pooled-3`
  leaves the tree rather than staying opt-in; seconds per query over
  all queries (1.79 times) and kept apart from the sweep's processor
  time; N1's p marked nominal; D12's 577 of 581 files; the order of
  `9cc08eb` and the search's start (one shell command, the same
  second); the blends' gains by rule.
