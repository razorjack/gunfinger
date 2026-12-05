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

## The review of `--sources-from` (13:40)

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
