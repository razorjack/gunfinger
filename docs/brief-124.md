# Session 124 brief: is the gain across breaks the pooling's or the invariant engine's?

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here), and the adviser's reports
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`
   and `astra-2026-12-16-b.md` ("Next sessions" 4 and "Publication").
3. This file and `docs/session-124-checklist.md` (progress).
4. Experiments 0580-0583 (pooling, session 116), 0611-0616 (session 119).
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 124: is the gain across breaks the pooling's or the invariant engine's?

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

- NN is 124. Branch `s124-matched-pooling`, made from `s119-composed` at the commit your worktree starts from. Fresh seeds 2240-2249. Experiments 0660-0669. Design-note section 34. New recordings: `exposed-118.json` (session 118 drew no panel, so its share is free).
- Time: start about 07:50 on 2026-12-16, a short session: registered by about 08:50, runs ended by about 09:50, WORK-DONE by 10:30. Cut the panel, not the controls. Session 119 (the ladder on two arms, the final checks) and session 121 (a NAS panel at about 08:45) run beside you; use the slot script, at most one NAS-scale run of yours at a time, at most 10 jobs.

#### Why

Pooling two locally aligned segments across one break lifted the invariant engine from 0 to 146 of 150 midpoint needle skips on new recordings, against 55 for the ladder (0582, 0613). The ladder has no pooling, and the gain depends on where the cut falls: at 9 s of 30 the ladder finds all and the invariant engine a third. The adviser's reading (`work/advice/astra-2026-12-16-b.md`, "Next sessions" 4 and "Publication"): the claim needs a matched comparison, each engine with and without the same pooling, with the cut placed at random. If the ladder gains as much, pooling is a better way to accept evidence that belongs to both engines, and the product engine could use it. If not, the invariant hashes earn it. Both answers are worth having.

#### Steps

1. Read `scripts/analysis/breaks.py`, `crates/gunfinger-eval/src/pool_breaks.rs` (session 119's port) and the ladder's lines before chaining (`crates/gunfinger-core/src/search.rs`, the trace functions near line 430, and `search/lines.rs`). Write the ladder's lines per window out of the harness, opt-in, as `--break-lines` does for the invariant engine. The ladder's search and results must not change: with the option off and on, the detections are equal.
2. The ladder's pooled rule: the same constraints (two segments of linked lines, at most 5 s between them, slopes within 0.004, a jump of 0.5 to 30 s, a shared window counted once, reused reference time discounted on a jump back). Its amounts in the ladder's own hits, derived from seen data only: the pilot of session 116 and session 119's present, absent and relatives renders if they are still there (they are seen now). Derive them as 0580 derived the invariant engine's, from the ladder's strangers, and keep the ladder's 240 in 3 windows as the scale. If the ladder's lines of both sides hardly exist in the seen skips, say so and stop there: that is the answer.
3. Register and run once on new recordings at NAS scale: about 100 present, 150 absent and the relatives the draw gives. Queries: an intact control; one needle skip per excerpt with the position drawn at random from 4 to 26 s and the sign at random, 2 s; one cue jump of random length and position; each at one speed below and one above 1 if time allows. Systems on the same renders: the ladder, the ladder with pooling, quota 40 under A40 or T3-36, the same with pooling. Report by position of the cut. Bars, for the ladder's pooling: a gain in answers stated in advance from step 2, none lost, no confident file on the absent arm that the ladder alone does not name, relatives counted in both directions as distinct recording-file pairs.
4. Say which share of the gain is the pooling's and which the engine's, where in the excerpt each fails, and what the product engine would need to take it (a decision for the user, in the decisions queue; nothing changes in the product).

The reviewer should look for: the ladder's results changed by the trace, constants chosen on registered data, one engine's null given less freedom than the other's, and a cut position known to the rule.

Your final message: the ladder's headroom on seen data, the rule, each bar, the table by engine, pooling and position, the errors by arm, and the recommendation.

## The state at the start (07:46)

- Branch `s124-matched-pooling` from `s119-composed` at `fd8c8fa`
  (session 119's registered result and outcome, 0613-0616).
- Pooling across one break exists for the invariant engine only: the
  harness's `--pool-breaks` (`pool_breaks.rs`, session 119's port of
  `breaks.py`'s rule) and `--break-lines`. The ladder writes no lines and
  its panel report saves no spans (0583 bounded its case from saved
  detections only: at most 55 of 75 midpoint skips).
- Session 119's renders of its panel (seed 2190, 485 recordings, 14
  conditions at -3%) are on disk, `work/s119/panel/nas-panel/`: seen now.
  Session 116's renders were deleted.
- The machine is loaded by sessions 119 and 121 (load average about 90
  at 08:14): times are indicative.

## The plan

| Time | Step |
|---|---|
| 07:50-08:10 | read; code: `--ladder-lines` (step 1), the drawn breaks (step 3), the scoring script |
| 08:11-08:50 | the ladder with `--ladder-lines` on session 119's seen renders of three breaks (1,455 queries) |
| 08:25-08:45 | the review of the code and the scoring script (Codex `gpt-6.2-sol`, high) |
| 08:50-09:00 | step 2: the ladder's headroom and its total from the seen null; registration (0661) committed |
| 09:00-10:00 | the registered panel: quota 40 with pooling, then the ladder with its lines |
| 10:00-10:30 | scoring, experiments 0662-0663, documents, WORK-DONE |

## Decisions

- D1. The ladder's lines are `search::trace_with`'s, the function
  `Matching::search` reaches through `search_with` (both run
  `Search::samples`, so the detections are the same by construction);
  the trace is refused with a search over the gaps, which `trace_with`
  does not run. `--ladder-lines` writes, per render, the lines of 5 hits
  or more of files with such lines in two windows, and every detection's
  query span and confidence; the scoring script checks each record's
  detections against the report's, and the seen run compares them with
  session 119's untraced report of the same renders (present arm).
  A ladder line's mapping is taken back as offset = reference seconds
  at the first hit - rung tempo x query seconds of the first hit; the
  trace clamps that reference time at 0, which can move a line at the
  very start of a file (not corrected: no core change).
- D2. The ladder's lines are first-pass lines: found on rungs 0.004
  apart, with the fullest posting lists set aside (18.7% of postings),
  and counted before the second pass measures each candidate at its
  fitted speed. Their hits are the ladder's own evidence before
  chaining, the analogue of the invariant engine's lines; they are
  fewer than the fitted hits the 240 counts. The slope test (0.004) lets
  a pair use lines of adjacent rungs, as the ladder's chains do.
- D3. Constraints as session 116's rule, unchanged: segments of 2 lines
  or more linked as the ladder links (4 frames + 0.004 x the time
  between centres), gap 5 s, slopes 0.004, jump 0.5-30 s, 3 distinct
  windows, a shared window counted once (its stronger line), the second
  side's hits on reference time the first side holds discounted pro
  rata, pairs over a confident detection of the same file left out, the
  strongest pair per file. The same code (`breaks.py`) for both engines
  offline; the invariant engine's pooling in the scored run is the
  harness's port (identical to the script, 0612).
- D4. The ladder's amounts, fixed here before the seen run's numbers are
  read, with 240 in 3 windows as the scale: a line counts when it holds
  20 hits or more (a quarter of a side, as the invariant engine's floor
  is a quarter of its side); each side needs 80 hits (a third of 240,
  as the invariant engine's side of 20 scaled hits is about a third of
  its A58); the total is max(240, twice the strongest pair of a file new
  to its recording that passes every other condition on the seen
  renders, rounded up to 10), as 0580 took twice the strongest stranger.
  A file is new to its recording when the ladder does not name it
  confidently on that excerpt's control (the intact play), as in 0580;
  files of the played cluster and its same titles are not strangers.
  The null is taken over the three breaks and the controls (review 1:
  the first draft excused a file named on any seen query, more freedom
  than 0580's null had; a second seen run searches the 485 controls). If the played file's pairs hardly pass
  (fewer than 10 of the 150 seen midpoint skips the ladder misses), the
  answer is that the ladder's lines do not hold both sides, and the
  session stops before the registered run.
- D5. The panel: `nas_panel.py draw --design s124 --seed 2240 --present
  100 --absent 100 --relatives 60` with
  `work/night-2026-12-16/exposed-118.json`: 224 recordings in 224
  clusters (100 present, 100 absent, 24 relatives), 1,344 queries
  (control, a needle skip of 2 s and a cue jump, each at -3% and +3%).
  Each excerpt's breaks are drawn with the panel by a generator of their
  own seeded from the seed (`drawn_breaks`): the skip at a place uniform
  in 4-26 s, its sign at random; the cue jump at a place uniform in
  4-26 s, forward or back by 4-64 beats (a jump back no longer than the
  play before it). The panel was cut from the adviser's 150 absent to
  100 so that both speeds and both systems end in the time (the machine
  is loaded); the controls stay. The rule never reads the place of a
  cut: only the renders and the scoring do.

## Running now

- 08:11: `work/s124/seen.sh` in tmux `s124-seen` (log
  `work/s124/logs/seen-ladder.log`): the ladder with `--ladder-lines` on
  session 119's renders of three breaks.
- 08:24: `STAGE=render work/s124/panel.sh` in tmux `s124-render` (log
  `work/s124/logs/panel-render.log`): renders of the registered panel.
- 08:30: the review (Codex `gpt-6.2-sol`, high) of the uncommitted diff;
  done 08:36. Taken: the identity check keyed by excerpt, condition and
  speed (paths differ in the copy) and required over the whole present
  arm; pass counts at full precision; the null excused only by the
  control (D4); M3 from the confident file sets, any group, recording-
  file pairs; both reports' panel digests and the invariant
  configuration checked; doc wording. Not taken: exporting the fitted
  offset (a core change; the clamp is at reference time 0 only, D1).
- 08:38: `work/s124/seen-control.sh` in tmux `s124-seenc` (log
  `work/s124/logs/seen-ladder-control.log`), starts when the first
  seen run ends.
- 09:00: the seen runs ended (`exit 0`); 0660 written, the total is 240
  (no stranger reached the total test); the registration 0661 committed
  (`bb6fe7a`) with the panel's digest, the rule and the bars.
- 09:03: `STAGE=search work/s124/panel.sh` in tmux `s124-panel` (logs
  `work/s124/logs/panel-q40.log`, then `panel-ladder.log`; queue in
  `work/s124/logs/queue.log`), build `s124-a`.
- 09:51: the registered run ended (quota 40 09:03-09:27, the ladder
  09:27-09:52, both `exit 0`); scored by `work/s124/score.sh`. Every bar
  held (0662); the outcome 0663. The regression ran 09:20-09:26 with
  build `s124-b`: equal.
- After the registration the scorer gained a report of where the
  invariant engine's pooling stops on the played file (no bar reads
  it); the numbers review covers it.
- 09:55: the numbers review (Codex `gpt-6.2-sol`, high) of 0660-0663.
- 10:05: the numbers review done: M1-M4 replayed (57, 0, 0, 0) and the
  regression confirmed. Taken: 0660's control time (17 min) and its
  no-pair counts on the ladder's misses, its comparison with the
  invariant engine restated on the same 150 skips (145 against 146);
  0662's absent-arm query count (600), the invariant engine's relatives
  counts (36 and 42 naming group (d), 38 and 44 with group (c)), the
  ladder's stops by place; 0663's clusters (5 and 68) and "new as
  queries"; the diagnostic's checks of duplicate, missing or other-quota
  lines (the rescore is byte-identical).
- 10:00: the orchestrator made this branch the night's last merge.
  Merged master (`cf933ae`, sessions 115-123; `caee5f7`) and
  `s119-composed` (`58dd4c9`, session 119's 0618; `eb831a8`), documents
  in session order; the ladder's pooling is decisions queue item 18
  (items 15-17 are sessions 118, 119 and 123's). Dated notes point to
  0662-0663 where the composed result read as a lead over the ladder
  across breaks (`a112db5`). The ledger already holds session 121's and
  this session's panels (session 119 extended it at 08:32). From 10:03:
  `work/s124/checks.sh` in tmux `s124-checks`: the merged build
  (`work/bin/s124-merged`), both `regress --strict` runs, then
  `scripts/check.sh`.
- 10:31: the full checks of the merged state `eb831a8` passed: both
  `regress --strict` runs with build `work/bin/s124-merged` equal to
  their baselines apart from timing (10:04-10:08 and 10:08-10:23, the
  NAS one with 4,997 and 4,162 detections identical on the two scans
  it holds), and `scripts/check.sh` exit 0 (10:04-10:31); logs
  `work/s124/logs/merged-*.log`. Then `work/s124/READY-TO-MERGE`, and
  the registered renders deleted.
