# Session 100 brief: the invariant engine's reach beyond 8% of speed

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-100-checklist.md` (progress).
3. ADR 0026; the roadmap's "The invariant engine" and "Public DJ-mix
   datasets"; the design note `docs/research/2026-12-05-invariant-engine-design.md`
   (§3 "Matching", O11, O20, O21, O25, §5 "The option weighed");
   experiments 0299, 0303, 0306, 0332, 0401, 0402, 0421, 0422; the notes
   "Session 96" to "Session 99".
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 100 of Gunfinger: how far the invariant engine's hashes reach beyond 8% of speed, and a search that uses that reach. It is the fifth session of tonight's run of the invariant-engine work (ADR 0026).

Where the work stands (roadmap, "The invariant engine" and "Public DJ-mix datasets"; notes "Session 96" to "Session 99"): the invariant engine looks each hash up once, whatever the speed, but its search then fits lines only at the ladder's 41 speeds, 0.92 to 1.08, so it finds nothing outside them. This is the design's own ground: the ladder engine pays one lookup per rung, so a wider range costs it in proportion, while hashes that a change of speed leaves alike should cost little more. Nobody has measured it here. On UnmixDB's open half (session 97, 0401-0402) 208 whole plays run more than 8% from native speed (the labels' speeds span 0.45 to 2.10); our version 0 finds 14 of them, and Panako 2.1, the authors' software, 40-42, most of them inside its documented factor range of 0.8 to 1.2 (session 99, 0421-0422). Version 1 (`query-dense`) is the default profile; session 98 recommended a reference quota of 40 (`--invariant-variant query-dense+quota-40`, rules of 100 hits at 262 tracks and 128 at NAS scale; 0410-0413), opt-in, the user's decision to adopt.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Another session (101, partner selection and finer frequency for the same engine) runs at the same time in its own git worktree, on branch `s101-partners`, and uses the processor and memory too: your timings are indicative only, so say so wherever you print one, and where a cost matters compare runs made under the same load, one after the other. Leave alone its worktree, its branch, `work/s101/` and every tmux session whose name starts with `s101-`. It changes how triplets are formed and how event points are stored; you change the search. Keep your changes out of the event points, the hash and the index format unless this prompt asks for it, so that the two merge cleanly.

Time box: started about 05:10 on 2026-12-06. Aim to finish everything by about 07:45. The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress. Start long runs early and write while they run.

Environment (check each; session 98's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Master at `06dc3f0` (session 98's work, and session 99's documents and scoring script merged by the orchestrating thread; no crate changed in that merge, so the code is that of `work/bin/s98-final/`), clean. Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 101 takes the same lock). `scripts/check.sh` takes 13 to 19 minutes on an idle machine, longer tonight.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/` (40,666 records), never rewritten. UnmixDB's open half: session 97's stores, truth and lists under `work/s97/` (its notes and `docs/research/2026-12-06-unmixdb-reproduction.md` give the commands; `gunfinger-eval external-mixes` scores it). The open half has been seen by both engines: runs on it are labelled as such. Its kept half (sets 123, 230 and 275) stays zipped and unsearched.
- Fresh sweep seeds are 2037 and up. New panel files stay out of `docs/panels/` (`regress --strict` digests that directory): keep them under `work/s100/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s100-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone apart from what the repository's experiments say. Engine code comes from papers and our own code only (ADR 0026): the two papers in `work/papers/` say how the authors derive a time factor and a frequency factor from a match, and what range they claim.

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, the roadmap's "The invariant engine", the design note (the search, the lines, the candidates on tying pitch to speed), the two papers' sections on matching and on the range of speeds, experiments 0299-0303, 0306, 0332, 0401-0402, 0421-0422, the notes "Session 96" to "Session 99".
2. Write `docs/brief-100.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-100-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0430-0439.
3. The start regressions follow docs/session-rules.md (skipped when the start build is byte-identical to `s98-final`; record the digests).

Steps:

1. The reach of the hashes, with no search (`event-survival` or its like, on the 262-track collection's recordings): true hits per second, as a share of the hits at native speed, at speeds from 0.70 to 1.40 in steps you choose (finer near 1), for pitch and tempo moving together (a turntable; resampling) and for tempo alone (time stretching, key lock), for version 1 and for the quota of 40. Say what bounds the reach in each direction and which part of the fingerprint sets it (the band's edges, the box in which partners are sought, the quantised ratios, the near-exact lookup), with counts. This step needs no code beyond a wider list of speeds; write its experiment before step 2's runs.

2. The search over a wider range, as an option of the search that is off by default (with it off, every output is byte-identical): the range in which lines are fitted, chosen by the run. How the candidate speeds come about is yours to design from the papers and our own code: more slopes on a grid, or the factor each hit implies through the interval its posting stores, gathered per asset; say what you chose and why, and what the papers do. The acceptance rules and the chains do not change. Also, a small fix on the way: the test `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records` depends on the length of the checkout's path (an error message wraps at 80 columns; sessions 92 and 99 met it in worktrees): make it independent of the path. Tests. Review before the commit (below).

3. The registration, in the brief and committed before any scored run with the wider range. With numbers, at least:
   - inside 0.92 to 1.08 nothing is lost: on the sweeps already seen at 262 tracks and at NAS scale, the same right answers and no new confident detection of another recording, for the profile you test;
   - the null does not rise: the strongest detection of a recording with no known relation (session 96's classes, unchanged), per query, with the wider range against without, at NAS scale;
   - outside it, on a fresh sweep rendered at speeds beyond 8% in both directions (seed 2037; the speeds fixed before rendering, out to where step 1 says hashes survive), how many queries must be right for the option to count as working, and no wrong answer;
   - the cost: search time with the wider range against without, under the same load, and what the ladder engine would pay for the same range (measured if the harness can run a wider ladder without a change to the ladder engine, otherwise computed from its lookups per rung and labelled as computed).
   Fix the range the option is tested at (one range, or two) before the runs. Test on version 1 (the default) and on the quota of 40, each under its own rule.

4. The runs, once each, at 262 tracks and at NAS scale; then UnmixDB's open half with the option (seen data, labelled): the 208 plays beyond 8%, the plays within 8% (none lost), wrong entries, beside the numbers of 0401 and 0421 for the ladder, version 0 and Panako. Then the outcome by the registration: an option that meets its bars stays, opt-in, with what making it the default would need; one that fails is reported and leaves the tree (reviewed), with what the failure shows.

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the reach without search; the registration; the sweeps inside and outside the old range at both sizes, with the null and the cost; UnmixDB; the outcome.

6. Documents and wrap-up: the roadmap's "The invariant engine" item and active queue item 12; the design note; `AGENTS.md` if the module map changes; a "Session 100" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s100-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; `docs/pair-verdicts.txt` and the stores unchanged; `git status` clean. Commit. Your final message: the reach by speed, what you built, each bar with its number and whether it held, the cost beside the ladder's, UnmixDB's table, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-100.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in how candidate speeds are formed and lines fitted outside the old range, for any path by which an output could change with the option off, for anything that touches the ladder engine, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 stay reproducible by name; the default profile, its range and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s100-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half. Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Scratch data goes under `work/s100/`; delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## The state at the start (05:05)

- Master `06dc3f0`, clean. Toolchain 1.98.0, FFmpeg 9.0.2. Load near
  idle at 05:02 (session 101 starting).
- The start build `work/bin/s100-start/` is byte-identical to
  `s98-final`: `gunfinger` `e0091d25d912...`, `gunfinger-eval`
  `34b6d9958bda...`. No crate changed between `8f63147` and `06dc3f0`.
  By `docs/session-rules.md` the start regressions are skipped. The
  store listings and `docs/pair-verdicts.txt` digest as at session 98's
  end (`work/s100/digests-start.txt` equals `work/s98/digests-end.txt`).
- What the code does now: `invariant::search_with` takes the ladder's
  41 speeds (`speed::ladder()`, 0.92 + k 0.004) as slopes and, per asset
  and window, tries every one (`invariant/lines.rs`, `best_alignment`).
  A hit already carries its own time factor: the reference's `t3 - t1`
  (8 bits in the posting) over the query's; `alignment_among` admits a
  hit at a slope only when the two spans agree within 2 steps. The
  lookup reads the same postings whatever the slopes, so a wider range
  changes only the line fitting. The chains have no speed bound (their
  link tolerance is 4 frames + 0.4% of the time between lines).
- The harness can run the ladder on a wider ladder without a change to
  the ladder engine: the global `--extra-rungs K` adds K rungs at each
  end of both ladders (0.4% apart; `speed::ladder_with_extra_rungs`).
- What the papers do (read in full for this session). Six & Leman 2014,
  §2.6 step 6: each match gives a time factor `(t3 - t1)/(t3' - t1')`
  and an offset from it; matches are aligned when `f1' - f1` and the
  offset are constant; the pitch factor follows from `f1' - f1`. §3: the
  evaluation varies speed by -16% to +16% in steps of 2%, and "the
  performance decreases severely above eight percent" of time-scale
  modification; §4 names the time parameters of the hash as the reason
  and redesigning them as the remedy, at a cost in discrimination.
  Six 2021, §2: a linear regression of the time difference from the
  first matches to the last, with a small margin, accepts linear
  time-stretching and speed changes; figure 2 shows queries modified by
  84% to 116%. Neither paper states a search range; the 0.8-1.2 factor
  range of session 99 is the software's documented configuration, not
  the papers'.

## The plan (05:10)

| Time | Work |
|---|---|
| 05:10-05:25 | Brief, checklist, CLAUDE.md; commit |
| 05:25-05:45 | Step 1's code: a wider list of speeds for `event-survival`; build `s100-a`; run (about 5 min); then 0430 |
| 05:45-06:20 | Step 2's code and tests (the search option, the sweep's wide speeds, the path-length test); review (Codex); fixes; commit; build `s100-b` |
| 06:20-06:30 | Registration (0431), committed before any scored run |
| 06:30-07:15 | Runs: 262 inside and outside (seed 2037), NAS inside and outside, cost (A B B A), UnmixDB |
| 07:15-07:45 | Experiments 0432-0434, documents, final checks (`check.sh`, both `regress --strict`, identity), numbers check, commit |

## Decisions

- **D1 (05:05): start regressions skipped.** The start build is
  byte-identical to `s98-final` and the store digests are unchanged
  (above).

- **D2 (05:08): step 1's code and run.** `event-survival --speeds wide`
  plays `WIDE_SPEEDS` (0.70, 0.75, 0.80, 0.84, 0.88, 0.90-1.10 two
  points apart, 1.12, 1.16, 1.20, 1.25, 1.30, 1.35, 1.40) on a turntable
  and under key lock; with the sweep's speeds the draw is unchanged
  (`source_needed` keeps 1.1 excerpt lengths; 1.42 for the wide list).
  Run on the working tree's build `s100-a` (seed 2026, 24 files,
  `--variants query-dense,query-dense+quota-40`; `work/s100/reach.sh`,
  log `work/s100/logs/reach-survival.log`). It is a measurement, not a
  scored run; if the review changes `survival.rs`, it runs again.

- **D3 (05:15): how the candidate speeds come about.** A grid of slopes
  over the run's range, pruned per asset and window by each hit's own
  time factor. The grid is the ladder's (0.4% apart, generated as
  `speed::ladder_with_extra_rungs` generates it, so that its speeds
  within 0.92-1.08 are the ladder's bit for bit), cut to the range
  (`invariant::SpeedRange::Wider`). Each hit's posting stores the
  triplet's span `t3 - t1`, so the hit implies a time factor
  (reference span over query span, as Six & Leman 2014 §2.6 step 6
  derive it), read to a step at each end; `alignment_among` already
  admits a hit at a slope only when the spans agree within 2 steps.
  Per group, `lines::admitted_slopes` counts for each slope of the
  grid the hits whose spans agree with it (the same predicate,
  `spans_agree`) and the group is tried only at slopes that 3 hits or
  more admit (`Fit::AdmittedSlopes`). A slope fewer admit cannot hold
  a line of 3 hits, and the order of the slopes kept is the grid's, so
  the lines are exactly those of trying every slope of the grid (a
  test checks it on random hits, and the range 0.92..1.08 with the
  pruning gives version 1's detections). Why not each hit's factor
  alone: read to a step on spans of about 85 steps it is good to 1-2%
  (design note §5, "The option weighed"), several rungs; it selects
  slopes but cannot fit them. Why not a regression (Six 2021): one
  chance hit pulls it, as version 0's design note said. The
  acceptance rule, the 3-hit floor, the tolerances, the chains and the
  default path (`SpeedRange::Ladder`, every one of the 41 slopes tried,
  `Fit::EverySlope`) do not change. The papers state no search range:
  2014 evaluates -16% to +16% and reports a severe drop past 8% of
  time-scale change; 2021's figure 2 shows 84% to 116%.
- **D4 (05:16): the harness.** A global `--invariant-speeds
  SLOWEST..FASTEST` (with `--engine invariant` or `invariant-nas`)
  chooses the range for every invariant search of the process
  (`invariant::variant::search_options`), adds `speeds=... fit=admitted`
  to the design text and puts reports under `speeds-<SLOWEST>-<FASTEST>/`
  below the profile's directory; `invariant-nas` records it in its
  `search` field only when set. `sweep --speeds wide|wide-key-lock`
  (and `invariant-nas sweep --speeds`) play `WIDE_SPEEDS_PERCENT`
  (-20, -15, -10, +10, +15, +20, +25, +30%). `in_place` (robust,
  mixes, shared, external-mixes) searches with the chosen options too.
- **D5 (05:17): the path-length test.** It now checks the error's
  message (`error.to_string()`, the outermost context) instead of
  miette's rendered report, which wraps at 80 columns.

- **D6 (05:25): the review (Codex `gpt-6.2-sol`, high) and the
  fixes.** Six findings; the pruning found exact (interval, bounds, tie
  order, `PitchRule::Tied`, repeated pruning), no change with the option
  off, the ladder untouched. Taken: (1, 2, 4) a range is now a
  `SpeedGrid` built by `SpeedGrid::new`, which refuses speeds outside
  0.5-2.0, the wrong order and a range holding none of the grid's
  speeds, and selects the grid's rungs by their nominal values (a
  margin of 1e-9 rung for the division only), so `0.801..0.803` is
  refused and `0.9200000005..0.924` holds 0.924 alone; (3) a group with
  fewer than 3 hits left skips the slope count; (6) a test of a tie
  among slopes and a second line. Declined: (5) range metadata inside
  `external-mixes` reports. The reports of a range already sit in their
  own directory (`speeds-.../`), as a variant's do, and the in-place
  reports record neither the variant nor the design text today; adding
  a field for one option alone would make them unlike the rest. The
  survival code did not change, so 0430 stands on `s100-a`. Build
  `s100-b` (`gunfinger` `028097a1cf65...`, `gunfinger-eval`
  `7bf6d413ed49...`) runs every scored run.

## The registration (05:30, before any scored run with the wider range)

Written after step 1 (0430) and the review, committed before the runs.
The bars do not move after a run.

**The range: one, 0.80..1.30** (`--invariant-speeds 0.80..1.30`: the
grid's 126 speeds from 0.800 to 1.300). Why: 0430 gives a fifth or more
of the native hits there for both playbacks and both profiles (0.18-0.26
at the ends), about 63-105 aligned hits for a median right answer
against a rule of 50; beyond it the share falls under 0.15 (0.75, 1.35).
It covers Panako's documented 0.8-1.2.

**Profiles and rules**, each under its own rule, levelled from each
detection's hits and windows (3 windows): version 1 (`query-dense`, the
default) at 50 hits everywhere; quota 40 (`query-dense+quota-40`) at 100
hits at 262 tracks and on UnmixDB, 128 at NAS scale (0413). "Right": a
confident detection of the query's cluster, or a same-title credit;
"another recording": any other confident detection. "Without": the
reports already made with the same code (version 1: `work/s96/p-v1`,
`work/s96/nas`, `work/s98/fresh`; quota 40: `work/s98/p-quota-40`,
`work/s98/nas`, `work/s98/fresh`), checked by the final identity runs;
where none exists, run here with `s100-b` without the option.

**R1, inside 0.92-1.08 nothing is lost** (seen sweeps). At 262 tracks:
seeds 2026-2029 (sweep speeds) and seed 2026 at half-bin speeds and
under key lock (2,160 queries, 79-84 recordings per seed). At NAS
scale: seeds 2031 and 2035 (1,440 queries). For each profile and size:
(a) every indexed query answered right without the option is answered
right with it; (b) no confident detection of another recording appears
with the option that is not confident without it, on indexed or
held-out queries.

**R2, the null does not rise** (NAS scale, seeds 2031 and 2035, both
profiles; session 96's classes unchanged, `work/s96/classes.py`, with
the ladder's NAS reports of the same seeds as witnesses). Per query,
the strongest class (iii) detection (no known relation) with the option
against without: (N1) no class (iii) detection confident with the
option; (N2) the strongest class (iii) detection over both seeds' queries
with the option is at most 1.10 times the strongest without (rounded
up); (N3) over the queries, the median of the per-query difference
(with minus without) is at most 1 hit and its 99th percentile at most
10 hits.

**R3, outside 0.92-1.08 the option works** (fresh seed 2037, panel
drawn into `work/s100/panels/`; 60 indexed and 20 held-out excerpts of
30 s; speeds fixed in the code before rendering: -20, -15, -10, +10,
+15, +20, +25, +30% on a turntable, `--speeds wide`, and the same tempos
under key lock, `--speeds wide-key-lock`; 640 queries per playback), at
262 tracks and at NAS scale, each profile under its rule: (O1) no wrong
answer: at 262 tracks no confident detection of another recording, on
indexed or held-out queries; at NAS scale no confident class (iii)
detection, and every confident detection of another recording named
with its class; (O2) at least 240 of the 480 indexed queries right, for
each playback; (O3) at 0.90 and 1.10, at least 54 of 60 indexed queries
right, for each playback. Expected from 0430, not a bar: 70-85% right
over the eight speeds, the fewest at 0.80 and 1.30. Beside it, version
1 without the option on the same queries.

**R4, the cost.** Search time per 30 s query on one thread, with the
option against without, back to back under the same load: at 262 tracks
`query-cost --seed 2026 --queries 10` (90 queries), order A B B A, both
profiles; at NAS scale `invariant-nas cost --seed 2031`, A B B A for
version 1 and A B for quota 40. (C1) at NAS scale the mean search time
with the option is at most 1.5 times without, for each profile. The
ladder: `query-cost` with both ladders at `--extra-rungs 55` (0.70-1.30,
the harness's extra rungs are symmetric) against 0, A B at 262 tracks
(measured), and for exactly 0.80-1.30 computed from the measured cost
per rung (126 rungs per ladder against 41; labelled as computed). Times
are indicative: session 101 shares the machine.

**R5, UnmixDB's open half** (seen by both engines; labelled as such):
`external-mixes` with the option for version 1 (rule 50) and for quota
40 (rule 100), and quota 40 without it (0401 ran version 1 without).
(U1) every whole play within 8% of native speed found without the option
is found with it, per profile; (U2) no confident wrong entry. Reported
beside 0401 and 0421: the 208 plays past 8%, by speed band, and the
plays within 8%.

**Outcome.** For each profile, the option meets its registration when
R1 (a, b), R2 (N1-N3), R3 (O1-O3 at both sizes), R4 (C1) and R5 (U1,
U2) hold; it then stays, opt-in, with what making it the default would
need. If it fails for both profiles, it leaves the tree (reviewed),
with what the failure shows.

**The runs** (build `s100-b`), in this order: 262 tracks (R1, R3 with
the ladder at extra rungs, R4's 262 cost), NAS scale (R1 and R2 on 2031
and 2035; R3 on 2037; R4), UnmixDB (R5). Scripts `work/s100/q262.sh`,
`qnas.sh`, `qunmix.sh`, logs `work/s100/logs/`.

- **D7 (05:52): a cut for the time box.** The NAS queue ran at about 9
  minutes per sweep of version 1 beside session 101 and the 262 queue,
  so as written it would end near 08:05. Version 1 without the option on
  seed 2037 at NAS scale (both playbacks, "beside it" in R3, not a bar)
  is cut: its logs were written as skipped so that `run` passes over
  them. At 262 tracks the same queries without the option found 0 of
  960. If the queue still runs late, the NAS cost's repeats (B2, A2)
  are cut next, leaving A B for each profile.

- **D8 (06:15): the NAS cost's repeats cut, the final checks started
  early.** The q40 NAS sweeps run at about 15 minutes each, so the NAS
  cost keeps A B for each profile (B2, A2 of version 1 logged as
  skipped, as D7 allowed). No code changed after the review, so
  `s100-final` is `s100-b` byte for byte; `work/s100/final.sh`
  (`tmux` `s100-final`) runs the 262-track regression, the identity runs
  and `scripts/check.sh` beside the NAS queue, then the NAS regression
  and the NAS identity run after it. Both regressions take the shared
  lock.

- **D9 (06:16): the NAS regression started early** in its own `tmux`
  session (`work/s100/regress-nas.sh`, the same log name, under the
  shared lock), beside the NAS queue; `final.sh` passes over it.
- **D10 (06:25): quota 40 fails R1(b) at NAS scale** (seed 2031): with
  the option, The Nine's Evol Intent VIP (class ii, verdict `different`)
  reaches 128 hits on The Nine at -8%, exactly the NAS rule, against
  118 without. The VIP's line runs 0.4% slower than the query's on
  every speed of that query (-8.39% at -8%), so at -8% it lies past the
  ladder's end and only the wider grid reaches it; on the same query it
  is confident at the other eight speeds with and without the option.
  The bar is as registered and is reported as failed; the remaining
  runs go on as registered.
- **D11 (07:00): the numbers check** (Codex `gpt-6.2-sol`, high,
  read only) compared experiments 0430-0435, the notes, the roadmap,
  the decisions queue and the status entry with the saved reports. The
  registered results R1-R3 and UnmixDB's counts reproduced. Corrected:
  the ladder's key-lock counts per speed in 0432 (the total, 386, was
  right); shares in 0430 (0.27 or more from 0.84 to 1.25, 0.18 or more
  over 0.80-1.30, so "a fifth or more" became "0.18 or more"); the
  352-hit median is version 0's under key lock (63-92 hits at the
  ends); seed 2035 holds 80 recordings; quota 40's strongest class
  (iii) on seed 2037 is 34 hits; the VIP of D10 is also found without
  the option, at -8.37% with 118 hits, so the text no longer says only
  the wider grid reaches it; the ladder's cost over exactly 0.80-1.30 is
  given from the measured cost per rung; claims of causes that a run
  does not isolate were weakened. The registration above stays as
  committed; two of its descriptive figures were wrong, which changes
  no bar: the 262-track R1 runs hold 4,080 queries per profile (not
  2,160) of 76-79 recordings per seed, and key lock keeps 0.18 and 0.21
  at 0.75 and 1.35.
- **D12 (07:35): the NAS cost.** One A B pair per profile (D8), one
  thread, 90 queries of seed 2031: version 1 2.06 s without the option,
  2.97 s with it (1.44 times, C1 holds against 1.5); quota 40 4.19 s and
  7.97 s (1.90 times, C1 fails). Quota 40 thus fails two bars (R1(b),
  C1). Times are indicative: the machine was shared.

## Running now

- Nothing (07:45): every `s100-` run has ended and its `tmux` session
  is closed. Logs stay in `work/s100/logs/`.
