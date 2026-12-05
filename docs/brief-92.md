# Session 92 brief: version 0 of the invariant engine at NAS scale

Written on 2026-12-05, so the plan survives context compaction. Work
autonomously and never stop to ask: where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md`, `docs/session-rules.md`
   ("The invariant engine" above all).
2. This file, and `docs/session-92-checklist.md` (progress).
3. ADR 0026, the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, experiments
   0299-0303 and the notes "Session 89".
4. Never open the source code of a fingerprinting implementation, and
   never read anything under `work/panako/`.

## The prompt (verbatim)

> Start session 92 of Gunfinger: version 0 of the invariant engine at the scale of the NAS collection. Session 89 (today; `docs/brief-89.md`, notes "Session 89", experiments 0299-0303, the design note `docs/research/2026-12-05-invariant-engine-design.md`, ADR 0026) built the engine from the papers and measured it at 262 tracks, where it answers as the ladder does and a 30 s query costs a quarter of the ladder's time. It named scale as the open question (0300, 0303, handoff item 5): the hash spreads badly (15.5% of the buckets in use, half the postings in the fullest 1%), a lookup reads 56 postings at 29.6 hours of audio and by inference about 8,600 at the NAS collection's 40,666 records, the first filter ("at least 3 hits of an asset in a 10 s window") cannot hold there, and the search is single-threaded. All of that is inference. This session builds the engine's store of the NAS collection, measures what version 0 does there, and then makes the smallest registered changes that let it be scored at that scale beside the ladder.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message; it merges your branch afterwards.
>
> Where you run.
> - You are in a git worktree on the local branch `s92-nas-scale`, created from master at `5b2b103`. Session 91 runs at the same time in the main checkout, `/home/razorjack/Projects/opensource/gunfinger`, on master: it wires `--engine invariant` into more harness commands and measures the 262-track protocol. Never write a tracked file there, never run git there, never touch its processes.
> - Read the main checkout's `corpus/` and `work/` by absolute path (the harness's `--corpus`, `--work`, `--panels`, `--verdicts` and peak-store options take paths; `docs/brief-24b.md`'s appendix and `work/s89/*.sh` show a harness run from elsewhere). In the main checkout you may write only these ignored paths, which outlive your worktree: `work/s92/` (scratch, logs, reports, your scratch work directories), `work/invariant/peaks-nas/` (the store, step 1) and `work/bin/s92-*` (your builds). Nothing else there. Never read anything under `work/panako/` (source code the engine's sessions must not see); leave `work/s90/`, `work/s91/` and `work/datasets/` alone.
> - The merge. Session 91 changes harness code on master and does not change `crates/gunfinger-core/src/invariant/`. You own the core's `invariant/` files and `invariant.rs` today. In the harness, put your code in new modules where you can, change shared files (`main.rs`, `commands.rs`, `harness.rs`, `matching.rs`) as little as possible, and reformat nothing you do not change. Create only new document files: `docs/brief-92.md`, `docs/session-92-checklist.md`, experiments 0330-0339 with their data files. Do NOT edit `CLAUDE.md`, `AGENTS.md`, `docs/session-notes.md`, `docs/status.md`, `docs/roadmap.md`, `docs/decisions-queue.md`, `docs/session-rules.md`, `docs/calibration.md` or `docs/references.md`: write the texts meant for them (the "Session 92" notes section with its index line, the status entry, the roadmap lines, the module-map lines for `AGENTS.md`) into one new tracked file, `docs/session-92-shared-entries.md`; the orchestrator moves them after the merge.
> - `regress` writes into the reports directory it compares, so two sessions must not run it at once: run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`, with the main checkout's work directory (its baselines and saved indexes), reading its output as the session rules say.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, tmux, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts. The NAS library is `/mnt/atlas/Music/dnb` (read only, on Ethernet); the ladder's NAS store is `~/.local/share/gunfinger/nas-dnb-peaks` (40,666 records, revision `0bd3f0c23fabc698`, never written); the NAS clusters are `work/reports/library-nas-dnb-peaks/duplicate-clusters.json`; baselines `session-78-linux` and `session-78-linux-nas`; build `work/bin/s89-final/`. The NAS-scale harness is described in the notes of sessions 33 and later (`--other-peaks-dir`, the saved index of ADR 0014, `--panels work/s33/panels` for some commands).
>
> Time box: started about 13:25 on 2026-12-05. Aim to finish everything by about 21:00. The deadline is soft: plan against it, scale steps down to fit and record what you cut, but do not abandon a run or a step in progress to meet it. The store build shares the machine with session 91's runs, and later with session 93's: say so beside every time you report, and measure the times that matter (step 3's cost) when the load allows, with the load beside them.
>
> First:
> 1. Read `CLAUDE.md` and follow its reading list (item 6 for NAS work, item 13 for Linux, item 16 for the invariant engine; ADR 0026, 0007, 0010, 0011 and 0014; experiments 0299-0303, and for scale 0012, 0013, 0017, 0052 and 0214; the notes "Session 89" and the newest NAS-scale handoff). Read the core's `invariant.rs` and `invariant/`, `indexing`, `store` and `parallel`, and in the harness `invariant-store`, `invariant-stats`, `padding` and how the NAS-scale sweep and scans choose and score their assets.
> 2. Write `docs/brief-92.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-92-checklist.md`. Commit on your branch.
>
> Steps:
>
> 1. The store of the NAS collection, started as early as you can, since it runs for hours. It holds exactly the files that have a record in the ladder's NAS store: read the list of sources from that store, decode each from the NAS, and write its event points under version 0's profile into `work/invariant/peaks-nas/` (main checkout). Files without a ladder record are never decoded: this keeps the two engines' libraries equal and keeps out everything the ladder's store leaves out, the test set's broadcast at the NAS root among it (check before the run that no source's name is `EM_1999_02_07_-_Ed_Rush_Optical.mp3`, and stop the step if one is). If `invariant-store` cannot take such a list and another root yet, add that first, tested and reviewed before the commit, as the rule below says. Run it detached under tmux at `nice -n 10` with a log, `/usr/bin/time -v` and an exit line; it must be resumable (records that are current are skipped) and must report failed files without stopping. Record FFmpeg's version, the count of records and failures, the time, and the store's size. Session 89 measured 82 times real time per thread with decoding from the local disk; the collection is about 4,200 hours.
>
> 2. While the store builds, the pre-registration, committed before any scored run at scale, and the code it needs. Register:
>    - The descriptive measurements (no bar): the index's build time, memory and bytes per posting at scale; the buckets in use, postings per bucket (mean, median, 99th percentile, largest), the share in the fullest 1%; postings read per lookup; hits per asset and window for audio that is not in the index (the chance level, from held-out queries); search time per 30 s query and per hour of mix, on one thread and on all.
>    - The scored runs, mirroring the ladder's NAS-scale protocol so that both engines index the same assets and are scored by the same scorer: sweep seed 2026 at NAS scale, then the three development mixes (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`, named explicitly), each beside the ladder's figures from `session-78-linux-nas` and the saved reports. Report right and wrong answers and, as `calibrate` does, the weakest right answer and the strongest other detection, held-out queries included.
>    - Version 0 first, unchanged, if it can run at all at this size within the memory and a time you state in advance; if it cannot, say exactly what stops it (memory, time, a field's width), with numbers.
>    - Then at most two changes, each opt-in, each registered before its scored run with what it is expected to do and what would count as failing, taken in the order the measurements suggest. Candidates: (a) the search run in parallel (no change to any answer: this one is a refactor, checked by identical detections, and does not count against the two); (b) a first filter that still holds when every asset has chance hits in every window; (c) the turntable's constraint from the design note's variant list: on a turntable a true hit's pitch shift must equal 72 log2 of its time factor, so hits can be sorted by pitch shift before any slope is tried, with key lock as the second case (no shift); (d) the fullest buckets set aside, as ADR 0014 does for the ladder's fullest lists. Whatever is added, version 0 at 262 tracks must give the same detections as experiment 0301 when the option is off: check it by rerunning that sweep.
>    The session's code changes follow the house style and the index-size rule (every stored field justified, bytes per posting reported).
>
> 3. The runs, in a scratch work directory under `work/s92/` (never the reports directory `regress` compares), long ones under tmux with logs.
>
> 4. Experiments 0330-0339, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the store and index at scale; version 0 at scale as it stands; each change; a closing table of both engines at NAS scale. A poor result is a result: say plainly what version 0 cannot do at this size.
>
> 5. The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-92.md`, ADR 0026, the design note and `AGENTS.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the index and search at large sizes (overflow of a field, an offset past 32 bits, quadratic work, unbounded memory), for any path by which the ladder's output or version 0's 262-track detections could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in your notes; try Codex again at the next review. The order is code, review, fixes, commit, then the scored runs. Commits of documents only need no review; a last review of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> 6. Wrap-up: `docs/session-92-shared-entries.md` (the notes section with a handoff: the store's path, profile, FFmpeg version and record count, the builds, how to run each measurement again, what is open; the status entry; the roadmap lines; the module-map lines), the checklist. Final checks with your final build (`work/bin/s92-final/` in the main checkout): `scripts/check.sh` green in your worktree (it takes about 13 minutes and has one load-sensitive test, `decode::watch`: rerun it before suspecting a change); `regress --strict session-78-linux` and `regress --strict session-78-linux-nas` identical, each under the `flock` above; `docs/pair-verdicts.txt` unchanged; the ladder's stores and the NAS clusters file unchanged (digests at the start and the end); `git status` clean on your branch. Commit. Your final message: the store, what version 0 does at NAS scale beside the ladder, what each change did, what stops it where it stops, and what the merge needs.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well ("The invariant engine" among its sections: engine code from the papers only, never the source code of any fingerprinting implementation); where it and this list differ, this list wins for this session.
> - No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - The ladder engine's behaviour does not change: no threshold, parameter, rule, default or output change. The invariant engine's fingerprint (transform, event points, hash, lookup window) does not change today: session 93 measures variants of it on master. Its acceptance rule is session 91's to register; use session 89's provisional one (12 hits on one chain in 3 windows) where a run needs one, and report the distributions so that another rule can be read off them.
> - No new crates, no SIMD, no `unsafe`.
> - The NAS is read, never written, its `.gunfingerignore` included. Do not run `index` or `prune` with the NAS configuration, and do not rebuild or replace the NAS clusters. Never write to `work/peaks` or to `~/.local/share/gunfinger/nas-dnb-peaks`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3`. Run nothing on the candidate mixes of experiment 0065. The validation halves of the panels stay unsearched.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Give tmux sessions names that are not prefixes of each other, and start them with `s92-`.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (the other sessions', and a `systemd-inhibit` the user may run).

## State at the start

- Branch `s92-nas-scale` at `5b2b103` in the worktree
  `~/.t3/worktrees/gunfinger/s92-nas-scale-...`, `git status` clean.
  The clock read 13:12 at the start (the prompt says about 13:25).
- Rust 1.98.0 through rustup, FFmpeg 9.0.2. 32 threads, 62 GiB of
  memory; load about 12 at 13:15 (session 91 and other work running).
- Ladder NAS store `~/.local/share/gunfinger/nas-dnb-peaks`: 40,666
  current records (all files present and unchanged on the NAS by size
  and modification time at 13:15), library `/mnt/atlas/Music/dnb`, 3.0
  GB. No source is named `EM_1999_02_07_-_Ed_Rush_Optical.mp3`, and no
  source's path holds `Ed_Rush_Optical` at all (checked from the list
  `work/s92/sources-list.txt` at 13:15).
- Start digests (`work/s92/digests-start.txt`): `docs/pair-verdicts.txt`
  `51dd1bba...5736065`; NAS clusters file `c4d3da2e...b9e4f`; listings
  (path, size, mtime) of the NAS store `cc68460b...` and of `work/peaks`
  `03006164...`.
- The invariant store of the 262-track library is
  `work/invariant/peaks-262/` (session 89). No NAS store of the
  invariant engine existed.

## What scale means for version 0 (from the code, before any run)

- Assets: 16 bits in a posting, so 65,536; the NAS index holds 40,666
  plus the corpus files that are not copies. Fits.
- Steps: 17 bits, 17:28 at 8 ms, the ladder index's own limit; a longer
  record fails the whole build by name (`IndexError::TooLong`).
- Postings: offsets are `u32`, and the build refuses more than
  `u32::MAX` postings. At 19.9 postings per second, 4,200 hours give
  about 300 million: fits, with 8 bytes each (2.4 GB) and a build buffer
  of `(u32, Posting)` pairs (16 bytes each, 4.8 GB) while sorting.
- The search collects every hit of a query into one `Vec<Hit>` before
  aligning. Session 89's inference of about 8,600 postings per lookup
  makes that about 5 million hits per 30 s query and about 620 million
  per hour of mix: the scans of the development mixes are the likely
  limit on memory.

## Plan with times

| When | What |
|---|---|
| 13:12-13:20 | Reading; `invariant-store --sources-from` written and tested |
| 13:20-13:45 | Brief, checklist; the review of `--sources-from`; fixes; commit |
| about 13:45 | Step 1: the NAS store starts under tmux (`s92-store`); about 2-3 h |
| 13:45-16:30 | Step 2: the NAS-scale harness for the invariant engine, the measurements' code, the parallel search (a); the review; the registration committed |
| about 16:30 | Step 3: index statistics (0330), version 0 at scale (0331) |
| 17:30-19:30 | The changes (0332-0334), each registered, reviewed and run |
| 19:30-20:15 | The closing table (0335); the review of the numbers |
| 20:15-21:00 | Shared entries, final checks, commit |

## Decisions

- **13:14. Sources of the NAS store.** `invariant-store --sources-from
  DIR` takes the files that the ladder store at DIR holds a current
  record of, under the root that store's `library.txt` names, and
  `--list` prints them without decoding. A file whose size or
  modification time differs from its ladder record is reported as
  failed and not decoded, so that the two engines describe the same
  audio. The test set's file name is checked in the shell from the
  `--list` output, not in code (no filename-derived logic in the tree).
- **13:14. Experiment numbers.** 0330 the store and index at scale; 0331
  version 0 at scale as it stands; 0332-0334 the parallel search and the
  two changes; 0335 the closing table; 0336-0339 spare.

## The review of `--sources-from` (13:20)

One reviewing agent, Codex `gpt-6.2-sol` at reasoning effort high,
read-only, on the uncommitted tree (no usage limit). It found no
quadratic work, no audio held for the whole collection, and no path into
the ladder's matching or the 262-track invariant results. Its eight
findings:

1. Taken. Opening a missing `--sources-from` directory created it, and
   the destination was opened before `--list` returned. The ladder store
   must now exist (`existing_ladder_store`), `--list` returns before the
   destination is opened, and a destination equal to or inside the ladder
   store or the library root is refused (`refuse_inside`).
2. Taken. The size and modification time were checked hours before a
   file is decoded. With `Recheck::SourceUnchanged` each decoded file is
   checked again after its record is written; a file that changed loses
   its record and is reported.
3. Taken. A record's path is refused unless every component is a plain
   name below the root.
4. Taken. An unreadable ladder record no longer stops the build: it is
   reported among the files left out, and `--list` fails when any file
   is left out.
5. Not taken: a bounded timeout on each file's metadata request. Listing
   all 40,666 files' metadata over the share took 5 s at 13:15, the
   decoder's own stall timeout covers the decoding, and a hang would show
   in the log; the run is resumable.
6. Not taken: refusing records in the destination that the list no
   longer names. The destination is new, and every NAS-scale load of
   this session reads the records by the ladder store's list, never by
   listing the invariant store.
7. Taken. `files` in the report counts the files left out, so that it
   equals the extracted, current and failed files together.
8. Taken in part. The test compares the root the store names with the
   canonical path. The further command-level tests it suggested are left
   out; the functions they would cover are tested one by one.

## Step 1 started (13:23)

`work/s92/store.sh` under tmux `s92-store` at `nice -n 10`, 32 jobs, build
`work/bin/s92-b` (commit `9956a98`), FFmpeg 9.0.2, log
`work/s92/logs/store.log`, result `work/s92/store-result.json`. It
shares the machine with session 91 (load 50-130 during the first hour),
so its time is no product timing. About 280 records a minute at the
start: some 2.5 hours for 40,666 records.

## Step 2: the code (13:25-13:37)

- Core, `invariant/index.rs`: `index::Builder` adds records a batch at a
  time on several threads and `finish`es the index; `Index::build` is
  one batch of it. The index is the same whatever the batches and threads
  (a test compares them), so a collection is indexed without holding its
  records in memory.
- Core, `invariant.rs`: `search` takes `jobs` and searches the windows of
  query time one per thread (candidate (a), the refactor). A line lies in
  one window and the lines are sorted stably by asset and window before
  the chains, so the detections do not depend on `jobs` (a test compares
  1 and 4 threads); per thread only one window's hits are held, where
  version 0 held every hit of the query (at NAS scale, by the inference
  of 0300, some 600 million for an hour of mix). `census` counts each
  query's hits per asset and window before any alignment, for the chance
  level.
- Harness: `invariant::scale` and `commands/invariant_scale.rs`, the
  command `invariant-nas --ladder-peaks-dir DIR --collection-peaks-dir
  DIR <stats|sweep|scan SET|cost>`. It indexes the corpus library's
  invariant records (from `--invariant-peaks-dir`) and then the
  collection's, less the copies corpus files stand for
  (`reports/library-<name>/library-map.json` in `--work`), named
  `second-library/<path>`, as `padding` does for the ladder; the sweep
  leaves out the held-out recordings by the collection's clusters
  (`duplicate-clusters.json` beside the map), as the ladder's NAS-scale
  sweep does, and scoring uses those clusters. The collection's records
  are read by the ladder store's list, 512 at a time. In
  `invariant.rs` the sweep's and scan's searches are split from their
  index builds (`sweep_on`, `scan_on`), and the index statistics from
  the records (`RecordSums`, `stats_of`), so that both scales share
  them; the sweep and scans at 262 tracks do what they did.
- **13:33. A smoke run** of `invariant-nas stats` on the partial store
  (3,288 of the collection's records then), in `work/s92/smoke`: 538
  postings per lookup at 349 hours of audio, 46.8% of postings in the
  fullest 1% of buckets, 0.84 GB peak memory, 22 s. Not an experiment;
  it registers nothing and changes no parameter.
- **13:35. The identity check of (a)** at 262 tracks runs: the sweep of
  seed 2026 and the three scans with the refactored search, in
  `work/s92/w262-s92-c`, compared detection by detection with session
  89's reports (`work/s89/w/reports/engine-invariant/`).

## The registration (13:37), before any scored run at NAS scale

All runs: `gunfinger-eval --work work/s92/w ... invariant-nas
--ladder-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks
--collection-peaks-dir work/invariant/peaks-nas`, with
`--invariant-peaks-dir work/invariant/peaks-262`, the committed panels,
verdicts and same-title judgments, and the NAS map and clusters copied
into `work/s92/w/reports/library-nas-dnb-peaks/` (the same bytes as the
main checkout's; digest of the clusters file `c4d3da2e...`). The index
is the corpus library's 265 invariant records and the collection's
40,666 less the copies corpus files stand for: the same files as the
ladder's NAS index, which holds 40,563 assets in the sweep with the held
out left out. Files whose invariant record is missing (failed in step 1)
are reported, and the two libraries then differ by them.

**0330, the store and the index at scale (descriptive, no bar).** The
store: records, failures, wall time, CPU time, size on disk, FFmpeg's
version. `invariant-nas stats`: the index's build time (32 threads for
hashing, one for the sort) and peak memory (`/usr/bin/time -v`), postings
and bytes per posting with the table, buckets in use, postings per
bucket in use (mean, median, 99th percentile, largest), the share of
postings in the fullest 1% of buckets, postings read by a lookup of the
index's own hashes, and each octave's share. From the sweep's census
(0331's run): postings read per lookup by real queries, indexed and held
out apart, and the hits per asset and window of the held-out queries
(the chance level): mean, median, 99th and 99.9th percentiles, largest,
the share of pairs with 3 hits or more. `invariant-nas cost --seed 2026
--queries 10`: seconds per 30 s query, one at a time, the analysis on
one thread and the search on one thread and on 32. Per hour of mix: the
scans' search seconds on 32 threads, divided by the mixes' hours. Load
averages are written beside every time.

**0331, version 0 at NAS scale as it stands.** `invariant-nas sweep
--seed 2026`, then `invariant-nas scan` for `stakka-skynet-knowledge`,
`razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, named
one by one. Version 0 unchanged: fingerprint, lookup window, lines,
chains, and session 89's provisional acceptance (12 hits on one chain in
3 windows; not changed here). Reported beside the ladder's figures from
`session-78-linux-nas` (sweep 540 of 540 indexed queries; 7 confident
detections on the 180 held-out queries, all of one remix of a held-out
recording; scans 11 of 11, 7 of 7, 9 of 9 with no wrong entry): right
answers of 60 per speed, wrong answers as `speed_row` counts them,
held-out queries with a confident detection, speed error; the margin at
each count of windows (weakest right answer, strongest other detection
on indexed and on held-out queries); for the scans, tracks identified,
wrong identifications and the strongest detection that matches no
track. Each figure says how many distinct recordings it rests on (the
sweep: 60 indexed and 20 held-out recordings; the scans: 27 referenced
tracks). Limits stated in advance: version 0 counts as unable to run at
this size if a run needs more than 40 GB of memory (the machine has 62
GB and is shared), or if the sweep takes more than 90 minutes or a scan
more than 60 minutes of wall time; a run past either is stopped and the
experiment says what stopped it, with numbers. There is no bar for the
answers: 0331 says what version 0 does.

**The changes.** At most two, each opt-in (off by default, version 0's
detections unchanged when off), each registered here before its scored
run, with what it is expected to do and what would count as failing,
chosen in the order 0331 suggests: if chance detections reach the
acceptance or crowd the right answers, a first filter that holds at
chance level (b) or the turntable's constraint (c) comes first; if time
or memory stops version 0, setting the fullest buckets aside (d). Each
change's code is reviewed and committed before its run, and with the
option off the sweep of seed 2026 and the three scans at 262 tracks are
rerun and must give experiment 0301's and 0302's detections.

**The identity check of (a).** The refactored search must give, at 262
tracks, the detections of session 89's reports (0301's sweep, 0302's
three scans): every query's detections equal in asset, times, speed,
windows, hits and confidence. Timing fields are left out of the
comparison.
- **13:39. The identity check of (a) holds.** With build `work/bin/s92-c`
  (the uncommitted step-2 code), the sweep of seed 2026 and the three
  scans at 262 tracks give session 89's reports exactly, timing fields
  left out (`work/s92/compare262.py`; sweep 720 queries, scans 51, 19 and
  18 detections). The scans' search ran on 32 threads, session 89's on
  one. Times (load 100-140, shared): sweep 2:16, scans 0:36-0:52.

## The review of step 2's code (13:42)

One reviewing agent, Codex `gpt-6.2-sol` at reasoning effort high,
read-only (no usage limit). It confirmed that the window-parallel search
keeps version 0's detections and their order, ties included, that no
posting field overflows for the registered inputs, that the builder
numbers assets in record order, and that `invariant-nas` selects,
names, leaves out and scores the same files as the ladder's NAS-scale
runs. It found no path into the ladder's matching. Its nine findings:

1. Taken. `strongest_per_moment` compares each detection with every kept
   one, of any asset: with chance detections of tens of thousands of
   assets, quadratic. The invariant engine's `detections_of` now uses
   `strongest_per_moment_of_each_asset`, which compares a detection only
   with its own asset's kept ones (the only ones that can drop it): the
   same detections in the same order (a test compares the two on a mixed
   set). The ladder's calls keep the old function.
2. Taken in part. A line's hits were removed from its group with
   `contains` on the members, quadratic in a dense group; now by a mask.
   Keeping the shifts' counts as the cluster of offsets moves is not
   done: an optimisation to take only if 0331 shows the alignment's time
   matters.
3. Not taken: merging the lookups by asset to hold fewer hits. A window
   holds about 1.3 million hits at the inferred 6,500-8,600 postings per
   lookup, some 40 MB per thread; 0330 reports the peak memory.
4. Taken. The NAS build counted octaves before the builder checked each
   point's bin, so a foreign bin would panic before the named error; the
   sums now follow `Builder::add`.
5. Taken. `invariant-nas sweep` and `cost` refuse a seed whose panel does
   not exist, as the ladder's NAS-scale runs do, so no panel is drawn with
   the collection's clusters.
6. Taken. The census keeps the largest pair's hits exactly
   (`Census::largest`); its percentiles count pairs of 1,024 hits or more
   as 1,024, as the field's comment says.
7. Taken. `invariant-nas cost` reports the indexed assets and the missing
   records, and prints its own line instead of the formatter that says
   "on one thread".
8. Not taken: reusing the scored run's fingerprints for the census. The
   census runs after the scored search and outside its times; its extra
   analysis costs seconds.
9. Taken in part. The test of the threads now also compares both with
   version 0's search of every hit at once, and the builder's rollback
   test uses a record with a triplet and compares offsets and postings.
   A NAS fixture for the asset selection is not added; the selection
   reuses `padding`'s functions and the map, and the reviewer checked it
   against the ladder's.
- **13:50. The identity check holds after the fixes.** Build
  `work/bin/s92-d` (the code of the next commit): the sweep of seed 2026
  and the three scans at 262 tracks give session 89's reports exactly
  (`work/s92/logs/check262-s92-d.log`).
- **13:50-13:53. A smoke run** of `invariant-nas sweep --seed 7` (a
  committed panel that no registered run uses) on the partial store
  (5,643 indexed assets then), build `s92-d`, in `work/s92/smoke`:
  it ran end to end in 2:45 at load 110; 0.76 s of search per 30 s query
  with every thread busy; 791-872 postings read per lookup; 91.5-93.6% of
  the pairs of an asset and a window with hits have 3 hits or more. Not
  an experiment: its answers are not read for any decision, and no
  parameter changed after it.

## The two changes, written before 0331 (13:55)

So that the review and the commit come before any scored run, both
candidate changes are written now, opt-in and off by default; which of
them run, and in what order, is still decided by 0331 as registered.

- (c) `--pitch tied` (`PitchRule::Tied` in `invariant/lines.rs`): at each
  slope, a hit joins a line only if its shift of pitch lies within 1.5
  bins of the turntable's shift for that slope (72 log2 of it) or within
  1.5 bins of none (key lock). 1.5 bins: each anchor's bin is read to the
  bin, and a play's speed lies within half a rung (0.2 bins) of the
  nearest slope.
- (d) `--set-aside-fullest PERCENT` (`Options::bucket_limit`,
  `Index::fullest_cut`): lookups skip the buckets above the cut that
  leaves the fullest PERCENT of the buckets in use above it, read off the
  index the run searches, after ADR 0014's 1% for the ladder's lists.
- (b) is not written: a count threshold per asset and window cannot
  separate a play from chance when the census's median pair holds 15-17
  chance hits and the right answers at 262 tracks hold 47-360 hits over
  three windows (0301); (c) is the filter that acts at chance level.

## The review of the two changes (14:00)

One reviewing agent, Codex `gpt-6.2-sol` at reasoning effort high,
read-only (no usage limit). It found no path that changes version 0's
detections with both options off, nor the ladder's output, and confirmed
the shift's sign and that the limit applies to the whole bucket before
the ratio's window. Its six findings:

1. Taken. `fullest_cut` truncated the share's count where the ladder's
   `kept_at_cut` rounds it; it now follows the ladder's rule (rounded,
   ties at the cut kept, nothing set aside when the share rounds to
   none), with fractional cases in the test.
2. Taken. The census of a run with `--set-aside-fullest` counted the
   lookups the search skips; it now applies the same limit (a skipped
   lookup reads nothing, and still counts as a fingerprint).
3. Taken. With `--pitch tied`, hits near the turntable's shift and hits
   near none could form one line whose playback was then read from the
   most frequent shift. The two cases are now aligned apart at each slope
   and the one with more hits wins (the turntable of equals), carrying its
   playback into the line; a test holds the reviewer's mixed case.
4. Taken. The reports' directory names the percentage with three
   decimals, so no value gives an unusable path.
5. Taken. The reports record the changes as fields (`pitch`,
   `bucket_limit`) instead of Rust's debug text.
6. Taken in part. The test of the defaults asserts that they are version
   0's (`Free`, no limit); the 262-track identity check reruns with the
   final code. A fixture telling a limit per bucket from one per ratio
   slice is not added: the limit reads `Index::bucket_size`, which is
   tested.
- **14:19. The identity check holds with both options off.** Build
  `work/bin/s92-f` (the code of the next commit): the sweep of seed 2026
  and the three scans at 262 tracks give session 89's reports exactly
  (`work/s92/logs/check262-s92-f.log`). 0331 and the changes run on this
  build.

## The changes registered (14:25), before any scored run at NAS scale

Each change runs alone against version 0 (not combined), on build
`s92-f`, with the same commands as 0331 plus its option, in
`work/s92/w`, its reports in `variant-<name>/`. The order: if 0331's
version 0 has a confident detection of another recording (on an indexed
or a held-out query, or a wrong entry in a scan), or its strongest other
detection comes within half of its weakest right answer in hits, (c)
runs first; if version 0 is stopped by the limits of 0331 (memory or
time), (d) runs first and (c) on top of it; otherwise (c), then (d).

- **(c) `--pitch tied`**, experiment 0332. Expected: chance lines need
  their hits near one of two shifts instead of whatever shift they
  share. The census's chance hits have shifts spread over tens of bins,
  so about a tenth of them or fewer are admitted at a slope, and the
  strongest other detection (indexed and held-out queries, and the
  scans' strongest detection of a file that does not play) falls by half
  or more. A turntable play's hits keep their shift, so the right
  answers keep at least 90% of their hits. It fails if any of these
  holds: an indexed query of the sweep, or a referenced track of a scan,
  that version 0 answered is not answered; the weakest right answer at
  any speed holds less than 90% of version 0's hits for the same query;
  a confident wrong detection or wrong entry that version 0 did not have
  appears; or the strongest other detection, over the sweep's indexed
  and held-out queries together, is not at most half of version 0's.
- **(d) `--set-aside-fullest 1`**, experiment 0333. Expected: the fullest
  1% of the buckets in use hold about half the postings (the smoke run:
  46.8%), so the postings read per lookup and the search time per query
  fall by about a third to a half; the chance hits per pair fall with
  them; right answers lose the share of their hits that fell in those
  buckets. It fails if any of these holds: the mean search time per 30 s
  query (one at a time, one thread; `invariant-nas cost`) falls by less
  than 30%; an indexed query or referenced track that version 0
  answered is not answered; a confident wrong detection or wrong entry
  appears that version 0 did not have; or the weakest right answer at
  any speed holds less than 50% of version 0's hits for the same query.
- If one change passes and time allows, the two together run as a
  third arm, reported beside them in the closing table (0335) without a
  bar of its own; it does not count as a third change.

## Early final checks on `s92-f` (14:19-14:39)

- **14:20.** The change runs are queued behind version 0's
  (`work/s92/queue-changes.sh`, tmux `s92-changes`): (c), then (d), as
  registered for the case that version 0 runs within its limits. If 0331
  shows version 0 stopped by a limit, the queue is stopped and (d) runs
  first.
- `regress session-78-linux --strict` (7:17) and `regress
  session-78-linux-nas --strict` (10:06), each under the lock, with
  build `s92-f`: identical, 720 of 720 sweep queries and every scan
  detection at both scales (`work/s92/logs/final-262-s92-f.log`,
  `final-nas-s92-f.log`; load 77-95, shared).
- **14:39. `scripts/check.sh` failed one test that this session did not
  touch**: `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`
  in the CLI crate (`crates/gunfinger/` is unchanged from master). The
  test asserts that the error's debug text contains "explicitly use
  --store-only"; the error is rendered at 80 columns with the test
  directory's absolute path in it, and this worktree's path is 26
  characters longer than the main checkout's, so the line breaks between
  "explicitly use" and "--store-only" (printed and checked at 14:45). It
  fails the same way on every run here and passes in the main checkout.
  The rest of `check.sh`'s steps run with `--no-fail-fast`
  (`work/s92/check-nofail.sh`) to show that nothing else fails. A note
  for the merge: the test depends on the checkout's path length.
- The `--no-fail-fast` run (`work/s92/logs/check-nofail-s92-f.log`)
  reached the harness's tests before 15:07 (below): fmt, clippy and
  clippy for the other platform clean; the CLI's tests 102 of 103 (the
  one above), its end-to-end tests 18 of 18, the core's 267 of 267, its
  codec and stall tests 15 and 2. The harness's tests and the page's and
  scripts' tests did not finish.

## The orchestrator's message (15:40, verbatim)

> The orchestrator's message, 15:40 on 2026-12-05. Record it in your brief. Your runs are dead, through no fault of yours; here is what happened and what to do, in order.
>
> What happened. At 15:07:43 every tmux session on the machine was stopped at once (the system journal shows it). The tmux server had been started first by session 90, so it lived in that session's process group; when that session's process was stopped (the account's usage limit was reached then, and the sessions were resumed at about 15:30), systemd stopped everything in the group, the tmux server and with it every session's panes. Your NAS store build died at 21,262 records of 40,666 (`work/invariant/peaks-nas/`, 2.0 GB), your queued NAS runs died with it (`queue-v0.log` and `queue-changes.log` are empty), and your `--no-fail-fast` check run died at 15:06:55 without its exit line, so the background wait you left on its log will never end: stop that wait.
>
> The fix, in place now. A tmux server runs in a systemd user unit of its own, `gunfinger-tmux.service`, with one session named `keepalive`. `tmux new-session -d -s s92-...` from your shell joins that server, which no session's stop can take down. Never kill the `keepalive` session, and never run `tmux kill-server`; kill only sessions you started, by name. Check with `tmux ls` that `keepalive` is there before you start a run.
>
> What changed on master. Session 91 is finished (master at `a7f7063`). It registered the invariant engine's acceptance rule (experiment 0304; `INVARIANT_RULE`: confident at 40 hits on one chain in 3 windows, possible from 35), put `--engine invariant` on `robust`, `mixes`, `seconds`, `shared`, `scan --leave-out` and `calibrate`, and added half-bin and key-locked sweeps. Against my request it also changed `crates/gunfinger-core/src/invariant.rs` (21 lines) and `confidence.rs`, and many harness files. A trial merge of your branch into master conflicts in four files: `crates/gunfinger-core/src/invariant.rs`, `crates/gunfinger-eval/src/commands.rs`, `crates/gunfinger-eval/src/commands/invariant.rs` and `crates/gunfinger-eval/src/invariant.rs`. I aborted it; you know your code, so the merge is yours.
>
> Do now, in this order:
>
> 1. Restart the store build under the new tmux server. It is resumable: check that the 21,262 records are whole (the store's writes are atomic, but confirm that the count of `.peaks` and `.tags` files agrees and that no temporary file is left), then run the same command again. It took 1 h 45 min to reach the half; expect about as long again.
>
> 2. While it runs, merge master into your branch, in your worktree (`git merge master`). Resolve the four conflicts so that both sessions' behaviour is kept: session 91's rule and its commands, your scale path and your two opt-in changes. Then verify: your 262-track identity check (version 0's detections equal to experiment 0301's with every option off), `cargo test` for the core and the harness, and both ladder regressions under the `flock`. The merge's resolution is code, so the standing rule applies: the Codex reviewer (`gpt-6.2-sol`, high) reads the resolved conflicts before you commit the merge; on a usage limit, Claude Opus 5.5 at high effort, and say so (session 91's last review already hit Codex's limit, so expect it). Commit the merge on your branch. Do this before anything else in your plan: I am waiting for that commit to fast-forward master to it, and session 93 starts on master right after.
>
> 3. From the merge on, use session 91's registered rule where a run needs an acceptance, in place of session 89's provisional one, and say in each experiment which rule its numbers use.
>
> 4. Then continue your plan (the registered measurements and the two changes at NAS scale) once the store is whole. Your deadline stays about 21:00, soft.
>
> After I fast-forward master to your merge commit, master moves again: session 93 measures variants of the fingerprint there. It will change `invariant/hash.rs`, `invariant/events.rs` and `invariant/profile.rs`, and possibly the hash's layout, which decides the index's bucket addressing in `invariant/index.rs`. Your later commits will be merged at your end, so from now on change those files only where your work requires it, and keep the search and the scale path in `invariant.rs`, `invariant/lines.rs` and your own modules.
>
> Two notes. Your `check.sh` failure from line wrapping in the worktree's longer path: once the merge is on master the orchestrator's sessions run `check.sh` there, where the path is the usual one; in your worktree, report that one test as failing for that reason, with the evidence, and treat every other failure as real. And the account's usage limit can pause you again: write the state of running work into the brief before each long wait, so that a resumed session knows what was running and where its logs are.

## After the stop (15:33)

- **15:33.** The store's 21,262 records are whole (21,262 `.peaks` and
  21,262 `.tags` files, no temporary file, 2.0 GB). The build restarted
  with the same command under the new tmux server (`work/s92/store2.sh`,
  tmux `s92-store2`, log `work/s92/logs/store2.log`, result
  `work/s92/store-result-2.json`); the machine was idle (load 0.2).
- The queues `s92-v0` and `s92-changes` died with the server and are not
  restarted until the merge is committed.

## The merge of master (15:35-15:56)

- `git merge master` (master at `a7f7063`, session 91's end) conflicted
  in the four files the orchestrator named. Resolved so that both
  sessions' behaviour stays: session 91's registered rule
  (`INVARIANT_RULE`, experiment 0304), its sweep `speeds`, its scan
  leave-outs, `invariant-other-store`, `in_place` and `margin`; this
  session's `sweep_on`/`scan_on` with `invariant::Options`, the
  threaded `search`, `invariant-store --sources-from` and
  `invariant-nas`. `run_scan` now loads the set, works out the leave-out,
  builds the index without the left-out files and calls `scan_on` with a
  `LeftOut`; `sweep_on` passes the sweep's speeds to the renders and the
  rows. Master's `in_place` search passes its `jobs` on to the core's
  search (its callers pass 1). The core tests take master's hit-count
  assertions.
- **The review of the resolution.** Codex `gpt-6.2-sol` reported a usage
  limit when started (15:45), so Claude Opus 5.5 at high effort reviewed
  it instead, read-only. It found no defect and nothing lost from either
  parent. Its style findings, taken: `LeftOut` is a struct with named
  fields instead of a tuple; `invariant-nas` passes
  `engine::LeftOut::default()` by name and the sweep's own speeds to the
  census's renders, and imports `load_set`; `print_sweep` names the rule
  as experiment 0304's instead of "provisional", and `InvariantScan`'s
  comment no longer calls it provisional; `invariant-nas` is listed among
  the engine's own commands. Not taken in the merge: master's
  `invariant-other-store` and this session's `--sources-from` both list a
  ladder store's files and check them on disk (two copies of one
  mechanism); joining them is left for later, outside the merge.
- **Checks.** `cargo test --release -p gunfinger-core -p gunfinger-eval`:
  267 and 511 tests pass; clippy and fmt clean. With the merged build
  `s92-g`, the invariant engine's 262-track sweep (seed 2026) and three
  scans give reports identical to master's build `s91-final` (every field
  but times) and detections identical to session 89's (experiment 0301,
  0302: asset, times, speed, windows and hits; `confident` now follows
  experiment 0304's rule). `regress session-78-linux --strict` and
  `regress session-78-linux-nas --strict`, under the lock, with `s92-g`:
  identical (720 of 720 sweep queries and every scan detection at both
  scales). The review's fixes were rechecked with build `s92-h`.
- From the merge on, runs that need an acceptance use experiment 0304's
  rule (40 hits on one chain in 3 windows; possible from 35), and each
  experiment names the rule its numbers use. The registration's margins
  (weakest right answer, strongest other detection) do not depend on it.

## Running work at 15:57 (for a resumed session)

- The merge commit `42ebf4c` was announced to the orchestrating thread.
- tmux `s92-store2` (keepalive server): the NAS store build, log
  `work/s92/logs/store2.log` (its exit line starts `exit store`), result
  `work/s92/store-result-2.json`; about 26,500 of 40,666 records at
  15:56, about 230 a minute, so whole near 17:00. Resumable: rerun
  `sh work/s92/store2.sh` with a new log.
- tmux `s92-v0b`: `work/s92/queue-v0.sh` waits for the store's exit line,
  then runs 0330/0331 with build `s92-h` (the merge's code) in
  `work/s92/w`: `stats`, `sweep`, the three `scan`s, `cost` (log
  `work/s92/logs/v0.log`), then the Stakka scan on one thread in
  `work/s92/w1` (log `v0-one-thread.log`), and prints `queue done`.
- tmux `s92-changesb`: `work/s92/queue-changes.sh` waits for that, then
  runs (c) `--pitch tied` (sweep, scans; log `pitch-tied.log`) and (d)
  `--set-aside-fullest 1` (sweep, scans, cost; log `fullest.log`).
- The registered runs move from build `s92-f` to `s92-h`: the same code
  of this session plus session 91's, with 0304's rule; `s92-h`'s 262-track
  invariant reports equal `s91-final`'s.
- **16:00. A correction to the registration's reference figures.** The
  registration (13:37) gave the ladder's NAS-scale scans as 11 of 11, 7
  of 7 and 9 of 9; those are the 262-track counts. At NAS scale the
  manifests' references to the collection's files count as well, and
  `session-78-linux-nas` has 11 of 11, 12 of 12 and 17 of 17 referenced
  tracks, with no wrong entry. No bar used these figures; the
  experiments use the baseline's.

## The orchestrator's message (16:00, verbatim)

> The orchestrator's message, 16:00. Record it in your brief; no action is needed now beyond continuing your plan.
>
> Your merge commit `42ebf4c` is in master: master is now `d175434` (your merge, on top of session 90's merged branch and its entries moved into the shared files, `a6e281f`). A fast-forward was not possible because master had gained session 90's two commits meanwhile, so it is a merge commit; nothing of yours was changed.
>
> Session 93 started on master at 16:00 and runs until about 21:15. It measures variants of the fingerprint. It owns `invariant/hash.rs`, `invariant/events.rs`, `invariant/profile.rs` and `invariant/transform.rs`, and may change `invariant/index.rs` where a variant's hash layout requires it. It is told not to touch the search and the scale path (`invariant.rs`, `invariant/lines.rs`, the harness's `invariant/scale.rs` and `commands/invariant_scale.rs`): those stay yours. It keeps version 0 as the default profile, so your NAS-scale measurements of version 0 stay valid. It runs `scripts/check.sh` and both regressions on master as its start checks, so the merge gets its full check there.
>
> At your end: finish on your branch as planned, with `docs/session-92-shared-entries.md`. Before your final commit, merge master into your branch once more in your worktree, resolve what conflicts (most likely `invariant/index.rs` and the shared harness files), verify as you did today, and have the resolution reviewed by the rule. Then tell me; I merge your branch into master when session 93 has finished.
>
> The duplicate you named (master's `invariant-other-store` and your `--sources-from`) is yours to join if time allows after the NAS-scale runs; otherwise list it in the handoff.

## Step 1 done (16:52)

The invariant store of the NAS collection is whole:
`work/invariant/peaks-nas/`, 40,666 records (every source of the ladder
NAS store; no file left out, none failed), 347,796,483 event points in
the second run's 19,404 records, 3.8 GB on disk, profile `events-v0
rate=8000 step=64 cq=72/oct from=110Hz bins=360 q=brown/36 tile=11x12
floor=-60 blur=3x3`, FFmpeg 9.0.2, build `s92-b`. First run 13:22:57 to
15:07:43 (stopped from outside; 21,262 records in 1:44:46, load 50-140
from session 91's runs); second run 15:33:32 to 16:52:12 (19,404 records
in 1:18:40, 81,793 s user and 13,215 s system CPU, 20 threads busy on
average, peak 1.2 GB; idle machine at first, session 93's runs from
16:00). Neither time is a product timing.

## Running work (17:25)

Experiment 0331 is committed (`80fd775`). Two tmux sessions run on the
keepalive server, both on build `s92-h`:

- `s92-v0b`: the one-thread scan of `stakka-skynet-knowledge` in
  `work/s92/w1` (from 17:20; log `work/s92/logs/v0-one-thread.log`),
  for 0330's search time per hour of mix on one thread.
- `s92-changes2`: (c) `--pitch tied` sweep and scans, then (d)
  `--set-aside-fullest 1` sweep, scans and cost, in `work/s92/w` (from
  17:24; logs `pitch-tied.log` and `fullest.log`). Decision: they were
  queued to start after the one-thread scan, which builds its index on
  one thread and may take an hour; to keep the deadline they start beside
  it (memory 47 GB free). The one-thread scan's time therefore shares
  the machine with them as well as with session 93; it was rough anyway.
  The old queue `s92-changesb` (still waiting) was stopped.

## The changes' results (17:50)

- (c) `--pitch tied` (0332, `3aacbb6`) fails its registered criterion
  on the strongest other detection (84 against version 0's 85; 43
  against 43 with the remix aside), which is shared material; it meets
  the other three.
- (d) `--set-aside-fullest 1` (0333, `283e1c2`) fails two criteria (2
  indexed queries and 1 referenced track lost; one right answer keeps
  37% of its hits); it meets the time criterion.
- Decision: no third arm. The registration allowed the two changes
  together only if one passed.
- Still running: the one-thread scan (`s92-v0b`), for 0334. Then 0334
  (the windows on threads), 0335 (the closing table), the review of the
  numbers, the shared entries, the merge of master, the final checks.

## The experiments, the second merge and the final checks (17:55)

- 0334 (the windows on threads) and 0335 (the closing table) are
  committed. Corrections to 0331 before its review: the analysis time
  per hour of mix is 2.3-2.8 s (2.1-2.6 s were the scans' raw seconds),
  and the ladder's other detections are 31,459 (not 31,451).
- Decision: the duplicate (master's `invariant-other-store` and
  `invariant-store --sources-from`) is not joined. The two differ in
  their checks (a cap of a panel's files and a check before decoding
  against a re-check after decoding and the path's components); joining
  them means choosing between them in session 91's code while session
  93 changes the files beside it. It is listed in the handoff.
- The review of the experiments' numbers runs (Codex `gpt-6.2-sol`,
  high).
- 17:53. Master (`0dfa1de`, session 93's work to 0342) merged into the
  branch: `e15c043`, no textual conflict. Session 93's `Index::near`
  now reads the buckets a hash design names (version 0: its own only);
  session 92's options and census compile against it unchanged. Build
  `work/bin/s92-final` (from `e15c043`). tmux `s92-verify`
  (`work/s92/verify-final.sh`, log `work/s92/logs/verify-final.log`):
  the 262-track identity check, then both `regress --strict` under the
  lock, then `scripts/check.sh`. A second Codex review reads the merge
  for semantic conflicts.

## The review of the second merge (18:05)

Codex `gpt-6.2-sol` (high), read-only, read both sides of `e15c043`. It
found no supported path in `invariant-nas` that mixes hash designs, and
no change to version 0's detections or the ladder's matching. Its five
findings:

1. Taken. `Options::bucket_limit` tests a hash's own bucket, while
   session 93's designs with neighbouring lookups make `Index::near`
   read other buckets too. Fix: `Options::check` refuses the combination
   in `search_with` and `census` (a panic, with a test); `invariant-nas`
   uses version 0's design, which reads one bucket. Applying the limit
   per bucket would change `index.rs`, which session 93 owns.
2. Not session 92's code: `seconds` names its output directory from the
   current flags, not from the saved mixes report's variant and rule
   (session 93's `--invariant-variant`). Passed to the orchestrator and
   the handoff.
3. Not session 92's code: `event-survival`'s `kept_and_met` identifies a
   posting by anchor step, anchor bin and span, which two triplets of
   `partners-3` can share. Passed on.
4. Taken. `invariant-nas` given `--invariant-variant` or
   `--invariant-rule` suggested `--engine invariant`, which it also
   refuses; it now says that it runs version 0 under 0304's rule (test
   added).
5. Not session 92's code: plain `event-survival` prints pooled damage
   sections for conditions it did not run. Passed on.

Checks on `s92-final` (`e15c043`): the 262-track identity check holds
(the reports equal `s91-final`'s, timing left out; the detections equal
session 89's); `regress session-78-linux --strict` identical (17:55).
The fixes for 1 and 4 are under review before their commit; the final
build is then rebuilt and the final checks run on it.

## The review of the experiments' numbers (18:07)

Codex `gpt-6.2-sol` (high), read-only, checked 0330-0335 and the shared
entries against the reports. The headline counts held (540 and 40 for
version 0 and the ladder; 540 and 40 with the tied pitch; 538 and 39
with the fullest buckets set aside). Its 18 findings, and what was
done:

- Taken, and a correction to a result: **(d) fails one registered
  criterion, not two.** The registration's hit criterion is the weakest
  right answer at each speed against version 0's hits on that query;
  read so, the least is 57% (69% counting the lost queries'
  detections), above 50%. The 37% was the least over all queries. 0333,
  the shared entries and the section "The changes' results (17:50)"
  above are corrected by this one; (d) still fails, on the 3 answers
  lost.
- Taken: "each right answer keeps exactly its hits from 262 tracks" was
  true of each query's own file only; on 14 queries another rip in the
  collection scores 2-35 hits higher (0331, 0335, the shared entries).
- Taken: the sweep has 80 draws of 79 distinct recordings (two indexed
  draws are copies of one recording); every experiment says so.
- Taken: 0330's 47% is the share of the fullest 1% of all bucket slots
  (5,242), not of the buckets in use, which (d) sets aside; 0330's hits
  per hour of mix are 413-444 million; the registered octave breakdown
  is added to 0330; the 93% is of the pairs with any hit.
- Taken: memory and store sizes are in decimal GB throughout
  (`/usr/bin/time -v` reports KiB); the store is 3.76 GB against the
  ladder's 2.87 GB, about a third larger.
- Taken: wording that the data do not establish. "Shared material"
  becomes related recordings by name or by the ladder's pairing;
  "unrelated" becomes no evident relation; the tied pitch's time saving
  is "probably" from fewer lines; the 43-hit detection would need a rule
  of 2 windows; the ladder's margins are 7 times in the sweep and 2-22
  times in the scans; (d) removes chance hits faster than the median
  right answer's.
- Taken: 0331's time per query at 262 tracks is the sweep's 0.030 s
  (0301), not the isolated 0.013 s; scan index builds are 141-156 s;
  0334 names the merged builds, whose confidence differs by 0304's rule.
- No action: the earlier registration's stale scan counts were already
  corrected in this brief (16:00).

## The final checks and the third merge (18:37)

- 18:05-18:30, build `s92-final` at `18875cb`: the 262-track identity
  check holds; both `regress --strict` identical (1:25 and 5:53);
  `check.sh` stops at the known path-length test, and its steps run
  without failing fast are otherwise clean (fmt, both clippy runs, all
  other tests, the page's and the scripts' tests). Digests at the end
  equal those at the start.
- Master had moved meanwhile (session 93 to `b62c8c5`: experiments
  0343-0344, version 1's candidate, its losing variants removed from
  the tree). Merged again: `29b4fdb`, no textual conflict, but
  `Neighbours::Intervals` is gone, so session 92's two refusal tests no
  longer compiled; `1532233` uses `Neighbours::IntervalsAndBand`. The
  merge commit itself does not compile its tests; history is not
  rewritten.
- Running: tmux `s92-verify3` (`work/s92/verify-final3.sh`, log
  `work/s92/logs/verify-final3.log`), every final check again on
  `s92-final` rebuilt at `1532233`; a Codex review of the third merge.

## The review of the third merge, and the store's destination (18:49)

Codex `gpt-6.2-sol` (high) read `29b4fdb` and `1532233`: `Options::check`
covers the remaining design with neighbouring lookups, `invariant-nas`
uses version 0, and nothing changes version 0's default or the
ladder's behaviour. Two findings, both taken:

1. The `invariant-nas` option test named a variant session 93 removed;
   it uses `query-dense` and `neighbours-band`.
2. `invariant-store --sources-from` opened (and so created) its
   destination before checking that it lies outside the ladder's store
   and the library. It now checks first. Because the destination may not
   exist yet, `refuse_inside` resolves it through its nearest existing
   ancestor. A review of that fix found two escapes (a `..` after a
   missing directory; a library root that is a dangling link), both
   closed: a `..` in the missing part is refused, and a protected path
   must be an existing directory (tests for each). Its re-review
   confirmed both closed and found three more: a path swapped for a
   link between the check and the creation, a bind mount of a protected
   directory, and a regular file as the library root. The last is taken
   (the protected path must be a directory, with a test). The first two
   are not: the guard is against configuration mistakes in a local,
   single-user harness command, not against another process changing
   the filesystem meanwhile, and the ladder's own stores have no such
   guard either. Master's `invariant-other-store` keeps its weaker check
   (a destination equal to the ladder store only): the duplicate, in
   the handoff.

Committed as `16dd0a1`. The third run of the final checks was stopped
(its `check.sh` steps compiled a tree that changed meanwhile). tmux
`s92-verify4` (`work/s92/verify-final4.sh`, log
`work/s92/logs/verify-final4.log`) runs every final check on
`s92-final` rebuilt at `16dd0a1`.

## The last checks (19:09)

On `s92-final` at `16dd0a1`, 18:49-19:09: the 262-track identity check
holds; both `regress --strict` identical (1:09 and 4:44); `check.sh`
stops at the known path-length test, and its steps without failing
fast are otherwise clean (the core 276, the harness 518, the CLI 102 of
103, its end-to-end tests 18; fmt, both clippy runs, the page's and the
scripts' tests). Master then held three more commits of session 93,
documents only (`be95844` to `4403994`); they are merged with no code
change, so the checks stand.
