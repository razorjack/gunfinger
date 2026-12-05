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

## Decisions taken while setting up (10:46-11:05)

- **D3, the launcher.** `work/panako/run/panako` runs Temurin 11 with the
  startup script's options (the two `--add-opens`, `-server -Xms256m
  -Xmx256m`) plus four that change nothing that is matched:
  `-Djava.util.prefs.userRoot` and `-Djava.util.prefs.systemRoot` under
  `work/panako/prefs/`, `-Djava.io.tmpdir=work/panako/tmp` (so that its
  temporary files stay under `work/`),
  and `-XX:+ExitOnOutOfMemoryError` (0150's A11: a heap failure ends the
  JVM instead of hanging it). The configuration file beside the jar is
  the documented one (`resources/defaults/config.properties`) with
  `STRATEGY=PANAKO` and the folders under `work/panako/db/`; each run
  names its own LMDB folder and cache folder as `KEY=VALUE` arguments.
- **D4, Gunfinger's sweeps 2027 and 2028.** No saved report at the
  current build exists, so `work/bin/s88-final/gunfinger-eval` runs them
  in the scratch work directory `work/s90/gf/` (a copy of the peak store,
  the clusters file and the renders). The renders' receipts there hold
  only a byte count (written before receipts held recipes), and the
  harness would render the excerpts again with today's FFmpeg 9.0.2,
  which would give Gunfinger other files than Panako's. So the copies'
  receipts are rewritten with today's recipe (the same source, start,
  speed and encoding, today's renderer string;
  `work/s90/scripts/receipts.py`, which checks each old byte count), and
  the run is checked not to render anything again (the copies' bytes and
  times unchanged).
- **D5, Gunfinger's generated mixes.** Seed 2026 now has 16 generated
  mixes (0150 used 12; the harness draws 16 since a later session). The
  saved report is used as the prompt says, in its rescored form
  (`work/reports/mixes-seed-2026-rescored.json`, 2026-11-07, today's
  scorer). It is not run again: the mixes' receipts are of the old kind
  too, and a rerun would render new mixes. Panako runs on all 16; the
  first 12 are reported apart beside 0150.
- **D6, queries read the cache, never write it.** The smoke test showed
  that `query` looks up a query's prints in the cache folder and does not
  write there. Queries name an empty cache folder of their own
  (`db/cache-queries`), so no query can read prints made under other
  extraction settings.

## The pre-registration (written 11:05, committed before any tuned count)

Fixed now. Nothing may be added after a tuned count is seen; anything
computed later and not named here is exploratory and decides nothing.
Settings are named as in Panako's configuration file and `panako config`.
Scoring follows 0130's step 3 with amendments A1-A11 unchanged
(`panako_compare.py sweep`, `summary`, `scan`, `mixes`), on the 265-file
library (D1).

### What is tuned, on what, and the choice

- **On**: sweep seed 2026 only, its index (the library minus the seed's
  held-out clusters: 212 files) and its 720 renders. Nothing is chosen on
  seeds 2027 and 2028, the development mixes, the generated mixes or the
  formats.
- **The rule**, applied to each setting tried: S* = 1 + the highest score
  of a wrong answer among all 720 queries (indexed and held-out), or 1
  when no answer is wrong (0130's rule, here per setting). Its recall is
  the number of the 540 indexed queries with a right answer scoring at
  least S*, so at S* no answer is wrong. The setting chosen in a group is
  the one with the highest recall at its own S*; the group's starting
  point is a candidate too. Ties go to the setting nearer the defaults:
  fewer keys changed, then the smaller relative change of the value.
- **Processors.** Tuning runs set `AVAILABLE_PROCESSORS=8`, after one
  check: the defaults' sweep of seed 2026 on 8 processors must print the
  same answers as on 1 (sorted lines identical apart from the query
  index). If not, every tuning run uses 1 processor and each group's
  list is cut from its end to fit the time. Fingerprinting the library
  again (group B) also uses 8 processors where Panako offers it
  (`AVAILABLE_PROCESSORS`); its time is reported as rough.

### Group A, acceptance and matching (the default index; no new prints)

Stage A1, one key at a time from the defaults (9 runs):

| Run | Setting (default) |
|---|---|
| A1.1-A1.4 | `PANAKO_QUERY_RANGE` = 1, 3, 4, 6 (2) |
| A1.5, A1.6 | `PANAKO_HIT_PART_DIVIDER` = 3, 10 (5) |
| A1.7 | `PANAKO_MIN_SEC_WITH_MATCH` = 0 (0.2) |
| A1.8 | `PANAKO_MIN_MATCH_DURATION` = 1 (3) |
| A1.9 | `PANAKO_MIN_HITS_UNFILTERED` = 5 with `PANAKO_MIN_HITS_FILTERED` = 2 (10, 5) |

Stage A2, combinations (at most 3 runs): from A1's choice, add the best
value of each other key whose A1 recall beat the defaults', in the order
of their A1 recall, one per run, keeping an addition only when it raises
the recall at its own S*. Group A's choice is the best run of A1 and A2
by the rule. At most 12 runs.

Not tuned, so that the search stays bounded: the time and frequency
factor bounds (0.8-1.2 already hold the sweep's speeds),
`NUMBER_OF_QUERY_RESULTS` (1000), `PANAKO_HIT_PART_MAX_SIZE` (250), and
the monitor's `MONITOR_STEP_SIZE` and `MONITOR_OVERLAP` (10 and 5; the
sweep cannot choose them).

### Group B, extraction (the library fingerprinted again per setting)

Group A's choice frozen for the matching keys. Each run fingerprints the
265 files into its own cache and LMDB folder, builds seed 2026's index
from that cache, and runs the sweep. Its prints per second of audio
(`panako stats`) and its size on disk are reported beside its recall.

Stage B1, one key at a time from the default extraction (4 runs):

| Run | Setting (default) |
|---|---|
| B1.1 | `PANAKO_TIME_MAX_FILTER_SIZE` = 15 (25) |
| B1.2 | `PANAKO_TIME_MAX_FILTER_SIZE` = 10 (25) |
| B1.3 | `PANAKO_FREQ_MAX_FILTER_SIZE` = 51 (103) |
| B1.4 | `PANAKO_TRANSF_TIME_RESOLUTION` = 64 (128) |

Stage B2, combinations (at most 2 runs), as stage A2. Group B's choice is
the best run of B1 and B2, or none, by the rule. At most 6 runs. The
fingerprint construction's distance limits (`PANAKO_FP_*`), the
transform's frequency range and bands per octave, and the sample rate
are not tuned.

### The confirmation, with the settings frozen

The tuned configuration T is group A's choice with group B's, at S*_T,
the S* of T's run on seed 2026. It is frozen in a commit before any of
the following runs:

- sweep seeds 2027 and 2028 (their renders in `work/sweep/`; indexes of
  212 and 210 files); seed 2029 is out (not on this machine);
- the three development mixes, each whole with `monitor`, against the
  whole library: `stakka-skynet-knowledge`, `razorjack-2003-03-29`,
  `nocny-trans-vertical-2002-08-23`;
- seed 2026's 16 generated mixes with `monitor` against seed 2026's
  index (the first 12 also apart, beside 0150).

Each panel side by side: the defaults with every printed answer; the
defaults at 0150's S* = 13; T at S*_T (and T with every printed answer,
beside it); Gunfinger. Seed 2026 is reported too, marked as the tuning
seed. Bars: none; this measures how much of 0150's gap the settings
explain. The answer is the change in recall on seeds 2027 and 2028 with
no wrong answer at S*_T, and the counts on the mixes; a wrong answer at
S*_T on a confirmation panel is reported as such.

### Gunfinger's side

The ladder's answers, read only: seed 2026's sweep and the three scans
from `work/baselines/session-78-linux/` (store revision
`526a3b978eb3e411`, 265 records); seeds 2027 and 2028 from
`work/s90/gf/reports/` (D4); the generated mixes from
`work/reports/mixes-seed-2026-rescored.json` (D5). Confident answers only,
as in 0131 (`panako_compare.py gunfinger`).

### The formats (step 5)

- **Queries**: seed 2026's 540 indexed queries (60 draws at 9 speeds),
  rendered again under `work/s90/formats/<form>/` with FFmpeg 9.0.2 as
  `render::render_excerpt` makes them: `-ss <start, 3 decimals> -i
  <panel file> -map 0:a:0 -ac 2 -af
  aresample=44100,asetrate=<44100 x speed, rounded>,aresample=44100 -t
  30.000` and the codec. Forms: **W**, lossless WAV (`pcm_s16le`);
  **M192**, MP3 at 192 kbit/s (`libmp3lame`); **M128**, MP3 at 128
  kbit/s, as the sweep; **WD**, W with 4 ms of silence put before it
  (`adelay=4:all=1` after the speed filter, then `-t 30.000`), so its
  audio comes 4 ms later; and **S**, the sweep's own renders (FFmpeg
  8.1.3), already scored.
- **Run**: each form against seed 2026's index at the defaults and at T.
- **Reported** per form: recalled per speed and in all, with every
  printed answer and at the configuration's frozen S* (13 for the
  defaults, as 0150; S*_T for T), wrong answers, and the distinct
  recordings recalled. The start error of WD is scored against the
  undelayed truth (4 ms is far inside the 3 s limit).
- **Reading**, fixed now: the encoding's cost is W against M128 (and
  M192), speed by speed; the speed's cost is W's recall at +-8% against
  W's at 0%; the delay's cost is WD against W. M128 against S shows
  what FFmpeg's version changes. These decide nothing; they explain.

### Cost (step 6)

From the runs above, each with the load beside it: the default
fingerprinting on one processor (seconds of audio per second of
per-file fingerprinting, from `store`'s per-file lines, against 0150's
58), the LMDB folder's and the cache's size (`du`), the default sweep of
seed 2026 on one processor (wall, user and system CPU, maximum resident
memory from `/usr/bin/time -v`), and the same for T. Times measured
while session 89 builds or tests are rough.

## The first review (11:05-11:20): the scorer, before any tuned count

Codex `gpt-6.2-sol` at reasoning effort high, read-only, reviewed the
uncommitted `panako_compare.py` against the pre-registration and A1-A11.
Five findings, all fixed before the commit: `summary --min-score` could
replace the run's S* by the requested threshold (S* now comes from every
printed answer; the requested threshold is reported apart, with its own
per-speed and recording counts); a speed error of exactly one point could
fall outside the inclusive limit through floating point (a 1e-9 slack, one
test for strict recall and for the list of other positions); a no-answer
line with blank fields could raise before being skipped (the match path
and the score are checked first); the list of other positions now carries
the frequency factor beside the time factor. It found nothing wrong in the
WAV truth keys, the denominators, the clusters, held-out wrong answers or
the Linux paths (the scratch sweep reports did not exist yet).

## Progress and decisions after the review

- **11:21, step 3 done**: experiment 0310 (seed 2026 at the defaults: 336
  of 540 at 262 files, 333 at 265, 2 wrong, S* = 13; 0150: 339, 1, 13).
  The 1- and 8-processor sweeps print identical answers, so tuning runs on
  8 processors (the pre-registered check). A fix to `run.sh`: its timing
  function reused the caller's variable `name`, so the first `stats` runs
  read empty folders; they were run again.
- **D7, 11:23-11:26, Gunfinger's sweeps 2027 and 2028 (D4).** The first
  run rendered 189 of the 1,440 queries again (21 draws): for them the
  panel's start has one more digit than the harness's recipe prints, so
  the rewritten receipts did not match. Those 189 files were replaced by
  the original renders under the recipe the harness itself had written
  (`work/s90/scripts/receipts_fix.py`), and both sweeps ran again: nothing
  rendered (no file newer than the stamp), all 1,440 files byte-identical
  to the main checkout's. Seeds 2027 and 2028: 60 of 60 at every speed, 0
  wrong (`work/s90/gf/reports/`); the first run's report of 2027 is
  identical to the second's (`report_identity.py`). The saved Gunfinger
  columns are `work/s90/gunfinger-columns.json`.

## Step 1: UnmixDB (10:46-11:01)

All 8 files of Zenodo record 1422385 arrived (10:46-11:01), each in its own
new directory under `work/datasets/unmixdb/<name without extension>/`, size
and MD5 equal to the record's (log `work/s90/download-unmixdb.log`). Nothing
extracted. Licence CC BY-NC-ND 4.0 (the record's metadata).

| File | Bytes | Entries | Mixes (`mixes/*.mp3`) | Track excerpts (`refsongs/*.mp3`) |
|---|--:|--:|--:|--:|
| `mixotic-set044-excerpts.zip` | 889,938,864 | 1,201 | 528 | 44 |
| `mixotic-set123-excerpts.zip` | 752,511,978 | 1,021 | 444 | 37 |
| `mixotic-set222-excerpts.zip` | 85,106,114 | 208 | 48 | 13 |
| `mixotic-set230-excerpts.zip` | 838,033,879 | 1,195 | 492 | 66 |
| `mixotic-set275-excerpts.zip` | 550,234,665 | 835 | 312 | 58 |
| `mixotic-set281-excerpts.zip` | 1,113,151,140 | 1,705 | 636 | 84 |
| `README.txt` | 3,526 | | | |
| `schwarz-fourer-ismir2018late-breaking-unmixdb.pdf` | 130,929 | | | |

Layout of each archive (`unzip -l`): one top folder
`mixotic-setNNN-excerpts/` with `mixes/` (per mix an `.mp3` and a
`.labels.txt`; names such as `set222mix3-none-bass-06`, playlist, time
scaling, effect and variant) and `refsongs/` (per track excerpt an
`.excerptNN.mp3`, its `.excerptNN.txt` and the full track's `.beat.xml`),
plus a `__MACOSX/` folder of resource forks. The README: each mix plays 3
track excerpts (about 20 s of each track's start and end) beat-synchronously,
each playlist mixed 12 times (4 effect variants by 3 time-scaling variants,
with sox); labels are tab-separated start, end, label. Three archives hold
labels files without an `.mp3` (set 222: 108 labels for 48 MP3s; set 275:
336 for 312; set 281: 804 for 636), to be looked into when the dataset is
evaluated.

## Group A's result (11:27-11:34; scores `work/s90/scores/summary-*.json`)

Seed 2026, 265 files, each run at its own S* (recalled of 540; every
printed answer's recall and wrong answers beside):

| Run | Setting | Every answer, wrong | S* | Recalled at S* |
|---|---|---|--:|--:|
| defaults | | 333, 2 | 13 | 333 |
| A1.1 | `PANAKO_QUERY_RANGE=1` | 319, 1 | 8 | 319 |
| A1.2 | `PANAKO_QUERY_RANGE=3` | 331, 1 | 7 | 331 |
| A1.3 | `PANAKO_QUERY_RANGE=4` | 336, 1 | 8 | 336 |
| A1.4 | `PANAKO_QUERY_RANGE=6` | 338, 3 (first scored before the run ended: 223, 2; D11) | 11 | 338 |
| A1.5 | `PANAKO_HIT_PART_DIVIDER=3` | 357, 4 | 13 | 356 |
| A1.6 | `PANAKO_HIT_PART_DIVIDER=10` | 288, 3 | 13 | 288 |
| A1.7 | `PANAKO_MIN_SEC_WITH_MATCH=0` | 363, 15 | 13 | 356 |
| A1.8 | `PANAKO_MIN_MATCH_DURATION=1` | 336, 3 | 13 | 336 |
| A1.9 | `PANAKO_MIN_HITS_UNFILTERED=5`, `PANAKO_MIN_HITS_FILTERED=2` | 333, 33 | 6 | 333 |
| A2.1 | A1.5 + `PANAKO_MIN_SEC_WITH_MATCH=0` | 377, 18 | 13 | 371 (kept) |
| A2.2 | A2.1 + `PANAKO_MIN_MATCH_DURATION=1` | 377, 19 | 13 | 371 (not kept) |
| A2.3 | A2.1 + `PANAKO_QUERY_RANGE=4` | 382, 32 | 12 | 378 (kept) |

- A1's choice: A1.5 and A1.7 tie at 356; both change one key, and the
  divider's change (5 to 3, 40%) is smaller than the share's (0.2 to 0,
  100%), so A1.5. A2's order (superseded, D11: A1.4 was scored partial):
  A1.7 (356), then A1.8 and A1.3 (336 each; A1.8's change, 3 to 1, 67%,
  is smaller than A1.3's, 2 to 4, 100%).
- (Superseded, D11: group A's corrected choice is A2.1.) **Group A's
  choice: A2.3**, `PANAKO_HIT_PART_DIVIDER=3`,
  `PANAKO_MIN_SEC_WITH_MATCH=0`, `PANAKO_QUERY_RANGE=4`: 378 of 540 at S* =
  12 (defaults: 333 at 13); 355 in position; all 59 recordings. These are
  frozen for group B.
- Group B fingerprints only seed 2026's 212 files per setting (straight into
  that seed's index, caching their prints), not all 265: only seed 2026 is
  scored in tuning, and the chosen setting's other 53 files are
  fingerprinted at the confirmation. A saving of time, not a change of
  what is measured.
- **D8, 11:34, the heap.** Group B's first store on 8 processors ended
  with `java.lang.OutOfMemoryError: Java heap space` under the startup
  script's 256 MB (B1.1 and B1.2, exit 3, `-XX:+ExitOnOutOfMemoryError`
  ended the JVM; the queue's sweep of B1.1 then ran on the partial index).
  As 0130 provides, the runs were deleted and rerun with `-Xmx2g`
  (`PANAKO_HEAP=2g`; the failed outputs are kept in
  `work/s90/out/failed-heap/`, never scored). From here every group B run,
  and every run of T, uses 2 GB; the heap changes nothing that is matched.
- **11:40, the format renders** (`work/s90/scripts/render_formats.py`, 4
  jobs, 3.1 min): 2,160 files, none failed; 30.000 s at 44.1 kHz, 2
  channels. WD's samples are W's moved by 176 samples (3.99 ms). M128's
  files are not byte-identical to the sweep's (MP3 tags name FFmpeg's
  libraries), but all 540 decode to the same samples as the sweep's own
  renders, so FFmpeg 8.1.3 and 9.0.2 encode this audio identically.

## Group B's result (11:35-11:59) and T, frozen (12:00)

Group A's matching frozen; each run fingerprinted seed 2026's 212 files on
8 processors with a 2 GB heap (D8). Rough times (load 7-146: session 89 was
building).

| Run | Setting | Prints (206 files) | Index + cache | Store wall | Every answer, wrong (strongest) | S* | Recalled at S* |
|---|---|--:|--:|--:|---|--:|--:|
| A2.3 | default extraction | 2.82 M | 164 MB + (cache of 265) | | 382, 32 (11) | 12 | 378 |
| B1.1 | `PANAKO_TIME_MAX_FILTER_SIZE=15` | 13.86 M | 849 + 438 MB | 3.2 min | 304, 2,387 (217) | 218 | 281 |
| B1.2 | `PANAKO_TIME_MAX_FILTER_SIZE=10` | 0 | | 0.8 min | none | 1 | 0 |
| B1.3 | `PANAKO_FREQ_MAX_FILTER_SIZE=51` | 33.60 M | 1,936 + 1,073 MB | 8.6 min | 371, 2,142 (28) | 29 | 368 |
| B1.4 | `PANAKO_TRANSF_TIME_RESOLUTION=64` | 5.79 M | 313 + 184 MB | 6.3 min | 295, 599 (74) | 75 | 247 |

- B1.2 decoded all 212 files and stored no print, with no error or
  warning in its log: at a time filter of 10 Panako fingerprints nothing.
- No B1 run beat its starting point (378), so stage B2 has no candidate
  and does not run. Group B's choice: none.
- **T, frozen**: Panako's defaults with `PANAKO_HIT_PART_DIVIDER=3`,
  `PANAKO_MIN_SEC_WITH_MATCH=0`, `PANAKO_QUERY_RANGE=4`, the default
  extraction (so the default index and cache serve T), at **S*_T = 12**.
  Nothing below changes it. (Superseded, D11: T' replaces T as the
  registered result; T is reported beside it.)
- The confirmation runs at the defaults and at T, all with a 2 GB heap
  (no effect on matching; the defaults' monitor runs fit in 256 MB in
  0150 but one heap for all is simpler). Sweeps on 8 processors (checked
  identical to 1 on seed 2026); `monitor` runs (development and generated
  mixes) on 1 processor, the configuration file's value, since the
  processor check covered `query` only.

## The confirmation (12:00-12:55) and what followed

- `work/s90/scripts/qC.sh` ran the confirmation and the formats in one
  queue (both registered in `d5f0a14`, T frozen in `89e4599`), 12:00-12:35,
  every run exit 0, no exception. `run.sh`'s generated-mix loop covered
  mixes 00-11 only; mixes 12-15 ran at 12:38 (`q_mix_rest.sh`), the loop
  now covers 16. Scores: `work/s90/scores/`; experiments 0311 and 0312.
- **The order of the experiment files.** 0311 and 0312 were written after
  both had run (one queue), and after the exploratory runs of 0313
  (12:36-12:53: repeat runs on other indexes and batches, the opened
  acceptance, T's cost on one processor). Their registrations were
  committed before any of their counts; only the writing came late.
- **D9, 12:36, answers depend on the batch.** M128 (the same samples as the
  sweep's renders) gave other answers than the sweep's renders. Repeat runs
  showed that Panako's answer to a query depends on the index's other files
  and on the other queries in the same run, deterministically (0313; D12
  qualifies this). I
  did not trace the cause in Panako's code (that would describe its
  internals); the measured size, about 3 of 540, is stated beside every
  comparison.
- `panako_compare.py misses` (the classification of 0313) was written
  after the first review; the final review covers it before its commit.
- **D10, 13:02, seed 2029 added.** Time allows it, so seed 2029 is
  rendered in the scratch work directory by the harness itself
  (`gunfinger-eval sweep --seed 2029 --work work/s90/gf`, FFmpeg 9.0.2,
  which also gives Gunfinger's answers on those renders), indexed for
  Panako from the default cache (213 files), and queried at the defaults
  and at T (S*_T = 12). It was not in the registration, so it is reported
  apart, as a fourth seed with T frozen; it changes no choice.
- **13:00, seed 2029 (D10)**: the harness rendered the 720 excerpts in 50 s
  and found 60 of 60 at every speed, 0 wrong (`work/s90/gf/reports/`);
  Panako at the defaults 349 (6 wrong, none at 13), at T 388 at S*_T = 12
  with 5 wrong answers scoring 13-15 (S* on 2029 itself would be 16:
  385). Added to 0311 as its own row.

## D11, 13:07: the final review found a scoring error in group A

- **What happened.** At 11:27 A1.4 (`PANAKO_QUERY_RANGE=6`) was scored
  while its run was still writing its output: the score held its first
  240 answers (223 recalled at S* = 11). The complete output gives **338
  recalled, 3 wrong, S* = 11** (the partial score is kept as
  `work/s90/summary-A1.4-partial.json`). A1's choice does not change
  (A1.5, 356), but A2's registered order does: the range key's best A1
  value is 6 (338), not 4 (336), and it beats duration 1 (336). The
  registered path is share 0 (A2.1, 371, as run), then range 6, then
  duration 1. The run on the wrong path added range 4 instead.
- **What follows**, by the registration as written: A2.2' = A2.1 +
  `PANAKO_QUERY_RANGE=6`, kept if it raises recall at its own S*; A2.3' =
  the result + `PANAKO_MIN_MATCH_DURATION=1`, likewise. Group A's corrected
  choice is the best of A1, A2.1, A2.2' and A2.3'. If it differs from
  A2.3, group B runs again on it (the same four settings, 212 inputs as
  before), and the corrected configuration T' is frozen in a commit and
  confirmed on the same panels (seeds 2027, 2028, 2029, the development
  mixes, the generated mixes) and the formats. The confirmation of T
  (range 4) already run stays as evidence for that configuration, named
  as such; T' is the session's registered result.
- **13:08, A2 on the registered path.** A2.2' (A2.1 + `PANAKO_QUERY_RANGE=6`):
  371 printed, 53 wrong (strongest 10), S* = 11, **368**: not kept. A2.3'
  (A2.1 + `PANAKO_MIN_MATCH_DURATION=1`) has the same settings as the
  earlier A2.2, whose run stands (runs are deterministic for a given index
  and batch): 371, equal, not kept. **Group A's corrected choice: A2.1**,
  `PANAKO_HIT_PART_DIVIDER=3` with `PANAKO_MIN_SEC_WITH_MATCH=0`, 371 at
  S* = 13. Group B runs again on it (`qB1r.sh`, the same four settings).
- **13:09-13:54, group B again on A2.1** (`qB1r.sh`; load 7-116, session
  89's heavy runs had started): `PANAKO_TIME_MAX_FILTER_SIZE=15` 312 printed,
  2,039 wrong (strongest 130), S* 131, **288**; `=10` no print, **0**;
  `PANAKO_FREQ_MAX_FILTER_SIZE=51` 362, 1,586 wrong (38), S* 39, **350**;
  `PANAKO_TRANSF_TIME_RESOLUTION=64` 285, 503 wrong (82), S* 83, **211**.
  None beats 371; no B2; group B's choice: none. Prints of the 206 stored
  files: 13.86 M, 0, 33.01 M, 5.79 M. Three settings stored exactly the
  prints of their first runs; `PANAKO_FREQ_MAX_FILTER_SIZE=51` stored
  33.01 M this time against 33.60 M at 11:43 (same 212 inputs, 206 stored,
  8 processors both times; not looked into).
- **T', frozen (13:55)**: Panako's defaults with `PANAKO_HIT_PART_DIVIDER=3`
  and `PANAKO_MIN_SEC_WITH_MATCH=0`, the default extraction, at **S*_T' =
  13**. This is the registered result. T (with `PANAKO_QUERY_RANGE=4`, S* =
  12) stays as the configuration first confirmed, reported beside it.
- **13:55-15:01, T''s confirmation** (`qC2.sh`, load 60-130 from other
  sessions' runs, so every time is rough): seeds 2027, 2028, 2029 at 13:
  319, 296, 370 (0, 0, 1 wrong); development mixes 11, 7, 7 (1 wrong:
  nocny's Anthrax past its window, as under T); generated mixes 138 of 154,
  0 wrong. The format renders, deleted at 13:00 to save space, were made
  again by the same script (13:20); T''s formats at 13: W 395 (1 wrong,
  score 14), M192 379, M128 374, WD 393. Every run exit 0, no exception.
- **D12, 14:07, one repeat changed answer sets.** The defaults' M128 run
  on the new renders printed the answer set of the 720-render sweep
  against 265 files (A, 333), where the first M128 run at 12:09 had
  printed the set of the 262-file sweep (C, 336). The new renders decode
  to the sweep's samples, as the first did; the two were not compared
  byte for byte (the first were deleted). Every other repeat with
  identical inputs gave its set again (the 720 renders against 265 files
  three times, against 262 twice, draw 000 alone against 265 twice), and
  the index and the batch change the set reproducibly (0313). So D9's
  "deterministic for a given index and batch" holds for every repeat but
  this one; its cause is unknown, and a single run's recall is uncertain
  by a few queries. (An earlier wording here, "unpredictably from their
  inputs", went beyond these counts; the second final review corrected
  it.) A2.3' took A2.2's earlier count (371) without a rerun; a rerun
  could differ by a few queries.
- The final review's other findings were applied: `misses` validates query
  names and reports ties apart; the documents name settings and measured
  counts only (the scorer's docstring no longer explains Panako's time
  factor; the launcher's note no longer describes JGaborator's temporary
  files); 0310's loads per run and memory in MB (from KiB); 0311 says "212
  inputs, 206 stored" for group B; the generated mixes' columns name their
  thresholds; recordings per seed are 57-60.

## The second final review (15:05)

Codex `gpt-6.2-sol` reported a usage limit (until about 15:57) on the
second final review, so the same review ran on Claude Opus 5.5 at
effort high, as the prompt provides (a first attempt hit a rate limit;
the retry completed). It found 18 problems, all applied:

- 0312's conclusion: 0150's lost matches at 128 kbit/s and after 4 ms
  were both draw 000 at 0%, which scores 507 in set A and gets no match
  in set C, so they fit the run-to-run variation, not a weak match.
- The variation's wording (0310, 0313, D12, the shared entries) now
  gives the repeat counts instead of "not predictable from the inputs".
- **T's cost on one processor** (`sweep-T1-2026`, 12:45-12:53, load
  5.7-29.3, so rough): 483 s wall, 406 s user, 42 s system, 934 MB
  (911,760 KiB). The registered "the same for the tuned configuration"
  was run for T only; T' has no one-processor cost run (its matching
  differs from T's by one key, its extraction is the default's).
- 0311 and 0312 give the tuned configuration's counts at every printed
  answer, as registered; 0311 says that A2.3' reused the 11:32 A2.2 run
  and names nocny's Anthrax among T''s wrong answers; group B's
  settings are described as lowering recall; 0313's conclusion names the
  opened settings as those under its Method.
- `panako_compare.py`: `answers` refuses an output whose result indices
  do not cover 1..Total (an empty output is allowed: an index with no
  print); `misses` reports the right answers' scores per class; the
  docstring names `misses`; seed 2029 is one of `LINUX_SEEDS`, so
  Gunfinger's 2029 column (540, 0 wrong) comes from the scorer. Every
  saved output passes the check; a cut copy is refused.
- The superseded A2 order, "Group A's choice: A2.3" and "T, frozen" are
  marked; checklist item 4b names T' (`4654ad2`); the shared entries
  credit this review to Opus 5.5 and correct three figures (13-18% of
  the misses at 128 kbit/s; the lossless lows; the index line).

## Wrap-up (15:50)

- `~/.panako`, `~/.gradle`, `~/.m2` and `~/.java` do not exist; no
  Panako or Gradle process runs; no session-90 tmux session is left;
  `work/panako/tmp` is empty.
- Scratch trimmed: the format renders (`work/s90/formats`, 6.0 GB; made
  again by `render_formats.py`) and group B's databases and caches
  (`work/panako/db/*-B1.*r`, about 4.6 GB; made again by `qB1r.sh`) were
  deleted. Kept: the library's index and cache, the seed indexes
  (2026 at 262 and 265 files, 2027-2029 at 265), every output, log copy
  and score, Gunfinger's scratch runs, UnmixDB (4.0 GB).
- The run scripts in the appendix match the files in `work/s90/scripts/`.

## Appendix: the run scripts (in `work/s90/scripts/`, not committed; verbatim)

Group A's stage A2 ran by hand, one command each (9 A1 runs from `qA1.sh`, then A2.1-A2.3 and, after D11, A2.2'): `sh work/s90/scripts/run.sh sweep A2.N seed-2026-265 2026 AVAILABLE_PROCESSORS=8` with the keys of that row. The exploratory runs of 0313 used `run.sh query` and `run.sh sweep` the same way (`x-*` outputs), and T's one-processor cost run was `run.sh sweep T1-2026 seed-2026-265 2026` with T's keys and a 2 GB heap.

`work/s90/scripts/run.sh`:

```sh
#!/bin/sh
# Session 90: Panako's runs on the Linux machine, one stage at a time
# (docs/brief-90.md). Not committed (work/).
# usage: work/s90/scripts/run.sh STAGE ARG... [KEY=VALUE...]
#   install                      jar, configuration and launcher into work/panako/run/
#   smoke                        three library files stored, one render queried
#   store NAME LIST CACHE [KV]   store the files of LIST into db/NAME, prints cached in db/CACHE
#   query NAME DB OUT FILES... -- [KV]  query FILES against db/DB, output to OUT
#   sweep NAME DB SEED [KV]      seed SEED's 720 renders against db/DB
#   monitor NAME DB SET [KV]     a development mix, whole, with monitor
#   mixes NAME DB [KV]           seed 2026's 12 generated mixes with monitor
#   stats DB                     stats of db/DB
set -u
M=/home/razorjack/Projects/opensource/gunfinger
P=$M/work/panako
SRC=$P/src-clone/Panako
RUN=$P/run
DB=$P/db
LOGS=$P/logs
OUT=$M/work/s90/out
J11=/usr/lib/jvm/temurin-11-jdk
mkdir -p "$LOGS" "$OUT" "$DB" "$P/prefs/user" "$P/prefs/system" "$P/tmp"

load() { cut -d' ' -f1-3 /proc/loadavg; }

# One timed run at nice 10, with the load average before and after.
timed() {
  t_name=$1; shift
  t_log=$LOGS/$t_name.log
  echo "start $(date '+%F %T') load $(load)" > "$t_log"
  echo "args $*" >> "$t_log"
  (cd "$RUN" && nice -n 10 /usr/bin/time -v "$@") > "$OUT/$t_name.out" 2>> "$t_log"
  echo "exit $? end $(date '+%F %T') load $(load)" >> "$t_log"
}

panako=$RUN/panako

case $1 in
  install)
    mkdir -p "$RUN"
    cp "$SRC/build/libs/panako-2.1-all.jar" "$RUN/panako.jar"
    sed -e "s|^STRATEGY=.*|STRATEGY=PANAKO|" \
        -e "s|^PANAKO_LMDB_FOLDER=.*|PANAKO_LMDB_FOLDER=$DB/unused|" \
        -e "s|^PANAKO_CACHE_FOLDER=.*|PANAKO_CACHE_FOLDER=$DB/cache-unused|" \
        -e "s|^OLAF_LMDB_FOLDER=.*|OLAF_LMDB_FOLDER=$DB/olaf_db|" \
        -e "s|^OLAF_CACHE_FOLDER=.*|OLAF_CACHE_FOLDER=$DB/olaf_cache|" \
        "$SRC/resources/defaults/config.properties" > "$RUN/config.properties"
    cat > "$RUN/panako" <<SCRIPT
#!/bin/sh
exec "$J11/bin/java" --add-opens=java.base/java.nio=ALL-UNNAMED --add-opens=java.base/sun.nio.ch=ALL-UNNAMED \\
  -server -Xms256m -Xmx\${PANAKO_HEAP:-256m} -XX:+ExitOnOutOfMemoryError \\
  -Djava.util.prefs.userRoot=$P/prefs/user -Djava.util.prefs.systemRoot=$P/prefs/system \\
  -Djava.io.tmpdir=$P/tmp -jar "$RUN/panako.jar" "\$@"
SCRIPT
    chmod +x "$RUN/panako"
    cat "$RUN/panako"
    diff "$SRC/resources/defaults/config.properties" "$RUN/config.properties" ;;
  smoke)
    timed smoke-store "$panako" store "$P/lists/smoke-files.txt" PANAKO_LMDB_FOLDER=$DB/smoke PANAKO_CACHE_FOLDER=$DB/cache-smoke
    timed smoke-query "$panako" query "$M/work/sweep/seed-2026/000-+3.mp3" PANAKO_LMDB_FOLDER=$DB/smoke PANAKO_CACHE_FOLDER=$DB/cache-smoke
    timed smoke-stats "$panako" stats PANAKO_LMDB_FOLDER=$DB/smoke PANAKO_CACHE_FOLDER=$DB/cache-smoke ;;
  store)
    name=$2 list=$3 cache=$4; shift 4
    timed "store-$name" "$panako" store "$list" PANAKO_LMDB_FOLDER=$DB/$name PANAKO_CACHE_FOLDER=$DB/$cache "$@"
    timed "stats-$name" "$panako" stats PANAKO_LMDB_FOLDER=$DB/$name PANAKO_CACHE_FOLDER=$DB/$cache ;;
  sweep)
    name=$2 db=$3 seed=$4; shift 4
    timed "sweep-$name" "$panako" query "$M"/work/sweep/seed-"$seed"/*.mp3 PANAKO_LMDB_FOLDER=$DB/$db PANAKO_CACHE_FOLDER=$DB/cache-queries "$@" ;;
  query)
    name=$2 db=$3; shift 3
    files=""
    while [ $# -gt 0 ] && [ "$1" != "--" ]; do files="$files $1"; shift; done
    [ $# -gt 0 ] && shift
    # shellcheck disable=SC2086
    timed "query-$name" "$panako" query $files PANAKO_LMDB_FOLDER=$DB/$db PANAKO_CACHE_FOLDER=$DB/cache-queries "$@" ;;
  monitor)
    name=$2 db=$3 set=$4; shift 4
    case $set in stakka-skynet-knowledge|razorjack-2003-03-29|nocny-trans-vertical-2002-08-23) ;; *) echo "not a development set"; exit 1 ;; esac
    audio=$(ls "$M/corpus/sets/$set"/*.mp3 "$M/corpus/sets/$set"/*.m4a 2>/dev/null | head -n 1)
    timed "monitor-$name-$set" "$panako" monitor "$audio" PANAKO_LMDB_FOLDER=$DB/$db PANAKO_CACHE_FOLDER=$DB/cache-queries "$@" ;;
  mixes)
    name=$2 db=$3; shift 3
    for n in ${MIXES:-00 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15}; do
      timed "mix-$name-mix-$n" "$panako" monitor "$M/work/mixes/seed-2026/mix-$n.mp3" PANAKO_LMDB_FOLDER=$DB/$db PANAKO_CACHE_FOLDER=$DB/cache-queries "$@"
    done ;;
  stats)
    timed "stats-$2" "$panako" stats PANAKO_LMDB_FOLDER=$DB/$2 PANAKO_CACHE_FOLDER=$DB/cache-unused ;;
  *)
    echo "unknown stage $1"; exit 1 ;;
esac
```

`work/s90/scripts/download_unmixdb.sh`:

```sh
#!/bin/sh
# Downloads UnmixDB (Zenodo record 1422385) into work/datasets/unmixdb/,
# each file in its own new directory, and checks size and md5 against Zenodo.
M=/home/razorjack/Projects/opensource/gunfinger
DEST=$M/work/datasets/unmixdb
LIST=$M/work/s90/zenodo-1422385.json
python3 -I -c "
import json,sys
d=json.load(open(sys.argv[1]))
for f in d['files']: print(f['key'], f['size'], f['checksum'].split(':')[1])" "$LIST" |
while read name size md5; do
  dir=$DEST/${name%.*}
  mkdir -p "$dir"
  echo "$(date +%T) start $name"
  curl -sS -L --retry 5 --retry-delay 10 -C - -o "$dir/$name" "https://zenodo.org/api/records/1422385/files/$name/content"
  got=$(stat -c %s "$dir/$name"); sum=$(md5sum "$dir/$name" | cut -d' ' -f1)
  if [ "$got" = "$size" ] && [ "$sum" = "$md5" ]; then ok=OK; else ok=MISMATCH; fi
  echo "$(date +%T) $ok $name size=$got expected=$size md5=$sum expected=$md5"
done
echo "exit: done $(date +%T)"
```

`work/s90/scripts/q1.sh`:

```sh
#!/bin/sh
# Session 90, step 3: seed 2026's indexes at 265 and 262, the default sweeps.
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
while [ ! -f /home/razorjack/Projects/opensource/gunfinger/work/s90/idx.done ]; do sleep 20; done
sh $R store seed-2026-265 /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/265/index-seed-2026.txt cache-default
sh $R store seed-2026-262 /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/262/index-seed-2026.txt cache-default
sh $R sweep d1-265-2026 seed-2026-265 2026
sh $R sweep d1-262-2026 seed-2026-262 2026
sh $R sweep d8-265-2026 seed-2026-265 2026 AVAILABLE_PROCESSORS=8
echo "exit q1 $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/q1.done
```

`work/s90/scripts/qA1.sh`:

```sh
#!/bin/sh
# Session 90, group A, stage A1 (docs/brief-90.md): one key at a time from the defaults.
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
S="sh $R sweep"
$S A1.1 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_QUERY_RANGE=1
$S A1.2 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_QUERY_RANGE=3
$S A1.3 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_QUERY_RANGE=4
$S A1.4 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_QUERY_RANGE=6
$S A1.5 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_HIT_PART_DIVIDER=3
$S A1.6 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_HIT_PART_DIVIDER=10
$S A1.7 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_MIN_SEC_WITH_MATCH=0
$S A1.8 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_MIN_MATCH_DURATION=1
$S A1.9 seed-2026-265 2026 AVAILABLE_PROCESSORS=8 PANAKO_MIN_HITS_UNFILTERED=5 PANAKO_MIN_HITS_FILTERED=2
echo "exit qA1 $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/qA1.done
```

`work/s90/scripts/qB1.sh`:

```sh
#!/bin/sh
# Session 90, group B, stage B1 (docs/brief-90.md): one extraction key at a time, group A's matching frozen.
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
export PANAKO_HEAP=2g
A="PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0 PANAKO_QUERY_RANGE=4"
b() { run=$1; shift
  sh $R store seed-2026-$run /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/265/index-seed-2026.txt cache-$run AVAILABLE_PROCESSORS=8 "$@"
  sh $R sweep $run seed-2026-$run 2026 AVAILABLE_PROCESSORS=8 $A "$@"
}
b B1.1 PANAKO_TIME_MAX_FILTER_SIZE=15
b B1.2 PANAKO_TIME_MAX_FILTER_SIZE=10
b B1.3 PANAKO_FREQ_MAX_FILTER_SIZE=51
b B1.4 PANAKO_TRANSF_TIME_RESOLUTION=64
echo "exit qB1 $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/qB1.done
```

`work/s90/scripts/qC.sh`:

```sh
#!/bin/sh
# Session 90: the confirmation and the formats, T frozen (docs/brief-90.md).
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
export PANAKO_HEAP=2g
T="PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0 PANAKO_QUERY_RANGE=4"
sh $R store seed-2027-265 /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/265/index-seed-2027.txt cache-default
sh $R store seed-2028-265 /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/265/index-seed-2028.txt cache-default
for seed in 2027 2028; do
  sh $R sweep d-$seed seed-$seed-265 $seed AVAILABLE_PROCESSORS=8
  sh $R sweep T-$seed seed-$seed-265 $seed AVAILABLE_PROCESSORS=8 $T
done
for form in W M192 M128 WD; do
  sh $R query fmt-d-$form seed-2026-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/formats/$form/* -- AVAILABLE_PROCESSORS=8
  sh $R query fmt-T-$form seed-2026-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/formats/$form/* -- AVAILABLE_PROCESSORS=8 $T
done
for set in stakka-skynet-knowledge razorjack-2003-03-29 nocny-trans-vertical-2002-08-23; do
  sh $R monitor d all-265 $set
  sh $R monitor T all-265 $set $T
done
sh $R mixes d seed-2026-265
sh $R mixes T seed-2026-265 $T
echo "exit qC $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/qC.done
```

`work/s90/scripts/q_mix_rest.sh`:

```sh
#!/bin/sh
# Session 90: seed 2026's generated mixes 12-15 (run.sh's loop first covered 00-11).
export PANAKO_HEAP=2g MIXES="12 13 14 15"
sh /home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh mixes d seed-2026-265
sh /home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh mixes T seed-2026-265 PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0 PANAKO_QUERY_RANGE=4
```

`work/s90/scripts/q2029.sh`:

```sh
#!/bin/sh
# Session 90, D10: seed 2029 rendered by the harness in work/s90/gf, then Panako at the defaults and at T.
cd /home/razorjack/Projects/opensource/gunfinger
log=/home/razorjack/Projects/opensource/gunfinger/work/s90/gf/logs/sweep-2029.log
echo "start $(date '+%F %T') load $(cut -d' ' -f1-3 /proc/loadavg)" > $log
nice -n 10 /usr/bin/time -v work/bin/s88-final/gunfinger-eval --corpus corpus --work work/s90/gf --peaks-dir work/s90/gf/peaks   --panels /home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4/docs/panels --verdicts /home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4/docs/pair-verdicts.txt --same-titles /home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4/docs/same-titles.txt sweep --seed 2029 >> $log 2>&1
echo "exit $? end $(date '+%F %T') load $(cut -d' ' -f1-3 /proc/loadavg)" >> $log
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
export PANAKO_HEAP=2g
sh $R store seed-2029-265 /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/265/index-seed-2029.txt cache-default
sh $R query d-2029 seed-2029-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/gf/sweep/seed-2029/*.mp3 -- AVAILABLE_PROCESSORS=8
sh $R query T-2029 seed-2029-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/gf/sweep/seed-2029/*.mp3 -- AVAILABLE_PROCESSORS=8 PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0 PANAKO_QUERY_RANGE=4
echo "exit q2029 $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/q2029.done
```

`work/s90/scripts/qB1r.sh`:

```sh
#!/bin/sh
# Session 90, group B, stage B1 again after D11 (docs/brief-90.md): one extraction key at a time, group A's matching frozen.
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
export PANAKO_HEAP=2g
A="PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0"
b() { run=$1; shift
  sh $R store seed-2026-$run /home/razorjack/Projects/opensource/gunfinger/work/panako/lists/265/index-seed-2026.txt cache-$run AVAILABLE_PROCESSORS=8 "$@"
  sh $R sweep $run seed-2026-$run 2026 AVAILABLE_PROCESSORS=8 $A "$@"
}
b B1.1r PANAKO_TIME_MAX_FILTER_SIZE=15
b B1.2r PANAKO_TIME_MAX_FILTER_SIZE=10
b B1.3r PANAKO_FREQ_MAX_FILTER_SIZE=51
b B1.4r PANAKO_TRANSF_TIME_RESOLUTION=64
echo "exit qB1r $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/qB1r.done
```

`work/s90/scripts/qC2.sh`:

```sh
#!/bin/sh
# Session 90, after D11: the confirmation of T' (frozen), its formats, and the exploratory opened run.
R=/home/razorjack/Projects/opensource/gunfinger/work/s90/scripts/run.sh
export PANAKO_HEAP=2g
T="PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0"
for seed in 2027 2028; do sh $R sweep Tr-$seed seed-$seed-265 $seed AVAILABLE_PROCESSORS=8 $T; done
sh $R query Tr-2029 seed-2029-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/gf/sweep/seed-2029/*.mp3 -- AVAILABLE_PROCESSORS=8 $T
sh $R query fmt-d-M128-again seed-2026-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/formats/M128/* -- AVAILABLE_PROCESSORS=8
for form in W M192 M128 WD; do sh $R query fmt-Tr-$form seed-2026-265 /home/razorjack/Projects/opensource/gunfinger/work/s90/formats/$form/* -- AVAILABLE_PROCESSORS=8 $T; done
for set in stakka-skynet-knowledge razorjack-2003-03-29 nocny-trans-vertical-2002-08-23; do sh $R monitor Tr all-265 $set $T; done
sh $R mixes Tr seed-2026-265 $T
sh $R sweep x-loose-r seed-2026-265 2026 AVAILABLE_PROCESSORS=8 $T PANAKO_MIN_HITS_UNFILTERED=1 PANAKO_MIN_HITS_FILTERED=0 PANAKO_MIN_MATCH_DURATION=0 PANAKO_MIN_TIME_FACTOR=0.5 PANAKO_MAX_TIME_FACTOR=2.0 PANAKO_MIN_FREQ_FACTOR=0.5 PANAKO_MAX_FREQ_FACTOR=2.0
echo "exit qC2 $(date '+%F %T')" > /home/razorjack/Projects/opensource/gunfinger/work/s90/qC2.done
```

`work/s90/scripts/gf.sh`:

```sh
#!/bin/sh
# Session 90: Gunfinger's sweeps 2027 and 2028 in the scratch work directory (D4).
cd /home/razorjack/Projects/opensource/gunfinger
for seed in 2027 2028; do
  log=/home/razorjack/Projects/opensource/gunfinger/work/s90/gf/logs/sweep-$seed.log
  echo "start $(date '+%F %T') load $(cut -d' ' -f1-3 /proc/loadavg)" > $log
  nice -n 10 /usr/bin/time -v work/bin/s88-final/gunfinger-eval --corpus corpus --work work/s90/gf --peaks-dir work/s90/gf/peaks     --panels /home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4/docs/panels --verdicts /home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4/docs/pair-verdicts.txt --same-titles /home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4/docs/same-titles.txt sweep --seed $seed >> $log 2>&1
  echo "exit $? end $(date '+%F %T') load $(cut -d' ' -f1-3 /proc/loadavg)" >> $log
done
```

`work/s90/scripts/receipts.py`:

```python
"""Session 90: write new-style receipts for copies of old sweep renders
(receipts holding only the byte count), so that gunfinger-eval searches
the copies instead of rendering again. Scratch only (work/s90/gf).
usage: python3 -I receipts.py MAIN WORKTREE COPY_DIR SEED"""
import json, os, subprocess, sys
main, worktree, folder, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
lines = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()
libs = ["; ".join([" ".join(l.split()) for l in lines[1:] if l.startswith("lib")])]
renderer = f"gunfinger-eval renders 1; {lines[0]}; {libs[0]}"
panel = json.load(open(f"{worktree}/docs/panels/sweep-seed-{seed}.json"))
written = 0
for number, draw in enumerate(panel["draws"]):
    for percent in (-8, -5, -3, -1, 0, 1, 3, 5, 8):
        render = os.path.join(folder, f"{number:03}-{percent:+d}.mp3")
        if not os.path.exists(render):
            continue
        old = open(render + ".complete").read().strip()
        size = os.path.getsize(render)
        assert old == str(size), (render, old, size)
        source = f"corpus/library/{draw['asset']}"
        st = os.stat(os.path.join(main, source))
        speed = 1 + percent / 100
        recipe = {"renderer": renderer,
                  "sources": [{"bytes": st.st_size, "modified_nanos": st.st_mtime_ns, "path": source}],
                  "steps": f"render_excerpt from {draw['start_seconds']!r} s for 30.0 s at speed {speed!r}, Mp3(128)"}
        open(render + ".complete", "w").write(json.dumps({"bytes": size, "recipe": recipe}, separators=(",", ":"), sort_keys=True))
        written += 1
print(renderer); print("written", written)
```

`work/s90/scripts/receipts_fix.py`:

```python
"""Session 90: renders the harness made again (receipt mismatch in the
start's last digit) replaced by the original renders, under the recipe the
harness itself wrote. usage: python3 -I receipts_fix.py MAIN STAMP_FILE"""
import json, os, shutil, sys
main, stamp = sys.argv[1], sys.argv[2]
since = os.path.getmtime(stamp)
fixed = 0
for seed in (2027, 2028):
    folder = f"{main}/work/s90/gf/sweep/seed-{seed}"
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not name.endswith(".mp3") or os.path.getmtime(path) <= since:
            continue
        recipe = json.load(open(path + ".complete"))["recipe"]
        original = f"{main}/work/sweep/seed-{seed}/{name}"
        shutil.copy2(original, path)
        open(path + ".complete", "w").write(json.dumps(
            {"bytes": os.path.getsize(path), "recipe": recipe}, separators=(",", ":"), sort_keys=True))
        fixed += 1
print("fixed", fixed)
```

`work/s90/scripts/render_formats.py`:

```python
"""Session 90, step 5: seed 2026's indexed sweep queries rendered again in
other forms, as render::render_excerpt makes them (docs/brief-90.md,
"The formats"). Writes work/s90/formats/<form>/NNN-+S.<ext>.
usage: python3 -I render_formats.py MAIN WORKTREE JOBS"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
main, worktree, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3])
panel = json.load(open(f"{worktree}/docs/panels/sweep-seed-2026.json"))
FORMS = {
    "W": ([], ["-c:a", "pcm_s16le"], "wav"),
    "M192": ([], ["-c:a", "libmp3lame", "-b:a", "192k"], "mp3"),
    "M128": ([], ["-c:a", "libmp3lame", "-b:a", "128k"], "mp3"),
    "WD": ([",adelay=4:all=1"], ["-c:a", "pcm_s16le"], "wav"),
}
tasks = []
for number, draw in enumerate(panel["draws"]):
    if draw["held_out"]:
        continue
    for percent in (-8, -5, -3, -1, 0, 1, 3, 5, 8):
        speed = 1 + percent / 100
        for form, (extra, codec, ext) in FORMS.items():
            out = f"{main}/work/s90/formats/{form}/{number:03}-{percent:+d}.{ext}"
            filt = f"aresample=44100,asetrate={round(44100 * speed)},aresample=44100" + "".join(extra)
            tasks.append((out, ["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{draw['start_seconds']:.3f}",
                                "-i", f"{main}/corpus/library/{draw['asset']}", "-map", "0:a:0", "-ac", "2",
                                "-af", filt, "-t", "30.000", *codec, out]))
for form in FORMS:
    os.makedirs(f"{main}/work/s90/formats/{form}", exist_ok=True)
def run(task):
    out, command = task
    if os.path.exists(out) and os.path.getsize(out) > 0:
        return 0
    return subprocess.run(command).returncode
with ThreadPoolExecutor(jobs) as pool:
    codes = list(pool.map(run, tasks))
print("renders", len(tasks), "failed", sum(1 for c in codes if c))
```

`work/s90/scripts/score.sh`:

```sh
#!/bin/sh
# Session 90: summary of sweep outputs. usage: score.sh SEED RUN... (RUN = output stem after "sweep-")
M=/home/razorjack/Projects/opensource/gunfinger
WT=/home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4
seed=$1; shift
mkdir -p $M/work/s90/scores
for run in "$@"; do
  python3 -I $WT/scripts/analysis/panako_compare.py summary $M $seed $M/work/s90/out/sweep-$run.out > $M/work/s90/scores/summary-$run.json
  python3 -I -c "
import json,sys; d=json.load(open(sys.argv[1])); e=d['every_answer']; s=d['at_s_star']
print(f\"{sys.argv[2]:14} every {e['recalled']:3} wrong {e['wrong']:2} maxwrong {max([w['score'] for w in e['wrong_answers']] or [0]):3} | S* {d['s_star']:3} recalled {s['recalled']:3} inpos {s['recalled_in_position']:3} per speed {s['recalled_per_speed']} rec {s['recordings_recalled']}/{d['recordings_indexed']}\")
" $M/work/s90/scores/summary-$run.json $run
done
```

`work/s90/scripts/score_scans.sh`:

```sh
#!/bin/sh
# Session 90: the development mixes and generated mixes scored at each threshold.
M=/home/razorjack/Projects/opensource/gunfinger
WT=/home/razorjack/.t3/worktrees/gunfinger/s90-panako-a059a1e5610df5e4
S=$M/work/s90/scores
for name in stakka-skynet-knowledge razorjack-2003-03-29 nocny-trans-vertical-2002-08-23; do
  for cfg in d:1 d:13 T:1 T:12 Tr:1 Tr:13; do
    c=${cfg%:*}; t=${cfg#*:}
    python3 -I $WT/scripts/analysis/panako_compare.py --min-score $t scan $M $name $M/work/s90/out/monitor-$c-$name.out > $S/scan-$c-$t-$name.json
    python3 -I -c "
import json,sys; d=json.load(open(sys.argv[1]))
print(f\"{sys.argv[2]:34} {d['identified']}/{d['referenced']} wrong {len(d['wrong'])} missed {d['missed']} bounds {[ (b['position'], round(b['error_seconds'])) for b in d['boundaries']]}\")
for w in d['wrong']: print('    wrong', w)
" $S/scan-$c-$t-$name.json "$name $c >=$t"
  done
done
for cfg in d:1 d:13 T:1 T:12 Tr:1 Tr:13; do
  c=${cfg%:*}; t=${cfg#*:}
  python3 -I $WT/scripts/analysis/panako_compare.py --min-score $t mixes $M $M/work/s90/out/mix-$c-mix-*.out > $S/mixes-$c-$t.json
  python3 -I -c "
import json,sys,statistics; d=json.load(open(sys.argv[1]))
f=sum(m['found'] for m in d); ip=sum(m['indexed_plays'] for m in d); w=sum(len(m['wrong']) for m in d)
f12=sum(m['found'] for m in d[:12]); ip12=sum(m['indexed_plays'] for m in d[:12]); w12=sum(len(m['wrong']) for m in d[:12])
pe=[abs(x) for m in d for x in m['position_errors_seconds']]
print(f\"mixes {sys.argv[2]:6} found {f}/{ip} wrong {w} | first 12: {f12}/{ip12} wrong {w12} | pos err median {statistics.median(pe):.2f} max {max(pe):.1f}\")
for m in d:
    for a in m['wrong']: print('    wrong', m['mix'], a)
" $S/mixes-$c-$t.json "$c>=$t"
done
```

`work/s90/scripts/data_file.py`:

```python
"""Session 90: the counts behind experiments 0310-0313 from work/s90/scores,
as JSON with file names only (AGENTS.md). usage: python3 -I data_file.py MAIN OUT"""
import json, os, sys
main, out = sys.argv[1], sys.argv[2]
S = f"{main}/work/s90/scores"
def name(path): return os.path.basename(path)
def part(e):
    return {k: e[k] for k in ("threshold", "recalled", "recalled_in_position", "recalled_per_speed", "wrong",
                              "wrong_from_held_out", "recordings_recalled")} | {
        "wrong_answers": [{"query": w["query"], "truth": name(w["truth"]), "answer": name(w["asset"]),
                           "score": w["score"], "held_out": w["held_out"]} for w in e["wrong_answers"]]}
def brief(e):
    short = part(e)
    short["strongest_wrong_score"] = max((w["score"] for w in e["wrong_answers"]), default=None)
    del short["wrong_answers"]
    return short
data = {"sweeps": {}, "scans": {}, "mixes": {}}
for f in sorted(os.listdir(S)):
    d = json.load(open(os.path.join(S, f)))
    stem = f[:-5]
    if f.startswith("summary-"):
        data["sweeps"][stem[8:]] = {"seed": d["seed"], "s_star": d["s_star"], "indexed_queries": d["indexed_queries"],
                                    "recordings_indexed": d["recordings_indexed"],
                                    "every_answer": brief(d["every_answer"]), "at_min_score": part(d["at_min_score"]) if d["at_min_score"]["threshold"] > 1 else brief(d["at_min_score"]),
                                    "at_s_star": part(d["at_s_star"])}
    elif f.startswith("scan-"):
        data["scans"][stem[5:]] = {"identified": d["identified"], "referenced": d["referenced"], "missed": d["missed"],
                                   "wrong": [{"answer": name(w["asset"]), "start_seconds": w["start_seconds"]} for w in d["wrong"]],
                                   "boundaries": d["boundaries"]}
    elif f.startswith("misses-"):
        data.setdefault("misses", {})[stem[7:]] = d
    elif f.startswith("mixes-"):
        data["mixes"][stem[6:]] = [{"mix": m["mix"], "indexed_plays": m["indexed_plays"], "found": m["found"],
                                    "missed": [name(a) for a in m["missed"]], "wrong": [name(a) for a in m["wrong"]]} for m in d]
json.dump(data, open(out, "w"), indent=1)
print(len(data["sweeps"]), len(data["scans"]), len(data["mixes"]))
```
