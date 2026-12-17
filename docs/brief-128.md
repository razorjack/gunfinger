# Session 128 brief: where short plays, broadcast sound and blends are first lost, and the research base on UnmixDB

Written on 2026-12-17 at 02:55, so the plan survives context compaction.
Work autonomously and never stop to ask. Where a decision is needed, take
the conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md` (the first part, and
   "Locate the first loss" and the public account).
3. This file and `docs/session-128-checklist.md` (progress).
4. Experiments 0590 (where the filtered hits go), 0611-0614 (session
   119's panel and mixes), 0400-0402 and 0487 (UnmixDB), `docs/brief-97.md`.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 128: where short plays, broadcast sound and blends are lost, and the research base on UnmixDB

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 128. Branch `s128-first-loss`. Fresh seeds 2280-2289. Experiments 0700-0709. Design-note section 38. Ledger `exposed-128.json`.
- Yours: new analysis scripts; opt-in probes in `crates/gunfinger-eval/src/invariant/` if needed. No change to the engine's matching is expected: this session explains, and proposes at most one change for a later one.
- Time: start about 02:45; WORK-DONE by about 06:30. Lowest priority on the machine: give way to session 126.

#### Why

R trails the ladder on broadcast sound (4 only R, 40 only the ladder, of 150), finds 22 equal-level blends the ladder misses and misses 11 it finds (0613), and loses five plays of 26-30 s in fresh mixes that the ladder finds (0614). Nobody has followed one of those losses from the event points to the rule. The adviser asks for the first place where the evidence goes, before anyone changes anything.

#### Steps

1. Replay from saved chains, lines and reports first (`work/s119/`, `work/s116/dev/`). For each disagreement in both directions (R only, ladder only) on broadcast, both blends and clipping, and for the five short plays: on the true mapping, are the hits missing, spread over too few windows, in lines that do not link, or present and under the rule? One table with counts by cause; blends score both sources.
2. For the causes that dominate, one step deeper, with `event-survival --before-quota` on the same excerpts: lost anchors, lost partners, or the quota (0590 measured 32 candidates per second lost to missing anchors on blends and 21 on broadcast). Broadcast is a chain of effects: render its parts alone (compression, band limit, codec) and find the one that costs the answers.
3. Short plays: the same audio at different phases against the 10 s windows. Report the share lost by phase alone, for both engines, and what a play of 20, 25 and 30 s can hold at best.
4. If one intervention recovers at least half of a class's net deficit on seen data without a new unsupported file, describe it as a candidate with a draft registration for a later session. Do not build it tonight unless it is a change of configuration. If none does, say that the loss is inherent in the design, and why.
5. UnmixDB's open half only (sets 044, 222 and 281; read `docs/brief-97.md` and the notes "Session 97" before touching it; sets 123, 230 and 275 are never opened): R beside the ladder, from 0487's saved chains if they hold quota 40's windows, otherwise by one run. Paired gains and losses and wrong entries by distortion, speed and overlap, clipped and silent cases apart (0400-0402). It is seen, public data: write the result as a recipe that someone outside could repeat (files, seeds, commands, digests), since this may become part of a public account.

The reviewer should look for: causes assigned by looking at the outcome instead of the true mapping, five plays presented as a rate, interventions scored on the excerpts that suggested them, and any contact with the kept sets.

Your final message: the table of causes, what one change could recover at best, the phase result for short plays, the UnmixDB table, and what you would do next.

## The state at the start (02:45)

- Branch `s128-first-loss` at `e278355` (master after the decisions and
  the listening of 2026-12-17), clean. Sessions 125-127 run beside this
  one; session 126 has priority on the machine.
- R is quota 40 (`--invariant-variant query-dense+quota-40`) under A40
  or T3-36 (`--invariant-rule a40-or-t3-36`), without pooling. The
  ladder is the product's default matcher (240 hits in 3 windows).
- Saved evidence: session 119's registered panel (seed 2190; 150
  present excerpts at -3%, renders kept) with quota 40's chains
  (`work/s119/panel/chains/q40.jsonl`), its lines (`lines/q40.jsonl`,
  every asset with lines of at least 10 raw hits, a quarter of the
  quota, in two windows or more) and the ladder's report of the present
  arm (hits, windows and speed per detection; no offsets); session
  119's fresh mixes (seed 2191) with the same files; session 105's
  UnmixDB chains at quota 40 (`work/s105/unmix/q40/`), which 0487 read.
- `event-survival` draws its own excerpts from the 262-track library;
  it cannot be pointed at NAS files. `grid` (session 29) slides brief
  plays across the window grid for the ladder only.

## Plan, with times (written at 02:55)

| Step | What | Planned end |
|---|---|--:|
| First | Reading, this brief, the checklist, CLAUDE.md's item; commit | 03:10 |
| Code | `grid` under `--engine invariant`; broadcast parts as panel conditions and as `event-survival` damages (opt-in); scripts `first_loss.py` (step 1), `unmixdb_r.py` (step 5); review; commit | 04:05 |
| Registration | 0700: classes, runs, the step 4 criterion and its candidate, committed before the runs | 04:10 |
| Runs | step 1 replay; grid (seeds 2280-2282, both engines, 262 tracks); broadcast parts on session 119's present arm (NAS slot; ladder and quota 40); `event-survival --before-quota --broadcast-parts`; UnmixDB reruns (ladder, quota 40 under R) | 05:30 |
| Write-up | experiments 0701-0706; design note section 38, roadmap, notes, status; numbers review | 06:20 |
| End | fmt, clippy, tests of `gunfinger-eval`; `WORK-DONE` | 06:30 |

## Decisions

- **D1, the classes of step 1 (02:40, before any class was counted).**
  `scripts/analysis/first_loss.py` follows the engine that loses a
  source on the recipe's mapping of that source, never on the file it
  named instead: `under the rule` (a chain on the true mapping holds 3
  windows or more), `lines do not link` (lines on it lie in 3 windows
  or more, no chain on it holds 3), `too few windows` (at most 2
  windows, hits reaching the rule's total: 80 raw at quota 40, 240 for
  the ladder), `missing` (the rest). The true mapping is `breaks.py`'s
  (0.25 s, slope 0.006); a beatmatched partner's speed is not stored,
  so its lines count when their slope is within 10% of 1 and their
  reference time at query 0 lies 0.25 s before to 1.5 s after the
  panel's start (the partner is shifted by up to a beat,
  `robust::beatmatched_partner`). R's lines are those of a quarter of
  the quota (10 raw hits) or more, so a third window under 10 hits is
  seen only through a chain. The ladder's side reads its report (hits,
  windows and speed per detection) and, from the seen rerun of D3, its
  lines (5 hits or more).
- **D2, step 2 on other excerpts (02:45).** `event-survival` draws its
  excerpts from the 262-track library and cannot measure NAS files
  without new loading code, so the survival counts by broadcast stage
  are measured on 0590's 24 recordings (seed 2026, seen), while the
  answers by stage are searched on the same 150 excerpts as step 1.
  0590 already gives the survival counts of the blend and clipping.
- **D3, the broadcast stages (02:45).** `robust`'s broadcast processing
  is two compressors and a limiter, encoded as MP3 at 128 kbit/s like
  every condition, control included: it has no band limit and no codec
  of its own, so its parts are the slow compressor, the fast
  compressor, the limiter, and the chain without its fast compressor
  (the adviser's test). They are opt-in panel conditions and
  `event-survival --broadcast-parts` damages. The seen rerun: session
  119's present arm (150 excerpts, a copy of its panel file with these
  four conditions, broadcast, both blends and clipping; the four saved
  conditions' renders hard-linked, so the audio is the same), quota 40
  under the union with chains and break lines (the saved conditions
  must give session 119's chains again) and the ladder with
  `--ladder-lines`, one NAS-scale run at a time in a slot.
- **D4, short plays (02:50).** `grid` (session 29) slides 8 brief plays
  at 2 positions each across the grid, 10-40 s, hard cuts between
  held-out tracks; it now runs under `--engine invariant` too. Seeds
  2280, 2281 and 2282 at 262 tracks (seen recordings), the ladder and
  quota 40 with `--second-grid`. Generated mixes have fades, the grid
  does not, so the step 4 candidate is also scored on fresh generated
  mixes of seed 2283 (32 mixes, seen recordings, not the five plays of
  seed 2191). The five plays of seed 2191 are searched again with
  `--second-grid` as a diagnostic only.
- **D5, the step 4 candidate, named before the runs (02:50).** The second
  grid of windows (session 116's `--second-grid`, windows moved 5 s;
  configuration only): R+grid2 names a file when R does or when a
  second-grid detection passes A40 or T3-36. It is a candidate for the
  short-play class if, on seed 2283's mixes, it recovers at least half
  of R's net deficit against the ladder on plays under 31 s (ladder-only
  minus R-only plays) and adds no wrong entry, with the grid seeds
  reported beside. No candidate is named for broadcast or the blends
  before step 2's numbers; if none fits, the loss is reported as the
  design's.
- **D6, UnmixDB (02:50).** The saved quota-40 chains of session 105 hold
  quota 40's windows, so R is read from them; the systems are also run
  once again with this session's build (the ladder's default matcher
  and quota 40 under the union, `--chain-windows`) so that the public
  recipe names a current commit, and the reruns are compared with the
  saved reports detection for detection. The table reads the rerun if
  they agree.
- **D7, review 1 (03:15).** Codex `gpt-6.2-sol` (high) read the code and
  the three scripts. Taken: a chain with no kept line is no longer
  placed by its speed alone (counted beside the class instead); lines
  that share window, hits and span are all kept; any placed chain of 3
  windows makes `under the rule`; each file of a cluster is classed on
  its own evidence; the ladder's detections count only where its lines
  place them (without lines, only the played excerpt's at its speed; in
  mixes by their reference position); missing ladder queries and lines
  stop the script; the grid counts every confident entry outside the
  brief play as wrong, checks the break lines' quota and the chains
  against the reports; UnmixDB's wrong entries by variant. `grid`'s
  printed span columns keep the ladder's hits (documented, not used).
  `broadcast_parts.py`, written after review 1 began, goes to review 2
  before its numbers are used.
- **D8, review 2 (03:10).** Codex `gpt-6.2-sol` (high) read
  `broadcast_parts.py`. Taken: the panel must hold broadcast and the
  four stages at -3% alone; R must be quota 40 of `query-dense`; the
  ladder's report the default matcher and rungs, each query once and
  exactly the panel's; the survival report seed 2026, 24 files, quota
  40's design, the chain and each stage at two speeds.
- **Running now (03:05).** tmux `s128-seen` (`work/s128/seen.sh`: quota 40
  then the ladder on the seen panel, NAS slot; logs
  `work/s128/logs/seen-*.log`) and `s128-small` (`work/s128/small.sh`:
  grid seeds 2280-2282, mixes 2283 and 2191, survival, UnmixDB; logs
  `work/s128/logs/`). Queue: `work/s128/logs/queue.log`.
- **D9, the queue split (03:45).** The seen runs ended at 03:39 and
  reproduced session 119 on all 600 saved queries for both engines. The
  grid runs take about 15 minutes each on the loaded machine, so the
  survival and UnmixDB steps of `small.sh` run beside it from
  `work/s128/late.sh` (tmux `s128-late`, the same step names, so
  `small.sh` skips them once their logs end in `exit 0`; its last line
  prints "small done" too). Experiment 0701 is written.
- **Done (04:20).** Every run ended with exit 0; the documents and the
  numbers check are committed; `WORK-DONE` holds the branch's head.
