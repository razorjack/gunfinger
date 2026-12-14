# Session 107 brief: the two engines together

Written on 2026-12-14, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-107-checklist.md` (progress).
3. ADR 0026; the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, candidate 8 and
   sections 9, 10 and 12; experiments 0054-0058, 0149, 0151, 0360-0365,
   0392, 0393, 0413, 0432-0435 and 0453; the notes "Session 94",
   "Session 100" and "Session 102".
4. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

Start session 107 of Gunfinger: the two engines together, for the first time. The invariant engine (ADR 0026) names a recording, a speed and an alignment with one lookup per hash, whatever the speed; the ladder engine's pair hashes then count the evidence at exactly that alignment. It belongs to a second overnight run of the invariant-engine work.

Why this (roadmap, "The invariant engine" and "Evidence beyond exact pair hashes"; notes "Session 94" to "Session 103"): after fifteen sessions the two engines' strengths and weaknesses are close to mirror images.
- The invariant engine reaches where the ladder does not: speeds from 0.80 to 1.30 with `--invariant-speeds` at 1.44 times its search time, where the ladder searches 0.92 to 1.08 and pays one lookup per rung (0430-0435); tempo without pitch; a pitch that wanders (80 of the pitch-ride queries against 24, 0307); and material unlike this collection (2,789 to 2,832 of UnmixDB's 3,573 open plays against the ladder's 2,368, most of the difference under distortion and bass boost, where the ladder holds hits but stops at "possible": 0401-0402, 0434).
- The ladder holds far more evidence per right answer (527 to 704 hits against 58 to 77 at the NAS collection's size, 0392) and a margin of 2.3 to 7.0 over other detections where the invariant engine has about 1 (3.3 with the reference quota of 40, 0413), and it keeps related recordings below its rule where the invariant engine names them: The Nine's Evol Intent VIP, confident on 7 to 14 queries per seed under every invariant profile, holds 168 to 239 ladder hits against the ladder's rule of 240 (0393, 0413).
- Session 94's second pass verified with the invariant engine's own event points and failed, twice, on related recordings (0360-0365, 0380-0383). The design note's candidate 8 also names the other form, never built: a second pass with the ladder's pair hashes at the fitted speed. The ladder engine already has the parts: a fit at a given speed (the fitted pass), a peak verifier and a tolerant pair count (`verifier.rs`; experiments 0054-0058, 0149 and after).
The questions: at an alignment the invariant engine names, how do the ladder's pair-hash counts separate right answers from related recordings and from recordings with no known relation; and does a joint rule exist under which the pair gives more right answers than either engine alone, with no wrong one, at a cost worth paying?

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s107-hybrid`, made from master while session 104 is finishing there (refined event points back in the tree, opt-in, and a store of the NAS collection for them being built under tmux as `s104-nas-store`, which loads the machine and the NAS for hours). Session 105 works in another worktree (a rule on hits per window, branch `s105-window-rule`). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 97 and 102 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s107/`; builds go to your worktree's own `target/` and to `work/bin/s107-*/` there. Leave alone `work/s104/`, `work/s105/`, `work/invariant/peaks-nas-refined/` and every tmux session whose name starts with `s104-`, `s105-` or `s106-`. Until 04:55 tonight do not touch `/mnt/atlas` at all (the NAS share is being left idle so that its automount comes back over the wired link); after that, read it only where a step needs it.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Timings are indicative only; compare costs only between runs made one after the other under the same load.

Time box: started about 04:35 on 2026-12-14. Aim to have every run finished and written up by about 08:15, and the branch ready to merge by about 08:45 (below). The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress; step 4's UnmixDB run is the first thing to cut, the NAS-scale separation of step 2 the last. Start long runs early and write while they run.

Environment (check each; the handoffs of sessions 98, 100 and 103 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (the other sessions take the same lock).
- The stores, all read only: the ladder's (`work/peaks` for the 262-track collection; `~/.local/share/gunfinger/nas-dnb-peaks` and its saved index for the NAS collection) and the invariant engine's (`work/invariant/peaks-262/`, `work/invariant/peaks-nas/`). Never write any of them. Saved reports of both engines on the same queries, read only: `work/s95/w`, `work/s96/`, `work/s98/`, `work/s100/` (the wide sweeps of seed 2037), `work/s102/`, `work/s103/`; session 96's `work/s96/classes.py` gives the classes of other detections by record. UnmixDB's open half: session 97's stores of both engines, truth and lists under `work/s97/`; its kept half (sets 123, 230 and 275) stays zipped and unsearched.
- Fresh seeds for every kind of panel: yours are 2090 to 2099. New panel files stay out of `docs/panels/` and out of the main checkout's tracked directories: keep them under `work/s107/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s107-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit at times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md` (the module map of both engines), `docs/session-rules.md`, ADR 0026, `docs/calibration.md`, the roadmap's "The invariant engine" and "Evidence beyond exact pair hashes", the design note's candidate 8 and sections 9, 10 and 12, experiments 0054-0058 and 0149 as far as they describe the verifier and the tolerant count, 0360-0365 (what the first second pass measured and how it failed), 0392, 0393, 0413, 0432-0435 and 0453, the notes "Session 94", "Session 100" and "Session 102".
2. Write `docs/brief-107.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-107-checklist.md`. In CLAUDE.md, do not edit the sentence that names the current session: add your documents to item 16's list of sessions instead. Commit on your branch. Experiments number 0500-0509.

Steps:

1. The measurement, as harness code and with as little new core code as the job needs: for each detection the invariant engine reports (recording, speed, alignment, the windows of its chain), the ladder's evidence at that alignment, counted from the ladder's own peaks of the query and of that recording (its store), at the speed the invariant engine fitted, whether or not that speed is one of the ladder's rungs or inside 0.92 to 1.08. Choose the count from what the ladder engine already has (its exact pair hashes at one assumed speed, the fitted pass, the tolerant count) and say why; report it per window as well as in total, and beside it the same count at decoy alignments, so that chance is measured and not assumed. An opt-in command or flag; with it off every output is byte-identical; no store is written; the ladder engine's own search, rule and outputs do not change. Tests. Review before the commit (below).

2. The separation, on data already seen, at 262 tracks and at NAS scale (the sweeps of seen seeds, the wide sweeps of seed 2037, the three development mixes' scans, the generated mixes): for version 1 with `--invariant-speeds 0.80..1.30` (and the quota of 40 if time allows), every invariant detection from a low level of its own hits upward, classed as right, related by record or no known relation (session 96's classes, unchanged), with its ladder count at the named alignment. The tables: how the three classes are distributed in the ladder count, in total and per window; the weakest right answer against the strongest of each other class; where the Evol Intent VIP and the other related recordings fall; what the ladder's own search reported for the same query (confident, possible, nothing), so that the cases only the pair can decide are counted apart: speeds beyond 8%, tempo without pitch, the pitch ride, damaged queries.

3. The joint rule, registered before any fresh run: from step 2, one statement of when the pair is confident (for example: the ladder alone is confident; or the invariant engine names the recording with at least a stated number of hits and the ladder's count at that alignment reaches a stated level in a stated number of windows), fixed with its numbers, and the bars on fresh panels (sweeps of two fresh seeds at 262 tracks and NAS scale, inside the old range and a wide one; generated mixes of a fresh seed; `robust` of a fresh seed): no confident detection of a recording with no known relation and no wrong entry; confident detections of related recordings no more than the ladder alone makes on the same queries, each named; right answers at least the better engine's on every panel, and a stated gain where the pair is meant to gain; the cost of the second step per query against the invariant search alone and against the ladder's search. Say what result would show that the ladder's count adds nothing at the invariant engine's alignments.

4. The fresh runs, once each, then UnmixDB's open half under the frozen joint rule (seen data, labelled; no rule was set on it): plays found beside 0401's and 0434's columns, the plays the ladder left at "possible" counted apart, wrong entries.

5. The outcome by the registration. If the joint rule meets its bars, the measurement stays in the harness, opt-in, with what a product use would need (two stores of one library and their cost, where in `identify` the second engine would run, an ADR): none of that is built tonight. If it fails, report it with numbers and names, say what it rules out, and remove what the tree no longer needs (reviewed).

6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the measurement and its choice of count; the separation; the registration and the fresh runs; UnmixDB; the outcome.

7. Documents: the roadmap's "The invariant engine" item and "Evidence beyond exact pair hashes"; the design note (candidate 8, a new section); `AGENTS.md` if the module map changes; a "Session 107" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist.

8. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s107/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s107/MERGE-NOW`, which the orchestrating thread writes when master is at rest (other sessions' work lands there first). When it exists, merge master into your branch. Conflicts in the documents several sessions append to (`docs/session-notes.md`, `docs/status.md`, the roadmap, CLAUDE.md, `AGENTS.md`, the design note, `docs/calibration.md`) are resolved by keeping all, in the order of the session numbers; a conflict in code goes to the reviewer before the merge is committed. After the merge, on your branch: `scripts/check.sh` green; both `regress --strict` runs identical with the merged build (`work/bin/s107-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; every store and `docs/pair-verdicts.txt` unchanged; `git status` clean. Then write `/home/razorjack/Projects/opensource/gunfinger/work/s107/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:15, merge what master holds then, do the same checks, write the file and say so.

Your final message: the count you chose, the separation's tables in short, the joint rule, each bar with its number and whether it held, UnmixDB's numbers, the cost, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-107.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in how the invariant engine's speed and alignment are carried into the ladder's coordinates (units, the two front ends' steps and sample rates, which side is scaled), in the count's arithmetic and its windows, in the decoys, for any way the joint rule could have been shaped by the fresh data or by UnmixDB, for any path by which either engine's existing output could change or a store be written, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's search, rule, stores and outputs do not change; the product does not change. Versions 0 and 1 of the invariant engine stay reproducible by name; its default profile and rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s107-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half. Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` among them).
- Delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## The state at the start (04:30)

- Branch `s107-hybrid` at `f9bef67` (session 104's brief D6 on master),
  clean. Session 104's tmux sessions are gone; session 105 runs three
  (`s105-fresh262`, `s105-freshnas`, `s105-unmix`), load about 22.
- The invariant engine: version 1 the default (50 hits in 3 windows at
  262 tracks); the NAS-scale rule of version 1 is open (67 failed by one
  query, 0393); `--invariant-speeds 0.80..1.30` met its registration for
  version 1 (0435), opt-in. The ladder: 240 hits in 3 windows.
- What a detection carries (`search::Detection`): the asset, query
  seconds of the first and last aligned hit, the reference seconds of
  the same two hits, the fitted speed (`SpeedRatio`, reference time per
  query time; for the invariant engine a slope of the ladder's grid or
  of the wider grid), the playback (key-locked when the pitch shift is
  nearer zero than the slope's) and the evidence (hits, windows). The
  chain's per-window lines are not kept.
- The ladder's parts for a count at a given alignment: `verifier.rs`
  (the query analysed at a detection's speed and playback with
  `Rung::points`, reference peaks looked for at ±1 bin and ±1 frame,
  chance at the reference moved -6.2, -5.0, +5.0 and +6.2 s) and
  `verifier/pairs.rs` (exact and near pair hashes matched one to one
  against the record's own pairs, anchors within ±1 frame). Both place
  each 10 s window by the densest run of the asset's hash hits in the
  ladder's index.

## The plan (times are targets)

- 04:30-04:55 brief, checklist, CLAUDE.md; commit.
- 04:55-06:00 step 1: code and tests; build `s107-a`; smoke runs.
- 06:00-06:25 review (Codex), fixes, commit, build `s107-b`.
- 06:25-07:05 step 2 on seen data (262 first, NAS beside it); 0500,
  0501.
- 07:05 step 3: the registration committed (0502).
- 07:10-07:55 step 4: fresh runs at 262 tracks and NAS scale; 0503.
- 07:55-08:10 UnmixDB (the first thing to cut); 0504.
- 08:10-08:45 outcome (0505), documents, numbers check, WORK-DONE.

## Decisions

- **D1 (04:40). The count: exact pair hashes, at the invariant engine's
  alignment, one to one.** The ladder's second pass counts exact pair
  hashes at a fitted speed, and its rule (240 hits in 3 windows) is set
  on that count, so the count is the ladder's own evidence and is read
  against the ladder's own rule. The two other parts were measured and
  rejected as separators: the peak verifier's share separates no better
  than hits at equal hits (0056, 0058), and the tolerant count raises
  related versions about as much as the played recording (0151; chance
  pairs gain 0.83 times their exact count). The near count and the
  peak verifier's share are written beside it, since the code computes
  them on the same alignment at no extra cost, but no rule reads them.
- **D2 (04:40). The alignment and its windows.** The line runs through
  the detection's first and last aligned hits in seconds (query and
  reference), so the two front ends' steps (the invariant engine's 64
  samples, the ladder's 128, both at 8,000 Hz) enter only through the
  seconds each engine reports. The query is analysed at the detection's
  speed and playback by the ladder's own `Rung::points`, which resamples
  the query (the scaled side) to the reference's speed, so any speed
  from the invariant engine's range works. Windows are the invariant
  engine's: 10 s of query time counted from the query's start, so a
  count per window lines up with the chain's windows. Each window is
  placed by the densest run (within 2 frames, at least 3) of the
  deviations of exact matches from the line, searched within ±12 ladder
  frames (192 ms) of it, instead of the verifier's ±48 frames of index
  hits: the invariant engine keeps a line's hits within 4 steps (32 ms)
  and chains windows within 4 frames and 0.4%, so 12 frames cover a
  chain's deviation over a long play with room, and a narrower search gives
  chance less to choose from. No index is read: the record's own pairs
  are the asset's postings.
- **D3 (04:40). Decoys get the same search.** At each of the
  verifier's four shifts (-6.2, -5.0, +5.0, +6.2 s) every window's
  offset is searched again around the shifted line, exactly as at the
  alignment, so the decoys measure chance including what the offset
  search gives it. A detection's chance level per window is the median
  of its four decoys (the median, as session 94's review chose).
- **D4 (04:46). The NAS-scale seen runs start before the review ends.**
  They are the long pole (about 10-15 minutes per NAS index). They run
  with build `s107-a` (the code under review) and are seen data, not
  scored against a registration. If the review's fixes change any
  count, they run again with the committed build and only those runs
  are reported; the brief says which. The 262-track runs start with the
  committed build. A smoke run at 262 tracks (seed 2037, wide, build
  `s107-a`, `work/s107/smoke/`) showed the count working past 8%:
  right answers a median of 937 exact pairs, the strongest other
  detection 14.

- **D5 (05:05). The review of step 1** (Codex `gpt-6.2-sol`, high;
  ten findings). Taken: (1) the rung's analysis now runs on the whole
  query's STFT grid (`Rung::points_in` over the frames from the span's
  start to a target zone past its end), so a detection's boundary no
  longer moves the analysis grid; (2) the analysis reaches
  `MAX_DELTA_FRAMES` divided by the speed past the span's end, so a
  slow play keeps its last anchors' targets; (3) a decoy window whose
  moved passage leaves the recording is marked unavailable (`None`) and
  each window's chance level is the median of the available decoys,
  written in the report (`chance`); (4) the ladder's stores are opened
  only if they exist, and an indexed file without a ladder record fails
  the run instead of reading as a detection below 10 hits; (8) every
  window the span touches is reported, those without a query pair
  among them, and D1 is changed to drop the peak verifier's share; (9)
  the counts' field is absent unless the flag is given, also for an
  empty panel; (10) `invariant-nas` refuses the flag on `stats`, `cost`
  and `specificity`, and a sweep writes the seconds per query the
  counts took (`mean_ladder_count_seconds`), for the registered cost.
  Recorded as limits: (5) a chain whose windows zigzag by more than 12
  frames about the line through its ends loses those windows' matches
  (the chain's own lines are not kept; widening the search gives
  chance more room, and the decoys use the same search); (6) the
  offset is chosen by raw coincidences of hash and place, and only the
  count at it is one to one; (7) `reference_pairs` is the passage's
  nominal size before each window's offset, read by no rule. The
  review also noted that panels drawn under the default `--panels`
  land in `docs/panels/`: every command of this session passes
  `--panels work/s107/panels`. It found no unit or direction error in
  the slope, the speed or the playback, no change to either engine's
  search, rules or reports without the flag, and no path from fresh
  data into a rule.

- **D6 (05:09). Step 2 runs with build `s107-b`** (the code of
  `ea5c9ec`; `gunfinger-eval` `43958031...`). The review's first fix
  changes the counts, so the provisional NAS run of `s107-a` (seed 2037
  wide, 04:46-05:08) is not reported; its log is kept in
  `work/s107/provisional/` and its report was deleted unread beyond a
  check that the run finished. If the NAS queue has not finished by
  about 06:40, the registration rests on the NAS runs finished by then,
  and the brief names them.

- **D7 (05:40). Scaled down under load** (load 80-150 with sessions
  104 and 105; a NAS run takes 30 minutes). Cut from step 2: the NAS
  sweeps 2035 and 2037 wide key lock, and the 262-track sweep 2035
  (`work/s107/trim.sh`). Kept: the NAS development scans after sweep
  2031, the 262-track mixes and `robust` of seed 2031.
- **D8 (06:07). No key-locked panel past 8% among the fresh bars.**
  The prompt names one wide range; the seen key-locked runs show the
  ladder's count losing most of its pairs there (0501), so the pair is
  not claimed there and `fresh262.sh` drops its key-locked runs.

- **D9 (06:15). UnmixDB ran beside the fresh runs** (06:09-06:14,
  `work/s107/qunmix.sh`, build `s107-b`, the rule frozen in `60eb519`),
  because the machine's load makes the fresh queue long. Its report is
  read only after 0503 is written, so that 0504 still follows 0503.
- **D10 (06:20). Low priority and at most two runs at once**, at the
  orchestrating thread's request: session 104's refined NAS store
  (`s104-nas-store`, nice 5) has to finish tonight, and this session's
  runs at nice 0 halved its rate. Every run of this session was
  reniced to 15 (each thread of its processes), and every later run
  starts under `nice -n 15`. The two NAS fresh queues had just started
  their first runs (06:16:57 and 06:17:06); they were stopped within
  seconds, before any report was written, and replaced by one queue,
  `work/s107/freshnas-q.sh`, which starts after the seen NAS queue
  ends. The timings were indicative already (load 80-150); from 06:20
  they are also measured at low priority, so J5 compares the count and
  the search measured in the same runs, under the same priority.

- **D11 (07:45). The numbers check** (Codex `gpt-6.2-sol`, high; no
  usage limit). J2-J5 and the UnmixDB table reproduced; J1 reproduced
  as no confident class (iii) detection. Taken: the sweep scorer's 9
  wrong answers on NAS seed 2090 (the VIP, class (ii)) are named in
  0503 and 0505 beside the registration's definition of a wrong entry;
  0501's seen NAS gain by B is 22 (net 21), not 36; class (iii)'s 99th
  percentile is 15-20 pairs (1 is the 90th); the decoy maxima and the
  other uploads' range (9-1,536, shares 0.03-0.68) corrected; counts of
  files and recording clusters in place of "distinct recordings" where
  they differ; UnmixDB's median over all found plays is 515 (310 is the
  subset below L), so "about half"; memory in GiB; the VIP's range
  83-361 over all runs; "adds nothing inside the range" limited to the
  inside sweeps and the mixes. In 0502 only wording was clarified (the
  4,220 detections are those meeting L in 3 windows; the decoy maximum
  is that of the data before the registration); the rule and bars are
  unchanged, and the brief's key-lock note is corrected below it. The
  scorer's mixes and `robust` paths class a B detection of another
  recording by record only; none occurred, so no result changes.

## The registration (step 3)

Fixed at 06:07 from step 2's seen data (0501), before any fresh run
(seeds 2090-2099 have drawn nothing yet).

**The joint rule (J).** The pair is the ladder's own search (its default
matcher and both ladders, unchanged) and the invariant engine's (version
1, `--invariant-speeds 0.80..1.30`) with `--ladder-count`. A recording is
confident for the pair on a stretch of query time when
- (A) the ladder alone reports it confident there (240 hits in 3 windows), or
- (B) the invariant engine detects it there with at least 10 hits, and
  the ladder's exact pairs at that detection's alignment number at least
  **L = 576** in total, with at least **3 windows holding at least 20
  each**.
The invariant engine's own rule does not make the pair confident. The
pair has no possible tier of its own (the ladder's is unchanged and
scored apart, as always). L is twice the strongest ladder count of any
detection of another recording (class ii or iii, any windows) on the
seen data at either size, by experiment 0304's procedure: the
strongest is Kemal - Animation (Silent Extent Remix) (class ii, verdict
`different`) on the query of Kemal - Animation at +25% at NAS scale,
288 pairs in 2 windows (0501); the strongest of class (iii) is 70. W = 3
follows the ladder's window condition. K = 20 leaves out one of the
4,220 seen right detections that L admits in 3 windows or more (its
third window holds 16) and lies above every decoy window of classes (ii)
and (iii) (at most 13). The registration rests on the seen runs finished
by 06:07 (0501); the NAS scans were still running, and the 262-track
`robust` 2031 had just ended, unread: neither entered it.

**The fresh panels.** 262 tracks: sweeps of seeds 2090 and 2091 inside
the old range (the sweep's nine speeds) and past it (`--speeds wide`,
turntable, -20% to +30%); generated mixes of seed 2092 (16); `robust` of
seed 2093. NAS scale: the sweep of seed 2090 inside and of seed 2091 wide.
Panels drawn by the ladder's 262-track sweeps into `work/s107/panels/`.
Each run once; nothing changed after. Classes by session 96's rules,
unchanged (`work/s96/classes.py`), with the ladder's report of the same
panel as witness; where the ladder has no report of a panel, class (ii)
is by record only.

**The bars.**
- J1: on every fresh panel, no confident detection of class (iii) and no
  wrong entry (mixes: a confident detection overlapping no play of its
  cluster and of no known relation; `robust`: a confident detection of
  role `other` of class iii).
- J2: on every fresh panel, the pair's confident detections of class (ii)
  no more than the ladder alone makes on the same queries, each named.
  Where the ladder's run of a panel is cut, its count is taken as 0.
- J3: right answers at least the better engine's on every panel: sweeps
  (indexed queries with a confident right detection), mixes (whole plays
  of indexed tracks confident), `robust` (queries with a confident right
  detection). The invariant engine alone under its rule of 50 hits in
  3 windows, the ladder alone under its own.
- J4: the gain where the pair is meant to gain: on each wide panel (262
  tracks: 2090, 2091; NAS: 2091) the pair answers at least 10 more of
  the 480 indexed queries than the invariant engine alone.
- J5: the cost: the count's mean seconds per sweep query no more than
  the invariant engine's mean search seconds per query in the same run,
  at both sizes; the ladder's search per query (0432: 0.634 s at 262
  tracks on 82 rungs) is cited beside, without a bar.

**What would show that the ladder's count adds nothing.** J4 failing on
the wide panels (fewer than 10 answers over the invariant engine alone)
while J3 holds only through clause (A): the count would then add no
answer where the ladder cannot search and none where it can.

**Seen limits, not bars.** Under key lock past 8% the ladder's analysis
keeps fewer pairs (0501: the clause answers 283 of the seen seed's
queries where the invariant engine answers 426), so no key-locked wide
panel is registered and the pair is not claimed there. Brief mix plays
in 2 windows (the ladder at "possible") are below W.

*Correction (07:40, from the numbers check): the seen key-locked wide
run gives 29 queries for the clause against the invariant engine's 414
(0501); the figures 283 and 426 above were wrong. The registration's
numbers and bars are unaffected.*

## Running now

Nothing since 07:14: every scored run has finished (0503, 0504); the
numbers check is done (D11). Next: WORK-DONE, then the merge after
MERGE-NOW and the final checks (`work/s107/final.sh`, `final-check.sh`).
