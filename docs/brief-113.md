# Session 113 brief: a second search limited to the ladder's unsure stretches

Written on 2026-12-15, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-113-checklist.md` (progress).
3. Experiments 0401, 0402, 0504 and 0520-0523; the notes "Session 97",
   "Session 107" and "Session 110"; `scripts/analysis/agreement.py`
   (`schedule`).
4. The adviser's report,
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md`
   (untracked): the executive summary, and in "What changes the
   decision" the bullet on the scheduling diagnostic.
5. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

The orchestrating thread's prompt, as given (its paths and times kept):

> Start session 113 of Gunfinger: measure a second search by the invariant engine that runs only on the stretches of a mix where the ladder is unsure, its recall and its cost against the full search. It belongs to tonight's run of the invariant-engine work (ADR 0026), which follows an outside review of the record. It is a short session.
>
> Where the work stands (notes "Session 107" and "Session 110"; experiments 0500-0505 and 0520-0522; the design note's sections 17 and 20): two joint rules of the engines have been measured. Session 107's J (the ladder confident, or an invariant detection holding at least 576 ladder pairs with 3 windows of at least 20) gains almost nothing on UnmixDB's open half (2,379 whole plays of 3,573 against the ladder's 2,368). Session 110's agreement clause G failed tonight: where a related file holds the same audio the two engines agree on it to within 0.02 s, so agreement cannot tell a version from the recording. What remains is the plain union: the ladder's confident answers, and the invariant engine's under its own rule ("A or I"; 2,907 plays on the open half). It costs a full second search of every mix (seconds per 30 s of audio at the NAS collection's size). Session 110's diagnostic (0522, seen data) prices a schedule: 478 of version 1's 539 gains over the ladder on the open half (89%) lie where the ladder already has a detection of at least 60 hits below confidence; padded by 10 s and merged, those stretches are 32,198 s of 126,395 (25%); the stretches with no ladder detection at all are 60,334 s (48%) and hold 61 gains. That counted audio only. Your task is the real thing: run the restricted search and measure what it finds, what it loses at the stretches' edges, and what it costs.
>
> An outside adviser (another model, read-only) read the record on 2026-12-15; its report is at `docs/research/` only after session 112 merges, and until then at `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md` (untracked; read the executive summary and, in "What changes the decision", the bullet on the scheduling diagnostic). Its counts marked "replay" are exploratory.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> Where you work: a git worktree on branch `s113-scheduled-search`, made from master at `dcf19ec` (sessions 104 to 108 and 110 merged; session 110's `--positions` flag and `scripts/analysis/agreement.py`, which computes the stretches of 0522, are in your tree). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 105 to 110 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s113/`; builds go to your worktree's own `target/` and to `work/bin/s113-*/` there. Other sessions are finishing or working tonight in their own worktrees and merge before or after you: session 109 (a NAS-scale panel of new recordings; `commands/invariant_scale.rs`, `invariant/scale.rs`), session 111 (search cost with identical output; every file under `crates/gunfinger-core/src/invariant/` and `crates/gunfinger-core/src/invariant.rs`), session 112 (the union rule in the harness; `invariant/variant.rs`, the rule, what reports record, `window_rule.py`), and a session 114 that may start later on the NAS panel. Do not change the core engine's files at all: restrict the search in the harness (which audio or which windows of a mix are searched), not in the core. Leave the others' scratch directories and tmux sessions (`s109-`, `s110-`, `s111-`, `s112-`, `s114-`) alone. You may read the saved reports under `work/s97/` (UnmixDB's open half), `work/s107/` and `work/s110/`.
>
> The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (16 cores, 32 threads; CPU n and n+16 share a core), 64 GB RAM. CPUs 12-15 and 28-31 are for session 111's timed runs alone until it ends. Start every build, check and run of yours as `taskset -c 0-11,16-27 nice -n 15 ...`, with at most 12 jobs, and keep at most 1 NAS-scale run going at a time. Your times are indicative on a shared machine: make the cost comparison robust to that by counting work (audio seconds searched, windows searched, fingerprints looked up, postings read) and by timing the full and the restricted search of the same mixes in A B B A order with the same build.
>
> Time box: started about 06:30 on 2026-12-15. Aim to have every run finished and written up by about 09:45; everything, the merge included, ends by 11:00. The deadline is soft for a step in progress, but start no run that cannot finish and be written up by then; cut step 4 first, then step 3's second schedule, and record what you cut.
>
> Environment (check each; the handoffs of sessions 107, 108 and 110 have the commands):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock).
> - The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten; UnmixDB's open half and its store as session 97 and session 107 left them (`work/s97/lists/README.txt`, the notes "Session 97"). The ladder's stores, saved indexes and clusters are read only.
> - Fresh seeds for generated mixes: yours are 2130 to 2139. New panel files stay under `work/s113/panels/`.
> - tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s113-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
> - The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
> - Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).
>
> First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, the notes "Session 97", "Session 107" and "Session 110", experiments 0401, 0402, 0504, 0520-0522, `scripts/analysis/agreement.py`). Write `docs/brief-113.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-113-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0550-0559.
>
> Steps:
>
> 1. The definitions and the bars, in the brief and committed before a restricted search is scored. Two schedules, both computed from the ladder's own report of a mix and nothing else: S1 searches the stretches where the ladder has a detection of at least 60 hits that is not confident, padded by 10 s on each side and merged; S2 searches every stretch the ladder's confident detections do not cover (S1's stretches and the gaps), padded the same way. Say exactly how a stretch maps to the audio or the windows searched (keep the mix's own 10 s window grid if the harness allows it, so that a restricted search's lines are a subset of the full search's; if you cut the audio instead, say what moves), and how a chain cut by a stretch's edge is scored. The joint answer of a schedule is the ladder's confident detections plus the invariant engine's confident detections from the restricted search, under its own rule (version 1; for UnmixDB the range 0.80..1.30 as in 0504). Errors as session 110 fixed them: every accepted file is (a) the played recording or its cluster, (b) a same-title credit under ADR 0022, (c) a documented different version or relation, or (d) unresolved. The bars for the fresh run of step 4: S1 keeps at least 85% of the full search's gains in whole plays over the ladder while searching at most 35% of the audio, and neither schedule accepts a file of group (c) or (d) that the full search does not accept. For the seen data of steps 2 and 3 there is no bar: they are measurements.
>
> 2. The harness: an opt-in way to give the invariant search of a mix its stretches (a file of spans, or the ladder's report), with tests; with the option off nothing changes its output. Review before commit (below).
>
> 3. The measurement on seen data, UnmixDB's open half (sets 044, 222 and 281 only): for the full search, S1 and S2, the whole plays found jointly with the ladder, the gains over the ladder kept and lost (lost at an edge, lost under a confident play, lost in a gap), wrong entries by group, the audio seconds and windows searched, the postings read, and the measured time of the search in A B B A order. Compare S1's kept gains with 0522's count of 478: the difference is what the edges and the cut chains cost. If time allows, the three development mixes at NAS scale (`stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`; name each explicitly): entries each schedule adds to the ladder's, against the tracklists, by group, with the cost.
>
> 4. One fresh run, by the bars of step 1: generated mixes of seed 2130 at 262 tracks (the recipe session 108 used for seed 2077), the ladder, the full invariant search and both schedules.
>
> 5. The outcome: what a second search limited to the ladder's unsure stretches finds and costs beside the full one, and what that means for the invariant engine as a second stage behind the ladder; written into the roadmap's "The invariant engine" item and the design note (a new section 23; sessions 109 to 112 take 19 to 22). Nothing enters the product: a joint decision of two engines is the user's decision, with an ADR.
>
> 6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the definitions and the harness; the open half; the fresh run and the outcome.
>
> 7. Documents: a "Session 113" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; both `regress --strict` runs identical under the `flock`; `git status` clean.
>
> 8. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s113/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s113/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left (renumber your design-note section if needed); conflicts in code keep both sides' behaviour and are shown to the reviewer; run `scripts/check.sh` and both `regress --strict` runs; then write `/home/razorjack/Projects/opensource/gunfinger/work/s113/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:35, merge what master holds then, do the same checks, write the file and say so.
>
> Your final message: the two schedules as defined; for the open half, the plays found, the gains kept and lost by cause, the wrong entries by group, and the cost by each measure, for the full search, S1 and S2; the development mixes if they ran; the fresh run's bars with their numbers; what you cut; and what you would do next.
>
> The review (the standing rule): when a step's code is written (the scoring scripts included) and before it is committed or its numbers are used, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-113.md`; never open anything under `corpus/` or `work/panako/`; look for any use of the truth or of the invariant engine's own results in choosing the stretches, for defects at the stretches' edges (a window counted twice, padding past the mix's end, a chain joined across two stretches that the full search would not join), for a change in any report's bytes with the option off, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - Neither engine's behaviour changes; the invariant engine's default profile and rule do not change; the product gains nothing. No new crates, no SIMD, no `unsafe`.
> - Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s113-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275): never extract, decode, fingerprint or search a file of those sets. Name every development set explicitly.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change. `corpus/` is private and never committed.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## The state at the start

- Branch `s113-scheduled-search` at `dcf19ec` (master), clean. The
  session began at 06:22 (prompt: about 06:30), under a load average
  of about 110 from the other sessions.
- What is measured: 0522 counted, from full searches, that 478 of
  version 1's 539 gains over the ladder on UnmixDB's open half lie in
  the ladder's unsure stretches (32,198 s of 126,395 padded); no
  restricted search has run. The plain union "A or I" finds 2,907 of
  3,573 whole plays there (0520).
- Saved inputs: the ladder's UnmixDB report
  `work/s97/runs/ladder/reports/external-mixes-truth.json` (0401);
  version 1's full search over 0.80..1.30 with `--ladder-count`,
  `work/s107/unmix/v1-count/reports/engine-invariant/speeds-0.80-1.30/ladder-count/external-mixes-truth.json`
  (0504, build `s107-b`); the truth `work/s97/truth/truth.json`; the
  NAS scans of the three development mixes by both engines in
  `work/s110/nas/` (with `--positions`; version 1 with `--ladder-count`).
- The invariant search (`invariant::search_traced`, core, read only):
  fingerprints are grouped by the window of query time that holds their
  anchor (10 s windows from the query's start), each window's hits are
  aligned on lines alone, and lines are chained across windows by
  `search::chains`, which links lines up to 2 missing windows apart
  (`chains::MAX_GAP_WINDOWS`). The search takes the query's fingerprints
  as an argument, so the harness can choose which are looked up without
  any change to the core.

## Step 1: the definitions and the bars

Written and committed before any restricted search is scored.

### The two schedules

Both are computed from the ladder's own report of a mix and nothing
else: its detections (a mixes report lists every detection of 2 windows
or more), each with its span `[start_seconds, end_seconds]`, hits,
windows and pass, and the mix's length. Neither the truth nor any
result of the invariant engine is read.

- **Sure stretches**: the spans of the ladder's confident detections
  (any file; confident by the ladder's rule: 3 windows and 200 hits, 240
  for a detection of the second pass, or the report's own `confident`
  field where it has one, as `agreement.py`'s `ladder_confident`),
  merged.
- **Unsure stretches**: the spans of the ladder's detections of at
  least 60 hits that are not confident (any file), merged, with the sure
  stretches taken out (as 0522 computed them).
- **S1** searches the unsure stretches, each padded by 10 s on either
  side, cut to the mix (0 to its length), and merged.
- **S2** searches every stretch the sure stretches do not cover (the
  complement of the sure stretches within the mix: the unsure stretches
  and the gaps), each padded by 10 s on either side, cut to the mix, and
  merged. S2 contains S1.

`scripts/analysis/schedule.py spans` writes each schedule as a file of
spans, one entry per query (the audio path the harness searches, as it
labels the search, and the merged spans in seconds).

### From stretches to the windows searched

The restricted search keeps the mix's own grid of 10 s windows: window
`w` holds query time `[10w, 10w + 10)` s, and a fingerprint belongs to
the window of its anchor, computed as the core computes it
(`step / steps(10 s)`, truncated).

1. A window is searched when it shares time with a stretch (an overlap
   longer than zero). A window is counted once, however many stretches
   reach it.
2. Between two searched windows, a run of at most 2 unsearched windows
   is searched as well. The chains link lines up to 2 missing windows
   apart, so after this step every run of unsearched windows is at least
   3 long and no chain of the restricted search can link lines across
   windows the search left out: a chain lies within one run of searched
   windows.
3. The event points and fingerprints are computed from the whole mix,
   exactly as in the full search; the search looks up only the
   fingerprints whose anchor lies in a searched window. A searched
   window's hits and lines are therefore exactly the full search's
   hits and lines of that window (a triplet's partner points may lie in
   the next window, as in the full search). Nothing moves in time: the
   restricted search's lines are a subset of the full search's.
4. A chain that the full search builds across a stretch's edge is cut
   there: the restricted search chains only the lines of the searched
   windows, and the strongest detection per moment of each file is kept
   among the restricted search's own detections. A cut detection is
   scored as any detection: it is confident only when it meets version
   1's rule (50 hits in 3 windows) by itself.

**The cost.** For each search the harness writes (opt-in) the query's
length, the windows holding fingerprints and those searched, the audio
seconds of the searched windows (each window's time within the mix),
the fingerprints of the query and those looked up, the postings read
(the near-exact lookups' postings, `Near::len`, over the looked-up
fingerprints, leaving out a bucket the search's limit sets aside), and
the measured seconds of the analysis (event points and fingerprints) and
of the search. In this harness the analysis runs over the whole mix for
every schedule; a second stage in a product would analyse only the
stretches (with the transform's support at each edge), so the
restricted analysis is reported both as measured (whole mix) and as an
estimate in proportion to the audio searched. The search's work is
counted, not estimated.

### The joint answer and its scoring

- The joint answer of a schedule: the ladder's confident detections,
  plus the invariant engine's detections from the restricted search that
  meet its own rule I (version 1, 50 hits in 3 windows). For UnmixDB,
  version 1 searches 0.80..1.30 as in 0504; for the generated mixes of
  step 4, version 1 with its default speeds as session 108 ran seed 2077.
  The full search's joint answer is "A or I" (0520's ceiling).
- A play is found jointly when the ladder's scorer has it confident, or
  a detection meeting I of its file overlaps it in mix time (as in 0520
  and 0522; on generated mixes "its file" is credited as the harness's
  scorer credits a play: the file's duplicate cluster or a same-title
  credit, D6). On UnmixDB the plays counted are its whole plays (3,573);
  for the generated mixes, every play of an indexed track (the harness's
  count; a held-out track's play cannot be found).
- **Gains over the ladder**: the plays the full search's I finds and the
  ladder's scorer does not have confident. A gain is **kept** by a
  schedule when the restricted search's I also finds it. A gain not kept
  is classed by the full search's strongest detection of its file that
  meets I and overlaps it (most hits; as 0522): **lost at an edge** when
  that detection's span shares time with both searched and unsearched
  windows; **lost inside** when its span lies wholly in searched windows
  (the restricted search chained or suppressed otherwise); otherwise it
  lies wholly in unsearched windows, and it is **lost under a confident
  play** when the sure stretches share more of its span than the rest,
  else **lost in a gap**. Plays the restricted search finds and the full
  search does not are counted apart.
- **Wrong entries by group**: every file the joint answer accepts in a
  mix (each detection of the ladder's confident ones or meeting I) is
  scored against the plays its span overlaps: (a) the played recording
  or its cluster, (b) a same-title credit under ADR 0022, (c) a
  documented different version or other relation (verdicts and the
  shared panels' families, as `agreement.py`'s `Relations`), (d)
  unresolved (no overlapping play gives a, b or c), taking the first of
  a, b, c that any overlapping play gives. On UnmixDB every file is its
  own cluster and no same-title line names one, so a file is (a) or (d).

### The bars for the fresh run (step 4)

Registered now, before the fresh mixes are drawn:

- **F1**: S1 keeps at least 85% of the full search's gains over the
  ladder, in plays of indexed tracks (kept / gains >= 0.85). If the full
  search has no gain, F1 is not tested and counts as not met.
- **F2**: S1 searches at most 35% of the audio: the audio seconds of its
  searched windows over the mixes' total length, summed over the mixes.
- **F3**: neither S1 nor S2 accepts a file of group (c) or (d) in a mix
  where the full search's joint answer does not accept it (as a pair of
  mix and file).

For the seen data of step 3 there is no bar.

## Plan with times

- 06:22-06:50 reading; this brief, the checklist, `CLAUDE.md`; commit.
- 06:50-07:45 step 2: `--stretches` and `--search-work` in the harness
  (a new module, small hooks where the invariant search runs), tests;
  `scripts/analysis/schedule.py` (spans and scoring) with a test.
- 07:45-08:15 the review (Codex `gpt-6.2-sol`, high), fixes, commit;
  build `s113-b`.
- 08:15-09:00 step 3 on UnmixDB: full, S1, S2 in the order F S1 S2 S2 S1
  F, 12 jobs; scored; 0551.
- 08:30-09:20 step 4 (fresh seed 2130): the ladder's mixes, version 1
  full, S1, S2; scored by the bars; then, if time allows, the NAS scans
  of the three development mixes under S1 and S2, one at a time.
- 09:20-09:45 0552-0553, roadmap, design note section 23, notes,
  status; numbers check (Codex).
- From about 09:00 `scripts/check.sh` and both `regress --strict` on the
  final code (they take 30-60 min under this load); then WORK-DONE and
  the merge.

## Decisions

- D1 (06:40). The restriction filters the query's fingerprints by
  window in the harness (step 1, "From stretches to the windows
  searched"); the audio is not cut, so nothing moves in time and no
  edge effect of the transform enters. The cost of the analysis is
  therefore not reduced in this harness; it is reported as measured and
  as a proportional estimate (step 1, "The cost").
- D2 (06:40). Gaps of at most 2 unsearched windows between searched
  windows are searched, so that no restricted chain links lines across
  windows the full search fills (the review's edge defect "a chain
  joined across two stretches"). The cost counts these windows.
- D3 (06:45). The fresh run draws 64 mixes of seed 2130 in place of
  session 108's 16, so that the gains F1 is tested on are more than a
  handful; the mixes are drawn in order from one generator, so the first
  16 are the recipe's 16 mixes, and they are reported apart. The other
  settings are the recipe's: 262 tracks, `mixes` (short mixes), version
  1 with `--invariant-rule 50,45` and the default speeds.
- D4 (06:45). On UnmixDB the ladder's report is 0401's saved one (as in
  0520 and 0522; the ladder has not changed since, by every session's
  `regress --strict`), and the full search runs again with this
  session's build so that the three arms share a build; its detections
  are checked against 0504's.
- D5 (06:58). The review of step 2's code (Codex `gpt-6.2-sol`, high;
  no fallback needed) made seven findings, all taken before the commit:
  (1) F3's comparison in the script now counts a (c) or (d) pair as new
  when the full search's joint answer does not accept that file in that
  mix at all, as the bar is written, and prints beside it the stricter
  count against the full search's own (c) and (d) pairs; (2) one rule
  for crediting a play (D6); (3) the script writes spans to the
  millisecond, so that the harness's parser and Python read the same
  number at a window's edge, and a span whose end divides to 0 no longer
  underflows the window count; (4) the harness cuts each span to the
  query's decoded length before it fills gaps, so that a span past the
  end never makes the windows before it a gap; (5) with neither option
  the search is called as before, with no label lookup (one clock read
  and a division stay in `answer`'s timer, a few nanoseconds; reports
  hold the same fields); (6) the scorer joins mixes by name, `--first`
  takes the ladder's first mixes, and the truth's file is checked play
  by play; (7) the scorer prints the analysis in proportion to the audio
  searched beside the measured one, and `fingerprints_searched` is
  documented to include lookups a bucket limit sets aside (version 1
  sets none aside).
- D6 (06:58). Credit of a play by an invariant detection: the play's
  file, its duplicate cluster or a same-title credit (ADR 0022), as the
  harness's mixes scorer credits the ladder's detections, so that "the
  ladder confident" and "I finds it" are counted alike. On UnmixDB every
  file is its own cluster and no same-title line names one, so this is
  the file alone, as in 0520 and 0522.

## Running now

- 06:49: `work/s113/unmix.sh` (build `s113-b`, `d825b93`) in tmux
  session `s113-unmix`: UnmixDB's open half, full, S1, S2, S2, S1, full;
  logs `work/s113/logs/unmix-*.log`, queue `work/s113/logs/queue.log`,
  work lines `work/s113/unmix/*-work.jsonl`, reports under
  `work/s113/unmix/<arm>-<order>/`.
- 07:07: `work/s113/fresh.sh` (build `s113-b`) in tmux session
  `s113-fresh`: seed 2130, 64 mixes at 262 tracks: the ladder, version 1
  full, then S1 and S2 from the ladder's report; logs
  `work/s113/logs/fresh-*.log`; reports under `work/s113/fresh*/`.
- D7 (07:14). The registered fresh run (0552) met F1-F3, but F1 rests
  on the one gain version 1 made over the ladder there. A supplementary
  measurement, registered here before its mixes are drawn and **without
  a bar** (its F1-F3 figures are reported, not tested): seed 2131, 64
  short mixes at 262 tracks with `--playing edge-speeds` (every second
  play on a turntable 8-10% from native speed, at and past the ladder's
  edge), the ladder, version 1 with `--invariant-speeds 0.80..1.30
  --invariant-rule 50,45` (the full search, S1, S2), scored as 0552.
  It asks how the schedule behaves where the ladder's evidence thins out
  at its speed edge rather than inside its range. Seeds 2132-2139 stay
  unused. Then, if time allows, the NAS scans of step 3 (0554).
- 07:14: `work/s113/edge.sh` in tmux `s113-edge` (D7, seed 2131); logs `work/s113/logs/edge-*.log`.
- 07:22: `work/s113/dev.sh` in tmux `s113-dev` (the NAS scans of
  `stakka-skynet-knowledge`, `razorjack-2003-03-29` and
  `nocny-trans-vertical-2002-08-23`: S1, S2, full; 8 jobs; logs
  `work/s113/logs/nas-*.log`, reports `work/s113/nas/<arm>/`), and
  `work/s113/check.sh 1` in tmux `s113-check` (log
  `work/s113/logs/check-1.log`).
- 08:17: `work/s113/regress.sh final1` in tmux `s113-regress` (both `regress --strict` under the lock, build `s113-b`); logs `work/s113/logs/final1-regress-*.log`. `check.sh` 1 passed (exit 0, 45:34).
- 08:19: numbers check (Codex `gpt-6.2-sol`, high) of 0550-0555 and the summaries, running.
- D8 (08:30). The numbers check (Codex `gpt-6.2-sol`, high; no fallback
  needed) found every scorer output reproduced and 0550 and 0552
  consistent; eight findings on wording and qualification, all taken,
  none changing a result or a bar: "no gain under a confident play" now
  reads "no gain's strongest I span mostly under confident plays" (151
  lie partly there); S1's losses are described by the ladder's level
  for the play (UnmixDB: 33 none, 18 weak, 3 possible), not as plays the
  ladder did not detect; UnmixDB's gains are split by speed (S1 keeps
  479 of 492 within 0.92-1.08, 6 of 47 outside; checked with
  `work/s113/scripts/check-review.py`); the schedules reach the first
  19 s of The Specialist's confident stretch in `razorjack-2003-03-29`
  (2 windows, below I); the generated mixes index a few related
  recordings (Clockwork and its Stakka remix); the postings shares are
  quoted as measured (64.5-86.0%); 0554 gains the proportional analysis
  estimate and S2's summed search 24.9 s; D7's time is its commit's.
- 08:36: both regressions done, every report equal to its baseline's;
  `check.sh` passed at `7a6555a`. WORK-DONE written; waiting for
  `work/s113/MERGE-NOW` (by 10:35 at the latest).
- 08:40: MERGE-NOW; the orchestrator asks for a merge of `s111-search-cost` (`4bf1fae`, holding sessions 109, 110, 112 and master) in place of master.
- 08:46: the merge of `s111-search-cost` resolved and staged (code conflicts in `commands.rs`, `invariant.rs`, `in_place.rs`, both sides kept; documents kept all in session order); its review (Codex) running; `check.sh 2` on the merged tree in tmux `s113-check2` (log `work/s113/logs/check-2.log`).
- D9 (08:58). The review of the merge's code (Codex `gpt-6.2-sol`,
  high) found the merged tree correct apart from session 111's profile
  writer, which in a `search-profile` build could write its file over
  the `--chain-windows` file (fixed meanwhile on `s111-search-cost` by
  `201a0b0`) or over the new `--search-work` file. The merge was
  committed (`771025d`), `s111-search-cost` at `201a0b0` merged again,
  and its check generalised: `write_if_probed` refuses the files of
  `--chain-windows`, `--search-work` and `--stretches` (the second
  review found the input file of `--stretches` open to the same
  overwrite), each named in the message. Reviewed a third time before
  the commit: the fix holds; the reviewer listed three further files a
  probed build's profile could still replace (a `--same-titles` file, a
  `--set-aside-from` file, or a file reached through a symlink named
  `search-profile.json` in the work directory). They belong to session
  111's profile writer in general, reach only a `search-profile` build
  run with such a path, and are recorded in the notes for that work,
  not changed here;
  `check.sh 3` on that tree (`work/s113/logs/check-3.log`); the
  regressions of build `s113-final` (the first merge) stand, since the
  change touches only a build with the probes.
- 09:47: both regressions of `s113-final` identical; `check.sh 3` green; waiting for `work/s111/MERGED` (until 10:15).
- 10:03: master (`cdd0f60`) merged, documents only; READY-TO-MERGE written.
