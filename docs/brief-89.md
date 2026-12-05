# Session 89 brief: the invariant engine, version 0

Written on 2026-12-05, so the plan survives context compaction. Work
autonomously and never stop to ask, with one planned exception: after
the design note is committed the turn ends, and the orchestrating thread
sends a message to continue. Everywhere else, where a decision is needed,
take the conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (the original brief; never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-89-checklist.md` (progress).
3. ADR 0026, and the design note
   `docs/research/2026-12-05-invariant-engine-design.md`.
4. The two papers in `work/papers/` when a detail of them matters. Never
   open the source code of a fingerprinting implementation, and never
   read anything under `work/panako/`.

## The prompt (verbatim)

> Start session 89 of Gunfinger: the first version of a second matching engine, `invariant`, built from the papers of Six & Leman (2014) and Six (2021). ADR 0026 (`docs/adr/0026-a-second-engine-with-speed-invariant-hashes.md`, committed today as `22d3012`) records the decision and `docs/session-rules.md`, "The invariant engine", its standing rules: read both first. In short: the brief's candidate B was never built because candidate A passed; the ladder engine then had 88 sessions of tuning, while the invariant design was only brushed (experiment 0014's triplets keep exact coordinates; experiment 0150 ran the authors' Java software once at its defaults). Gunfinger does what its user needs. The aim now is a public record of implementing this design from its papers and tuning it as hard as the ladder was tuned, with every experiment kept, whatever the outcome. This session reads the papers, designs the engine and writes version 0; later sessions tune it.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask, with ONE planned exception: after the design note (step 2 below) you end your turn, and the orchestrating thread that launched you reads the note and sends you a message to continue. Everywhere else, where a decision is needed, take the conservative option, write it down in the brief and continue.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; default jobs (32).
>
> Time box: started about 10:50 on 2026-12-05. Design note committed by about 12:30. Aim to have everything finished at about 22:00. That deadline is soft: plan against it, scale steps down to fit and record what you cut, but do not abandon a run or a step in progress to meet it.
>
> Another session runs at the same time: session 90 benchmarks the authors' Java software in its own git worktree, on branch `s90-panako`. In this checkout it writes only the ignored directories `work/s90/`, `work/panako/` and `work/datasets/`, and it never touches tracked files or git here. Leave its files and processes alone, and never read anything under `work/panako/` (it holds source code you must not see). Its heavy runs are planned to end by about 17:30; plan your own heavy and timed runs after that where you can, and report times measured while it runs as rough. Its experiments number from 0310; yours from 0299 to 0309.
>
> Environment (check each; sessions 33-88's handoffs are in docs/session-notes.md and docs/history/):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. Python 3, tmux, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - FFmpeg is now 9.0.2 (earlier handoffs say 8.1.3). Peaks differ between FFmpeg versions (experiment 0153), so this matters for anything decoded today: record the version beside what you build, and never rewrite a ladder store.
> - Corpus configuration `~/.config/gunfinger/config.toml` (store `work/peaks`, never written by a session). NAS configuration `~/.config/gunfinger/nas-dnb.toml` (store `~/.local/share/gunfinger/nas-dnb-peaks`, library `/mnt/atlas/Music/dnb`, read only). No NAS-scale work is planned today: the front end will still change, so do not build the invariant engine's NAS store in this session.
> - Baselines `session-78-linux` (262 tracks) and `session-78-linux-nas` (NAS scale); `regress --strict` fails on any difference. Builds `work/bin/s88-final/` (master before today) and `s87-final`.
> - The two papers are in `work/papers/` (`six-leman-2014-panako.pdf`, 6 pages; `six-2021-panako-2.pdf`, 3 pages). You may download further papers on the constant-Q transform into `work/papers/` (for example Brown 1991, Brown & Puckette 1992, Velasco et al. 2011, Holighaus et al. 2012) and read textbooks' treatments. You must never open the source code of any fingerprinting implementation (Panako, Olaf, Gaborator, JGaborator, audfprint, Qfp or any other), in a clone, on the web or through a search. `docs/brief-24b.md` and experiment 0150 describe the Java software's measured behaviour and configuration values; reading those documents is fine.
> - The repository root may hold an untracked `yafc20261031.log` on some machines; it is not on this one today. If it appears, leave it alone.
> - Leave alone every process this session did not start (a `systemd-inhibit` the user may run among them).
>
> First:
> 1. Read CLAUDE.md and follow its reading list (for this session: ADR 0026, ADR 0001, 0003, 0004, 0005, 0011 and 0013; `docs/references.md`; experiments 0001, 0014, 0034, 0130, 0131, 0150 and 0207; `docs/calibration.md`). Read both papers in full, and the core's code along the pipeline `AGENTS.md` describes (`spectrogram`, `peaks`, `store`, `profile`, `hash`, `index`, `speed`, `search` with `lines` and `chains`, `confidence`, `plays`), plus the harness's `sweep`, `survival` and `hash_cost`.
> 2. Write `docs/brief-89.md` (this prompt verbatim, the state at the start, the plan with times and each decision as you take it) and `docs/session-89-checklist.md`; point CLAUDE.md's reading list at them and add an item to that list for work on the invariant engine (ADR 0026, the design note, the papers in `work/papers/`, this session's experiments). Commit.
>
> Step 1, the design note: `docs/research/2026-12-05-invariant-engine-design.md`, committed before any engine code. It holds:
> - What each paper specifies, section by section: the transform, peak picking (the tile, the count of event points per second, the refinement), triplets, the hash's components and their order, what is stored with a hash, the matching steps, the 2021 changes (the transform, near-exact hashing by a range query over the least significant components, acceptance around a regression line).
> - What the papers leave open, as a list. That list is a finding of this work: keep it complete.
> - Version 0's choice for each open point, with the reason. Version 0 stays as close to the papers as they allow, so that later variants are measured against a faithful starting point. Ideas that go beyond the papers belong in a separate list of candidate variants, not in version 0. Some to consider for that list: peaks refined below one bin, as the ladder engine does, with differences quantised after subtraction; and what a turntable adds, namely that pitch and tempo move together, so a true match's frequency shift and time factor must agree, while key lock is a time factor with no shift.
> - The architecture in the core: an enum that selects the engine (no trait: the house style rules out a trait here), the invariant engine's modules, its profile and peak store (its own directory; ADR 0003 holds for each engine), the hash layout bit by bit, the posting layout byte by byte with what each field is for (the index-size rule), and exactly which parts of the ladder engine it shares (decoding, the store's format, lines and chains, plays, the harness) and which it cannot. One option to weigh: every invariant hit carries its own estimate of speed, so hits could be sorted into the ladder's rungs and then grouped by the existing `lines` and `chains`, replacing 41 analyses with one.
> - The known risk, measured first: experiment 0001 found that peaks picked on the query's own grid and then transformed kept 39% of hashes where the reference's grid kept 79%. An engine with one analysis always picks peaks on the query's own grid. Say how the logarithmic front end is expected to change that and how today's first measurement will show it.
> - The plan of today's measurements and what would count as version 0 working (not a product bar: the confidence rule comes later, by the procedure in `docs/calibration.md`).
> Keep it under about 300 lines. Commit it, then END YOUR TURN with a summary of the choices and the open points you most want a second opinion on. Do not write engine code before the orchestrator's message.
>
> After the orchestrator's message:
>
> Step 2, version 0, tested: the front end, the peaks and their store, the triplet hashes, the index and the matcher, in `gunfinger-core` beside the ladder engine; in the harness, a way to run the existing measurements with the invariant engine (a global `--engine` option or the nearest equivalent that fits the harness). Keep the product CLI as it is today unless exposing the engine is trivial and leaves every default, output and help text of the ladder unchanged. Unit tests for the pure logic (hash packing and its invariance under a synthetic change of speed, pitch and both; the store round trip; the alignment arithmetic), in the house style. With the engine not selected, every output and both regressions stay byte-identical.
>
> Step 3, the review, before the code is committed (the standing rule): start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-astra`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, the design note, ADR 0026 and `AGENTS.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the DSP and the alignment arithmetic, places where the code departs from the design note or the papers without saying so, and breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` instead and say so in the notes. Fix what the review finds, then commit. Later code commits in this session follow the same rule with the same models; commits of documents only need no review.
>
> Step 4, the measurements, each registered in the brief before its run and written as an experiment (at most 40 lines, written before the next starts):
> a. Peaks and hashes without a search, in the manner of experiment 0001: for lossless excerpts at speeds from 0.92 to 1.08 (turntable), and with key lock, the share of reference event points found again and the share of hashes that meet their reference at the true alignment. This is the risk named above, so it comes first; if it fails badly, diagnosing it has priority over step 4b.
> b. The invariant store of the 262-track library (its own directory under `work/`, named in the handoff; never `work/peaks`) and the index: time to build, postings per second of audio, bytes per posting, bucket occupancy.
> c. Sweep seed 2026 at 262 tracks with the invariant engine, in a scratch work directory (never the reports directory `regress` compares): answers per speed, wrong answers, held-out queries, speed error, under a provisional acceptance registered before the run; beside it the ladder's numbers from the baseline. If time allows, the three development mixes (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`, named explicitly).
> d. Cost: analysis and search time per query beside the ladder's, measured alone on the machine where you can.
> Report what version 0 does as it falls. A poor result is a result: it is the starting point later sessions tune from.
>
> Step 5, documents: `AGENTS.md` (the module map, and the "No dead code" line pointing at ADR 0026 for the engine as a whole); the roadmap (a new item under "Matching" for the invariant engine with its state and next step, the "Longer hashes" and "Panako as an outside benchmark" lines pointing at it, and a line in the active queue saying this work runs beside the queue by ADR 0026); `docs/references.md` if you read further papers; a list in the handoff of the next variants worth measuring, in the order you would take them.
>
> Step 6, wrap-up: a "Session 89" section at the end of `docs/session-notes.md` with its line in the index and a handoff (the build, the invariant store's path and FFmpeg's version, how to run each measurement again, what is open); a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; `regress --strict session-78-linux` and `regress --strict session-78-linux-nas` identical with the final build (`work/bin/s89-final/`); `docs/pair-verdicts.txt` unchanged; `git status` clean. Commit. Your final message: what was built, the numbers of each measurement beside the ladder's, what the papers left open, and what you would do next.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - The ladder engine's behaviour does not change: no threshold, parameter, rule, default or output change.
> - No new crates. The transform is written here, on the FFT crate the core already uses. No SIMD, no `unsafe`.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The validation halves of the panels stay unsearched. Name the development sets explicitly; never glob `corpus/sets/*`.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change.
> - Repository text follows `AGENTS.md`'s wording rule and the engineering style of the existing documents. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Scratch data goes under `work/s89/`; delete renders you no longer need.
> - Commit after each step that changes tracked files.

## State at the start

- `master` at `22d3012` (ADR 0026), `git status` clean; no
  `yafc20261031.log` in the root. Session 90's worktree is
  `~/.t3/worktrees/gunfinger/s90-panako-...` on branch `s90-panako`.
- Rust 1.98.0 through rustup, Python 3.15.2, tmux 3.8, FFmpeg 9.0.2.
  32 threads, 62 GiB of memory, load 1.5 at 11:02.
- Builds `work/bin/s88-final/` (master before ADR 0026, a commit of
  documents only) and `s87-final`. Baselines `session-78-linux` and
  `session-78-linux-nas` are in `work/baselines/`.
- The ladder's store `work/peaks` (its `library.txt` names
  `corpus/library`), read only. The papers are in `work/papers/`.
- `docs/pair-verdicts.txt`: SHA-256 `51dd1bba...5736065`
  (`work/s89/pair-verdicts-start.txt`).
- `realfft` 3.5 re-exports `num_complex`, `num_traits` and `FftNum`
  only, so the core has real-to-complex and complex-to-real transforms
  and no complex-to-complex one. The transform is designed on those.
- The start regressions are not run: no code differs from `s88-final`
  yet, and the final regressions always run.

## Plan with times

| When | What |
|---|---|
| 10:50-11:05 | Reading (CLAUDE.md's list, both papers, the core's pipeline, the harness's `sweep`, `survival`, `hash_cost`) |
| 11:05-11:25 | This brief, the checklist, CLAUDE.md; commit |
| 11:25-12:30 | Step 1: the design note; commit; the turn ends |
| after the message, about 4 h | Step 2: version 0 in the core and the harness, tested |
| then about 45 min | Step 3: the review, the fixes, the commit |
| from about 17:30 | Step 4a (0299), 4b (0300), 4c (0301; development mixes 0302 if time allows), 4d (0303), each registered below before its run |
| about 20:00 | Step 5: documents |
| about 21:00-22:00 | Step 6: notes, status, final checks, commit |

Scored and timed runs wait for session 90's heavy runs to end (about
17:30) where the plan allows; a time measured beside them is reported as
rough.

## Decisions

- **11:02. Experiment numbers.** 0299 is step 4a, 0300 step 4b, 0301 the
  sweep, 0302 the development mixes if they run, 0303 the cost; 0304-0309
  stay free for a diagnosis of 4a, should it be needed.
- **11:02. Scratch.** Everything under `work/s89/`; the sweep's work
  directory is `work/s89/w/`, so that no report lands where `regress`
  reads. The invariant store of the 262-track library will be
  `work/invariant/peaks-262/` (its own directory, kept after the
  session; FFmpeg 9.0.2).
- **11:02. Further papers.** The transform follows Brown (1991) and Brown
  & Puckette (1992) as they are generally known; if they are downloaded
  and read today, `docs/references.md` gains entries, and otherwise it
  says they were not read again.
- **11:05. The design note** (`docs/research/2026-12-05-invariant-engine-design.md`)
  holds version 0's choice for each of the 26 open points, with its
  reason. The ones taken with the least support from the papers: 72 bins
  per octave with Brown's Q (O3, O4); partners chosen as the two loudest
  points of a one-second box instead of the nearest (O11); the ratio in
  6 bits with a window of ±2 (O15, O18); alignment by trying the ladder's
  41 speeds as slopes per asset and window, then the existing chains
  (O20-O23). The tile's ΔT is fixed from the library's density before
  any matching result (O7).
- **11:05. The transform** is Brown & Puckette's (one real FFT per step
  and sparse kernels), since `realfft` has no complex transform and no
  crate may be added. The non-stationary Gabor transform is a variant
  for cost.
- **11:05. The software's configuration** was not opened (it is under
  `work/panako/`). If the orchestrator relays documented values for the
  open points before the code is written, version 0 takes them where the
  note says so, and this brief records which.
