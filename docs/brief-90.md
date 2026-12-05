# Session 90 brief: Panako tuned, as an outside benchmark, on the Linux machine

Written by the agent for itself on 2026-12-05, so the plan survives
context compaction. Work unattended and never stop to ask. Where a
decision is needed, take the conservative option, write it down here and
continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md`, `docs/session-rules.md`
   ("The invariant engine" above all), ADR 0026 and ADR 0004.
2. This file and `docs/session-90-checklist.md` (progress).
3. `docs/brief-24b.md` (the pre-registration, amendments A1-A11, the run
   of 2026-10-17, the run scripts), experiments 0130, 0131, 0150, and
   this session's experiments (0310 and up).
4. `scripts/analysis/panako_compare.py` (this session's to change).

The session runs in the worktree
`/home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4`
on branch `s90-panako`. Session 89 runs at the same time in the main
checkout (`/home/razorjack/Projects/opensource/gunfinger`, master),
writing the invariant engine from the papers. It must never see
Panako's source: nothing about Panako's internals goes into a file it
reads, and the clone stays in `work/panako/src-clone/`.

## The prompt, verbatim

```text
Start session 90 of Gunfinger: run Panako 2.1 (Joren Six's Java fingerprinter) again as an outside benchmark at 262 tracks, this time tuned, on the Linux machine. Session 24b ran it once on the Mac at its defaults with one stricter threshold (experiments 0130, 0131, 0150; `docs/brief-24b.md`): 59% of the sweep queries against Gunfinger's 100%, 26 of 27 development-mix tracks, 105 of 115 generated-mix plays. Its setup checks pointed at settings or the implementation (a match lost at 128 kbit/s MP3 and after a 4 ms delay, kept at 192 kbit/s), and nobody followed that up. ADR 0026 (`docs/adr/0026-a-second-engine-with-speed-invariant-hashes.md`) now starts a second engine in Gunfinger, written from the papers, and asks for Panako itself as a tuned outside benchmark beside both engines. This session answers: with its settings chosen on one sweep seed and confirmed on the others, how much of 0150's gap was settings, and what explains the rest? Nothing of Panako goes into the repository. `docs/session-rules.md`, "The invariant engine", holds the standing rules: read it and ADR 0026 first.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message; it merges your branch afterwards.

Where you run.
- You are in a git worktree on the local branch `s90-panako`, created from master at `22d3012`. Session 89 runs at the same time in the main checkout, `/home/razorjack/Projects/opensource/gunfinger`, on master, writing the new engine. Never write a tracked file there, never run git there, never touch its processes.
- Session 89 must never see Panako's source code (ADR 0026: its engine is written from the papers only). So: tell it nothing, write nothing about Panako's internals into files it reads, and keep the clone where this prompt puts it. Your documents describe settings by their names in Panako's documentation and configuration file, and behaviour you measured; they do not reproduce or paraphrase its source.
- Read the main checkout's `corpus/` and `work/` by absolute path. In the main checkout you may write only three ignored directories, which outlive your worktree: `work/s90/` (your scratch, logs, scores), `work/panako/` (the clone, the build, Gradle's home, the databases) and `work/datasets/` (step 2). Nothing else there.
- To keep the merge simple, create only new tracked files: `docs/brief-90.md`, `docs/session-90-checklist.md`, experiment files numbered from 0310 (session 89 uses 0299-0309), data under `docs/experiments/data/` with names starting `0310` and up, and new or changed scripts under `scripts/analysis/` (`panako_compare.py` is yours to change; session 89 does not touch it). Do NOT edit `CLAUDE.md`, `AGENTS.md`, `docs/session-notes.md`, `docs/status.md`, `docs/roadmap.md`, `docs/decisions-queue.md`, `docs/session-rules.md` or `docs/references.md`. Write the texts meant for them (your "Session 90" notes section with its index line, your status entry, the roadmap line) into one new tracked file, `docs/session-90-shared-entries.md`; the orchestrator moves them into the shared files after the merge.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. FFmpeg 9.0.2, Python 3, tmux, `/usr/bin/time`. Rust (only if you need the harness): `export PATH="$HOME/.cargo/bin:$PATH"`, `RUSTUP_TOOLCHAIN=1.98.0`; the built harness is `/home/razorjack/Projects/opensource/gunfinger/work/bin/s88-final/gunfinger-eval`. zsh does not split a command held in a variable: run queues from `sh` scripts.

Time box: started about 10:55 on 2026-12-05. Session 89's heavy and timed runs start at about 17:30, so plan your own heavy runs to end by then; light work (scoring, writing) afterwards. Aim to have everything finished and committed by about 21:00. The deadline is soft: plan against it, scale steps down and record what you cut, but do not abandon a run in progress to meet it. Report times measured while session 89 builds or tests as rough.

Java and what is allowed.
- Java 11 is installed for this: `/usr/lib/jvm/temurin-11-jdk` (Temurin 11.0.33). The default `java` is OpenJDK 25 and stays so: call Java 11 by its path (`JAVA_HOME` for `./gradlew`, its `bin/java` for Panako). Install nothing; do not change Panako's wrapper.
- Downloads are allowed under the main checkout's `work/` only: Panako's clone (`https://github.com/JorenSix/Panako`, into a new, empty directory `work/panako/src-clone/`), what its Gradle wrapper downloads (`GRADLE_USER_HOME=<main>/work/panako/gradle-home`), and step 2's dataset. Session 24b skipped Panako's unit tests because they download audio from its site; skip them too (a smoke test is the self-check).
- Nothing is written to the home directory outside `work/`. Session 24b found Panako opens a Java Preferences node: redirect it with `-Djava.util.prefs.userRoot=<main>/work/panako/prefs` (and the system root likewise if it complains), keep its configuration beside its jar and its logs under `work/panako/`, and check at the end that `~/.panako`, `~/.gradle`, `~/.m2` and `~/.java` do not exist (none exists now).
- On this platform the jar is expected to carry its native code (LMDB through lmdbjava for Linux x86-64; JGaborator's Linux x86-64 library), so the Mac's LMDB build from source should not be needed; the smoke test shows it. If native code fails, record exactly what fails and what it would need, and continue with the steps that do not need Panako.
- You may read Panako's README, documentation and configuration file, and, where needed to run it and to read its output, its source. You write no engine code.

First:
1. Read `CLAUDE.md` and follow its reading list as far as it bears on this session (the brief, `AGENTS.md`, the session rules, ADR 0026 and 0004), then `docs/brief-24b.md` in full (the pre-registration, amendments A1-A11, the run of 2026-10-17, the run scripts in its appendix, written for the Mac's paths), experiments 0130, 0131 and 0150, the notes' "Session 24b" (`docs/history/session-notes-01-39.md`), and `scripts/analysis/panako_compare.py`, `store_records.py` and `report_identity.py`.
2. Write `docs/brief-90.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-90-checklist.md`. Commit on your branch.

Steps:

1. In the background from the start: download UnmixDB (Schwarz & Fourer 2018, Zenodo record 1422385, about 4.2 GB, CC BY-NC-ND 4.0) into the main checkout's `work/datasets/unmixdb/`: the file list from `https://zenodo.org/api/records/1422385`, each file from `https://zenodo.org/api/records/1422385/files/<name>/content`, each archive in its own new directory, left unextracted, with its size and checksum compared with Zenodo's. Record what arrived and each archive's layout (`unzip -l`) in the brief. Do not evaluate it this session and extract nothing. (Mixotic's archives need access the user has requested; do not try them.)

2. Panako built and checked: clone, record the commit, build with its own wrapper under Java 11, lay out the jar and the documented default configuration under `work/panako/run/` as session 24b did, run the smoke test (a few library files stored, one sweep render queried).

3. The Mac's run reproduced at the defaults, before any tuning: the library list from the corpus store's records (the 262 files the harness indexes; check it against the clusters file as session 24b did), the index for sweep seed 2026 (the library minus the seed's held-out recordings), and that seed's 720 renders (`work/sweep/seed-2026/` in the main checkout), scored with `panako_compare.py` exactly as amendments A1-A11 say. 0150's counts for that seed were 339 of 540 recalled and 1 wrong answer. If yours differ, find out why before going on (FFmpeg's version differs from the Mac's, and the renders may have been made again here: check the renders' receipts).

4. The pre-registration, committed before any tuned count, in the brief and in short in the experiment file. It fixes:
   - What is tuned: settings from Panako's configuration file and documentation, in two groups. Acceptance and matching settings, which need no new index. Extraction settings (how many event points and fingerprints it keeps per second, and the like), which need the library fingerprinted again; use more than one processor for that where Panako offers it, and record it.
   - On what: sweep seed 2026 only. The choice: the setting with the most indexed queries recalled, among those with no wrong answer at an acceptance threshold chosen as 0130 chose S* (1 + the highest score of a wrong answer on that seed). Ties go to the setting nearer the defaults.
   - The order: one group at a time, the acceptance group first; a bounded number of settings per group, stated in advance, so that the tuning is a search you can describe and not a walk.
   - The confirmation, with the settings frozen: sweep seeds 2027 and 2028 (their renders are in `work/sweep/`; seed 2029's are not on this machine, so it is out unless you render it in a scratch work directory and still have time), the three development mixes whole with `monitor` (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`, named explicitly), and seed 2026's generated mixes if their renders are on this machine. Report the defaults, 0150's S* and the tuned settings side by side.
   - Gunfinger's side: the ladder's answers on the same queries from the saved reports and baselines in the main checkout (`work/baselines/session-78-linux/`, `work/reports/`), read only; where a report is missing, run `work/bin/s88-final/gunfinger-eval` with `--work` set to a scratch directory under `work/s90/`, never the reports directory.

5. The two setup findings of session 24b, measured on the sweep, registered in the same commit: is the sweep's format responsible for the misses? Take seed 2026's indexed queries and make the same excerpts again in other forms with FFmpeg under `work/s90/` (as `render::render_excerpt` makes them, from the panel's file, start and speed): lossless WAV, MP3 at 192 kbit/s, and the sweep's own 128 kbit/s; and one form of the lossless excerpt delayed by a few milliseconds. Recall per form at the defaults and at the tuned settings. This separates what the encoding costs Panako from what the speed costs it.

6. Cost, each run alone where you can, with the load beside it: fingerprinting time per second of audio on one processor (to compare with 0150's 58 times real time), the index's size on disk, a sweep's wall and CPU time and memory.

7. Experiment files from 0310, at most 40 lines each, each written before the next experiment starts: the reproduction; the tuning and its confirmation; the formats; cost if it does not fit elsewhere. Say for each result how many distinct recordings it rests on beside the query count (session rules).

8. The review, before any code is committed (scripts under `scripts/analysis/` count as code): start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read your diff, `docs/brief-90.md` and experiment 0150; never open anything under `corpus/` or `work/panako/`; check the scoring against the pre-registration and amendments A1-A11, and every number in your experiment files against your score files under `work/s90/`. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in your notes. Fix what it finds, then commit. A last review of the experiment files and the shared-entries file before the final commit follows the same rule.

9. Wrap-up: `docs/session-90-shared-entries.md` (the notes section: what Panako is, how it was built and run here, the numbers beside 0150's and Gunfinger's, what the tuning changed and what the formats showed, how to run it again, what a NAS-scale run would need; the status entry; the roadmap line), the checklist, the run scripts verbatim in an appendix of the brief (they live in `work/`, which is not committed). `scripts/check.sh` only if you changed Rust code. Check the home directory as above; no Panako process left. `git status` clean on your branch; commit. Your final message: what was done, the numbers side by side, what explains the gap, and what the merge needs.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- Nothing of Panako's (source, jars, databases, configuration files copied whole) is committed. The product and the harness's Rust code do not change.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Give tmux sessions names that are not prefixes of each other. Heavy runs one at a time at `nice -n 10`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest or any report of it, do not pass it to any command. Never touch the NAS (`/mnt/atlas`). The validation halves of the panels stay unsearched. The five test-derived versions named in `docs/brief-24b.md` are never used to tune anything.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- `AGENTS.md`: evaluation JSON in docs holds file names only; Python analysis scripts in `scripts/analysis/`.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (session 89's, and a `systemd-inhibit` the user may run).
```

## State at the start (10:46-10:55)

- `git status` clean at `22d3012` on `s90-panako`. Experiments up to
  0298 on master; session 89 numbers 0299-0309, this session 0310 and up.
- JDKs: Temurin 11.0.33.1 at `/usr/lib/jvm/temurin-11-jdk` (Panako's
  build and runs, by path); the default `java` is OpenJDK 25. FFmpeg
  9.0.2. Load average about 0.4 at 10:48 (session 89 had not yet started
  heavy work).
- None of `~/.panako`, `~/.gradle`, `~/.m2`, `~/.java` exists. The main
  checkout's `work/s90/`, `work/panako/` and `work/datasets/` did not
  exist; this session created them.
- **The library is 265 files here, not 262.** The corpus store
  (`work/peaks`, revision `526a3b978eb3e411`, as session 78's Linux
  baseline records) holds 265 records. Experiment 0152 (session 32)
  explains it: the Mac's store kept skip notes for 3 files that decode
  short with a "Header missing" error, and the Linux machine's store,
  built under the 1% tolerance, has records for them:
  `extra/03-Profound_Noize-Dropzone-sour.mp3`,
  `extra/kosheen [resist] -02- hide u.mp3` and
  `extra/rawkuts-gridlok-rkt337-2001-sour/a-gridlok-dilusion-sour.mp3`
  (the difference between `work/s32/peaks-262`, session 32's copy
  without them, and `work/peaks`). Gunfinger's saved sweep of seed 2026
  in `work/baselines/session-78-linux/` indexes 212 files (0150's Mac
  run: 209), so Gunfinger's side here is at 265.
- **The renders were made here.** The sweep renders' receipts
  (`*.mp3.complete`) name FFmpeg 8.1.3 (seed 2026's renders are dated
  2026-11-07; seeds 2027 and 2028 2026-10-23); the Mac's were made by
  the Mac's FFmpeg. Seed 2029's renders are not on this machine. Seed
  2026's generated mixes are (`work/mixes/seed-2026/`, 12 mixes with
  truth files).
- Gunfinger's saved reports in the main checkout (read only):
  `work/baselines/session-78-linux/` (sweep seed 2026, the three scans,
  the stakka leave-outs; store revision `526a3b978eb3e411`, 265
  records), `work/reports/` (the scans of 2026-11-08,
  `mixes-seed-2026.json` of 2026-10-22). No saved report of sweeps 2027
  and 2028 at the current build in `work/reports/`; they are run from
  `work/bin/s88-final/gunfinger-eval` into `work/s90/`.

## Decisions

- **D1, the library (10:55).** The reproduction (step 3) runs on two
  indexes for seed 2026: 0150's 262-file library (the store's records
  without the 3 above), which is what 0150 ran, and the 265-file
  library, which is what the harness indexes on this machine and what
  Gunfinger's saved reports here use. Every later step (tuning,
  confirmation, formats) uses 265, so that the queries and the indexed
  recordings match Gunfinger's side. The 3 extra files fingerprint in
  seconds, and a seed index is built from the cache of prints, so the
  second index costs little.
- **D2, the download layout (10:46).** Each Zenodo file goes into its
  own new directory named after the file without its extension
  (`work/datasets/unmixdb/<name>/<file>`), the README and the PDF
  included; `curl` with resume and retries; size and MD5 compared with
  the record's (`work/s90/scripts/download_unmixdb.sh`, log
  `work/s90/download-unmixdb.log`, tmux session `s90dl`).

## Plan, with times (written at 10:55)

| Step | What | Planned end |
|---|---|--:|
| 0 | reading, brief, checklist; commit | 11:15 |
| 1 | UnmixDB download (background, from 10:46) | when it ends |
| 2 | clone, build (Java 11), lay out `work/panako/run/`, smoke test | 11:45 |
| 3 | library lists; the library fingerprinted at the defaults on one processor (also the cost run of step 6); seed 2026's indexes at 262 and 265; seed 2026's sweep at both; scored; any difference from 339/1 explained; experiment 0310 | 13:00 |
| 4+5 | pre-registration (tuning, formats) written while the index runs, committed before any tuned count | 13:00 |
| 4 | tuning on seed 2026: the acceptance group, then the extraction group (library fingerprinted again per setting, on several processors) | 16:00 |
| 4 | confirmation with frozen settings: seeds 2027, 2028, the three development mixes, seed 2026's generated mixes, at the defaults and tuned; Gunfinger's missing reports (sweeps 2027, 2028 and the mixes at 265) | 17:00 |
| 5 | formats: seed 2026's indexed queries rendered again (WAV, MP3 192k, MP3 128k, WAV delayed), at the defaults and tuned | 17:30 |
| 7 | experiment files 0311 (tuning and confirmation), 0312 (formats), 0313 (cost) | 18:30 |
| 8 | review (Codex `gpt-6.2-sol`, high), fixes, commit of the script | 19:30 |
| 9 | shared entries, checklist, appendix, home-directory check, last review, final commit | 21:00 |
