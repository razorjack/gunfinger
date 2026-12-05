# Session 94 brief: a second pass for the invariant engine that confirms event points

Written on 2026-12-05, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-94-checklist.md` (progress).
3. ADR 0026, the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, experiments
   0299, 0304, 0331, 0335, 0342, 0054 and the notes' "Session 92" and
   "Session 93".
4. Never open the source code of a fingerprinting implementation, and
   never read anything under `work/panako/`.
5. `work/s94/logs/queue.log` (what ran and what is running) and the
   section "Running now" at the end of this file.

## The prompt (verbatim)

> Start session 94 of Gunfinger: a second pass for the invariant engine that verifies event points at the alignment the hash search found. Today's sessions (89, 91, 92, 93; ADR 0026; the design note `docs/research/2026-12-05-invariant-engine-design.md`) built the engine from the papers and measured it. What they found, in one paragraph: the engine answers what the ladder answers, at 262 tracks and at the NAS collection's size (0301, 0305, 0331), but on few hits. A right answer holds about a third of the ladder's hits, the weakest right answers hold 47 hits in the sweep and 54 in a mix, and at NAS scale the strongest other detections hold 43 and 35 (0331, 0335): a ratio of 1.09 where the ladder keeps 7. Variants of the hash moved the count by a few percent and the rule derived from each rose with it (0340-0345). Requiring the pitch shift to fit the speed, and setting aside the fullest buckets, both failed their bars at NAS scale (0332, 0333). So the count of hash hits is the wrong thing to make larger. But experiment 0299 measured something the hash count does not use: 85 to 91% of a reference's event points are found again in the query at any turntable speed, within 1 bin and 2 steps of where the speed puts them, while only 28 to 66% of hashes survive, and after the quota a second of audio keeps 20 hashes of its 49 event points.
>
> The idea to build and measure. Use the hash search as it is to propose candidates: a file, a slope, an offset and a pitch shift, per line and chain. Then count, for each candidate, how many of the reference's event points the query confirms at that alignment: for each stored event point of the file in the span the candidate covers, predict its place in the query (time from the line's slope and offset, frequency from the line's pitch shift) and look for a query event point within a small tolerance. A true match of 10 s should confirm some 400 of about 490 points; an alignment that is wrong should confirm about as many as chance gives, which can be measured for that very candidate by counting again at decoy alignments (the same slope and shift at offsets moved by amounts that cannot line up, and decoy shifts in frequency). Evidence is then the confirmed count against its own null, per window and over the chain. This is the verification stage of Sonnleitner & Widmer (2016, quads proposed by hashes, then verified on the peaks; `docs/references.md`), and the ladder's harness has a diagnostic of the same family (`verifier.rs`, experiments 0054-0058) and a second pass (`search::refine`, ADR 0008) to read for how the project does such things. It is an idea beyond Six's two papers, on the design note's list of candidate variants (number 8), and the engine's standing rule holds: written from papers and from our own code, never from the source code of any fingerprinting implementation.
>
> What must be found out: does the verified count separate right answers from other detections by a wide margin where the hash count does not, at 262 tracks and at NAS scale; what does it do to related versions (remixes and VIPs share real audio, so some of their points will confirm: the share of the span's points confirmed may tell them from a play where a count cannot, or may not); does it recover what the 3-window rule loses (brief plays whose hits fall in 2 windows); and what does it cost.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; default jobs (32). No other session runs while you run, so times you measure alone are real: say so beside them.
>
> Time box: started about 19:15 on 2026-12-05. Aim to finish everything by about 22:15. The deadline is soft: plan against it, scale steps down to fit and record what you cut (the order of step 4's panels is their priority), but do not abandon a run or a step in progress to meet it.
>
> State of master (`2d99e9c`): sessions 89 to 93 are all merged. Session 92's branch came in last by fast-forward; its texts for the shared files wait in `docs/session-92-shared-entries.md`, and moving them is your first task (below). Its merge was verified in its worktree (both ladder regressions identical, version 0's reports identical); `scripts/check.sh` failed there in one test only, from the worktree's longer path, and has not run on master since that last merge.
>
> Environment (check each; the handoffs of sessions 89, 91, 92 and 93 have the commands):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Builds `work/bin/s93-final/` and `work/bin/s92-final/`. Baselines `session-78-linux` and `session-78-linux-nas`; `regress --strict` fails on any difference; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`. `scripts/check.sh` takes 13 to 28 minutes and has one load-sensitive test (`decode::watch`): rerun it before suspecting a change.
> - The invariant stores: `work/invariant/peaks-262/` (265 records) and `work/invariant/peaks-nas/` (40,666 records, 3.8 GB, complete; version 0's event points, FFmpeg 9.0.2). Never rewrite them. The ladder's stores are never written. A NAS-scale index builds in about 140 s and takes 2.4 GB; `invariant-nas` (session 92) runs the sweep and the scans at that size.
> - `scripts/invariant-protocol.sh` (session 93) runs the whole 262-track panel set for a named profile in one scratch directory and writes one table; read its handoff before you run it.
> - tmux: a tmux server runs in a systemd user unit of its own (`gunfinger-tmux.service`) with a session named `keepalive`. `tmux new-session -d -s s94-...` joins it. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name. Check `tmux ls` shows `keepalive` before you start a run.
> - The account's usage limit can pause you for a while, and the Codex reviewer has hit its own limit several times today. Before each long wait, write into the brief what is running and where its log is.
> - Never read anything under `work/panako/` (source code the engine's sessions must not see); leave `work/s90/` and `work/datasets/` alone.
>
> First:
> 1. Read CLAUDE.md and follow its reading list (item 16 for the invariant engine; ADR 0026, 0004, 0008 and 0013; the design note; experiments 0299, 0301, 0304, 0320, 0321, 0331, 0335, 0340 and 0342-0344; for the idea, `docs/references.md` on Sonnleitner & Widmer 2016 and experiments 0054-0058 and 0149; the notes "Session 91" and "Session 93", and session 92's notes in `docs/session-92-shared-entries.md`). Read the core's `invariant.rs` and `invariant/` (above all `lines.rs` and what a line and a chain hold), `search::refine`, and the harness's `verifier.rs`, `event-survival`, the margin report and `invariant-nas`.
> 2. Move session 92's texts into the shared files, as that file says: its notes section into `docs/session-notes.md` (between "Session 91" and "Session 93", with its index line), its status entry into `docs/status.md` in the same place, its roadmap lines into the roadmap's "The invariant engine" item and active queue item 12 (session 93 has edited both since: merge the content, do not overwrite), its module-map lines into `AGENTS.md`. Then delete `docs/session-92-shared-entries.md`. Commit.
> 3. Write `docs/brief-94.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-94-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0360-0379.
> 4. Start checks on master as merged: build `work/bin/s94-start`; `scripts/check.sh`; both `regress --strict` runs under the `flock`; version 0's 262-track sweep of seed 2026 identical to session 93's start report. Run them in the background while you read and design; if anything fails, find out why before the scored runs and say so in your final message.
>
> Steps:
>
> 1. The design, written into the brief and committed before any code, in about a page: what a candidate carries into the second pass (per line: asset, slope, offset, pitch shift; per chain: its lines); which reference event points are eligible (the file's stored points in the reference span a window's line covers, taken from the store's record for that file, so at NAS scale only the candidates' records are read); the tolerance in steps and bins, taken from 0299's measured distribution and stated before any scored run; whether the alignment is refined before counting (a small search over offset and shift around the line's values, bounded and stated); the null (how many decoy alignments, how they are chosen so that none can line up with the true one, and how the confirmed count is compared with them: a ratio, a difference in units of the decoys' spread, or the share of eligible points confirmed against the decoys' share); what is reported per detection (confirmed points, eligible points, the decoys' counts, per window and summed); and which candidates enter the pass (every chain the first pass keeps, including the ones in 2 windows that today's rule cannot accept; state a lower bound on first-pass evidence and what it costs). It is a second pass behind an option; with the option off every output is byte-identical, for both engines.
>
> 2. The code, tested, in the house style: the pass itself in the core beside the invariant engine's search (its files are free to change now: no other session runs), the harness option on the invariant engine's commands (`sweep`, `scan`, `mixes`, `robust`, `shared`, the margin report, `invariant-nas`) and the fields in their reports. Unit tests for the arithmetic of the prediction and the decoys, and an end-to-end test on synthetic audio that a play at a changed speed confirms most of its points while a decoy alignment confirms few. Review before the commit (the rule below).
>
> 3. The registration, committed before any scored run with the pass: the statistic and its rule derived from the calibration set by experiment 0304's procedure, applied to the verified evidence (sweep seed 2026, the Stakka scan and its leave-outs; say how many recordings it rests on); and what the pass is expected to do, with what would count as failing: for example, that the ratio of the weakest right answer to the strongest other detection, remix and related versions aside, at NAS scale is at least 3 where the hash count gives 1.09; that no answer version 0 gives under 0304's rule is lost; and that the shared panels' queries naming a related version with the played file left out do not exceed version 0's 149 of 419. Write your own numbers, before the runs.
>
> 4. The runs, version 0's fingerprint with the pass and the registered rule, beside version 0 without it and the ladder, in this order:
>    a. The calibration set at 262 tracks, then sweep seeds 2027-2029 and the half-bin speeds: right, wrong, held-out, the margin on the verified statistic.
>    b. NAS scale (`invariant-nas`): the sweep of seed 2026 and the three development mixes (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`, named explicitly): the margin there is the session's main number. Report the remix both engines name (Cool Rock Stuff in Cool Rock Shook Ones) apart, with its verified evidence beside a true play's.
>    c. The shared panels' development halves, with the played file indexed and left out: the verified count and the share of eligible points confirmed, for related versions against true plays. Does either separate them? Report the distributions, not only a threshold.
>    d. Generated mixes of seed 2026 and `robust`: the brief plays and the damaged queries that only the ladder finds (0321, 0342): how many does a rule on verified evidence, without the 3-window condition, make confident, and with how many wrong answers?
>    e. Cost: the pass's time per 30 s query and per hour of mix at both sizes, measured alone on the machine, and the store reads it adds at NAS scale.
>    The validation halves stay unsearched.
>
> 5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings or relation families it rests on. If the pass meets its registration, say what adopting it would mean (the evidence a detection reports, the rule, the possible tier) and leave the adoption to a later session: no default changes today. If it fails, say exactly where, with numbers; the code then leaves the tree and the result stays (the house rule).
>
> 6. Documents: the roadmap's "The invariant engine" item and active queue item 12; the design note's list of candidate variants, marked with what was measured; `AGENTS.md`'s module map; `docs/calibration.md`'s section on the invariant engine if a second rule is registered.
>
> 7. Wrap-up: a "Session 94" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s94-final/`); version 0's invariant reports without the option identical to the start's; `docs/pair-verdicts.txt` unchanged; the stores unchanged; `git status` clean. Commit. Your final message: whether the pass met its registration, the margin with and without it at both sizes beside the ladder's, what it does to related versions and to brief plays, its cost, and what you would do next.
>
> The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-94.md`, ADR 0026, the design note and `AGENTS.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the prediction's arithmetic (the slope's direction, the offset's units, steps against the ladder's frames, the pitch shift's sign), in the decoys (one that can line up with the true alignment, or with a repeat of the music a bar later), in counting (a query point confirming several reference points, or the reverse), and for any path by which an output could change with the option off; and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes; try Codex again at the next review. The order is code, review, fixes, commit, then the scored runs. Commits of documents only need no review; a last review of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - The ladder engine's behaviour does not change. Version 0's fingerprint, its first pass and its registered rule do not change; the second pass is opt-in.
> - No new crates, no SIMD, no `unsafe`.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Give tmux sessions names that are not prefixes of each other, and start them with `s94-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. Name every development set explicitly.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change. List questions for listening instead.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (a `systemd-inhibit` the user may run among them).
> - Scratch data goes under `work/s94/`; delete renders and builds you no longer need.
> - Commit after each step that changes tracked files.

## The state at the start

- Master at `2d99e9c`; sessions 89 to 93 merged. Session 92's texts
  moved into the shared files in `c2b6113` (first task 2).
- `work/bin/s94-start` built from `2d99e9c` with toolchain 1.98.0
  (`gunfinger` `a67c1f642c11...`, `gunfinger-eval` `aba922d575a8...`).
  Not byte-identical to `s93-final` (session 92's code came in after
  it), so both start regressions run.
- Start checks (`work/s94/start-check.sh`, `start-regress.sh`; logs in
  `work/s94/logs/`), started 19:12 in tmux sessions `s94-startcheck`
  and `s94-startregress`: `scripts/check.sh`; both regressions under
  the lock; version 0's sweep of seed 2026 and the Nocny and Stakka
  scans in `work/s94/start`, compared with session 93's start reports
  (`work/s93/start`). Outcome: recorded below (D2).

## Plan with times (soft end 22:15)

| Time | Work |
|---|---|
| 19:11-19:35 | First tasks; start checks in the background; reading; the design; the code, review, commit; the registration |
| 19:36-20:40 | `work/s94/protocol.sh` (calibration, rule, seeds, half-bin, `robust`, mixes, scans, shared panels); NAS sweep and scans beside it once the rule is derived |
| 20:40-21:20 | Analysis; experiments 0360 and up |
| 21:20-21:40 | Cost, alone on the machine |
| 21:40-22:15 | Documents; final checks |

## The design (step 1)

**Name.** The pass is "confirmation": it counts reference event points
that the query confirms. It is named apart from the ladder's peak
verifier (`--verify`, `verifier.rs`), whose reports use `verified`.

**What a candidate carries.** The first pass is unchanged. The chains
already know which lines each detection took; the core returns them
beside each detection (`search::detections_of` gains a sibling that
keeps the chains' line indexes; `detections_of` itself is unchanged).
Each line carries its asset, window, slope (the ladder rung it was found
on), offset (ladder frames, converted back to the invariant engine's
steps: one ladder frame is two steps) and playback. The line holds no
pitch shift of its own (the search keeps the most frequent shift of its
hits but `Line` has no field for it). The pass predicts with the shift
the playback implies: `72 log2(slope)` bins for a turntable, 0 for key
lock. A true play has one of those two shifts; a chance line whose hits
shared another shift is checked at the one its playback names, which
can only lower its count. This is the pitch rule of session 92's variant
(c), applied in the second pass and not in the first.

**The prediction.** A line says `reference step = slope x query step +
offset`. A reference event point at step `r` and bin `b` (the record's
refined values, fractions kept) is expected in the query at step
`(r - offset) / slope` and bin `b + shift`, with `shift` in bins as
above (positive when the play is faster on a turntable: query bin minus
reference bin).

**Which reference points are eligible.** For each line of the chain:
the record's points whose expected query step falls in the line's
window of query time (10 s, `[w x 1250, (w + 1) x 1250)` steps), cut to
the query's length, and whose expected bin lies in the transform's
range. The points are read from the store's record of the candidate's
file: at 262 tracks from the records already loaded; at NAS scale from
the store, one record per candidate asset per query (only candidates'
records are read).

**Tolerance, from 0299 and stated before any scored run.** A query
event point confirms a prediction when it lies within **±2 steps and ±1
bin** of it. 0299's found points lie at 0 steps in 72.0% and ±1 in
27.4%, at 0 bins in 71.7% and ±1 in 28.2%; the extra step absorbs the
slope's error (the rung lies within 0.2% of the speed, 1.25 steps at
the end of a 10 s window from its middle) and matches 0299's own box
and 0054's 1 bin x 1 ladder frame. With about 49 points per second in
360 bins x 125 steps, chance is about 1.6% of eligible points per
alignment.

**No refinement.** The alignment is the line's, unsearched: a search
over offset or shift raises chance counts by taking a maximum, and 0054
found that a searched offset reached the next bar. Each window has its
own line, so the slope's error stays within one window.

**One-to-one counting.** Within one alignment of one line, a query
point confirms at most one reference point: the reference points are
taken in order of time, each takes the nearest unused query point in its
box (distance in steps and bins, each over its half-width). Reference
points, not query points, are counted, so a blend's extra query points
add nothing.

**The null: four decoy alignments per line**, the same slope and shift
with the reference moved by **-6.2, -5.0, +5.0 and +6.2 s** of reference
time (the ladder verifier's `CHANCE_SHIFTS_SECONDS`, 0054: none is a
whole number of bars at 160-180 beats per minute, so a loop repeating
every bar does not line up again). The decoys move in time only: a shift
in frequency at the true time keeps the onsets' rhythm (event points
concentrate at onsets) and would measure a different null; it is
reported as an open question, not used. Each decoy's eligible points
and confirmed points are counted as the alignment's are. The chance
rate of a line is the mean of the decoys' shares (confirmed over
eligible, decoys with no eligible point left out), and its expected
chance count is that rate times the line's eligible points. (Changed
before any scored run, D6: the median of the decoys' shares, not the
mean.)

**The statistic.** Confirmed evidence, per detection: the sum over the
chain's lines of `confirmed - expected chance`, rounded down to an
integer and at least 0. It replaces the first pass's hit count in the
detection's evidence, with the windows unchanged, so every command, the
margin report and `--invariant-rule` read it as they read hits, and a
rule on it is derived by 0304's procedure. The share of eligible points
confirmed (summed confirmed over summed eligible) and the decoys' share
are reported beside it.

**What is reported.** Under `--invariant-confirm`: in every invariant
command's reports, `hits` is the confirmed evidence; the reports go below
`confirmed/` in the invariant reports' directory (and in
`invariant-nas`'s), so they never overwrite version 0's. Every checked
detection is also written, one JSON line each, to
`confirmations.jsonl` beside the reports: the asset, the query's span,
the first pass's hits and windows, and per line the window, slope,
offset, shift, eligible and confirmed points and the four decoys'
eligible and confirmed points. The sweep report's outcomes carry the
summed numbers in a `confirmed` field. Analysis scripts join the two.

**Which candidates enter the pass.** Every detection the first pass
returns with **10 hits or more**, in any number of windows (2-window
chains included). Detections below 10 hits are dropped from the answer
under the option: 10 hits is a quarter of 0304's rule, and a play
found in 2 windows needs at least 6 (3 per line). Cost: at NAS scale a query has hundreds
of detections of 10 hits or more; each costs one record read (about 93
KB) and five alignments of a few hundred predictions. It is measured
(step 4e).

**Off by default.** Without `--invariant-confirm` no code path of the
pass runs, every report keeps its bytes and directory, and the ladder
engine is untouched (both regressions and version 0's reports compared at
the end).

## The registration (step 3), committed before any scored run with the pass

Build `work/bin/s94-a` (commit `83645db`), store
`work/invariant/peaks-262` and `work/invariant/peaks-nas`, FFmpeg 9.0.2.

- **R0, the statistic.** A detection's confirmed evidence (the design
  above): confirmed reference event points less the chance count its
  decoys give, summed over its chain's lines, with its first-pass windows.
  Detections of fewer than 10 first-pass hits are left out.
- **R1, the rule, by experiment 0304's procedure applied without
  judgment** to the confirmed evidence of the calibration set (Stakka's
  leave-outs 3 and 11 of seed 2026, the Stakka scan, sweep seed 2026;
  `calibrate --engine invariant --invariant-confirm`; 84 distinct
  recordings, as 0304): confident at twice the strongest false
  candidate's evidence, rounded up to a multiple of 5, in 3 windows,
  provided it lies below the weakest identifying detection; possible
  from twice the strongest false candidate without a documented
  relation, rounded up likewise. If twice the strongest false is not
  below the weakest identifying, the procedure fails and R1 fails. The
  rule is computed by `scripts/analysis/invariant_protocol.py
  --derive-rule` from the margin report, as session 93 did.
- **R2, the main bar (NAS scale, sweep seed 2026 under `invariant-nas`):
  the weakest right answer's evidence over the strongest other
  detection's evidence (indexed and held-out queries, any windows; the
  remix pair that both engines name, Cool Rock Stuff in Cool Rock Shook
  Ones, aside, as in 0331) is at least 3.** Version 0's hit count gives
  1.09 (47 against 43), the ladder about 7. My expectation: about 10 or
  more (a right answer of 30 s confirms several hundred points; an
  unrelated alignment a few above chance), unless the strongest other
  detection is a related recording that shares audio, which the bar does
  not set aside: then 3-5.
- **R3, nothing lost.** Every indexed sweep query and every referenced
  development-mix track that version 0 makes confident under 0304's rule
  is confident under R1's rule with the pass, on the calibration set,
  sweep seeds 2027-2029, the half-bin speeds, and at NAS scale on the
  sweep of seed 2026 and the three development mixes. Any loss fails R3.
  Expectation: no loss on the sweeps; at most a few at half-bin speeds,
  which would fail R3.
- **R4, related versions.** On the shared panels' development halves
  with the played file left out, the queries that name a related version
  confidently number at most version 0's 149 of 419. Expectation: about
  120; a related version that shares a passage confirms the passage's
  points, so the count falls less than chance detections do.
- **R5, no confident wrong answer** on an unrelated recording on any
  panel with exact truth (sweeps, scans, generated mixes, `robust`).
- Described, without a bar: the margin at 262 tracks; the share of
  eligible points confirmed for related versions against true plays
  (4c), as distributions; how many brief mix plays and `robust` queries
  that only the ladder finds a rule on the evidence without the 3-window
  condition would make confident, and its wrong answers (4d, by script
  from the reports, with the confident threshold of R1 and windows 2 or
  more); the cost.
- The pass meets its registration when R1-R5 all hold. If it fails, the
  code leaves the tree and the result stays (the house rule).

## Decisions

- D1 (19:20). The start checks run in the background in tmux while
  reading and designing; `scripts/check.sh` runs in the main checkout on
  `2d99e9c` (session 92's failure was the worktree's longer path).
- D2 (19:29). Start checks all pass: `scripts/check.sh` green (16:26,
  under the start regressions' load); `regress session-78-linux --strict`
  (2:52) and `-nas` (6:17) identical; version 0's sweep 2026 and the
  Nocny and Stakka scans identical to session 93's start reports apart
  from timings (`work/s94/same_reports.py`).
- D3 (19:25). Naming: `--invariant-confirm`, module
  `invariant::confirm`, report directory `confirmed/`, to keep the
  ladder verifier's `--verify` and `verified/` apart.
- D4 (19:25). Scope cut, by the time box: the confirmed evidence
  replaces `hits` in the detections, so `sweep`, `scan`, `mixes`,
  `robust`, `shared`, the margin report and `invariant-nas` all report
  it through their existing fields without new report types; only the
  sweep's outcomes get the summed `confirmed` field, and the per-line
  detail goes to `confirmations.jsonl`. `invariant-nas` takes
  `--invariant-rule` together with `--invariant-confirm` (it refuses the
  rule alone, as before).

- D4 revised (19:34). The sweep's outcomes get no `confirmed` field
  either: `confirmations.jsonl` holds every check, and each run appends
  to it a line with its command line and the pass's design, so runs that
  share a report directory (leave-out scans, seeds) do not overwrite each
  other's lines (review finding 2).
- D5 (19:31). The plumbing was smoke-tested on sweep seed 2030 and one
  mix of seed 2030 (no panel of this session uses that seed) with the
  development build; only exit codes and that the log fills were looked
  at, no number (`work/s94/smoke`, deleted later).
- D6 (19:34). The review (Codex `gpt-6.2-sol`, high) found: (1) a decoy
  can line up with a loop at some tempos (5 s is 14 beats at 168 BPM;
  shifts are in reference time, so a play's speed moves the tempos that
  line up); taken: a line's chance is now the **median** of its decoys'
  shares, not their mean, so one decoy on a repeat moves it little; the
  shifts stay 0054's. (2) the log was replaced by each run; taken
  (D4 revised). (3) the in-place commands (`mixes`, `robust`,
  `shared`) log no query name, so their lines are joined to the reports
  by asset, span and evidence; recorded as a limit. (4)
  `--invariant-rule` keeps 3 windows; a rule without the window
  condition is computed from the reports by script (step 4d), as
  planned. (5) one-to-one counting holds within a line; a reference
  point predicted by two neighbouring lines at a window's edge can count
  once in each (a few points at most); recorded as a limit. (6)
  `invariant-nas stats` accepted the option; taken: refused. (7) a
  comment's arithmetic and an unused `confirm::design()`; taken (the
  design is now written in each run's log line). No finding in the
  prediction's arithmetic (slope, offset units, pitch sign, windows) or
  in any path with the option off.

- D7 (19:36). The protocol runs from `work/s94/protocol.sh`, a copy of
  `scripts/invariant-protocol.sh` with `--invariant-confirm` and without
  the key-lock sweep, `seconds` and the table (the copy's reports lie in
  `confirmed/`, which the table script does not read).
- D8 (19:38). The rule is the one the protocol's `--derive-rule` gives:
  585, possible 580 (possible = confident - 5, session 93's form), which
  differs from R1's text on the possible tier; no bar uses the possible
  tier.
- D9 (19:50). R2 failed at NAS scale (0362: 2.68 against 3). By the house
  rule the pass's code leaves the tree. The remaining runs (shared
  panels, cost) finish first with `work/bin/s94-a`, so that the result is
  complete; the code is removed by reverting `83645db`'s code, and stays
  in that commit.

- D10 (20:25). Cost measured alone with `s94-a` after the final checks
  (0365). Builds `s94-start` (identical to `s94-final`) and `s94-a` are
  deleted; the experiments name `83645db`. Renders under `work/s94` are
  deleted; reports and logs stay.
- D11 (20:40). The final check of the experiments' numbers (Codex
  `gpt-6.2-sol`, high) found every registered outcome reproduced and
  asked for corrections, all taken: 0360 names R1's literal possible tier
  (100) beside D8's 580 and calls the remaining candidates undocumented,
  not unrelated; 0361's weakest confident answers by panel (674-881,
  1.15-1.51 times the rule; the weakest single one 589); 0362's 59
  indexed recordings in 60 draws, the remix's shares 0.54-0.62, the 557
  other detections described correctly, the Cool Rock pair's listening
  verdict; 0363's ranges (389-817 for the 13, 587-817 for the 12),
  high-pass 21 to 23, 29 needle skips among the 140 recovered queries,
  and that version 0's wrong detections there lie below its rule too;
  0364's shares rounded from the raw values (0.32, 0.52), the duplicate
  log key, and that the higher rule (191 queries at 40 points) explains
  the fall in related versions; 0365's Nocny figures (2%, per hour of
  mix), the analysis's share at NAS scale and the slower B run (5.5%).

## Running now

Nothing: every run of the session has ended (logs in `work/s94/logs/`).
