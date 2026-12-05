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

## The orchestrator's message on the design note (11:10, verbatim)

> The orchestrator's message on the design note (`ee210b8`). The note is accepted: continue with step 2 and the rest of the prompt. Record this message in the brief. Five points, in the order of your questions, then two additions to step 4a.
>
> 1. Bins per octave and Q (O3, O4): keep 72 bins per octave, but do not fix Q by argument. Make Q a parameter of the profile and let step 4a decide between two values that are equally faithful, since the papers are silent: Brown's Q for 72 bins per octave (103.4) and Brown's Q for 36 bins per octave (about 51.4) on the same 72-bin grid, whose atoms are half as long. My concern with 103.4 is time resolution: below about 800 Hz its atoms are longer than the ladder's 128 ms window, and this music's energy sits there, at about 170 beats per minute. Register the rule before the run: version 0 takes the Q with the larger share of query hashes meeting their reference at the true alignment, averaged over the turntable speeds; report key lock beside it without letting it decide. Record the loser's numbers in the experiment. Do not take the software's documented values now (and do not use the ones you recalled from memory): they stay variant 11. Session 90's documents will hold the documented configuration after the merge, and 8 kHz keeps both engines on the same decoded audio.
>
> 2. Partners (O11): the two loudest in the box is accepted for version 0, and your reasoning for it belongs in the note as it is. Make the number of partners per anchor a parameter with the value 2, so that the first variant costs nothing to try. One thing the note does not address: the brief's §6.2 warns that this music is bass-heavy and that one band must not monopolise the peaks. Loudest-in-box and the quota by summed energy both rank by level, and the levels are highest where the atoms are longest. Tiles spread the event points, but nothing spreads the triplets. So in 4a and 4b report, per octave, the share of event points, of triplets after the quota, and of the hashes that meet at the true alignment. If the lowest octave or two hold most triplets, say so plainly and put a ranking by level relative to the band (or a quota per band) first on the variant list; do not change version 0 for it today.
>
> 3. Ratio width and window (O15, O18): accepted. In 4a report how far the ratio moved for triplets whose three points were all found again (the histogram in levels), so the window's width can be judged from data.
>
> 4. Alignment (O20-O23): accepted, and I agree that trying the slopes on one asset's hits in one window is the robust form of the regression. Note for the provisional acceptance: at NAS scale a window holds many chance hits per asset, so "at least 3 hits" will not filter there; that is for a later session, but say it in the handoff. For today's sweep, besides the registered acceptance, report the margin as `calibrate` does: the weakest right answer and the strongest wrong one, held-out queries included, so that the next session can register a rule from the distribution and test it on other seeds.
>
> 5. The faithful but fragile parts (magnitude bits, the band, the symmetric quota): keep them in version 0, as you propose. In 4a's breakdown of which field broke, count each of them apart, since that table orders the variant list.
>
> Two additions to step 4a:
>
> - Speeds at half-bin shifts. With 72 bins per octave one bin is 0.97% of speed, so the sweep's speeds fall close to whole bins on the fast side (+1%, +3%, +5%, +8% shift by 1.03, 3.07, 5.07 and 7.99 bins) and off them on the slow side (-3%, -5%, -8%: 3.16, 5.33 and 8.66). Six & Leman's figure 3 shows recall dipping at odd multiples of half a bin. Add to 4a a few speeds placed exactly on half-bin shifts (for example 0.5, 3.5 and 7.5 bins, both signs), so the worst case is measured and the sweep's nine speeds are not read as the whole picture. Say in the experiment which speeds sit near whole bins.
> - State for each 4a number how many distinct recordings it rests on (the session rules).
>
> Time: it is about 11:10, well ahead of the plan. Use the slack for 4a's breakdowns and for the three development mixes in 4c, not for extra variants: variants are the next sessions' work.

## Decisions after the message

- **11:12. Q is a parameter of the profile**, with two candidates on the
  72-bin grid: 103.4 (Brown's for 72 bins per octave) and 51.4 (Brown's
  for 36). Each gets its own ΔT, fixed from the library's density at
  about 50 event points per second before any matching result. Step 4a
  decides (its registration is written below before its run); the loser
  is then deleted from the tree, its numbers kept in experiment 0299.
  That deletion is a code commit, so it gets a short review of its own.
- **11:12. The number of partners per anchor is a parameter** with the
  value 2; with K partners an anchor gives every pair of them.
- **11:12. The provisional acceptance, registered now** because its
  numbers are constants of the code under review: an answer is a
  detection with at least 12 hits on one chain in at least 3 windows;
  "possible" from 6 hits. Three windows as the ladder (a 30 s excerpt
  spans three); 12 is four hits per window, the upper of the 2014
  paper's "three or four" per identifier. It is not a product rule. The
  sweep's report also gives the weakest right answer and the strongest
  wrong one, held-out queries included, at every count of windows, so
  that a rule can be registered from the distribution and tested on
  other seeds.
- **11:44. The tiles' ΔT fixed** from the library's density, before any
  matching result: `event-density` over 12 library files (seed 2026)
  gives 51.0 event points per second at ±9 steps with Q 103.4 (47.4 at
  ±10) and 48.5 at ±11 steps with Q 51.4 (52.0 at ±10). The candidates
  are Q 103.4 with ±9 and Q 51.4 with ±11.
- **11:45. Step 4a registered (experiment 0299)**, before any run of it.
  - Method: `event-survival --seed 2026 --files 24`. One 30 s excerpt of
    each of 24 library files, every file a different recording by the
    corpus clusters, drawn with the seed among the files of 132 s or
    more; each starts between 15% and 85% of its file, at no chosen
    place on the step grid. Each is rendered lossless from the file's
    indexed timeline at 15 turntable speeds and 9 key-lock tempos and
    analysed as a query by both candidates. The turntable speeds are
    the sweep's nine (-8, -5, -3, -1, 0, +1, +3, +5, +8%) and six that
    shift the spectrum by exactly ±0.5, ±3.5 and ±7.5 bins (-6.97,
    -3.31, -0.48, +0.48, +3.43, +7.49%); key lock (FFmpeg's `atempo`)
    takes the sweep's nine. Two seconds at either end of an excerpt
    are left out of every count. The offset between a render's
    timeline and the source's is estimated per render and reported.
  - Measures, each for both candidates and every playback: the share of
    reference event points found again within ±1 bin and ±2 query steps
    of where the speed puts them; the share of the query's hashes
    (after its quota) that meet a reference posting through the
    near-exact lookup, the posting's anchor within ±2 reference steps
    and ±1.5 bins of the true place, and such hits per second of query;
    per octave, the shares of event points, of triplets after the quota
    and of the hashes that meet; for the reference triplets whose three
    points were all found again, how far the ratio moved (in levels)
    and which fields differ, each field counted apart; and how many of
    them the query's partner choice formed and its quota kept.
  - The rule for Q: version 0 takes the candidate with the larger share
    of query hashes that meet their reference, each speed's share
    pooled over the 24 excerpts and then averaged over the 15 turntable
    speeds. Key lock is reported beside it and does not decide. The
    loser's numbers stay in the experiment.
  - The failure line is the design note's (section 6): a share of event
    points found again below 50% at any turntable speed, or more than
    15 points below the unchanged speed's, puts diagnosis before 4b.
  - Every number rests on 24 recordings, one excerpt each.
- **11:51. A slip to record.** A shell command meant to print the newest
  experiment file (`ls docs/experiments | tail -1`) printed the first
  2 kB of `docs/experiments/test-set-ledger.md` instead: the head of
  the ledger's first evaluation of the held-out test set (its 2026
  result line and the first lines of its output). Nothing was run on
  the test set, nothing from the ledger is used in any step, and the
  rest of the output was not read. Experiment files are named by
  number from here on.
- **11:52. Smoke runs before the review**, to find crashes before the
  reviewer's time is spent, all in `work/s89/smoke/` with a scratch
  store and none on the registered inputs of 4a and 4c: `event-survival`
  on one file with seed 7; `invariant-store` and `invariant-stats` on
  the library; `sweep --engine invariant --seed 99` on a scratch panel
  directory; `scan --engine invariant stakka-skynet-knowledge`;
  `query-cost` for both engines. Their numbers are in no experiment and
  no parameter was changed after them; the Stakka scan is one of 0302's
  three inputs, so 0302's Stakka figure was seen once before its
  registered run.
- **11:53. Steps 4b to 4d registered**, before their runs.
  - 4b (0300): `invariant-store` into `work/invariant/peaks-262/` and
    `invariant-stats`: build time (wall and CPU), event points and
    postings per second of audio, bytes per posting with the table,
    buckets in use and postings per bucket (mean, median, 99th
    percentile, largest, the share in the fullest 1%), postings read
    per lookup, and each octave's share of event points and triplets.
    Descriptive: no bar.
  - 4c (0301): `--work work/s89/w --engine invariant sweep --seed 2026`
    on the committed panel, under the provisional acceptance of 11:12;
    the ladder's sweep run in the same work directory on the same
    renders beside it. Reported per speed: right answers of 60, wrong
    answers, the speed's error; held-out queries with a confident
    detection; the margin. "Working" is the design note's section 7:
    at the unchanged speed every indexed query names its file within
    0.5 points of speed, and the right answers fall with speed no
    faster than 4a's hits per second explain.
  - 4c (0302): `--engine invariant scan` of `stakka-skynet-knowledge`,
    `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, each
    scored as the ladder's scan and beside the ladder's scan from the
    same build: referenced tracks identified, wrong identifications,
    the strongest detection that matches no track. The possible tier
    is not scored.
  - 4d (0303): `query-cost --seed 2026 --queries 10` for each engine:
    90 excerpts of 30 s, one at a time on one thread, the invariant
    engine's analysis and search apart, the ladder's whole search (it
    analyses on every rung); and the three scans' analysis and search
    times. Times taken while session 90's runs or other work load the
    machine are marked rough.

## The review of version 0 (step 3)

One reviewing agent, Codex `gpt-6.2-astra` at reasoning effort high,
read-only, on the uncommitted tree (no usage limit, so no second
reviewer). It read the diff, the design note, ADR 0026 and `AGENTS.md`,
and ran no binary. It found nothing in the ladder's paths, the
transform's conjugation and normalisation, frame padding, block overlap,
hash packing, the ratio's window or the units the chains read. Its ten
findings, all taken, fixed before the commit and before any registered
run:

1. `lines.rs`: a cluster of offsets was chosen by its hit count before
   its hits were filtered by their shift of pitch, so four hits with
   four different shifts could hide three that agree. Clusters are now
   compared after the filter (a test holds the reviewer's case).
2. 4a counted anchors up to a partner box before the end margin but
   divided hits by the whole interior. Anchors are now counted in the
   whole interior, as registered: the 2 s margin already holds the box.
3. 4a counted a triplet whose partner moved onto the anchor's step as a
   lost point. Points found and the order that makes a triplet are now
   counted apart (`all_points_found`, `in_order`).
4. The invariant scan passed no plays to the scorer and so reported an
   empty possible tier. Its report now has its own types and leaves the
   possible tier out, as registered for 0302.
5. `invariant-store` refused only current ladder records of library
   files. It now refuses a store holding any record that is not of
   event points, by the stored profile identifiers.
6. `event-density` accepted tiles under ±2 steps, which the picker
   cannot process. The command refuses them and the front end asserts
   it.
7. A record with a bin outside the profile's bins would spill into the
   next field of a hash or posting. The index refuses it by name
   (`IndexError::NotEventPoints`) and asserts the profile's width.
8. Two `event-survival` runs at once shared scratch file names. Each
   run has a directory of its own now.
9. The sweep's margin pooled window counts. It is now reported at each
   exact count of windows, for right answers, other recordings on
   indexed queries and detections on held-out queries.
10. 4a summed the per-render offsets. Each file's offset is kept and
    the range printed.

Also from the review: the note said one frame size for both candidates
(8,192 and 4,096 samples) and called the step a quarter of either
candidate's shortest atom (it is half of the shorter candidate's); both
corrected. An unused accessor is removed.

## After step 4a

- **12:15. Step 4a ran** (experiment 0299, commit `26812d8`; code
  `dc75176`, build `work/bin/s89-b`). Query hashes that meet their
  reference, averaged over the 15 turntable speeds: Q 103.4 36.41%, Q
  51.4 43.29% (key lock 42.07% and 43.32%). By the registered rule
  version 0 is Q 51.4 with a tile of ±11 steps. The failure line holds
  for it (event points found again 84.5-91.1%), so 4b follows.
- **12:19. The loser removed**: one profile, `Profile::VERSION_0`; Q
  stays a field of the profile. The end-to-end tests of the search keep
  a test-only profile with the longer atoms, because the synthetic
  bursts of pure tones keep few hashes with the shorter ones; the
  transform's tests follow the shorter atoms. This is a code change, so
  it gets its own short review (Codex `gpt-6.2-astra`, high) before its
  commit, and 4b to 4d run on the build made from that commit.
- **12:22. The short review** (Codex `gpt-6.2-astra`, high; no usage
  limit) of the removal: no stale use of the loser, the transform
  tests' new figures confirmed by its own calculation (-1.38 and
  -5.78 dB one and two bins off, the null at four), the covariance
  test's 3% explained by the kernels' cut (2.10% with sparse kernels,
  1.01% with full ones), no ladder file touched. Two findings, both
  taken: a test of the search on version 0's own profile at the
  unchanged speed is added, and the profile's comment and the note's
  row O2 no longer say the atoms last over a second below 110 Hz
  (0.47 s at 110 Hz now).

## After the commit of version 0

- **12:36-12:46. Steps 4b to 4d ran** on the build `work/bin/s89-c`
  (commit `1ab9596`), each with its experiment committed after its run:
  0300 (the store and index), 0301 (the sweep; the provisional
  acceptance of 11:53 was not changed after it), 0302 (the three
  development mixes, named one by one), 0303 (the cost). No code changed
  after `1ab9596`, so no fix follows a scored run. The slack went to
  0299's breakdowns and to the three mixes; no variant was run.
- **12:49. The product's output checked beside the last session's.**
  `gunfinger identify` on the Stakka mix (`--saved-index off`, JSON,
  `work/peaks` read and not written) gives byte-identical reports with
  `work/bin/s88-final` and `work/bin/s89-final`, on standard output and
  under `--save-dir`. The binaries differ, because the core now holds
  the engine's code.
- **12:53. Documents.** The roadmap gets the engine as an item under
  "Matching" and as active queue item 12; the notes' handoff orders the
  variants by 0299's table. The ranking by level relative to the band is
  fifth, not first: the two lowest octaves hold 43% of the triplets from
  31% of the event points (0299; 41% in the whole library, 0300), which
  is more than their share and not most of the triplets. The handoff
  says that at NAS scale "at least 3 hits for an asset in a window" will
  not filter chance hits.
- **13:07. Final checks** with `work/bin/s89-final` (the code of
  `1ab9596`): `regress --strict` identical on `session-78-linux` and
  `session-78-linux-nas`; `scripts/check.sh` green (888 tests);
  `docs/pair-verdicts.txt`, the NAS clusters file and the answer log at
  their start digests. The builds `s89-a`, `s89-b` and `s89-c`, the
  smoke data and the sweep renders under `work/s89/` are deleted. The
  session ends about nine hours before its time box; the slack is not
  spent on variants, as the orchestrating thread asked.

