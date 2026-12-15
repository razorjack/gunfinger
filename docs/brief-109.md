# Session 109 brief: a NAS-scale panel of new recordings, damaged, absent and with relatives

Written on 2026-12-15, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-109-checklist.md` (progress).
3. `docs/calibration.md`; experiments 0391, 0393, 0480-0487; the notes
   "Session 96" and "Session 105" to "Session 108"; the adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md`
   ("Ranked sessions" item 3; "Registration, statistical power and audit
   findings").
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 109 of Gunfinger: a NAS-scale panel whose queries are recordings never used as queries before, played damaged, with their recording absent from the index, and with relatives left in. It belongs to tonight's run of the invariant-engine work (ADR 0026), which follows an outside review of the record.

Where the work stands (notes "Session 104" to "Session 108"; `docs/calibration.md`; the design note's sections 12 to 18): the invariant engine's version 1 (`query-dense`, quota 20) is the default profile with a rule of 50 hits in 3 windows; A58 is the common statement of the rule (hits x 20 / quota of at least 58 on a chain with hits in 3 windows), and the union "A58 or T3-44" (session 108) is the candidate statement, scored from reports written with `--chain-windows` by `scripts/analysis/window_rule.py`. Every registration at NAS scale so far has been decided on sweeps of fresh seeds, and several by a single detection (the margin over session 96's class (iii)).

What the outside review found, and what this session is for. An outside adviser (another model, read-only) read the record on 2026-12-15; its report is `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md` (untracked; read "Ranked sessions" item 3, and all of "Registration, statistical power and audit findings"). Its counts marked "replay" are exploratory: reproduce one before you rest anything on it. Its finding for you: the NAS sweeps draw their queries from the corpus's roughly 262 tracks, so a fresh seed gives new excerpts and speeds of recordings already seen. Of 131 recording clusters in session 108's two fresh NAS sweeps, 125 had appeared in rule development, and 38 of 39 left-out clusters recur. A fresh seed therefore tests transformations, and says little about new recordings, new relatives or absent recordings; and zero errors in a few dozen independent families bounds the error rate weakly (zero in 39 leaves a one-sided 95% bound of 7.4%, zero in 131 of 2.3%, by 1 - 0.05^(1/n)). The NAS command has no arm for damaged queries (`crates/gunfinger-eval/src/commands/invariant_scale.rs`). This session builds the missing panel and runs it once.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s109-nas-panel`, made from master at `f1c6c8d` (sessions 104 to 108 merged). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 105 to 108 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s109/`; builds go to your worktree's own `target/` and to `work/bin/s109-*/` there. Other sessions work tonight in their own worktrees: session 110 (the two engines' agreement on file and timing; it owns any change to the sweep summaries' detection fields and to `ladder_count.rs`), session 111 (search cost with identical output; it owns every file under `crates/gunfinger-core/src/invariant/` and `crates/gunfinger-core/src/invariant.rs`), and from about 04:00 session 112 (the union rule built into the harness; it owns `crates/gunfinger-eval/src/invariant/variant.rs`, the rule and what reports record of their configuration). You own the new NAS-scale arm (`commands/invariant_scale.rs`, `invariant/scale.rs` and new files). Keep out of the others' files where you can, to keep the merges small; leave their scratch directories and tmux sessions (`s110-`, `s111-`, `s112-`) alone.

The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (16 cores, 32 threads; CPU n and n+16 share a core), 64 GB RAM. The cores are split tonight so that session 111 can time searches: CPUs 12-15 and 28-31 are for session 111's timed runs alone. Start every build, check and run of yours as `taskset -c 0-11,16-27 nice -n 15 ...`, with at most 12 jobs, and keep at most 2 NAS-scale runs going at once. Timings of yours are indicative only.

Time box: started about 02:30 on 2026-12-15. Aim to have every run finished and written up by about 10:00; everything, the merge included, ends by 11:00. The deadline is soft for a step in progress, but start no run that cannot finish and be written up by then, and record what you cut. Do a timing pilot before you fix the panel's size, and start the decoding and renders early: they are the long pole.

Environment (check each; the handoffs of sessions 106 to 108 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock).
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/` (40,666 records), never rewritten. The ladder's saved NAS index `work/indexes/library-nas-dnb-peaks.index` is read only. The NAS share is `/mnt/atlas` (an automount; read, never written). The collection's clusters of duplicates: `work/reports/duplicate-clusters.json`.
- Fresh seeds, should you draw any panel by seed: 2100 to 2109. New panel files stay out of `docs/panels/` and out of the main checkout's tracked directories: keep them under `work/s109/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s109-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).

First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, `docs/calibration.md`, the notes "Session 96" for the classes and "Session 105" to "Session 108", experiments 0391, 0393, 0480-0487, the adviser's sections named above). Write `docs/brief-109.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-109-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0510-0519.

Steps:

1. The exposure count. Reproduce the adviser's count from the saved panels and reports (which recording clusters have served as queries, in which panels, seeds and roles, and which decisions rested on them), with a script under `scripts/analysis/` and a unit test. State the count you get beside the adviser's. Keep the ledger itself where the corpus's privacy allows (counts and cluster identifiers in the tree as the committed panels already name them; anything else under `work/s109/`). This ledger is meant to last: later sessions add to it, so say in the notes how.

2. The panel, registered before any of its queries is searched. Queries are 30 s excerpts decoded from recordings of the NAS collection that belong to no cluster used as a query before (step 1), one excerpt per cluster, chosen by a seeded draw written down first; use the harness's existing rules for which files are eligible, for padding and for exclusion, and say what they are. Three arms, never pooled:
   - **Present, damaged.** The recording stays in the index. Each excerpt is played under a small fixed set of conditions at speeds inside 0.92-1.08: clean, and the damage kinds of `robust` that sessions 105 and 108 found the window rule to matter for (clipping, a high-pass, a blend with another new recording, or what the existing recipes offer nearest to these). Aim for at least 60 clusters.
   - **Absent.** The recording's whole cluster is removed from the index before the search (the mechanism the NAS sweep uses for its left-out draws, or its extension), and the same conditions are played. Every confident detection here is an error or a relative. Aim for at least 100 clusters, more if the pilot allows: this arm sets the bound on the error rate. Audit, and record, that the removed files were absent and that every other record loaded.
   - **Relatives kept.** A deliberately enriched set: recordings with a known related version in the collection (the shared panels' families and the relation records the harness already holds; never a guess from a filename), with the played file removed and its relatives left in. Report it separately as a stress test; it estimates no rate.
   The primary configuration is version 1 with the default range of speeds. From the same detections (run once with `--chain-windows`) score three rules: 50 hits in 3 windows, A58, and "A58 or T3-44". Beside them, the ladder under its own rule on the same queries, if the harness can search them at NAS scale without writing any ladder store or index; if it cannot in the time, say so. Quota 40 and the range 0.80..1.30 are secondary: run them only if the primary is written up and time remains.
   What counts as an error is fixed before the run and does not depend on either engine: a confident detection is (a) the played recording or its cluster, (b) a same-title credit under ADR 0022, (c) a relation the record already documents, or (d) unresolved. Unresolved detections stay in a conservative error total for every system; a ladder witness is shown in its own column and moves nothing between these groups (session 96's classes are reported beside, as before). Agents write no verdicts: list every unresolved confident detection by name for the user's listening.
   The bars, with numbers, written before the run (these are the adviser's; tighten them if the record gives reason, do not loosen them): for the union against A58 on the present arm's damaged queries, at least 2 percentage points more right answers, gains in at least 5 clusters, no clean answer of A58's lost, and a net change of zero or more against the rule of 50; on the absent arm, no confident unresolved detection under any of the three rules, and no confident detection of a documented different version under the union that the rule of 50 does not also make. State what each outcome would mean: for the union as the candidate rule, and for the error bound (report 1 - 0.05^(1/n) with n the number of absent clusters, and say why it is an idealisation).

3. The harness. Add what the panel needs as an opt-in arm of the NAS command or a neighbour of it (excerpts decoded from named files, the conditions, the removal of clusters, `--chain-windows`), with tests; nothing existing changes its output. Review before commit (below), then the scored runs, once each.

4. Scoring and reading. Per arm and rule: right, missed, wrong by group (a) to (d), counted per cluster as well as per query, with paired gains and losses between rules named by cluster. The strongest unresolved detection per arm and its distance to each clause of each rule. For the present arm, how the weakest right answers and the strongest other detections compare with those of the corpus recordings' sweeps (is the corpus typical of the collection?).

5. The outcome by the registration, written into the roadmap's "The invariant engine" item, the design note (a new section 19) and `docs/calibration.md` (the union's evidence on new recordings, either way). No default changes.

6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings and clusters it rests on: the exposure count; the panel's registration; the runs by arm; the outcome.

7. Documents: a "Session 109" section at the end of `docs/session-notes.md` with its index line and a handoff (how to rerun the panel, how to extend the ledger, what is seen now); a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; both `regress --strict` runs identical under the `flock`; `git status` clean.

8. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s109/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s109/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left (renumber your design-note section after the others' if needed); conflicts in code keep both sides' behaviour and are shown to the reviewer; run `scripts/check.sh` and both `regress --strict` runs; then write `/home/razorjack/Projects/opensource/gunfinger/work/s109/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:35, merge what master holds then, do the same checks, write the file and say so.

Your final message: the exposure count; the panel's sizes by arm (queries and clusters); each bar with its number and whether it held; the error totals by group for each rule and for the ladder; every unresolved confident detection by name; the error bound; what you cut; and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-109.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the removal of clusters (a removed recording still in the index, a distractor missing), in the draw (a cluster seen before let in), in the scoring's groups and denominators, for any way a bar or setting could have been shaped by the panel's own results, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- Neither engine's behaviour changes; the invariant engine's default profile and rule do not change. No new crates, no SIMD, no `unsafe`.
- Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s109-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change. `corpus/` is private and never committed.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## The state at the start (02:12)

- Branch `s109-nas-panel` at `f1c6c8d`, clean. Load average about 2.
- Version 1 is the default profile under 50 hits in 3 windows; A58 and
  "A58 or T3-44" are scored from chain lines by
  `scripts/analysis/window_rule.py` (0485-0487). The NAS command
  (`invariant-nas`) has `stats`, `sweep`, `scan`, `specificity` and
  `cost`; `sweep` removes the held-out clusters of a corpus sweep panel
  (`scale::build`'s `excluded`, by prefixed name). No arm searches
  excerpts of collection files, and none renders damage.
- Clusters. `work/reports/duplicate-clusters.json` holds the 262-track
  corpus's clusters (17 with duplicates);
  `work/reports/library-nas-dnb-peaks/duplicate-clusters.json` (the NAS
  clusters in use, `c4d3da2e7e37...`) holds the corpus recordings with
  their NAS rips (284 clusters, 1,004 files) and 39 clusters of NAS
  files alone. Rips of other NAS recordings are clustered only in
  session 86's scratch file `work/s86/clusters/library-wide.json`
  (0295: 4,880 clusters with duplicates, 11,157 files, every old join
  kept, the same criterion run over every file of the index). The
  prompt's description of the first file as the collection's clusters
  is corrected here (D1).
- Timing from session 108's logs (machine shared): `invariant-nas
  sweep` of 720 queries with 10 jobs took 12:26, the index built in
  151 s, 5.9 s of search per query with every thread busy; the
  ladder's NAS sweep of the same queries 11:11 with 10 jobs. Peak memory
  7.0 GB and 5.0 GB.

## Plan with times

| Until | What |
|---|---|
| 02:45 | Brief, checklist, CLAUDE.md; commit |
| 04:00 | Step 1, the ledger (a child task writes the script and its test from this brief's D2; I review its output); step 3, the harness arm, in parallel |
| 04:30 | Pilot on seen recordings (timing); review of the code (Codex); fixes; commit |
| 05:00 | Step 2: the draw, the panel and the bars committed before any of its queries is searched; renders start |
| 07:00 | The scored runs, once each: version 1 with `--chain-windows`, then the ladder (at most 2 NAS-scale runs at once) |
| 08:30 | Step 4, the scoring script (reviewed before its numbers are read), experiments 0510-0513 |
| 09:30 | Step 5 and 7: roadmap, design note 19, calibration, notes, status; numbers check (review) |
| 10:00 | Final checks: `check.sh`, both `regress --strict`; WORK-DONE |
| 11:00 | The merge on MERGE-NOW; READY-TO-MERGE |

Secondary configurations (quota 40, the range 0.80..1.30) run only if
the primary is written up by about 08:30 and the machine allows.

## Decisions

- **D1. The clusters this session removes and scores by.** The union
  (by shared members) of the NAS clusters in use and session 86's
  library-wide clusters. The clusters in use alone leave the rips of
  every recording outside the corpus unclustered, so an absent query
  would find its own other rip and count it as unresolved; session 86's
  clusters apply the same criterion (an alignment covering 80% of the
  shorter file, verdicts by ear applied) to every file of the index and
  keep every old join (0295). They were made before this session and
  do not depend on its queries. A rip both files miss stays in the
  index; its detection then counts as unresolved, which is
  conservative.
- **D2. What counts as exposed (the ledger).** A recording cluster has
  served as a query, or been inspected, when it holds (1) a corpus
  library file (every corpus recording has been indexed and searched
  by the development protocol), (2) a file named in a panel file
  (`docs/panels/*.json`, `work/s*/panels/*.json`: sweep draws and
  held-out sets, the recall panel, both shared-material panels whole,
  validation halves included, read for their file lists only, and the
  shared-mixes panels), (3) a file the three development sets'
  manifests reference (`stakka-skynet-knowledge`,
  `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`; the test
  set's manifest is never opened), or (4) a file named in
  `docs/pair-verdicts.txt` or `docs/same-titles.txt` (inspected by
  ear). The diagnostic searches of every file (`clusters
  --library-wide`, `parts`) are not counted as queries: by that reading
  every cluster would be exposed. The adviser's count is reproduced
  separately from the sweeps it names.
- **D3. Eligibility (the harness's rules).** A file is eligible when
  the invariant collection store holds its record and the NAS
  collection indexes it (`Collection`'s indexed files: not a copy a
  corpus file stands for), its record lasts at least 60 s (the sweep's
  `2 x EXCERPT_SECONDS`), and the store's track limit (17:00) admits it.
  Excluded besides: every file experiment 0065 lists as too long; every
  file in a folder 0065 scores at 0.30 or more joined boundaries (its
  mixed-CD candidates start at 0.75; releases that hold a mixed disc
  score 0.35-0.52, so 0.30 is the conservative cut); every file directly
  at the NAS root (`EM_1999_02_07_-_Ed_Rush_Optical.mp3` lives there);
  everything under `sety/`. The excerpt starts uniformly between 15% of
  the file's length and 85% less 30 s, as the sweep's draws do.
- **D4. The step-1 ledger by a child task.** `scripts/analysis/query_ledger.py`
  and its test were written by a child task (Claude Opus 5.5) from D1
  and D2 and read here before use. It reproduces the adviser's count
  exactly (experiment 0510).
- **D5. The relatives arm's sources.** A played recording qualifies
  when its cluster has a related cluster by (1) a `different` verdict in
  `docs/pair-verdicts.txt`, or (2) a pair of session 86's library-wide
  search that is not the same recording and whose alignment covers at
  least 40% of the shorter file (0295's "borderline" pairs: shared
  material measured before this session, never a guess from a name).
  For this arm only, a cluster exposed only by a verdict line (inspected
  by ear, never a query) may be played; the arm estimates no rate. The
  shared panels' families are all exposed (D2), so they supply no new
  played recording. The related clusters stay in the index, and no
  cluster of another arm that is a relative of a played relatives-arm
  cluster is left out.
- **D6. The groups, fixed before the run, independent of either
  engine.** For a confident detection of a file on a query of excerpt
  E: (a) the file is in E's cluster (D1); (b) its cluster and E's are
  joined by a `same-title` line (ADR 0022); on a blend, a detection of
  the partner's cluster or same-title files is `partner`, neither right
  nor wrong; (c) its cluster and E's (or, on a blend, the partner's,
  marked) are joined by a `different` verdict; (d) anything else,
  unresolved. Session 86's measured shared passages (D5 (2)) do not
  move a detection out of (d): they are shown in their own column, as
  the ladder's hits on the same file and query are. Session 96's classes
  are reported beside: (ii) a verdict line, a shared panel's family, or
  the ladder at 60 hits or more on the same file and query; (iii)
  neither. A query is right when it has a confident (a) or (b); the
  conservative error total counts every confident (c) and (d) detection.
  A confident (a) on a left-out arm is a failed removal: the scoring
  stops.
- **D7. Conditions and speeds.** `control`, `clipping-12db`,
  `high-pass-1khz` and `blend--6db` (`robust`'s recipes rendered by the
  same functions: the speed change, then the filter, clipping or the
  partner at -6 dB relative to the excerpt, limited and encoded as MP3
  at 128 kbit/s), each at -5% and +4% on a turntable: 8 queries per
  excerpt. A blend's partner is the next excerpt of the same arm (the
  last takes the first), played at the same speed from its own start, so
  a present excerpt's partner is indexed and an absent excerpt's partner
  is left out. Two speeds per condition rather than more, so that more
  clusters fit: the bound depends on clusters, not queries.
- **D8. The pilot.** On seen recordings only (`nas_panel.py pilot`:
  exposed clusters with no corpus file, seed 2109), 6 excerpts, 48
  queries: version 1 took 2:28 wall with 12 jobs under a load of about
  40 (index 120 s, 4.2 s of search per query with every job busy), the
  ladder 0:46 (index 6 s from the saved index, read only; 7.6 s per
  query). The first pilot drew clusters with a corpus file, whose corpus
  file stayed in the index while its NAS rips were left out, and the
  scorer found 14 detections of the left-out recordings: the draw now
  leaves out no cluster with a member outside the collection, and the
  scorer stops on a confident (a) in a left-out arm.
- **D9. The sizes.** From the pilot, about 0.35 s per query for version
  1 and 0.65 s for the ladder with 12 jobs: present 80 clusters, absent
  400, relatives up to 60, so about 4,300 queries, about 30 and 50
  minutes. Seed 2100. The bound for 400 absent clusters with no error
  would be 1 - 0.05^(1/400) = 0.75%.
- **D10. The review of the code** (Codex `gpt-6.2-sol`, high; no
  fallback needed): seven findings, all taken before the commit. (1)
  The ladder's replayed index is now refused unless its recorded
  profile, hash design and sources equal today's corpus records and
  collection files. (2) The panel file lists each excerpt's cluster; the
  harness refuses a left-out arm whose cluster has a member outside the
  collection or a member the index keeps, and the scorer stops on any
  detection, confident or not and under any rule or the ladder, of a
  left-out arm's played or partner cluster. (3) Reports record the
  panel file's SHA-256; the scorer refuses a report of another panel
  file, engine or configuration (version 1 at quota 20 on the default
  range; the ladder's default matcher) or one whose queries are not the
  panel's, each once, in order, and checks each chain line's speed. (4)
  The bound is printed per rule only when no absent cluster has a
  confident (c) or (d) detection, and names that event. (5) The draw
  checks exposure for the played cluster only (a kept relative may have
  served as a query), and stops unless it fills exactly 80 present and
  400 absent clusters. (6) Session 96's classes are reported beside the
  groups, and the column of measured passages reads the relation's
  source. (7) The ladder's corpus store is opened without creating it,
  render names carry the speed to a hundredth and colliding names are
  refused; the docstring of the groups was corrected.
- **D11. The second pilot** (seen recordings, after the registration's
  commit): end to end through the scorer. Its absent arm already showed
  a confident group (d) detection: a remix of the played recording,
  a pair on no record. Nothing in the registration was changed.
- **D12. The secondaries** (04:05, after 0512 and 0513 were committed):
  quota 40 under its NAS rule (128; A58 and T3-44 scaled to 116 and 88)
  and version 1 on 0.80..1.30 (rule 50) run once each on the same panel
  and renders, scored by the same script, and reported as secondary:
  no bar is judged on them and nothing in the outcome moves.
- **D13. The review of the script changes after 0513** (Codex
  `gpt-6.2-sol`, high; the secondaries' scoring options, `typical`,
  the ledger's NAS panels and `compact`): eight findings, all taken.
  (1) The scorer compares a report's configuration text exactly with
  the expected one (a wider range or another variant was accepted as
  primary by substring); `--speeds` replaces `--range`. (2) The compact
  ledger keeps each source's repository path (base names merged
  distinct sources). (3) Output names the own rule by its threshold and
  records the configuration; the bars are computed for the primary
  only. (4) NAS panels are recognised by their fields, so the saved
  pilots count as such. (5) `relative kept` is the relatives arm's
  role; the other arms' relations are named as relations of their
  excerpt. (6) Without `--ladder` an invariant (c) detection keeps
  class (ii). (7) `typical` checks the panel report and the sweeps'
  configuration. (8) Quantiles are nearest-rank, the median the usual
  one: the typicality figures of 0512 and 0513 changed (5th percentile
  150 against 149, median 262.5 against 263.5; before, 153 against 150
  and 263 against 264), and were corrected there. The primary scores,
  bars and the 1,084 exposed clusters did not change.
- **D14. The numbers check before the final commit** (Codex
  `gpt-6.2-sol`, high; experiments 0510-0514 and the session's
  documents against the outputs, and the four clippy fixes): no wrong
  bar value, score or count; no finding on the code. Thirteen findings
  on scope and wording, all taken: the zero-event bound needs no
  confident (c) or (d) detection under the rule, which A1 and A2 alone
  do not imply (0511 corrected with a note); A1 is stated for the three
  invariant rules, the ladder's result beside it as a comparator's; the
  pairs are called unresolved (no qualifying verdict), not unrelated;
  on the relatives arm U passes one pair A58 never passes (Technical
  Itch - Shift, two uploads); the listening list holds six pairs in
  five entries, and the relatives arm's 42 pairs are pointed to; the
  high-pass counts are given per rule (38, 35, 44) and 0307's share is
  41% of triplets, not most; Pathogen's ER-1636 range under U starts at
  49 hits; the corpus comparison gives both rates (6.25 points of 480
  damaged queries, 3.19 of 2,600 `robust` queries); the ledger's
  counts are dated (485 clusters and 1,289 files before, 1,084 and
  1,990 after); the quota-40 memory is 13.1 GiB; the load range was
  dropped; the draw command names its output; the notes name this
  session's CPUs.

## The registration (written before the draw of the scored panel)

The panel: `nas_panel.py draw --seed 2100 --present 80 --absent 400
--relatives 60` into `work/s109/panels/s109-panel-seed-2100.json`, its
SHA-256 and its counts committed before any of its queries is searched.
The draw is run once; its seed is not changed after it is seen.

Primary configuration: version 1 (`query-dense`, quota 20), the default
range of speeds, searched once with `--chain-windows` by `invariant-nas
panel`. Rules scored from the same detections (`nas_panel.py score`,
predicates of `window_rule.py`): R50 (50 hits in 3 windows), A58 (58
hits in 3 windows), U ("A58 or T3-44": A58, or at least 3 windows of at
least 5 hits summing to at least 44). Beside them the ladder's default
matcher under its own rule (240 hits in 3 windows), searched once on
the same renders with its saved NAS index read as it is. Secondary
(quota 40, 0.80..1.30): only if the primary is written up by 08:30.

The bars (the adviser's; none loosened; P3 and A1 are already the
strictest form, so none is tightened):

| Bar | Arm | Holds when |
|---|---|---|
| P1 | present, damaged queries (clipping, high-pass, blend) | U's right answers exceed A58's by at least 2 percentage points of the damaged queries |
| P2 | present, damaged | U gains over A58 in at least 5 clusters |
| P3 | present, clean (`control`) | no answer of A58's lost under U |
| P4 | present, damaged | U's gains less its losses against R50 at least 0 |
| A1 | absent | no confident group (d) detection under R50, A58 or U |
| A2 | absent | no confident group (c) detection under U on a query where R50 does not make the same file confident |

What each outcome means:
- P1-P4 all hold: the union's gain on damaged audio, measured so far on
  corpus recordings (0486), carries over to recordings no rule has
  seen, in the NAS collection's index, without losing clean answers or
  net answers against the rule of 50. Any of them failing: the union
  stays the candidate statement on its earlier evidence, with this panel
  recorded as a failure to transfer (P1, P2) or as a cost (P3, P4).
- A1 and A2 hold: no recording without a known relation, and no known
  different version beyond what R50 already makes, was confident on 400
  absent recordings. Under the idealisation that the absent clusters
  are independent draws with one shared error risk, zero errors in n
  clusters bounds that risk at 1 - 0.05^(1/n) with 95% confidence
  (0.75% for n = 400). It is an idealisation: the clusters are drawn
  from one collection, mostly of one genre and era, the eight queries
  of a cluster are not independent, the draw excludes inspected and
  queried families, and the unclustered rips the D1 clusters miss are
  counted as errors though they are the same recording. A1 or A2
  failing: the union (or the rule that fails) makes confident errors on
  new absent recordings; the named detections go to the user's
  listening, and the union cannot stand as the candidate statement
  without a new registration.
- The relatives arm has no bar. It is reported as a stress test.

### The drawn panel (before any of its queries was searched)

`work/s109/panels/s109-panel-seed-2100.json`, SHA-256
`c0253657fb323169f3f2b8ded1e5238adca1ebcce89f3347e0906672413d23c4`:
540 excerpts of 540 files in 540 clusters (present 80, absent 400,
relatives 60, of which 57 by a measured shared passage and 3 by a
`different` verdict), 535 files left out of the index (466 members of
the absent clusters, 69 of the relatives'), 4,320 queries.

## Running now

- From 02:51: `work/s109/panel.sh` under tmux `s109-panel` (build
  `work/bin/s109-a/`, `5854be9`): renders (`panel-render`), then version
  1 with `--chain-windows` (`panel-v1`) and the ladder (`panel-ladder`)
  at once; logs `work/s109/logs/panel-*.log`, queue
  `work/s109/logs/queue.log`; reports under `work/s109/panel/reports/`,
  chain lines `work/s109/panel/chains/v1-panel.jsonl`.
- Done: `panel.sh` finished at 04:01 (all three steps exit 0); scored
  and written up in 0512 and 0513.
- From 04:05: `work/s109/secondary.sh` under tmux `s109-secondary`
  (same build and renders): quota 40 under its NAS rule
  (`--invariant-variant query-dense+quota-40 --invariant-rule 128,123`,
  log `work/s109/logs/panel-q40.log`) and version 1 on 0.80..1.30
  (`--invariant-speeds 0.80..1.30`, log `work/s109/logs/panel-wide.log`),
  both with `--chain-windows` (`work/s109/panel/chains/q40-panel.jsonl`,
  `wide-panel.jsonl`); queue line "secondary done" in
  `work/s109/logs/queue.log`. Secondary only (D12).
- From 04:20: `work/s109/final-a.sh` under tmux `s109-final-a`:
  `scripts/check.sh` (log `work/s109/logs/check-1.log`), `regress
  session-78-linux --strict` under the lock (`regress-262-1.log`), and
  version 1's sweep 2026 and Stakka scan at 262 tracks against session
  98's identity reports (`work/s109/identity.txt`). The NAS regression
  waits for the secondaries (at most 2 NAS-scale runs).
- 04:33: `final-a.sh` done: `regress session-78-linux --strict` exit 0;
  version 1's sweep 2026 and Stakka SAME as session 98's;
  `scripts/check.sh` failed on four clippy lints in the new code
  (fixed without a change of behaviour; `check-2` passed, 59:05). Build
  `work/bin/s109-b/` (the fixed tree, `work/s109/build-b.txt`).
- 05:30: the wide-range secondary done (1:30:59). From 05:41:
  `work/s109/final-c.sh` under tmux `s109-final-c`: both regressions
  with `s109-b` under the lock (`regress-262-2.log`, `regress-nas-2.log`).
- 05:57: the quota-40 secondary done (1:51:28); both secondaries
  scored (`work/s109/score-q40.*`, `score-wide.*`) and written up in
  0514. The panel's renders deleted after it.
- 06:06: WORK-DONE (`a120826`). 06:19: MERGE-NOW; master (session
  110) merged as `3c21ca7`, documents only in conflict. From 06:21
  `work/s109/final-d.sh` (tmux `s109-final-d`): build `s109-final`,
  `scripts/check.sh` and both regressions, all passed by 06:58.
