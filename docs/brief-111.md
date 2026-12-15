# Session 111 brief: a cheaper search that reports the same

Written on 2026-12-15, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-111-checklist.md` (progress).
3. ADR 0026; the design note's sections 3 (version 0, matching), 8
   (version 1) and 10 (speeds past the ladder); experiments 0303, 0334,
   0392 and 0433; the adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md`
   ("Ranked sessions" items 4 and 7; "Algorithm review": "Geometry and
   bits", "Line fit and chains", "Search cost", "Index layout").
4. The code this session owns: `crates/gunfinger-core/src/invariant.rs`
   and `crates/gunfinger-core/src/invariant/`.
5. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

Start session 111 of Gunfinger: make the invariant engine's search cheaper without changing one line, chain or detection it reports. It belongs to tonight's run of the invariant-engine work (ADR 0026), which follows an outside review of the record.

Where the work stands (experiments 0303, 0334, 0392, 0433, 0492, 0503; the design note): at the NAS collection's size (40,666 recordings, about 303 million postings for version 1's store, 597 million for the quota of 40) a 30 s query costs seconds to search: session 100 measured, on one thread, 2.06 s for version 1 with the default range of speeds and 2.97 s with 0.80..1.30, and 4.19 s and 7.97 s for the quota of 40 (0433; indicative, the machine was shared). Experiment 0392 found that a query-second reads about 247,500 postings, that an (asset, 10 s window) pair gathers about 61 raw hits by chance, and that 99.6% of the pairs with any hit pass the first filter of 3 hits, so nearly every group reaches the line fit. No session has yet profiled the search by stage or tried to cut work that cannot change the result.

What the outside review found, and what this session is for. An outside adviser (another model, read-only) read the record on 2026-12-15; its report is `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md` (untracked; read "Ranked sessions" items 4 and 7 and, in "Algorithm review", the paragraphs "Geometry and bits", "Line fit and chains", "Search cost" and "Index layout"). Its claims about the code are a reading, not measurements: check each against the code and a profile before acting on it. Its reading for you: the search materialises seven 32-bit fields per hit, sorts everything, copies each group, and scans and allocates again per slope and per cluster of offsets (`crates/gunfinger-core/src/invariant.rs`, `invariant/lines.rs`). It proposes, each to be tested alone: (1) a table, per pair of whole spans from 16 to 128 steps, of the first and last slope the actual floating-point predicate admits, so that postings whose spans agree with no slope are discarded before a hit is materialised (the raw census keeps its present definition); (2) scratch buffers reused per worker; (3) iterating the active hits per slope in their original order if rescanning dominates; (4) skipping clusters of offsets that cannot win (fewer than 3 hits, or strictly fewer than the best valid support so far), never discarding a candidate of equal size, and preserving `last_end`, every tie-break, the spread, the removal of a line's hits and the order of the output. It estimates 20-50% less search time if the fit dominates, which is a guess.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s111-search-cost`, made from master at `f1c6c8d` (sessions 104 to 108 merged). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 105 to 108 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s111/`; builds go to your worktree's own `target/` and to `work/bin/s111-*/` there. Other sessions work tonight in their own worktrees: session 109 (a NAS-scale panel of new recordings; it owns the NAS command's new arm), session 110 (the two engines' agreement on file and timing; it owns the sweep summaries' detection fields and `ladder_count.rs`), and from about 04:00 session 112 (the union rule built into the harness; it owns `crates/gunfinger-eval/src/invariant/variant.rs`, the rule and what reports record of their configuration). You own every file under `crates/gunfinger-core/src/invariant/` and `crates/gunfinger-core/src/invariant.rs`, and the harness's cost and census measurements. Keep out of the others' files where you can; leave their scratch directories and tmux sessions (`s109-`, `s110-`, `s112-`) alone.

The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (16 cores, 32 threads; CPU n and n+16 share a core), 64 GB RAM; its memory bandwidth is low for its core count (`docs/research/2026-10-21-low-bandwidth-search.md`). The cores are split tonight for your sake: CPUs 12-15 and 28-31 (four cores) are yours alone for timed runs; the other sessions run under `taskset -c 0-11,16-27 nice -n 15`. Time one-thread searches pinned to one of your cores with its sibling idle (for example `taskset -c 13`), and runs on several threads on `taskset -c 12-15`. Run everything that is not timed (builds, checks, equality runs) as `taskset -c 0-11,16-27 nice -n 15 ...` with at most 12 jobs. The other sessions still share the memory bus and the caches, so every comparison is an A B B A block of the two builds on identical renders, at least two blocks, and you report medians with the spread; say plainly that the machine was shared. Keep at most 1 NAS-scale run going at a time outside the timed slots.

Time box: started about 02:40 on 2026-12-15. Aim to have every run finished and written up by about 09:30; everything, the merge included, ends by 11:00. The deadline is soft for a step in progress, but start no run that cannot finish and be written up by then, and record what you cut.

Environment (check each; the handoffs of sessions 106 to 108 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock).
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten; the store's format does not change in this session, and no store is built.
- A fresh seed for a last equality check: 2120 (yours are 2120 to 2129). New panel files stay out of `docs/panels/`: keep them under `work/s111/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s111-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`, and never open the source code of any fingerprinting implementation. Engine code comes from papers, textbooks and our own code only (ADR 0026).

First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, ADR 0026, the design note's sections on the lookup, the line fit and the chains, experiments 0303, 0334, 0392, 0433, the adviser's paragraphs named above, and the code you own). Write `docs/brief-111.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-111-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0530-0539.

Steps:

1. The bars, in the brief and committed before any optimisation is timed. Identity first: for every change, the ordered lines, chains and detections must be identical to the base build's, shown by (a) unit tests with fixtures for ties (equal support, equal spread, equal offsets, clusters ending at the same place, a hit on a slope's floating-point boundary), with the table of step 3 checked exhaustively against the present predicate over every pair of spans and every slope of the grid for both ranges of speeds; and (b) reports equal byte for byte, apart from fields that record time, on seen panels: the 262-track sweep of seed 2026 at the sweep's speeds, at half-bin speeds and under key lock; the NAS sweep of seed 2031 for version 1 with the default range and with 0.80..1.30 and for `query-dense+quota-40`; one NAS scan of a development mix (`nocny-trans-vertical-2002-08-23`); and, at the end, a NAS sweep of the fresh seed 2120 for version 1 (equality only; its answers are not otherwise read). A different floating boundary, order of ties or second line is a failure of that change, which is then dropped. The raw census (hits per pair before any filter) keeps its definition and its numbers. Then cost, for the changes that pass identity: the primary measure is the search's seconds per 30 s query on one thread for version 1 over 0.80..1.30 at NAS scale (the `cost` arm of the NAS command or its extension, the same queries for both builds); the bar is a median at least 20% below the base's, with the median for the default range no worse, the 95th percentile for the default range at most 5% worse, and peak resident memory at most 5% higher. Report the quota of 40 and the search on several threads beside. A change that passes identity and helps by less than the noise of the blocks is not kept.

2. The profile, before any change: where a NAS-scale query's search time goes, by stage (lookups and postings read; materialising hits; the sort; grouping; per group the slopes tried, the clusters scored and the allocations; chains; the rest), with counts beside the times, for version 1 with both ranges and for the quota of 40. Counters and timers are opt-in and cost nothing when off. Write experiment 0530 from it, with what the profile says about each of the adviser's four proposals before trying them (which can pay, which cannot).

3. The changes, one at a time in the order the profile suggests, each reviewed before commit (below), each then checked for identity and timed alone and on top of the kept ones. Stop when the profile shows no stage worth more. Anything that would change a result, however slightly, is out of scope tonight and goes to step 5's list.

4. Two findings of the adviser's reading to settle with tests, changing no behaviour: (a) the hash's time-order bit (`later_gap_longer`) is implied by the ratio field (the earlier gap is the shorter exactly when the ratio's level is at most 31), so the hash carries 24 bits of information on paper where the documents say 25; prove or refute it with an exhaustive test over every pair of spans, say what the bit does at a near lookup across the levels 31 and 32, and correct the design note's statement of the bit budget if it holds. Do not change the hash or the store. (b) The line fit's choice of the pitch shift takes the most frequent shift in a cluster and keeps the hits within the tolerance of it, so hits at shifts 0, 9, 10 and 11 bins leave one hit where a band centred on 10 would hold three (`lines.rs`, `of_one_shift` and `most_frequent_shift`). Add an opt-in census, off by default, that counts on seen panels how often the band with the most hits differs from the band around the most frequent shift, by how many hits, and how often the difference would move a window across 3 hits or a detection across its rule; run it on the 262-track sweep of seed 2026 and the NAS sweep of seed 2031. It is a measurement for a later registered variant, not a change.

5. The outcome: the search's cost before and after, by stage; what was kept and what was dropped and why; a list of the changes that could cut more but would alter results (a 6-byte posting, a second pass, a band chosen by support), each with what it would need. Written into the roadmap's "The invariant engine" item and the design note (a new section 21; sessions 109 and 110 take 19 and 20).

6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the profile; the changes and their identity checks; the cost table; the two findings of step 4.

7. Documents: a "Session 111" section at the end of `docs/session-notes.md` with its index line and a handoff (the build that later sessions should use, how to rerun the profile); a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; both `regress --strict` runs identical under the `flock`; the invariant default's identity reports equal to session 98's as sessions 104 to 106 checked them; `git status` clean.

8. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s111/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s111/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left (renumber your design-note section if needed); conflicts in code keep both sides' behaviour and are shown to the reviewer; run `scripts/check.sh`, both `regress --strict` runs, and one identity check of the merged build against your base reports; then write `/home/razorjack/Projects/opensource/gunfinger/work/s111/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:35, merge what master holds then, do the same checks, write the file and say so.

Your final message: the profile by stage in a few lines; each change with its identity result and its measured effect; the primary bar's numbers (medians, spread, blocks) and whether it held; memory; what the two tests of step 4 found, with the census's counts; what you cut; and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-111.md`; never open anything under `corpus/` or `work/panako/`, nor any fingerprinting implementation's source; look for any input on which the changed code could return a different line, chain or detection than the code before it (ties, floating-point boundaries, the order of equal elements after a changed sort or filter, a skipped cluster that could have won on a tie-break), for counters that cost time when off, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- Neither engine's results change; the ladder's code is not touched. No new crates, no SIMD, no `unsafe`.
- Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s111-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change. `corpus/` is private and never committed.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## The state at the start (02:10, by the machine's clock)

- Branch `s111-search-cost` at `f1c6c8d`, clean. Toolchain 1.98.0,
  FFmpeg 9.0.2; `gunfinger-tmux.service` active; session 110 building.
- The search as the code stands (read, not measured): per 10 s window
  of query time, `invariant::hits_of` materialises one `lines::Hit`
  (seven 32-bit fields, 28 bytes) per posting read, with no filter;
  `lines::lines` sorts the window's hits by every field
  (`sort_unstable`, a total order, so equal elements are identical),
  copies each (asset, window) group (`to_vec`), and for up to 3 lines
  tries every slope (`Fit::EverySlope`, the ladder's 41) or the slopes
  that 3 hits' spans admit (`Fit::AdmittedSlopes`, the wider grids).
  Per slope `alignment_among` filters the hits by `spans_agree`,
  collects and sorts their offsets, and scans clusters of 4 steps,
  calling `of_one_shift` (an allocation and a sort in
  `most_frequent_shift`, a second allocation for the members) at each
  cluster end. Lines are sorted by (asset, window) and chained by the
  ladder's `search::traced_detections_of`.
- The adviser's reading of the code matches it on every point named
  above. Its claim on `later_gap_longer` holds on paper:
  `ratio_level(p, w) <= 31` exactly when `126 p + w < 64 w`, which is
  `2 p < w`, which is `later_gap_longer` (step 4a tests it).
- Builds: `work/bin/s111-base/` (the code of `f1c6c8d`; digests in its
  `digests.txt`). It is not byte-identical to `s106-final` (the build
  paths differ), so the start regressions run (D1).

## The bars (step 1; committed before any optimisation is timed)

**I. Identity.** A change is kept only if all of these hold; any
difference, however small, drops it.

- I-a. Unit tests: (1) the old line fit, kept in the tests as the
  oracle, against the changed one on fixtures with ties: equal
  support, equal spread, equal offsets, clusters ending at the same
  place, hits whose spans lie exactly on a slope's floating-point
  boundary (|r - s q| = 2 to the last bit), two lines of one asset,
  `PitchRule::Free` and `Tied`, both `Fit`s; and on seeded random
  groups at both ranges of speeds, comparing the ordered `Line`s field
  for field (`Line: PartialEq`, floats compared exactly). (2) The span
  table checked exhaustively against `spans_agree` for every query span
  and reference span from 0 to 255 (what the 8-bit field can hold;
  16-128 occur) and every slope of the ladder's grid and of the grid
  of 0.80..1.30.
- I-b. Reports equal to the base build's apart from fields that record
  time (`work/s96/same.py`'s list, plus any timing field this session
  adds), and the chain lines of `--chain-windows` equal byte for byte:
  the 262-track sweep of seed 2026 at the sweep's speeds, at half-bin
  speeds and under key lock (version 1, default range), plus, beyond
  the prompt's list, seed 2026 at the wide speeds over 0.80..1.30;
  the NAS sweep of seed 2031 (panels `work/s96/panels`) for version 1
  with the default range, version 1 with 0.80..1.30 and
  `query-dense+quota-40` under the rule 128,123; the NAS scan of
  `nocny-trans-vertical-2002-08-23`; at the end, the NAS sweep of the
  fresh seed 2120 for version 1, equality only. The raw census in the
  NAS reports must be equal too (its definition does not change).

**C. Cost**, for changes that pass I.

- The measure: `invariant-nas cost` (extended in step 2 to record each
  query's search seconds and to time several ranges of speeds on one
  index), 90 queries of 30 s (the first 10 indexed excerpts of seed
  2031's panel at the sweep's 9 speeds), the same renders for both
  builds; the search alone (hashing, lookups, lines, chains), one
  query at a time on one thread pinned to CPU 13 (sibling 29 idle);
  the index built first on CPUs 12-15 and 28-31.
- A block is A B B A (base, candidate, candidate, base); at least two
  blocks. The statistic per run is the median over the 90 queries (and
  the 95th percentile); the build's figure is the median of its runs,
  reported with the range of its runs.
- C1 (primary): version 1 over 0.80..1.30, one thread: the
  candidate's median at most 0.80 times the base's.
- C2: version 1, default range: the candidate's median no higher than
  the base's, and its 95th percentile at most 1.05 times the base's.
- C3: peak resident memory (`/usr/bin/time -v`, the same run) at most
  1.05 times the base's.
- Beside, not bars: the quota of 40 (one block), the search on 4
  threads (`taskset -c 12-15`), the profile's stages.
- A change is kept only if it passes I and its gain exceeds the
  spread of the blocks (the larger of the two builds' ranges of run
  medians), measured alone against the base or on top of the kept
  changes.

## The plan (times by the machine's clock)

- 02:10-02:45 brief, checklist, CLAUDE.md, commit; base build; start
  regressions; the base's identity panels queued (untimed).
- 02:45-03:45 step 2's code: opt-in probes (a cargo feature, so that
  nothing is compiled without it), the cost arm's per-query times and
  ranges; step 4a's test; review; commit.
- 03:45-04:30 the profile on the probe build (NAS, one thread, both
  ranges and the quota of 40); experiment 0530.
- 04:30-07:00 the changes in the profile's order, each with tests,
  review, commit, the 262 identity panels, a timing screen; the NAS
  identity panels for the kept set.
- 07:00-08:30 the cost blocks for the kept set (C1-C3), the quota of
  40 and 4 threads beside; experiments.
- From about 05:00, between timed slots: step 4b's census (code
  reviewed with a change's code where possible) on seed 2026 at 262
  tracks and seed 2031 at NAS scale.
- 08:30-09:30 fresh seed 2120, documents; 09:30-11:00 final checks,
  `WORK-DONE`, the merge.

## Decisions

- D1 (02:10). The base build is not byte-identical to `s106-final`
  (paths in its debug information), so both start regressions run,
  with `s111-base`, under the lock.
- D2 (02:10). Probes: a cargo feature (`search-profile`) of
  `gunfinger-core`, forwarded by `gunfinger-eval`, so that a build
  without it compiles no counter or timer; the profile build is
  separate (`work/bin/s111-profile`). A feature-free build is what
  every identity and cost run uses.
- D3 (02:10). The 262-track identity panels add seed 2026 at the wide
  speeds over 0.80..1.30, which exercises `Fit::AdmittedSlopes` at 262
  tracks; quota 40 at NAS scale runs under the rule 128,123 (as
  session 106), which changes only confidence and is the same for
  both builds.

- D4 (02:28). Timed runs go through `work/s111/cost.sh`: the process
  starts on CPUs 12-15 and 28-31 (8 jobs build the index), and at each
  `timing:` line the harness prints (then pauses 2 s) the wrapper moves
  every thread to CPU 13 for one-thread searches or to CPUs 12-15 for
  searches on several threads (`taskset -a -p`); the moves are logged
  beside each run (`.pins`).
- D5 (02:55). The chain lines of `--chain-windows` are written as the
  searches finish, and each label holds the run's work directory, so
  `work/s111/scripts/same_all.py` compares them per label with the work
  directory's part removed, each line's text otherwise byte for byte.
- D6 (03:05). Builds come from `git archive` of a commit
  (`work/s111/build.sh NAME COMMIT [FEATURES]`), so that edits in the
  worktree never enter a build. Builds: `s111-base` (`f1c6c8d`),
  `s111-probe` (`e7157e4`, with the probes), `s111-A` (`d2ccc4c`,
  change A), `s111-B` (`ff7415d`, changes A and B), `s111-probe-B`
  (`ff7415d`, with the probes).
- D7 (03:05). Change B is checked on top of change A only (the order the
  profile gave); its effect alone is read from the profile and from the
  cost of A against A and B.
- D8 (03:40). `s111-base` predates the extended cost arm, so the timing
  base is `s111-a`: commit `e7157e4` built without the probe feature,
  whose search is the base's with every probe compiled out (the review
  of `e7157e4` checked this in the optimised code). Its identity panels
  run like every build's. A block of `s111-base` against `s111-a` on
  the old arm's figures is run if time allows.

- D9 (04:40). The changes stop at C. After A, B and C the probe build
  spends 60-65% in the fit's per-slope work (offsets of the 6-7 hits a
  slope admits, sorted, clusters scanned: the work of trying every
  slope itself), 15-18% in the sort of a window's hits and 12-14% in
  the slope lists. An identity-preserving radix sort by asset would
  need a second buffer of a window's hits (about 65 MB per thread; the
  numbers review corrected this at 08:00 to 20-30 MB on average after
  A, which counts 2.3-3.8 M hits per query over 3-4 windows) for
  a gain of perhaps a twelfth, against bar C3's 5% of memory; storing
  each hit's run of slopes would save part of the lists' 12%. Both go
  to step 5's list; no change D.
- D10 (04:40). The kept build is `s111-K`, commit `3854b51` (changes A,
  B, C and the census, compiled out) without the feature: the code the
  branch ends with. It runs the identity panels and the cost blocks;
  `s111-census` is the same commit with the probes, for step 4b.
- D11 (06:20). The census finished before the cost blocks, so its
  experiment is 0533 and the cost table with the fresh seed 2120 is
  0534 (experiments number in the order written).
- D12 (08:00). The numbers review (Codex `gpt-6.2-sol`, high) found
  roundings, peak memory given as KiB / 1e6 instead of GB, the sampling
  period (17, not 16), the bit's polarity in "top half", the radix
  sort's buffer (20-30 MB per thread on average after A, not 65 MB) and
  claims to narrow (A and B profiled together; the fresh check is K's
  alone; exported chain lines, not every line); every finding taken in
  `f1cbfe2` and 0534.
- D13 (08:35). The orchestrating thread released the merge at 08:33
  and changed step 8: merge session 112's branch `s112-union-in-harness`
  (`29e474f`, which holds master `e2039e6` with sessions 109 and 110)
  rather than master alone. Merge `4bf1fae`: documents keep every
  session's text in session order (the design note's 19, 20, 21, 22);
  code conflicted only in `invariant_scale.rs` (both sides kept). The
  merge's review (Codex, high) found that a probed run's refusal of a
  `--chain-windows` path at its profile compared spellings; `32290a8`
  resolved the paths, its review found cases still missed (letter case,
  a dangling link, a missing directory before `..`), so the next commit
  compares file identity (device and inode) when the profile is written
  and refuses to write over the chain file, keeping the early check by
  spelling; and that the census cannot test counted-window
  rules (a limit stated in 0533). Session 112 adds a configuration
  record to invariant reports, so the merged build's identity runs are
  compared with the base's and with a build of `29e474f`.

## Running now

- (08:40) `s111-merge` (`work/s111/merge-checks.sh`): builds
  `s111-final` (the merged head) and `s111-s112` (`29e474f`),
  `scripts/check.sh` (`check-2`), both regressions under the lock, the
  262-track sweep of seed 2026 and the NAS sweep of seed 2031 with both
  builds, compared into `work/s111/merged-identity.txt`. Progress:
  `work/s111/logs/queue.log`.
