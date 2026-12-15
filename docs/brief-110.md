# Session 110 brief: agreement of the two engines on file and timing

Written on 2026-12-15, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-110-checklist.md` (progress).
3. `docs/brief-107.md` ("Decisions", "The registration"); experiments
   0391, 0402 and 0500-0505; the notes "Session 96" (the classes) and
   "Session 107"; the design note's section 17.
4. The adviser's report,
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md`
   (untracked): the executive summary, "What changes the decision",
   "Ranked sessions" item 1, and in "Registration, statistical power and
   audit findings" the paragraphs "Freeze the meaning of an error" and
   "Reproducibility fixes".
5. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

The orchestrating thread's prompt, as given (its paths and times kept):

> Start session 110 of Gunfinger: an attempt to disprove a new joint rule of the two engines, their agreement on file and timing. It belongs to tonight's run of the invariant-engine work (ADR 0026), which follows an outside review of the record.
>
> Where the work stands (notes "Session 107"; experiments 0500-0505; the design note's section 17): session 107 counted the ladder's exact pair hashes at each invariant detection's alignment (`--ladder-count`) and registered a joint rule J: a recording is confident when the ladder alone is confident (clause A), or when an invariant detection with at least 10 hits holds at least 576 ladder pairs with 3 windows of at least 20 each (clause B). J met its five bars on fresh seeds, and gained almost nothing on UnmixDB's open half: 2,379 whole plays of 3,573 against the ladder's 2,368 and 2,832 for version 1 searched over 0.80..1.30 under its own rule (call that I), because the plays hold too few exact pairs.
>
> What the outside review found, and what this session is for. An outside adviser (another model, read-only) read the record on 2026-12-15; its report is `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md` (untracked; read the executive summary, "What changes the decision" in full with its paragraph on replay inputs and joins, "Ranked sessions" item 1, and in "Registration, statistical power and audit findings" the paragraphs "Freeze the meaning of an error" and "Reproducibility fixes"). Its counts marked "replay" are exploratory counts on seen reports: reproduce each before you rest anything on it. Its finding for you: of the 528 open-half plays that I finds and J misses, 485 already have a ladder detection below confidence on the right file. A clause G was tried without using the truth to choose candidates: a version 1 detection with at least 50 hits in 3 windows, and a ladder detection with at least 60 hits on the same file; the two spans share at least 10 s; and at both ends of the shared span the two engines' file positions, each computed as `track_start_seconds + speed x (t - start_seconds)`, differ by at most 0.100 s. "J or G" found 2,838 plays, 459 more than J, from 77 excerpts, with no detection that missed every labelled play of its file. A pair count relative to the query's own pairs recovered only 95 and is bounded at 109 of 528 by one related detection. The adviser expects G to fail on related recordings: two accurate estimators can agree on the wrong version when the versions share audio, and nine class (ii) detections on NAS sweep 2031 already pass the invariant threshold with a ladder witness. The sweep summaries hold no positions, so the timing condition could not be tested there. Your task is that test, done to disprove G; a clean failure that measures whether the two engines supply independent evidence is a full result.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> Where you work: a git worktree on branch `s110-agreement`, made from master at `f1c6c8d` (sessions 104 to 108 merged). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 105 to 108 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s110/`; builds go to your worktree's own `target/` and to `work/bin/s110-*/` there. Other sessions work tonight in their own worktrees: session 109 (a NAS-scale panel of new recordings; it owns `commands/invariant_scale.rs`'s new arm and `invariant/scale.rs`), session 111 (search cost with identical output; it owns every file under `crates/gunfinger-core/src/invariant/` and `crates/gunfinger-core/src/invariant.rs`), and from about 04:00 session 112 (the union rule built into the harness; it owns `crates/gunfinger-eval/src/invariant/variant.rs`, the rule and what reports record of their configuration). You own the detection fields the sweep summaries gain (positions and speeds for both engines), `ladder_count.rs` and the agreement scoring. Keep out of the others' files where you can, to keep the merges small; leave their scratch directories and tmux sessions (`s109-`, `s111-`, `s112-`) alone. You may read the saved reports under `work/s96/` to `work/s108/` and `work/s97/` (UnmixDB's open half); never anything of UnmixDB's kept sets.
>
> The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (16 cores, 32 threads; CPU n and n+16 share a core), 64 GB RAM. The cores are split tonight so that session 111 can time searches: CPUs 12-15 and 28-31 are for session 111's timed runs alone. Start every build, check and run of yours as `taskset -c 0-11,16-27 nice -n 15 ...`, with at most 12 jobs, and keep at most 1 NAS-scale run going at a time. Timings of yours are indicative only.
>
> Time box: started about 02:35 on 2026-12-15. Aim to have every run finished and written up by about 08:30; everything, the merge included, ends by 11:00. The deadline is soft for a step in progress, but start no run that cannot finish and be written up by then, and record what you cut.
>
> Environment (check each; the handoffs of sessions 106 to 108 have the commands):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock).
> - The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten. The ladder's stores, saved indexes and clusters are read only.
> - Fresh seeds for every kind of panel: yours are 2110 to 2119. New panel files stay out of `docs/panels/` and out of the main checkout's tracked directories: keep them under `work/s110/panels/`.
> - tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s110-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
> - The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
> - Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).
>
> First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, `docs/brief-107.md` ("The registration", "Decisions"), the notes "Session 96" for the classes and "Session 107", experiments 0391, 0402, 0500-0505, the adviser's sections named above). Write `docs/brief-110.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-110-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0520-0529.
>
> Steps:
>
> 1. The registration, in the brief and committed before any control is scored. Freeze G exactly as stated above (50 hits in 3 windows for version 1; 60 ladder hits; the same file; 10 s shared; 0.100 s at both ends), with the candidate chosen without the truth, and say how ties and several detections of one file are handled. Three rules are compared on the same queries: J; "J or G0", where G0 is G without the timing condition (the two hit conditions and the same file only); and "J or G". Beside them the ceiling "A or I" (the ladder confident, or the invariant engine confident under its own rule). What counts as an error is fixed now and does not depend on either engine's evidence: every accepted file is scored, and it is (a) the played recording or its cluster, (b) a same-title credit under ADR 0022, (c) a documented different version or other documented relation, or (d) unresolved; session 96's class (ii), which a ladder witness defines, is circular for a rule that requires a ladder witness, so it is reported beside and decides nothing. The test of failure: one accepted file of group (c) or (d) under "J or G" that J does not accept, on any control of step 3, ends G as a rule that may name a title. Say also what would show that timing adds nothing: no control that G0 admits and G rejects.
>
> 2. The replay, reproduced. A script under `scripts/analysis/` with a unit test that computes J, G0, G and the ceiling on UnmixDB's open half from the saved reports the adviser names (seen data). State your counts beside the adviser's (2,838; 459 from 77 excerpts; 483 and 459 of 485; ceiling 2,907; the pair-share screen's 95 and its bound of 109 of 528) and explain any difference. If the bound on the pair share reproduces, record a relative pair count as closed for these plays and do no more on it.
>
> 3. The controls, chosen to break G. Add the positions and speeds both engines report to the sweep summaries (opt-in or additive; nothing existing changes its output; review before commit), then:
>    - NAS sweep 2031 (seen), version 1 and the ladder, with the nine class (ii) detections and every other detection of another file: does G0 admit them, and does G reject any?
>    - Both shared development panels (the development halves only), with the played file present and with it absent: how many queries accept a related version under each of the three rules, by family. The validation halves stay unsearched.
>    - The NAS scans of the three development mixes (`moving-shadow-2003-mixed-by-timecode`, `metalheadz-doc-scott-2000-10-10` and `nocny-trans-vertical-2002-08-23`; name each explicitly), from saved reports where they hold what is needed: entries G adds, against the tracklists, by group.
>    - Related recordings the record names: The Nine and its Evol Intent VIP, The Nine and Bullet Time (Maldini VIP), China Cup, Cool Rock Shook Ones, wherever the saved or new reports hold both engines' detections.
>    Reruns are allowed where a saved report lacks positions; each control's result is written before the next is read.
>
> 4. Only if G survives every control: one registered run on fresh seeds, the bars written first (the adviser's: at least 1 percentage point more right answers than J on a fresh `robust` panel at 262 tracks, gains in at least 5 recording families, no accepted file of group (c) or (d) that J does not accept, on `robust`, on sweeps of two fresh seeds at NAS scale and on generated mixes of a fresh seed). If G fails in step 3, do not tune its settings tonight: a failed bar ends the variant. Use the time left for the two diagnostics of step 5.
>
> 5. Diagnostics (seen data, labelled as such, no bar): (a) on UnmixDB's open half, what share of I's gains over the ladder lies inside spans where the ladder already has a detection below confidence, and what share in spans with none, with the audio seconds a second search limited to each kind would have to cover (padding for edge windows included): this prices a scheduling in which the invariant search runs only where the ladder is unsure; (b) for the controls of step 3, the distribution of the two engines' disagreement in position and in speed on right files and on related files: is there any timing statistic at all that separates them?
>
> 6. The outcome by the registration: the roadmap's "The invariant engine" item, the design note (a new section 20; session 109 takes 19), `docs/calibration.md` only if a rule survives (as an opt-in measurement; no default changes, and a joint decision of two engines in the product is the user's decision with an ADR).
>
> 7. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration and the replay; the controls; the fresh runs or the diagnostics; the outcome.
>
> 8. Documents: a "Session 110" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; both `regress --strict` runs identical under the `flock`; `git status` clean.
>
> 9. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s110/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s110/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left (renumber your design-note section if needed); conflicts in code keep both sides' behaviour and are shown to the reviewer; run `scripts/check.sh` and both `regress --strict` runs; then write `/home/razorjack/Projects/opensource/gunfinger/work/s110/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:35, merge what master holds then, do the same checks, write the file and say so.
>
> Your final message: your replay's counts beside the adviser's; for each control, what J, "J or G0" and "J or G" accept by group, with every accepted file of group (c) or (d) by name; whether timing rejected anything co-occurrence admits; the outcome by the registration; the two diagnostics' numbers; what you cut; and what you would do next.
>
> The review (the standing rule): when a step's code is written (the scoring scripts included) and before it is committed or its numbers are used, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-110.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the joins (rows paired by order, a missing join read as no evidence, plays counted twice), in the position arithmetic at both ends of a span, for any use of the truth in choosing a candidate, for any way a setting could have been shaped by the controls, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - Neither engine's behaviour changes; the invariant engine's default profile and rule do not change; the product gains no rule. No new crates, no SIMD, no `unsafe`.
> - Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s110-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275): never extract, decode, fingerprint or search a file of those sets. Name every development set explicitly.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change. `corpus/` is private and never committed.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## The state at the start (02:10)

- The clock read 02:05 at the session's start, not 02:35; the plan below
  uses the clock.
- Branch `s110-agreement` at `f1c6c8d`, clean. The standing tmux server
  holds only `keepalive`; load average about 1.
- The ladder: 240 hits in 3 windows (200 for the first pass). Version 1
  of the invariant engine: 50 hits in 3 windows at 262 tracks, the
  default; `--invariant-speeds 0.80..1.30` opt-in (0435); its NAS-scale
  rule open. J (0502) met its bars (0505).
- What reports hold. Mixes reports (`mixes`, `external-mixes`) list each
  detection with `start_seconds`, `end_seconds`, `track_start_seconds`,
  `speed`, `windows` and `hits`, and with `--ladder-count` the counts in
  the order of `detections`. `shared` reports list the same fields for
  every detection of two windows or more. Sweep reports (`sweep`, the
  invariant sweep and `invariant-nas sweep`) give each detection's
  `speed_percent`, `windows`, `hits` and `confident`, but no place in the
  query or the file. Scan reports give the place in the query and the
  speed, but no place in the file.
- Saved reports with both engines' places: UnmixDB's open half (the
  ladder `work/s97/runs/ladder`, version 1 over 0.80..1.30 with counts
  `work/s107/unmix/v1-count`); the shared development panels for the
  ladder (`work/s91/w/reports/library-other/`, session 91; the ladder has
  not changed since) and for version 1 at the ladder's range of speeds
  (`work/s105/p-v1/reports/engine-invariant/library-other/`).
- The three development mixes of the record (0391, 0501, `regress`) are
  `stakka-skynet-knowledge`, `razorjack-2003-03-29` and
  `nocny-trans-vertical-2002-08-23`. Neither
  `moving-shadow-2003-mixed-by-timecode` nor
  `metalheadz-doc-scott-2000-10-10` exists under `corpus/sets/` or in any
  document (D1).

## The plan (times are targets, by the clock)

- 02:10-02:55 brief, registration, checklist, CLAUDE.md; commit.
- 02:55-03:45 the replay script and its test (step 2); the opt-in
  positions in sweep and scan reports (step 3's code); build `s110-a`.
- From about 03:00 the shared panels' version 1 runs over 0.80..1.30
  (no new code needed: `shared` reports hold places) with the start
  build `s110-0`.
- 03:45-04:15 review (Codex), fixes, commit, build `s110-b`.
- 04:15-05:30 the NAS-scale reruns one at a time: the ladder's sweep
  2031, version 1's sweep 2031 with `--ladder-count`, then the three
  development scans for each engine.
- 04:20-04:45 the replay's numbers (0520).
- 05:00-06:30 the controls, one at a time, each written before the next
  is read (0521).
- 06:30-07:45 step 4 if G survives, otherwise the diagnostics of step 5
  (0522).
- 07:45-08:30 the outcome (0523), roadmap, design note, notes, status,
  the numbers check; WORK-DONE.
- Then wait for MERGE-NOW; merge, checks, READY-TO-MERGE by 11:00.

## Decisions

- **D1 (02:20). The development mixes.** The prompt names
  `moving-shadow-2003-mixed-by-timecode` and
  `metalheadz-doc-scott-2000-10-10`, which exist neither under
  `corpus/sets/` nor in any document. The record's three development
  mixes, whose NAS scans 0391 and 0501 report and `regress` runs, are
  `stakka-skynet-knowledge`, `razorjack-2003-03-29` and
  `nocny-trans-vertical-2002-08-23`; this session scans those three, each
  named explicitly, and no other set.
- **D2 (02:25). Version 1 is searched over 0.80..1.30 on every control.**
  I and G were defined on that search (0434, 0504), so the controls test
  the same configuration. For the shared panels this needs new runs
  (session 105's saved reports used the ladder's range); the saved
  reports are scored beside them as a second, seen reading and decide
  nothing.
- **D3 (02:25). J on the shared panels is clause A alone.** `shared` has
  no `--ladder-count`, and this session adds none (the review and the
  runs would not fit). Every accepted file that G adds over clause A
  counts toward the test of failure, whether or not clause B would have
  accepted it; the ladder's own hits on that file are listed beside. No
  detection of another recording has held more than 361 ladder pairs on
  any seen or fresh panel (0501, 0503), so clause B is unlikely to
  accept one, but this is not assumed.
- **D4 (02:30). Positions are opt-in.** A global flag `--positions` adds
  to each sweep and scan detection its place (query start and end, file
  start and end) and its exact speed; without it no report changes, and
  the flag adds nothing else. Runs with it go to scratch directories
  under `work/s110/`, never to a directory `regress` compares.

## The registration (step 1)

Fixed at 02:40, before any control is scored and before the replay's
script exists. Nothing below is changed after a control is read.

**Inputs.** For one query (a sweep excerpt at one speed, a shared-panel
query against one index, a mix, a scan), the detections of the ladder's
report and of version 1's report (over 0.80..1.30) of the same query.
The two reports are joined by a key that names the query (sweep: file,
`start_seconds`, speed; shared: scenario, query name and `index`; mixes:
the mix's name; scans: the set), never by row order across queries; a
query present in one report and absent from the other stops the scoring
with an error, and is not read as a query without evidence. Within one
query, version 1's ladder counts are paired with its detections in
report order, with equal lengths checked.

**A detection's place.** For a detection d with `start_seconds` s,
`end_seconds` e, `track_start_seconds` f and `speed` r (file time per
query time, the ratio the report gives), its file position at query time
t is `f + r x (t - s)`.

**The clauses.**
- **A**: a ladder detection reported confident (the ladder's own rule).
- **B**: a version 1 detection with at least 10 hits whose ladder count
  holds at least 576 exact pairs in total and 3 windows of at least 20
  (0502, unchanged).
- **I**: a version 1 detection with at least 50 hits and at least 3
  windows (its rule at 262 tracks, used at every size here).
- **G0**: a version 1 detection v with at least 50 hits in at least 3
  windows and a ladder detection l with at least 60 hits, of the same
  file (the same asset path; another file of its cluster does not
  count), in the same query. In a query of one excerpt (sweep, shared,
  `robust`) that is all. In a recording of several plays (mixes, scans)
  the two spans must also overlap by more than 0 s, so that "the same
  query" means the same stretch of audio.
- **G**: G0, and the two spans share at least 10.0 s (the shared span
  runs from the later start to the earlier end), and at both ends of the
  shared span the two file positions differ by at most 0.100 s.

**Several detections, ties.** No candidate is chosen. G (or G0) accepts
a file on a query when any pair (v, l) of that file's detections passes;
every pair of the file is examined, so a tie or the order of detections
cannot change the outcome. In mixes and scans each passing pair is an
entry, placed on its shared span (G) or on v's span (G0). The truth is
read only after acceptance, to score what was accepted.

**The rules compared** on the same queries: **J** = A or B; **J or G0**;
**J or G**; and the ceiling **A or I**. Under each, the accepted files
of a query are the files of every detection or pair that passes any of
its clauses.

**What an accepted file is** (fixed now; it reads no engine's evidence).
Every accepted file is scored, not only the first right one:
- (a) the played recording: the file is in the query's own duplicate
  cluster (sweep `correct`; shared role `played`; mixes and scans: a
  labelled play or track of that file's cluster overlapping the entry),
  or a `same` verdict joins them;
- (b) a same-title credit under ADR 0022 (`docs/same-titles.txt`; sweep
  `same_title`; scans and mixes as their scorers credit titles);
- (c) a documented different version or other documented relation: a
  `different` verdict in `docs/pair-verdicts.txt` between the file's
  cluster and the played recording's cluster, or the two in one family of
  a shared panel (shared role `related`); a blend's partner, which is in
  the query's audio, is listed apart as "partner" and is not an error;
- (d) unresolved: everything else, including another file of no known
  relation. A filename is never read as evidence of identity.
On a held-out query, or with the played file left out, no accepted file
can be (a) unless another file of the same cluster stays in the index.
Session 96's class (ii) (a ladder witness of 60 hits or more) is given
beside, as a column, and decides nothing.

**The test of failure.** One accepted file of group (c) or (d) under
"J or G" that J does not accept on the same query, on any control of
step 3, ends G as a rule that may name a title. The same is reported for
"J or G0".

**What would show that timing adds nothing.** No accepted file on any
control that G0 admits and G rejects. Because G also adds the 10 s
overlap, each file that G0 admits and G rejects is reported as rejected
by the overlap or by the positions alone (overlap of 10 s met, a
position differing by more than 0.100 s). If the positions alone reject
nothing on any control, timing earns no credit.

**The controls (step 3)**, all seen data:
1. NAS sweep 2031 (inside, nine speeds): the ladder and version 1 with
   `--ladder-count`, rerun with `--positions`.
2. The shared development panels (`shared-material-seed-2026-development`
   and `shared-material-2-seed-2026-development`), every index: the played
   file present (`everything`) and absent (`played left out`, `source
   left out`); queries that accept a related version (group c) under each
   rule, by family.
3. The NAS scans of `stakka-skynet-knowledge`, `razorjack-2003-03-29` and
   `nocny-trans-vertical-2002-08-23` (D1), both engines, rerun with
   `--positions` and version 1's `--ladder-count`: the entries G adds over
   J, against the tracklists, by group.
4. The named related recordings (The Nine with its Evol Intent VIP and
   with Bullet Time (Maldini VIP), China Cup, Aphrodite - Cool Rock Stuff
   with Mobb Deep vs Urban Takeover - Cool Rock Shook Ones): read from controls 1-3 and
   UnmixDB wherever both engines detect them.

**Step 4's bars, if G survives every control** (fixed now): on fresh
seeds 2110-2119, (S1) at least 1 percentage point more queries with a
right answer than J on a fresh `robust` panel at 262 tracks, (S2) gains
in at least 5 recording families, (S3) no accepted file of group (c) or
(d) under "J or G" that J does not accept, on that `robust` panel, on
sweeps of two fresh seeds at NAS scale and on generated mixes of a fresh
seed. If G fails in step 3, no setting changes tonight and step 4 is not
run.

- **D5 (02:25). The NAS-scale reruns start before the review ends.**
  They are the long pole (about an hour, one run at a time). They run
  with build `s110-a` (the start commit and the uncommitted code under
  review, `work/s110/review-1.diff`). The flag only copies fields that
  each detection already holds, so a fix to the scoring script changes
  nothing they write; if a fix changes what `--positions` writes, they
  run again with the committed build and only those runs are reported.
  The shared panels' runs need no new code and use `s110-0`.

- **D6 (02:30). The review of steps 2 and 3's code** (Codex
  `gpt-6.2-sol`, high; nine findings). Taken: (1) a scan entry is scored
  by its own span (a G entry by its shared span) against the tracklist's
  windows, built as the scorer builds them (`scoring::slots`: each
  track's start less 90 s to the next start plus 90 s, the references'
  clusters, same-title credits), into groups (a)-(d) instead of "matches
  a track or not"; (2) "G0 admits, G rejects" now lists every such file,
  whether or not J accepts it, and scans list such pairs too; (3) the
  mix joins check that every mix of the truth is in both reports and that
  both plan each mix alike; a shared query with a render error in either
  report is left out and counted after the join, not before; (5) the
  schedule takes the unsure stretches outside the sure ones before
  padding and classes a gain by the kind of stretch covering most of its
  span, not by its midpoint; (6) the spread covers every pair that meets
  G0's hit conditions and shares any query time, scans included, with
  the shared seconds beside, and the median is the true median; (7) a
  listing shows a passing pair first; (8) no slack at the cut-offs (10 s
  and 0.100 s exactly as registered). Recorded: (4) in UnmixDB every file
  is its own cluster and no same-title line names one (brief 97, D2), so
  A's saved levels and the other clauses credit the same file; (9)
  `regress` prints a changed scan detection with `Debug`, which now shows
  `placed: None`; with identical reports nothing is printed, so the
  final checks are unaffected. No finding changes what `--positions`
  writes (one comment removed), so the NAS runs of `s110-a` stand (D5);
  no truth-dependent choice of a candidate and no pairing by order across
  queries was found.

- **D7 (02:50). Control 4 needs two more seen NAS sweeps.** Sweep 2031
  holds The Nine with its Evol Intent VIP and Bullet Time (Maldini VIP),
  but neither China Cup nor Cool Rock Stuff. The record's queries of
  those are sweep 2026 (Aphrodite - Cool Rock Stuff held out, its remix
  indexed; 0391) and sweep 2073 (both China Cup files held out; session
  105's panel). Both are rerun at NAS scale for both engines with
  `--positions` (build `s110-b`), after the scans, one run at a time
  (`work/s110/nas4.sh`). G has already failed (controls 1 and 2), so
  step 4 is not run (the registration); this is measurement only.
- **D8 (02:50). The shared panels' counts use version 1 over 0.80..1.30**
  (D2); the saved run at the ladder's range gives the same counts (4 of
  605 results of panel 1 differ, none changes a count).

- **D9 (05:15). The numbers check** (Codex `gpt-6.2-sol`, high; no
  usage limit). Every control output and the replay reproduced. Taken:
  0520's bound states its condition (3 windows of 20 pairs; the plays I
  finds and J misses); 0521 names each control's build, counts the
  shared panels' 297 as acceptances (query and file pairs, 20 distinct
  files), gives the 2 of 440 differing results of panel 2, splits panel
  2's 33 related rejections (32 by position, 1 by overlap; the 27
  outside J in We R The Ones, the 6 others J accepts) and panel 1's 9
  (7, 2), corrects the Alien Girl and -5% details, and adds sweep 2026's
  35 additions and 12 rejections of right files and sweep 2073's 18
  under the ceiling; 0522 labels the 60-hit floor of "unsure", says the
  schedule estimates coverage only, gives the position maxima and limits
  the timing conclusion to the statistics measured; 0523 counts every
  rejection by the positions (43 right, 32 related) and the overlap (3,
  1); the summaries follow. No result or test outcome changes. The
  reviewer's own replay of the schedule with every ladder detection
  below confidence is not reported as a number of this session, since
  no reviewed script computes it.

## Running now

- tmux `s110-regress1`: `work/s110/regress.sh final1` (both `regress
  --strict` under the shared lock, build `s110-b`), logs
  `work/s110/logs/final1-regress-{262,nas}.log`.
- The numbers check of 0520-0523 (Codex `gpt-6.2-sol`, high).
- Done: every control and diagnostic run (`work/s110/logs/queue.log`);
  `scripts/check.sh` at `64f250f` passed (`work/s110/logs/check-1.log`).
