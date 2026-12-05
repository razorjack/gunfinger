# Session 91 brief: version 0 of the invariant engine under the whole protocol

Written on 2026-12-05, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-91-checklist.md` (progress).
3. ADR 0026, the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, experiments
   0299-0303 and the notes' "Session 89".
4. Never open the source code of a fingerprinting implementation, and
   never read anything under `work/panako/`.

## The prompt (verbatim)

> Start session 91 of Gunfinger: version 0 of the invariant engine under the whole 262-track protocol, and an acceptance rule registered from one panel and tested on the others. Session 89 (today; `docs/brief-89.md`, notes "Session 89", experiments 0299-0303, the design note `docs/research/2026-12-05-invariant-engine-design.md`, ADR 0026) built the engine from the papers and measured it on one sweep seed and the three development mixes: 540 of 540 sweep queries and 27 of 27 tracks, as the ladder, with a thinner margin (the weakest right answer has 2.9 times the hits of the strongest other detection; the ladder 6.9) and a provisional acceptance (12 hits on one chain in 3 windows) that is not a rule. Its handoff lists what was not measured: other seeds, key-locked queries, damaged queries, generated mixes, the shared-material panels, leave-outs, the speeds that shift the spectrum by half a bin. This session measures those, beside the ladder on the same queries, and says where each engine finds what the other misses. It changes nothing in the engine's fingerprint: no variant of the transform, the event points, the hash or the lookup. Variants are session 93's, and they will be ordered by what this session finds.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; default jobs (32).
>
> Time box: started about 13:20 on 2026-12-05. Aim to finish everything by about 17:00; session 93 starts on master after you. The deadline is soft: plan against it, scale steps down to fit and record what you cut (the order of step 3's panels is their priority), but do not abandon a run or a step in progress to meet it.
>
> Other sessions at the same time, each in its own git worktree, never touching tracked files or git in this checkout:
> - Session 92 (branch `s92-nas-scale`) builds the invariant engine's store of the NAS collection and studies the search at that scale. From about 13:30 it decodes the NAS collection on every thread at `nice -n 10` for two to three hours, so your runs will be slower: report no time as a measurement today. It writes `work/s92/`, `work/invariant/peaks-nas/` and `work/bin/s92-*` in this checkout. It changes `crates/gunfinger-core/src/invariant/` (the search and the index) and the harness on its branch; to keep the later merge small, do not change the core's `invariant/` files yourself, and put new harness code in new modules where you can.
> - Session 90 (branch `s90-panako`) is finishing its benchmark of the authors' Java software. Never read anything under `work/panako/` (source code the engine's sessions must not see) and leave `work/s90/` and `work/datasets/` alone.
> - `regress` writes into the reports directory it compares, so two sessions must not run it at once: run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`.
> The orchestrator merges the other branches after you finish; do not merge anything.
>
> Environment (check each; the handoff of "Session 89" in docs/session-notes.md has the commands):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, tmux, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Build `work/bin/s89-final/` (master at `5b2b103`). Baselines `session-78-linux` and `session-78-linux-nas`; `regress --strict` fails on any difference. `scripts/check.sh` takes about 13 minutes and has one load-sensitive test (`decode::watch`): rerun it before suspecting a change.
> - The invariant store of the library: `work/invariant/peaks-262/` (265 records; profile `events-v0 ...`; rebuilt by `gunfinger-eval invariant-store` in 48 s). The ladder's stores (`work/peaks`, `~/.local/share/gunfinger/nas-dnb-peaks`) are never written.
> - Run every invariant measurement in a scratch work directory under `work/s91/` that holds a copy of `work/reports/duplicate-clusters.json` under `reports/` (session 89's handoff, item 3); never in the reports directory `regress` compares.
> - Sweep renders for seeds 2026-2028 are in `work/sweep/`; seed 2029 is rendered by the harness on demand into your scratch directory.
> - The standing rules for this work are in `docs/session-rules.md`, "The invariant engine": engine code from the papers only, never the source code of any fingerprinting implementation; the review before code is committed; the ladder identical.
>
> First:
> 1. Read CLAUDE.md and follow its reading list (item 16 for the invariant engine; ADR 0026, 0004, 0006 and 0013; `docs/calibration.md`; experiments 0299-0303; for the panels: experiments 0009 and 0016 for `robust` and key lock, 0020 for generated mixes, `docs/panels/` and the newest experiments on the shared panels' development halves; the notes "Session 89"). Read the core's `invariant.rs` and `invariant/`, and in the harness how `--engine` reaches `sweep`, `scan` and `query-cost` and how `calibrate`, `robust`, `mixes`, `shared`, `scan --leave-out` and `seconds` work.
> 2. Write `docs/brief-91.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-91-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0304-0309, then 0320-0329 (0310-0319 are session 90's, 0330-0339 session 92's).
> 3. Build `work/bin/s91-start`. The start regressions follow docs/session-rules.md (skipped when the build is byte-identical to `s89-final`; record the digests).
>
> Steps:
>
> 1. The harness, tested: `--engine invariant` on the commands step 3 needs, as far as each can be done without touching the core's `invariant/` files: the margin report (`calibrate` or its equivalent for the invariant engine's evidence), `robust`, `mixes` (generated mixes), `scan --leave-out`, the shared panels' development halves (`shared` and, if it fits, `shared-mixes`), `seconds`, and a way to run the sweep at chosen speeds (for the half-bin speeds of 0299) and with key-locked renders. Where a panel needs files of the other library (the shared panels' extra files), build invariant records for exactly those files into a small store of its own under `work/s91/`, decoding them from the NAS read-only; do not use or wait for session 92's store. With `--engine` not given, every output and both regressions stay byte-identical. Review before the commit (the rule below).
>
> 2. The acceptance rule, registered and committed before any run of step 3. Its form: hits on one chain and windows, as the provisional one, plus a possible tier if the data support one. Its values come from the calibration set only, by the procedure of `docs/calibration.md` and ADR 0013 applied to the invariant engine's evidence: sweep seed 2026 (0301's distribution: weakest right 47 hits in 3 windows, strongest other 16 hits in 2), the Stakka scan and Stakka's leave-outs (run the leave-outs first; they are part of the calibration set, as in the brief's section 7.4). Say how many recordings the rule rests on. It is a provisional rule for these measurements, not a product rule; the product does not change.
>
> 3. The panels, version 0 with the registered rule, each beside the ladder's result on the same queries (from the baselines and saved reports where they exist, otherwise the ladder run with your build in the same scratch directory). In this order:
>    a. Sweep seeds 2027, 2028 and 2029: right, wrong, held-out, speed error, the margin.
>    b. The sweep at the half-bin speeds (shifts of 0.5, 3.5 and 7.5 bins, both signs), seed 2026: 0299 predicts about half the hits of a whole-bin speed. Does any query fall below the rule?
>    c. Key lock: the sweep's panel rendered key-locked at the sweep's tempos, and `robust`'s key-lock conditions. The ladder needs its second ladder for this; the invariant engine does not.
>    d. `robust`: every condition (filters, echo, clipping, noise, low bit rates, blends at -6 and 0 dB, needle skips, ramps), confident counts per condition for both engines. Experiment 0014 expected triplets to lose about half their evidence under heavy damage: this is the test.
>    e. Generated mixes (seed 2026's, and a fresh seed's if time allows): plays found, wrong, position error; by name, the plays only one engine finds. Then `seconds` on both.
>    f. The scans of `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23` under the registered rule (0302 used the provisional one), and Stakka's leave-outs if not already in step 2.
>    g. The shared panels' development halves: with the played recording indexed and left out, how often a related version is confidently wrong, for both engines. 0301 saw the Stakka remix of Clockwork reach 7 hits where the ladder gives it 91-100: is shared material weaker under this engine in general, or was that one case?
>    The validation halves stay unsearched. Name every development set explicitly.
>
> 4. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings or relation families it rests on: the rule; then the panels, grouped as they read best. One closing experiment or a table in the notes: per panel, both engines side by side, and what each finds that the other misses.
>
> 5. Documents: the roadmap's "The invariant engine" item and active queue item 12 (state, next step, the few current numbers); `docs/calibration.md` only with a short section naming the invariant engine's provisional rule and what it rests on; `AGENTS.md`'s module map for new harness modules. In the handoff: the variants ordered by what this session found (which loss matters on which panel), for session 93.
>
> 6. Wrap-up: a "Session 91" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; `regress --strict session-78-linux` and `regress --strict session-78-linux-nas` identical with the final build (`work/bin/s91-final/`), each under the `flock` above; `docs/pair-verdicts.txt` unchanged; `git status` clean. Commit. Your final message: the rule and what it rests on, each panel's numbers beside the ladder's, what each engine finds that the other misses, and the order of variants you recommend.
>
> The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-91.md`, ADR 0026 and `AGENTS.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the scoring and in how the invariant engine is wired into each command, for any path by which the ladder's output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes; try Codex again at the next review. The order is code, review, fixes, commit, then the scored runs. Commits of documents only need no review; a last review of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - The ladder engine's behaviour does not change: no threshold, parameter, rule, default or output change. The invariant engine's fingerprint and search do not change either; only its acceptance rule is set, in the harness or wherever version 0 holds it.
> - No new crates, no SIMD, no `unsafe`.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Give tmux sessions names that are not prefixes of each other, and start them with `s91-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change. List questions for listening instead.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (the other sessions', and a `systemd-inhibit` the user may run).
> - Scratch data goes under `work/s91/`; delete renders you no longer need.
> - Commit after each step that changes tracked files.

## State at the start (13:15)

- Master at `5b2b103`, `git status` clean. FFmpeg 9.0.2.
- `work/bin/s91-start/` built from `5b2b103`: `gunfinger`
  `9c799f864648...`, `gunfinger-eval` `19548fb87200...`, byte-identical
  to `work/bin/s89-final/`. The ladder's stores were not rebuilt, so by
  `docs/session-rules.md` the start regressions are skipped.
- The invariant engine as session 89 left it: `--engine invariant` on
  `sweep`, `scan` and `query-cost`; the provisional rule
  `INVARIANT_RULE` (12 hits in 3 windows, possible from 6) in
  `crates/gunfinger-core/src/confidence.rs`, outside `invariant/`.
- Ladder reports to compare against: `work/reports/` (the regress
  directory: sweep 2026, the three scans, both leave-outs,
  `robust-seed-2026.json`, `mixes-seed-2026..2029.json`), the baseline
  `session-78-linux`. Ladder sweeps of seeds 2027-2029 are run with this
  session's build in the scratch directory.
- Load: session 92 decodes the NAS on every thread at `nice -n 10`, so
  no time measured today is a measurement.

## Plan with times

| Time | Work |
|---|---|
| 13:15-13:30 | brief, checklist, CLAUDE.md; commit |
| 13:30-14:45 | step 1, the harness: one new module that holds either engine's index and search, wired into `scan --leave-out`, `robust`, `mixes`, `seconds`, `shared`; the sweep at chosen speeds and key-locked; a margin report for the invariant reports |
| 14:45-15:05 | review (Codex `gpt-6.2-sol`, high), fixes, `scripts/check.sh`'s parts, commit |
| 15:05-15:30 | step 2: the calibration runs (Stakka leave-outs first, then the Stakka scan, sweep 2026), the rule, its review and commit |
| 15:30-16:25 | step 3 a-g in their order; experiments as they finish |
| 16:25-17:00 | documents, notes, final build and final checks |

Cuts, decided in advance if time runs short (in this order): a fresh
generated-mix seed; `shared-mixes`; `seconds`; the shared panel 2.

## Decisions

- D1 (13:15). Start regressions skipped: `s91-start` is byte-identical
  to `s89-final` and the stores are unchanged (digests above).
- D2 (13:30, the harness design). The invariant engine reaches
  `robust`, `mixes`, `shared` (and `seconds`, which reads `mixes`'s
  reports) through one new module, `invariant/in_place.rs` in the
  harness: each command builds the ladder's index as before, and under
  `--engine invariant` an invariant index of the same assets in the same
  order beside it, so an `AssetId` names one file under either engine and
  the command reads, scores and reports both alike. Only the search call
  is switched. The ladder's index is still built (for its list of assets
  and, in `shared`, the peak verifier's diagnostic). The alternative, a
  second runner per command as session 89 wrote for `sweep` and `scan`,
  would copy each command's plan, render and scoring code.
- D3 (13:30). `scan --engine invariant --leave-out` extends session 89's
  invariant scan (same report, with the left-out tracks and files), so
  that its scans and leave-outs keep one report format; `calibrate
  --engine invariant` (`invariant/margin.rs`) reads those reports and the
  invariant sweep reports, counts their evidence under `Pass::Invariant`,
  prints `calibrate`'s two blocks and a table by windows.
- D4 (13:30). `sweep --speeds half-bin` (the six speeds of 0299 that
  shift the spectrum by ±0.5, ±3.5, ±7.5 bins) and `sweep --speeds
  key-lock` (the sweep's nine tempos, key-locked with `atempo`, rendered
  under `sweep/seed-N/key-lock/`) for both engines; the ladder runs them
  with both ladders, its default.
- D5 (13:30). `mixes --engine invariant` refuses `--kind drops`, which
  searches indexes of its own; `shared --engine invariant` refuses
  `--harmonic`. `mixes`' saved detections gain an `invariant` flag
  (skipped when false, so ladder reports are unchanged), because
  `mixes` and `seconds` re-derive a play's level from the stored counts.
- D6 (13:30). The shared panels' extra files (the 109 NAS files of
  session 85's `work/s85/stores/other`, a ladder store) get invariant
  records from a new command, `invariant-other-store`, decoded from the
  NAS read-only into `work/s91/invariant-other/` (at most 1,000 files);
  `--invariant-other-peaks-dir` names it for `shared`.
- D7 (13:40, the review of step 1). Codex `gpt-6.2-sol` at high effort
  (no usage limit) reviewed the harness diff and found no path that
  changes the ladder's output; eight findings, all taken:
  (1) `invariant-other-store` refuses a store that is the other
  library's ladder store or holds any record not of event points;
  (2) the invariant scan report keeps every false candidate (the
  ladder's keeps ten), through `scoring::unmatched`; (3) the other
  library's invariant records are loaded by the ladder store's assets
  (path, size and time), the two stores must name one library, and the
  builder checks each file's size and time before decoding it; (4)
  `seconds --engine invariant` reads only reports of `mixes --engine
  invariant` and writes under `seconds/engine-invariant/`; (5) the
  margin's identifying detection is the strongest confident right one
  (per sweep query; per track, the strongest credited), else the
  strongest right one; (6) no ladder saved index is read or written
  under the invariant engine; (7) `robust --engine invariant` refuses
  index variants; (8) half-bin speeds are named to the hundredth, and
  the summaries of `robust` and `mixes` name "the invariant engine".
- D8 (13:45, before any calibration result was read: the procedure of
  step 2). The calibration set is sweep seed 2026 (60 indexed and 20
  held-out recordings at nine speeds), the Stakka scan and its two
  leave-outs (`--leave-out 3 --seed 2026`, `--leave-out 11 --seed
  2026`), all under `--engine invariant` in `work/s91/cal`, read by
  `calibrate --engine invariant`. The rule's form is the ladder's:
  confident at H hits on one chain in at least 3 windows (the window
  condition is not library-dependent, `docs/calibration.md`). H is set
  as the register sets the ladder's: about twice the strongest false
  candidate of the calibration set, whatever its windows (audio not in
  the index included), rounded up to a multiple of 5, and it must lie
  below the weakest identifying detection; if twice the strongest false
  reaches the weakest identifying, H is the geometric mean of the two
  and the collision is reported as a failure of hits alone to separate
  them. A possible tier is registered only if the data support one: its
  threshold P is twice the strongest false candidate that is not a
  documented remix or version of the played recording (documented: a
  relation named in `docs/calibration.md`, ADR 0006, experiments 0006,
  0291 or `docs/same-titles.txt`; anything else counts as unrelated),
  rounded up to a multiple of 5, and the tier exists only if P is
  below H; otherwise there is no possible tier (P = H).
- D9 (13:55, step 2). The procedure of D8 on the calibration set
  (experiment 0304) gives confident at 40 hits in 3 windows, possible
  from 35, set as `INVARIANT_RULE` in `crates/gunfinger-core/src/confidence.rs`
  (outside `invariant/`). Three end-to-end tests on synthetic tones in
  `crates/gunfinger-core/src/invariant.rs` asserted levels of the
  provisional rule; they now assert the same floors of hits (12 in 3
  windows, 6), since a calibrated rule is not what they test. Reviewed
  by Codex `gpt-6.2-sol`, high: no blocking findings; two comments
  clarified.
- D10 (14:00, the time box). Two cuts, in step 3's order: `mixes` ran
  on seed 2026 only (no fresh seed), and `shared-mixes` was not run
  under either engine; the shared panels' development halves ran with
  `shared` alone. The step-1 harness has no `shared-mixes --engine
  invariant` path (`ENGINE_COMMANDS` refuses it).
- D11 (14:25, the final checks). The comparison of the product's
  Stakka report ran `s89-final` and then `s91-final` with an empty
  `--config`, so with the default cache: the first run found the saved
  product index at `~/.cache/gunfinger/indexes/peaks-f6a63326e935e0d3.index`
  built for another track-length range and rebuilt it in place (a cache
  of the product's, rebuilt from `corpus/library`'s peaks, which were
  read and not written). Both reports are byte-identical, on standard
  output and in the saved report.
- D12 (14:30, the last review). The review of the experiment files'
  numbers against the reports started on Codex `gpt-6.2-sol` (high),
  which stopped at once on a usage limit; by the review rule it runs on
  the fallback, Claude Opus 5.5 at effort high.
  The first pass (0304-0309) found 11 mismatches in 0304-0308, the
  second (0320, 0321 and the corrections) 7 and 2 minor in 0320-0321
  and none in the corrections; every one was checked against the
  reports and corrected before the commit.
