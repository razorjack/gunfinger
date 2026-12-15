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

- **D1. The ledger and the draw's exclusions.** `query_ledger.py
  ledger` rerun at 07:10 into `work/s114/ledger-start/` lists the same
  1,084 exposed clusters as session 109's final ledger (sessions 110,
  111 and 113 added only sweep panels of corpus recordings, already
  exposed). The draw reads that ledger (`--exposed`); the panel file
  records it (`exposed_from`). Session 109's rules of eligibility
  (brief 109, D3) apply unchanged: one excerpt of 30 s per cluster,
  starting uniformly between 15% of the file and 85% less 30 s.
- **D2. The conditions, each `robust`'s recipe under its own name**
  (`robust.rs`; the panel renders them through the same functions,
  made visible to the crate, with no change to `robust`'s behaviour):
  `control`; `pitch-ride-2pct` (`Ramp`: native-speed audio resampled so
  that the speed rises linearly from the base speed to 2% above it over
  the 30 s); `pink-noise-snr-0db` (the loud level of 0307, where the
  invariant engine answered 12 of 80 and the ladder none; the noise is
  seeded by the panel's seed XOR the excerpt's number shifted by 8, as
  `robust` seeds it with its own seed); `beatmatched-0db` and
  `beatmatched--6db` (`robust` offers beatmatching, so the blends are
  beatmatched: the partner is the next excerpt of the panel, brought to
  the excerpt's tempo with its beats on the excerpt's, or played at the
  excerpt's speed unmatched where no tempo is found, as `robust` does);
  `needle-skip-2s` (2 s of output dropped at mid-excerpt); `key-lock-5pct`
  and `key-lock+5pct` (`atempo` at 0.95 and 1.05, `robust`'s key lock);
  and beyond 8%, `speed-15pct`, `speed-10pct`, `speed+10pct`,
  `speed+15pct` (turntable, `robust`'s `Speed`) and `key-lock-15pct`,
  `key-lock-10pct`, `key-lock+10pct`, `key-lock+15pct`. Every condition
  except the key-locked and turntable plays is rendered at `robust`'s
  base speeds, 0.95 and 1.03 (a pitch ride from 0.95 to 0.97 and from
  1.03 to 1.05, inside the default range); those plays at their own
  speed only. 22 queries per excerpt: 14 inside 0.92-1.08, 8 beyond.
  Every render is encoded as MP3 at 128 kbit/s after the limiter, as
  session 109's. What had to be added: the panel's parsing, rendering
  and checks of these names (an own speed must lie in -20%..+30%, the
  widest range searched), the panel's `seed` for the noise, and nothing
  in `robust` beyond visibility.
- **D3. The systems.** Version 1 (`query-dense`, quota 20) on the
  default range, searching the 14 inside queries of each excerpt
  (`--conditions`, the report lists them); version 1 with
  `--invariant-speeds 0.80..1.30` on all 22; both with
  `--chain-windows`, scored under R50, A58 and U ("A58 or T3-44") from
  the same detections. The ladder's default matcher (both ladders, 82
  rungs) on all 22. The ladder with `--extra-rungs 55` (both ladders
  extended symmetrically to 0.70..1.30, 302 rungs; its slow side
  reaches 0.70, past the invariant engine's 0.80) on its saved NAS
  index, read as it is: the rungs change only the query's analysis.
  The panel command passed `--extra-rungs` to the ladder's matcher
  already; the report now records the rungs (`rungs`) and goes to
  `extra-rungs-55/` beside the default ladder's, and `invariant-nas`
  refuses `--extra-rungs` anywhere but `panel --ladder-index`.
- **D4. Seconds per query.** Each query's report row now records its
  analysis and search seconds (`search_seconds`, decoding left out, as
  the mean already was), so that the costs can be compared on the same
  queries when two systems searched different parts of the panel.
- **D5. The byte-for-byte check** (step 2): session 109's panel cut to
  its first 4 present excerpts (32 queries, `work/s114/check/slice.json`)
  rendered and searched by build `s109-final` and build `s114-a`, each
  in its own work directory: renders compared by SHA-256, reports and
  chain lines compared after removing the fields that record time
  (`index_build_seconds`, `mean_search_seconds`, the new
  `search_seconds`) and the work directory's prefix in render paths.
  Result (07:22, `work/s114/check/compare.txt`): 32 of 32 renders
  identical, both reports and the 32 chain lines identical apart from
  those fields; the only new field in a row is `search_seconds`.
- **D6. The pilot** (seen recordings: `nas_panel.py pilot --design
  s114 --seed 2149 --present 4`, 4 exposed clusters with no corpus
  file, 88 queries; build `s114-a`, 6 jobs per run, two runs at once,
  load average 55-65). Seconds of analysis and search per query (mean
  over the run's queries, each query on one thread) and wall time:
  the ladder 7.49 s (2:11 wall), the ladder with 55 extra rungs 30.51 s
  (8:44, 4.1 times the default ladder), version 1 on 0.80..1.30 14.64 s
  (8:04, index 243 s). Every condition rendered; one excerpt's partner
  could not be beatmatched (164 and 136 bpm) and played unmatched, as
  `robust` does. Projected for 100 clusters with 12 jobs (about 0.6
  times the wall per query of 6 jobs, under this load): version 1 on
  0.80..1.30 over 2,200 queries about 60 minutes and on the default
  range over 1,400 about 20, one after the other; the default ladder
  over 2,200 about 30 minutes, and the extended ladder over 2,200 about
  130, or over the 800 queries beyond 8% about 47.
- **D7. The size and the first cut.** 100 clusters (the prompt's
  preferred size). The extended ladder over every condition would end
  near 10:35, past the write-up, so the cut order's first cut is taken:
  **the ladder with extra rungs searches only the 8 conditions beyond
  8%** (`--conditions`, its report lists them). Its comparisons inside
  the default range are then not judged (the registration says so), and
  the default ladder is the ladder of the same range there. If both
  queues end by 09:15, the extended ladder also searches the pitch
  ride, the noise and the two blends (8 queries per excerpt, about 45
  minutes), reported as secondary; otherwise not.
- **D8. The review of the harness code** (Codex `gpt-6.2-sol`, high;
  no fallback needed): four findings and two notes, all taken before
  the commit. (1) A search of part of the conditions now writes
  `panel-<name>-<n>-conditions.json`, so it never replaces a whole
  panel's report. (2) A draw of another design than session 109's
  needs `--exposed` (the old ledger is no longer a silent default).
  (3) A needle skip whose decode is shorter than 17 s is a render error
  instead of a panic. (4) The panel's condition names must be written
  as the harness writes them (`speed+010pct` is refused), and
  `--conditions` is checked before rendering. `rustfmt` applied; the
  module comment names the conditions' own speeds. The reviewer found
  every registered recipe matching `robust`, no change to session 109's
  recipes, order or serialisation apart from `search_seconds`, and the
  systems on the same render paths. The fixes do not touch the old
  conditions' renders or the whole panel's report path; the slice check
  is repeated with the committed build in the final checks.
- **D9. The review of the scorer and the registration** (Codex
  `gpt-6.2-sol`, high; started about 07:36 and finished by 07:39,
  while the panel's renders were made and before any of its queries was
  searched): seven findings, all taken.
  (1) The scorer refuses any panel but the registered one (its
  SHA-256) unless `--pilot` is given. (2) A level or ladder verdict can
  leave answers only the invariant engine gives: each judged pair now
  carries its gains, losses and ceiling (right under either system),
  and the pooled count over both ranges and both ladders is named as
  pooled. This clarifies the registration's "What each outcome means":
  a family's verdict says which system answers more; the pair's gains
  say what the invariant engine adds there, whatever the verdict. The
  predictions, comparisons and margin are unchanged. (3) The scorer
  checks each query's file, the rule's whole text and the index audit
  (nothing left out, the whole collection and the corpus loaded), and
  records the SHA-256 of every render searched. The default ladder's
  report does not record `--ladder`; `panel.sh` passes none, so both
  ladders (82 rungs) were searched. (4) D7's secondary report, if it
  is made, is scored with `--x55-inside` and its judgements are marked
  as from the secondary run. (5) Families show how many clusters
  answered 0, 1 or 2 of their queries; errors count group (a) too; a
  query without its seconds is refused. (6) Two citations are
  narrowed: 0503's wide NAS sweep was of turntable plays at -20% to
  +30%, so it supports the turntable family against the default ladder
  directly and the key-locked family only by extension; its 28 against
  22 on blends at 0 dB is the invariant engine alone against the joint
  rule (ladder or clause B), under a label wider than 0307's
  beatmatched row. (7) A comment and a split list were removed. The
  registration commit `9ef80e6` named the review's model in its message,
  which this session's rules forbid; history is not rewritten, and no
  later commit names a model.
- **D10. The numbers check before the final commit** (Codex
  `gpt-6.2-sol`, high): no count, point, verdict, digest or time
  wrong; findings on claims and wording, all taken. (1) The blends
  hold unmatched renders: `robust`'s helper also plays the partner
  unmatched when matching would move it more than 10% from its native
  speed, which D2 did not say. The render log lists 32 of 200 renders
  per level in 29 excerpts, every one for that reason (a tempo was
  found each time). A post-hoc split, not registered: on the 142
  queries of the 71 excerpts with both renders beatmatched, U against
  the default ladder is +9.9 points at 0 dB (64 against 50) and -0.7
  at -6 dB (121 against 122). (2) The panel does not establish why
  each engine wins: the causes are 0307's explanations, and the
  secondary tested one extension of the ladder (55 rungs). The
  documents now say so. (3) The registration's sentence that a level
  or ladder verdict means the engine adds nothing is read with D9: the
  paired gains are reported for every family (for example 14 answers
  at -6 dB and 15 key-locked plays beyond 8% that only the invariant
  engine gives). (4) `inv` and `wide` agree on which queries are right
  under each rule, but their confident files differ on 7, 6 and 9
  queries (R50, A58, U); beyond 8% 31 queries are answered by only one
  of `wide` U and `x55`. (5) The Konverge minimix was not confident on
  the needle skip; whether it holds the played audio, and whether the
  Kid Lib detection comes through the partner, needs listening. 4 of
  the 20 inside detections are also the ladder's. (6) 0503's sweep
  covered -20% to +30% without the default range (the table's
  "+-10..30%" is corrected here); 0512 had already shown a blend
  advantage at -6 dB on new recordings and 0432 the extended ladder
  beyond 8% at 262 tracks. (7) The memory figures are peak process
  memory, not index memory; the index builds took 154 and 214 s. (8)
  The invariant seconds include writing the `--chain-windows` lines.
  The prompt above is the orchestrating thread's, kept verbatim as it
  asks; it quotes no words of the user.

## The registration (written before the draw of the scored panel)

**The panel.** `nas_panel.py draw --design s114 --seed 2140 --present
100 --absent 0 --relatives 0 --exposed
work/s114/ledger-start/ledger.json` into
`work/s114/panels/s114-panel-seed-2140.json`, run once; its SHA-256 and
counts are committed before any of its queries is searched, and the
seed is not changed after it is seen. A present arm only: 100 clusters
that no panel has used as a query (D1), one excerpt each, 22 queries
per excerpt (D2).

**The systems** (D3), on the same renders: version 1 on the default
range (inside conditions; `inv`), version 1 on 0.80..1.30 (all
conditions; `wide`), each under R50, A58 and U from one run with
`--chain-windows`; the ladder's default matcher (`ladder`, 82 rungs);
the ladder with 55 extra rungs (`x55`, 0.70..1.30, 302 rungs). U is
fixed as the best invariant rule for the paired comparisons (0512: U
answers at least as many damaged queries as R50 and A58, losing none).
Scored by `scripts/analysis/engines_panel.py` (reviewed before its
numbers are read).

**Right, and the groups.** As session 109 fixed them (brief 109, D6):
a query is right under a system when it has a confident detection of
group (a) (the played cluster) or (b) (a same-title credit); on a
blend the partner's recording is `partner`, neither right nor wrong;
(c) a `different` verdict, (d) anything else, unresolved. Errors are
counted by group for every system, and every confident (c) and (d)
detection is listed by name for the user, with no verdict written.

**The margin.** For each family, the difference between U and the
ladder it is compared with, in percentage points of the family's
queries (gains less losses, per query; clusters ahead, behind and level
shown beside). A difference of at least 2 points in the predicted
direction confirms a directional prediction; at least 2 points the
other way reverses it; less is "no difference shown". A prediction of
level is confirmed when the difference is under 2 points either way,
and reversed (with the side named) otherwise.

**The comparisons.** Inside the default range, two per family: U on
the default range against the default ladder (the same range,
0.92-1.08), and U on 0.80..1.30 against the ladder of 0.70..1.30 (the
same wide range, the ladder's reaching further on the slow side).
Beyond 8%: U on 0.80..1.30 against the ladder of 0.70..1.30 (the
primary), and against the default ladder.

**The predictions, from the record** (rows of 0307 at rule 40 on 40
indexed corpus recordings at 0.95 and 1.03; 0432 on 60 indexed corpus
recordings; 0503 and 0512 at NAS scale):

| Family (queries per excerpt) | Predicted | From |
|---|---|---|
| control (2) | level | 0307: 80 and 80 of 80; 0512: clean 158 (U) against 160 of 160 |
| pitch ride of 2% (2) | invariant ahead | 0307: 80 against 24 of 80 |
| pink noise at 0 dB SNR (2) | invariant ahead | 0307: 12 against 0 of 80 |
| beatmatched blend at 0 dB (2) | ladder ahead | 0307: 20 against 28 of 80 (rule 40); 0503 points the other way on blends at 0 dB (28 for the invariant engine alone against 22 for the pair, rule 50, a fresh seed of corpus recordings), so the record is split and the condition-exact experiment is registered |
| beatmatched blend at -6 dB (2) | invariant ahead | 0307: 72 against 69 of 80; 0512 (plain blend at -6 dB, NAS scale): U 147 against 138 of 160 |
| key lock at -5% and +5% (2) | level | 0307: 80 and 80 of 80 |
| needle skip of 2 s (2) | ladder ahead | 0307: 0 against 31 of 80 |
| turntable at -15, -10, +10, +15% (4) | ladder of 0.70..1.30 ahead | 0432 at these four speeds: 240 against 235 of 240 for version 1 (2.1 points) |
| key lock at -15, -10, +10, +15% (4) | level against the ladder of 0.70..1.30 | 0432 at these four speeds: 223 (ladder) against 224 of 240 (version 1) |
| both families beyond 8%, against the default ladder | invariant ahead | 0503: NAS seed 2091 (turntable, +-10..30%), the default ladder 20 of 480 against version 1's 460 |

Inside the default range the same direction is predicted for both
comparisons: the extra rungs lie outside the speeds these renders were
played at, and 0514 found version 1's confident detections inside the
range unchanged on 0.80..1.30.

**What each outcome means.** A family confirmed for the invariant
engine against the ladder of the same range is a condition where the
second engine adds answers that more rungs do not. A family confirmed
for the ladder, or reversed against the invariant engine, is a
condition where the second engine adds nothing. Level families say the
second engine is not needed there. The costs (seconds of analysis and
search per query, from the reports, on a shared machine) are reported
beside, with what each system searched. No default changes.

**Sizes and cuts** (from the pilot, D6 and D7): 100 clusters, 2,200
queries. The first cut of the prompt's order is taken: the ladder with
extra rungs searches the 8 conditions beyond 8% only (800 queries), so
the comparison of U on 0.80..1.30 against it inside the default range
is not judged unless the secondary run of D7 happens. No other cut.

### The drawn panel (before any of its queries was searched)

`work/s114/panels/s114-panel-seed-2140.json`, SHA-256
`a8b0886f1694320c99cd5504cc17c1eb51126fa2fc35e927931296645448a79a`:
100 excerpts of 100 files in 100 clusters, all present, none in the
ledger of D1 and none of session 109's panel; no file left out of the
index; 2,200 queries (1,400 inside 0.92-1.08, 800 beyond 8%). 90 files
come from the YouTube archivists' folders, 8 from the scene releases,
2 from other releases. Searched by build `s114-b` (the code of
`9ef80e6`, `work/s114/build-b.txt`).

## Running now

- Done: the start build (07:04-07:05) and `work/s114/check-and-pilot.sh`
  (tmux `s114-pilot`, 07:13-07:34; logs `work/s114/logs/slice-*.log`,
  `pilot-*.log`).
- From 07:34: `work/s114/panel.sh` under tmux `s114-panel` (build
  `work/bin/s114-b/`, `9ef80e6`): renders (`panel-render`), then two
  queues at once: `panel-wide` then `panel-v1`; `panel-ladder` then
  `panel-x55`. Logs `work/s114/logs/panel-*.log`, queue
  `work/s114/logs/queue.log` (lines "queue-invariant done",
  "queue-ladder done", "panel done"); reports under
  `work/s114/panel/reports/`, chain lines `work/s114/panel/chains/`.
- Done by 07:39: the review of the scorer and the registration (D9).
- Renders done 07:34-07:39; the two queues started 07:39.
- From 07:40: `work/s114/final-a1.sh` under tmux `s114-final1`:
  `scripts/check.sh` (log `work/s114/logs/check-1.log`) beside
  `regress session-78-linux --strict` under the lock
  (`regress-262-1.log`), build `s114-b`. `final-a2.sh` (the slice
  repeated with `s114-b`, then `regress session-78-linux-nas --strict`)
  waits for the panel runs.
- 08:26: `final-a1.sh` done: `scripts/check.sh` exit 0 (07:40-08:26),
  `regress session-78-linux --strict` every report equal to its
  baseline's apart from timing (720 of 720 sweep queries identical).
- 08:43 and 09:05: both queues done, every log `exit 0`; scored at
  09:06 (`work/s114/score-primary.*`, 0561).
- From 08:44: `work/s114/final-a2.sh` under tmux `s114-final2`: the
  slice repeated with `s114-b` (SAME, `work/s114/check/compare-b.txt`),
  then `regress session-78-linux-nas --strict` under the lock
  (`regress-nas-1.log`).
- From 09:06: D7's secondary (both queues ended by 09:15):
  `work/s114/secondary.sh` under tmux `s114-secondary`, the extended
  ladder on the pitch ride, the noise and the two blends (log
  `panel-x55-inside.log`); scored by `work/s114/score.sh`.
- 09:23: `final-a2.sh` done: `regress session-78-linux-nas --strict`
  every report equal to its baseline's apart from timing.
- 09:35: the secondary done (`exit 0`); scored (`score-secondary.*`).
- 09:36-09:42: the numbers check (D10); the panel's renders deleted after it.
- 09:42: WORK-DONE (`fb24f58`). 09:44: MERGE-NOW, with the session
  111 and 113 branches to merge in place of master: `7e2411f`
  (`s111-search-cost`; one code conflict in the panel arm, reviewed:
  no finding) and `814b2f9` (`s113-scheduled-search`).
- From 09:46: `work/s114/final-merge.sh` (tmux `s114-finalmerge`):
  build `s114-final`, `scripts/check.sh`, both `regress --strict` under
  the lock; all passed by 10:10.
- 10:11: master at `e4bfeb7` merged (documents only); READY-TO-MERGE.

