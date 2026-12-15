# Session 114 brief: where each engine wins on new recordings, against a ladder of the same range

Written on 2026-12-15, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-114-checklist.md` (progress).
3. The notes "Session 109"; `docs/brief-109.md` (its registration and
   decisions D1-D14); experiments 0307, 0432, 0503 and 0510-0514; the
   adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md`
   (executive summary, "Ranked sessions" item 5, "What I would publish
   and what would change my mind").
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 114 of Gunfinger: on recordings never used as queries, at the NAS collection's size, test the record's own predictions of where each engine wins, with a ladder of the same range of speeds and the costs beside. It belongs to tonight's run of the invariant-engine work (ADR 0026), which follows an outside review of the record. It is a short session that reuses session 109's panel command.

Where the work stands (notes "Session 109"; experiments 0510-0514; earlier 0307, 0432, 0486, 0503): session 109 built `gunfinger-eval invariant-nas panel` and `scripts/analysis/nas_panel.py` (a panel of excerpts of the collection's own files in arms, rendered under named conditions at named speeds, searched by the invariant engine and, with `--ladder-index`, by the ladder's default matcher on its saved NAS index, read only), and `scripts/analysis/query_ledger.py` (which clusters have served as queries). Its panel of 540 new recordings had four conditions (control, clipping, high-pass at 1 kHz, a blend at -6 dB) at speeds inside 0.92-1.08. There the ladder answered 565 of 640 present queries and the invariant engine's union rule 453: every high-pass query against 44, clipping 107 against 104, blends 138 against 147. So on new recordings and inside the ladder's range the ladder leads, except on blends. The cases the record says favour the invariant engine were not in that panel: on the corpus's recordings (262 tracks) it led under a pitch ride (80 of 80 against 24), under loud noise and on blends (0307), and beyond 8% of speed under key lock (414 to 430 of 480 against 386 for a ladder with 55 extra rungs, which in turn answered 480 of 480 turntable queries against 450; 0432). All of that rests on the corpus's roughly 262 recordings, which every rule was tuned on.

What the outside review asked (its report: `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md`, untracked until session 112 merges a copy into `docs/research/`; read the executive summary, "Ranked sessions" item 5 and the last section, "What I would publish and what would change my mind"): price the extra range fairly. Of the hybrid's 256 extra answers on damaged queries, 237 came from speeds outside the default ladder, which more rungs also reach; the invariant engine's real advantage may lie in key lock, damage, overlap or cost, and that should be shown against a ladder of the same range, with each engine charged for every stage it runs. This session produces that table on new recordings.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s114-engines-on-new-recordings`, made from master at `e2039e6` (sessions 104 to 110 merged). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (session 109's handoff has the commands). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s114/`; builds go to your worktree's own `target/` and to `work/bin/s114-*/` there. Other sessions are finishing or working tonight in their own worktrees and merge before or after you: session 111 (search cost with identical output; every file under `crates/gunfinger-core/src/invariant/` and `crates/gunfinger-core/src/invariant.rs`), session 112 (the union rule in the harness; `invariant/variant.rs`, the rule, what reports record, `window_rule.py`), session 113 (a restricted search of mixes; `external-mixes` and the scan). You own `nas_panel.rs`, the panel arm of `commands/invariant_scale.rs`, `nas_panel.py` and `query_ledger.py` (session 109 has ended). Change no file of the core engines. Leave the others' scratch directories and tmux sessions (`s111-`, `s112-`, `s113-`) alone; read `work/s109/` freely.

The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (16 cores, 32 threads; CPU n and n+16 share a core), 64 GB RAM. CPUs 12-15 and 28-31 are for session 111's timed runs alone until it ends. Start every build, check and run of yours as `taskset -c 0-11,16-27 nice -n 15 ...`, with at most 12 jobs, and keep at most 2 NAS-scale runs going at once. Your times are indicative on a shared machine: report cost as seconds of search per query from the reports, with the rungs or the range each system searched, and say that the machine was shared; session 111 is cutting the invariant search's time tonight with identical results, so name the build you measured.

Time box: started about 07:05 on 2026-12-15. Aim to have every run finished and written up by about 10:10; everything, the merge included, ends by 11:00. The deadline is soft for a step in progress, but start no run that cannot finish and be written up by then. Size the panel by a pilot. The cut order, recorded when used: first the ladder with extra rungs runs only the conditions beyond 8% of speed; then fewer clusters (not fewer than 60); then the conditions of least interest (say which, before the run).

Environment (check each; session 109's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock).
- The invariant stores `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, the ladder's NAS store and `work/indexes/library-nas-dnb-peaks.index`: read only, never rewritten. The NAS share `/mnt/atlas` is read, never written.
- Fresh seeds: yours are 2140 to 2149. Panel files stay under `work/s114/panels/`, where the ledger finds them.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s114-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).

First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, the notes "Session 109", `docs/brief-109.md` (the registration and its decisions), experiments 0307, 0432, 0503, 0510-0514, the adviser's sections named above). Write `docs/brief-114.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-114-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0560-0569.

Steps:

1. The predictions, registered in the brief and committed before any query of the panel is searched. The panel: a present arm only, of clusters that no panel has used as a query (the ledger, session 109's 540 clusters now among the seen), one 30 s excerpt each, drawn by seed 2140; at least 60 clusters, 100 if the pilot allows. The conditions, each from an existing recipe of `robust` or the sweeps where one exists (say which, and what you had to add): inside 0.92-1.08, a control; a pitch ride; noise at the loud level 0307 names; blends at 0 dB and at -6 dB, beatmatched where the recipe offers it; key lock at two tempos; a needle skip; and beyond 8%, turntable and key-locked plays at -15%, -10%, +10% and +15%. The systems, on the same renders: the invariant engine's version 1 under the rule of 50, A58 and the union (one run with `--chain-windows`), with the default range for the conditions inside it and with `--invariant-speeds 0.80..1.30` for all conditions; the ladder's default matcher; and the ladder with extra rungs covering the same range (the option session 100 used at 262 tracks, `--extra-rungs`; say what range it gives and that it is symmetric), if the panel command can pass it to the ladder's matcher on the saved index without writing an index (the rungs change the query's analysis only; if it cannot be done in the time, say so and report the 262-track figures of 0432 beside). For each family of conditions write the prediction the record supports (which system answers more, from which experiment) and what margin counts as confirmed: a difference of at least 2 percentage points of the family's queries in the predicted direction, counted per query and shown per cluster; a smaller difference is "no difference shown". Errors as session 109 fixed them, groups (a) to (d), for every system; a confident detection of group (d) is listed by name for the user and no verdict is written.

2. The harness: the conditions and speeds the panel lacks and the ladder's extra rungs, opt-in, with tests; session 109's panel and its report reproduce byte for byte apart from fields that record time (check on a small slice). Review before commit (below). Then the runs, once each.

3. The table: per family of conditions and system, right answers of the family's queries, per cluster too; paired gains and losses between the best invariant rule and each ladder; the answers only one engine gives; the union of the two engines' confident answers as a ceiling; errors by group; seconds of search per query for each system and what each searched (rungs, range, postings read where the report has it). Then each prediction: confirmed, not shown, or reversed.

4. The outcome, written for a reader who asks what the second engine is for: on new recordings, which conditions the invariant engine wins against a ladder of the same range, which it loses, and what each costs; and what that says about its place (a second stage behind the ladder for named conditions, or nothing the ladder with more rungs does not do). Written into the roadmap's "The invariant engine" item and the design note (a new section 24; sessions 109 to 113 take 19 to 23). No default changes and nothing enters the product.

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings and clusters it rests on: the predictions and the panel; the runs by family; the outcome with the costs.

6. Documents: a "Session 114" section at the end of `docs/session-notes.md` with its index line and a handoff; the ledger extended as session 109's handoff says (the committed compact copy too); a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; both `regress --strict` runs identical under the `flock`; `git status` clean.

7. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s114/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s114/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left (renumber your design-note section if needed); conflicts in code keep both sides' behaviour and are shown to the reviewer; run `scripts/check.sh` and both `regress --strict` runs; then write `/home/razorjack/Projects/opensource/gunfinger/work/s114/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:35, merge what master holds then, do the same checks, write the file and say so.

Your final message: the panel's size; the table by family and system; each prediction with its numbers and whether it was confirmed; the answers only one engine gives; errors by group with every group (d) detection by name; the costs; what you cut; and what you would do next.

The review (the standing rule): when a step's code is written (the scoring scripts included) and before it is committed or its numbers are used, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-114.md`; never open anything under `corpus/` or `work/panako/`; look for a condition rendered otherwise than its recipe says (speed and key lock above all), for a cluster seen before let into the draw, for systems searched on different renders or different index contents, for defects in the scoring's groups and denominators, for a prediction or margin that could have been shaped by the results, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- Neither engine's behaviour changes; no default changes. No new crates, no SIMD, no `unsafe`.
- Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s114-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written; no ladder store, saved index or cluster is written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change. `corpus/` is private and never committed.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## The state at the start (07:05)

- Branch `s114-engines-on-new-recordings` at `e2039e6`, clean. Load
  average about 20 (sessions 111 and 113 running: tmux `s111-check`,
  `s111-screens`, `s113-unmix`).
- The panel command (`invariant-nas panel`, `nas_panel.rs`) renders
  four conditions (`control`, `clipping-12db`, `high-pass-1khz`,
  `blend-<level>db`), each at every speed of the panel's
  `speeds_percent`, and refuses a speed beyond 8%. With `--ladder-index`
  it searches the ladder's matcher with `harness.rungs()`, so the global
  `--extra-rungs` already reaches the query's analysis there, but the
  report neither records the rungs nor goes to another path (a run with
  extra rungs would overwrite the default ladder's report), and the
  invariant path ignores the option silently.
- `robust` (`robust.rs`) holds every recipe this session needs:
  `pitch-ride-2pct` (`Ramp`: the speed rises by 2% over the excerpt from
  the base speed), `pink-noise-snr-0db` (the loud level of 0307),
  `blend-0db`, `blend--6db`, `beatmatched-0db`, `beatmatched--6db`
  (the partner at the excerpt's tempo, its beats on the excerpt's),
  `key-lock<+-n>pct` (`atempo`, its own speed), `needle-skip-2s` and
  turntable plays at their own speed (`Speed`). Its base speeds are
  0.95 and 1.03.
- The extra rungs: `--extra-rungs K` extends each of the ladder's two
  ladders (turntable and key lock, 41 rungs each from 0.92 to 1.08 a
  step of 0.004 apart) by K rungs past either end. Covering 1.30 needs
  K = 55, which gives 0.70..1.30 (151 rungs per ladder, 302 in all,
  against the default 82): symmetric, so its slow side reaches 0.70
  where the invariant engine's wide range stops at 0.80.
- The ledger in `work/s109/ledger/` lists 1,084 exposed clusters,
  session 109's panel included (handoff item 4).
- Timing from session 109 (machine shared, 12 jobs): version 1 on the
  default range 6.1 s of search per query with every job busy, on
  0.80..1.30 13.8 s; the ladder's default matcher 4,320 queries in
  1:04:37 beside version 1. 0432: the ladder on 302 rungs costs 3.81
  times its search on 82 at 262 tracks.

## Plan with times

| Until | What |
|---|---|
| 07:40 | Brief, checklist, CLAUDE.md; commit |
| 08:30 | Step 2's code: the conditions with their own speeds, `--conditions`, the extra rungs recorded in the report and its path; the draw's design for this session; tests; build; the byte-for-byte check on a slice of session 109's panel |
| 08:50 | Pilot on seen recordings (sizes); review of the code (Codex) beside it; fixes; commit |
| 09:00 | Step 1: the registration (predictions, margins, sizes) committed; the draw; renders |
| 10:00 | The runs, once each, at most two NAS-scale runs at once; the scorer written and reviewed while they run |
| 10:15 | Scores, experiments 0560-0562, roadmap, design note 24, notes, status; numbers check |
| 10:35 | Final checks (`check.sh` beside the runs once the code is final; both `regress --strict`); WORK-DONE |
| 11:00 | The merge on MERGE-NOW; checks; READY-TO-MERGE |

## Decisions

(Each decision is added here as it is taken.)

## Running now

- From 07:04: `work/s114/build-start.sh` under tmux `s114-build`: a
  release build of the start head into the worktree's `target/` (log
  `work/s114/logs/build-start.log`).
