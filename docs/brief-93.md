# Session 93 brief: the first registered variants of the invariant engine's fingerprint

Written on 2026-12-05, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-93-checklist.md` (progress).
3. ADR 0026, the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, experiments
   0299-0309, 0320, 0321 and the notes' "Session 89" and "Session 91".
4. Never open the source code of a fingerprinting implementation, and
   never read anything under `work/panako/`.
5. `work/s93/logs/queue.log` (what ran and what is running) and the
   section "Running now" at the end of this file.

## The prompt (verbatim)

> Start session 93 of Gunfinger: the first registered variants of the invariant engine's fingerprint, and a recommendation for its version 1. Session 89 built version 0 from the papers (ADR 0026; the design note `docs/research/2026-12-05-invariant-engine-design.md`; experiments 0299-0303), and its experiment 0299 counted, without a search, where version 0's hashes are lost: the three magnitude bits most often, then frequency read to the whole bin (the band, the intervals and their order, worst at speeds that shift the spectrum by half a bin), then the choice of partners and the quota. Session 91 (experiments 0304-0309, 0320, 0321; notes "Session 91") registered an acceptance rule (confident at 40 hits on one chain in 3 windows) and ran version 0 through the 262-track protocol beside the ladder: no confident wrong answer on an unrelated recording, about 96% of the ladder's confident answers on the panels with exact truth (4,950 against 5,170), and three weaknesses: brief plays (their hits fall in 2 windows), audio that has lost its low octaves (high-pass at 1 kHz 21 against the ladder's 80, broadcast processing 31 against 66), and related versions (with the played file not indexed, 149 of 419 shared-panel queries name a related version, against the ladder's 105). This session measures variants against those losses, each registered before its scored run, and ends with the combination it recommends as version 1. It does not change the default: version 0 stays the default profile today, because session 92 is measuring version 0 at NAS scale.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; default jobs (32).
>
> Time box: started about 16:00 on 2026-12-05. Aim to finish everything by about 21:15. The deadline is soft: plan against it, scale steps down to fit and record what you cut, but do not abandon a run or a step in progress to meet it.
>
> State of master (`d175434`): it holds session 91's work, session 90's merged branch (the authors' Java software tuned as an outside benchmark, experiments 0310-0313) and session 92's branch as of its merge of master (the scale path: `invariant-nas`, a batched index build, the search by windows on threads, two opt-in changes to the search). That merge was verified by session 92 in its worktree (the 262-track invariant reports identical to `s91-final`'s, both ladder regressions identical), but `scripts/check.sh` has not run on master since. Your start checks are therefore real, not a formality.
>
> Other work on the machine:
> - Session 92 (branch `s92-nas-scale`, in its own worktree) continues: the invariant store of the NAS collection is building on every thread at `nice -n 10` until about 17:20, then its NAS-scale runs follow, until about 21:00. Your runs will be slower: report no time as a measurement. It writes `work/s92/`, `work/invariant/peaks-nas/` and `work/bin/s92-*` in this checkout; never touch them. It owns the search and the scale path (`crates/gunfinger-core/src/invariant.rs`, `invariant/lines.rs`, the harness's `invariant/scale.rs` and `commands/invariant_scale.rs`): do not change those files. Yours are `invariant/hash.rs`, `invariant/events.rs`, `invariant/profile.rs` and `invariant/transform.rs`; change `invariant/index.rs` only where a variant's hash layout requires it, as little as possible, since session 92 changed it too and its later commits are merged after you.
> - `regress` writes into the reports directory it compares, so two sessions must not run it at once: run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`.
> - tmux: a tmux server runs in a systemd user unit of its own (`gunfinger-tmux.service`) with a session named `keepalive`. Earlier today a session's stop took down the tmux server it had started and every session's runs with it. `tmux new-session -d -s s93-...` joins the standing server. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name. Check `tmux ls` shows `keepalive` before you start a run.
> - The account's usage limit can pause you for a while (it did once today, for about 25 minutes), and the Codex reviewer hit its own limit twice this afternoon. Before each long wait, write into the brief what is running and where its log is, so that a resumed session can pick it up.
> - Never read anything under `work/panako/` (source code the engine's sessions must not see); leave `work/s90/` and `work/datasets/` alone.
>
> Environment (check each; the handoffs of "Session 89" and "Session 91" in docs/session-notes.md have the commands):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Builds `work/bin/s91-final/` (master before the merges) and `s89-final`. Baselines `session-78-linux` and `session-78-linux-nas`; `regress --strict` fails on any difference. `scripts/check.sh` takes 13 to 28 minutes depending on load and has one load-sensitive test (`decode::watch`): rerun it before suspecting a change.
> - The invariant store of the library: `work/invariant/peaks-262/` (265 records, version 0's event points). The hash is derived from the stored event points, so a variant that changes only partners, quota, hash fields or lookup needs no new store; a variant that changes the event points needs a store of its own under `work/s93/`. The ladder's stores are never written.
> - Session 91's panel runs, their scratch work directory layout and their scripts are in `work/s91/` and its handoff. Run every measurement in a scratch work directory under `work/s93/`, never in the reports directory `regress` compares.
>
> First:
> 1. Read CLAUDE.md and follow its reading list (item 16 for the invariant engine; ADR 0026, 0004, 0013; the design note, above all its sections 2 to 4; experiments 0299-0309, 0320 and 0321; `docs/calibration.md`'s section on the invariant engine's rule; the notes "Session 89" and "Session 91"; `docs/brief-92.md` for what the scale path added). Read the core's `invariant/` and `invariant.rs`, and the harness's `event-survival`, the margin report and the commands session 91 put `--engine invariant` on.
> 2. Write `docs/brief-93.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-93-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0340-0359 (0330-0339 are session 92's).
> 3. Start checks on master as merged: build `work/bin/s93-start`; `scripts/check.sh`; `regress --strict` on both baselines under the `flock`; and version 0's 262-track sweep of seed 2026 and one scan, identical to session 91's reports. If anything differs or fails, find out why and fix it before step 1 (a fix to code is reviewed before it is committed, as below), and say so in your final message.
>
> Steps:
>
> 1. One command for the protocol. Session 91 ran its panels by hand. Write a harness command or a script under `scripts/` that runs the invariant engine's panel set for a named profile in one scratch directory and writes one table beside version 0's and the ladder's: the calibration set (sweep seed 2026, the Stakka scan and its leave-outs) with the rule derived from it by experiment 0304's procedure, applied without judgment; sweep seeds 2027-2029; the half-bin speeds; key lock; `robust` by condition; generated mixes of seed 2026; the scans of `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`; the shared panels' development halves with the played file indexed and left out. Check it by reproducing session 91's numbers for version 0. Every later session that measures a variant will use it, so make it resumable and make its table name the profile, the rule and the build.
>
> 2. Screening without a search. Extend `event-survival` (0299) so that it reports the same stage table under a few damaging conditions as well as under speed: at least high-pass at 1 kHz, the broadcast processing and an equal-level blend with another track, as `robust` makes them, since two of session 91's three weaknesses are losses of that kind and 0299 measured clean audio only. One number to compare variants by: true hits per second of query (hashes meeting their reference at the true alignment), per condition, with the count of postings per second of reference beside it, because a variant that only stores more must not look better than it is.
>
> 3. The variants, each registered in the brief and committed before its screening run, with what it is expected to gain, where, and what would count as failing. Each is an opt-in value of the profile or of the hash's design, with version 0 unchanged and its reports identical when no variant is chosen. In this order, which follows the losses session 91 and 0299 measured:
>    a. The magnitude bits: removed, and reduced to the one comparison that 0299's table shows steadiest. Expected: more hashes meet under every condition, at the price of a less specific hash (report the buckets in use and the postings a lookup reads, as 0300 does).
>    b. The low octaves: a quota per octave or per band, and partners ranked by level relative to their band, for audio that has lost its low end. Expected: high-pass and broadcast keep more; clean audio loses little.
>    c. Frequency finer than a bin: neighbouring values of the frequency fields looked up too (no new store), and event points refined below a bin with the differences quantised after subtraction (a store of its own). Expected: the half-bin speeds rise towards the whole-bin ones.
>    d. Partners and density: three partners per anchor; the query denser than the reference (no quota on the query side). Expected: more true hits per second, most under damage.
>    Take them one at a time against version 0 in the screening, then the combination of those that pass. Stop adding variants when the time left is needed for step 4: a variant not reached is listed as next, not rushed.
>
> 4. The protocol for what passed the screening, with step 1's command: each passing variant alone if time allows, and the combination in any case. For each, the rule is derived again by 0304's procedure on the calibration set, since hit counts change, and the table is read against version 0's and the ladder's. Report per panel, and three things above all: confident right answers on the panels with exact truth (version 0: 4,950; the ladder: 5,170); any confident wrong answer on an unrelated recording (version 0: none); and the shared panels' queries naming a related version with the played file left out (version 0: 149 of 419; the ladder: 105), since a variant that raises every count raises related versions too.
>
> 5. The recommendation, as an experiment and in the handoff: which combination should become version 1, by a criterion you register before step 4's runs (for example: more confident right answers than version 0 on the panels with exact truth, no confident wrong answer on an unrelated recording, and no more shared-panel queries naming a related version than version 0). If nothing meets it, say so; that is a result. Variants that lost are deleted from the tree at the end (the house rule; their results stay in the experiments); the recommended ones stay as opt-in values. Do not change the default profile, `Profile::VERSION_0` or the registered rule's values for version 0: adopting version 1 is a later step, after session 92's branch is merged, and it would need the NAS store's event points to remain valid or be rebuilt, so say plainly whether the recommended combination changes the event points.
>
> 6. The brief plays (session 91's first weakness) belong to the acceptance rule's window condition and to the search, not to the fingerprint, so they are not this session's to change. But from your saved reports, count for the handoff how many of the plays and queries that only the ladder finds would be confident under a condition on supported time (for example 15 s) in place of 3 windows, with the wrong answers that would come with it, as experiments 0136-0142 did for the ladder. A count, not a change.
>
> 7. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings or relation families it rests on. Documents: the roadmap's "The invariant engine" item and active queue item 12; the design note's list of candidate variants, marked with what was measured; `AGENTS.md`'s module map for new modules and the protocol command.
>
> 8. Wrap-up: a "Session 93" section at the end of `docs/session-notes.md` with its index line and a handoff (the build, how to run the protocol command and the screening, the recommended combination and whether it needs a new store, what was not reached); a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; `regress --strict session-78-linux` and `regress --strict session-78-linux-nas` identical with the final build (`work/bin/s93-final/`), each under the `flock`; version 0's invariant reports identical to the start's; `docs/pair-verdicts.txt` unchanged; `git status` clean. Commit. Your final message: the start checks' outcome, each variant's screening and protocol numbers beside version 0's and the ladder's, the recommendation and its criterion, and what you would measure next.
>
> The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-93.md`, ADR 0026, the design note and `AGENTS.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the hash's fields and their packing, in the lookup, and in the screening's counting; for any path by which version 0's reports or the ladder's output could change; and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes; try Codex again at the next review. The order is code, review, fixes, commit, then the scored runs. Commits of documents only need no review; a last review of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well ("The invariant engine" among its sections: engine code from the papers only, never the source code of any fingerprinting implementation); where it and this list differ, this list wins for this session.
> - No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - The ladder engine's behaviour does not change: no threshold, parameter, rule, default or output change.
> - No new crates, no SIMD, no `unsafe`.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Give tmux sessions names that are not prefixes of each other, and start them with `s93-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The validation halves of the panels stay unsearched. The NAS is read, never written. Name every development set explicitly.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change. List questions for listening instead.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (session 92's, and a `systemd-inhibit` the user may run).
> - Scratch data goes under `work/s93/`; delete renders and builds you no longer need.
> - Commit after each step that changes tracked files.

## State at the start (16:00)

- Master at `d175434`, `git status` clean. FFmpeg 9.0.2.
- `work/bin/s93-start/` built from `d175434`: `gunfinger` `b1c4d7cfdc92...`,
  `gunfinger-eval` `d2a76e9fcbca...`. Not byte-identical to
  `s91-final` (session 92's merge changed the core and the harness), so
  the start regressions run (`work/s93/start-regress.sh`, logs
  `work/s93/logs/start-*.log`).
- Session 92's tmux sessions `s92-store2`, `s92-v0b`, `s92-changesb` were
  running at the start; `keepalive` was up.
- Version 0's reports to compare against: `work/s91/cal/reports/engine-invariant/`
  (sweep 2026, the Stakka scan and its leave-outs) and
  `work/s91/w/reports/engine-invariant/` (the other panels); the ladder's
  in `work/s91/w/reports/` and the regress directory `work/reports/`.

## The plan (times are targets)

| Time | Work |
|---|---|
| 16:00-16:40 | reading; this brief and the checklist; start checks launched (check.sh, both regressions, version 0's sweep 2026 and the Nocny and Stakka scans) |
| 16:40-18:00 | code, one review for steps 1-3 together: the variant switch (`--invariant-variant`), the variants' values in the hash's design, the screening's damage conditions and counts, the protocol script |
| 18:00-18:20 | review fixes, commit; registrations of the variants committed |
| 18:20-18:40 | screening (step 2's runs; each variant beside version 0 on the same renders); experiment 0340 |
| 18:40-20:30 | the protocol (step 1's script) for version 0 (reproduction), the passing variants and their combination, in parallel scratch directories with one total worker budget |
| 20:30-21:15 | experiments, the recommendation, the supported-time count (step 6), documents, final checks, wrap-up |

## Decisions

- **D1. One review for the code of steps 1-3.** The variants' values, the
  variant switch and the screening's extension touch the same files
  (`hash.rs`, the harness's `invariant.rs` and `survival.rs`), and two
  review rounds would cost an hour of a five-hour session. The code of
  steps 1-3 is written first and reviewed once before any of it is
  committed; registrations follow in a commit of documents before the
  screening's run. The order (code, review, fixes, commit, then scored
  runs) is kept.
- **D2. The second half of variant c (event points refined below a bin,
  a store of its own) is not attempted** unless the time left after the
  first protocol runs allows it: it changes the event points, the record
  format's use and the posting, and needs a store, a review of its own
  and the NAS store rebuilt for any adoption. It is listed as next.
- **D3. Start checks (16:20).** `regress --strict session-78-linux` and
  `session-78-linux-nas` with `s93-start`, each under the lock: every
  report equal to its baseline's apart from timing
  (`work/s93/logs/start-regress-*.log`). Version 0's sweep 2026 and the
  Stakka and Nocny scans in `work/s93/start`: the Nocny scan is
  identical to session 91's (`work/s91/w`) apart from timings; the sweep
  and the Stakka scan differ from `work/s91/cal`'s only in the rule's
  text and the confident flags it sets, because session 91's calibration
  reports were made under the provisional rule (12 hits) before the
  registered one (40) existed; hits and windows are identical
  (`work/s93/same_reports.py`). `scripts/check.sh` compiled master at
  16:01, before this session's first edit (16:10).
- **D4. How a variant is chosen and measured.** The hash's design is a
  value of `Profile` (`hash::Design`), outside `Profile::id()`, so
  version 0's store serves every variant of steps 3a, 3b, 3c (first
  half) and 3d. The harness's global `--invariant-variant NAMES`
  (names joined by `+`; `invariant/variant.rs`) chooses one for the
  process; reports go to `reports/engine-invariant/variant-NAMES/`, so
  version 0's paths and reports do not change. The scale path
  (`invariant-nas`) refuses it. `invariant.rs` and `lines.rs` are not
  changed: the query's fingerprints and the lookup reach the design
  through the profile and `Index::near`. In `index.rs` the builder calls
  `reference_triplets` (the query side may differ under `query-dense`),
  and `near` returns the runs of up to 8 buckets (`Near`), because a
  neighbour lookup reads several; with version 0 it reads one, as
  before.
- **D5. A variant's rule.** Hit counts move with the hash, so each
  variant's rule is derived again from the calibration set by 0304's
  procedure (D8 of brief 91), applied by `scripts/invariant-protocol.sh`
  without judgment, and the panels run under it through the harness's
  `--invariant-rule HITS,POSSIBLE` (`confidence::choose_invariant_rule`,
  a process-wide choice that nothing in the product makes;
  `INVARIANT_RULE` itself is unchanged). The possible tier is set 5
  hits below the confident rule (version 0's width), since 0304 set it
  by judging which false candidates are documented relations, which a
  script cannot; the headline numbers use the confident rule only.
- **D6. The screening's damages** (step 2) are made as `robust` makes
  them: high-pass at 1 kHz and the broadcast processing as filters in
  the render, then `limited`; the blend mixes the next excerpt drawn at
  the same playback at the same RMS level (`robust`'s `mixed` at 0 dB),
  then `limited`; each at `robust`'s turntable speeds 0.95 and 1.03.
  Undamaged renders are made as before. `robust`'s high-pass and
  broadcast strings, `mixed` and its two speeds became `pub(crate)`
  without change.
- **D7. The review of the code of steps 1-3** (Codex `gpt-6.2-sol`,
  high; commit `d6db928`). Seven findings, all taken: (1) a calibration
  query with no right detection made the derived rule 0 hits; it is now
  reported, and the rule stays twice the strongest false candidate;
  (2) a resumed protocol could mix profiles, builds and rules; the
  directory now records each and refuses another, and the calibration
  runs in a report directory of its own (`WORK/cal`) so that `calibrate`
  reads only its four reports; (3) the table counted a held-out wrong
  answer twice; wrong detections and held-out queries are now apart, and
  the headline sums the reports' own wrong counts; (4) the script's
  scratch-path check let `work` itself through, and a failed copy did
  not stop the setup; both fixed, and the script is executable; (5) the
  screening's stage counts compare fields, so a twin a neighbour lookup
  recovers counted as lost: a count of kept twins whose lookup finds
  their reference posting (`kept_and_met`) is beside them, and the blend
  needs 2 files or more; (6) plain `event-survival` and `invariant-stats`
  changed version 0's reports: damages now render only with `--variants`
  and the query-side lookup cost is reported only with a variant chosen
  (`--invariant-variant v0` names version 0's design for it); (7) the
  set-aside limit reads only a lookup's own bucket: documented, and no
  variant is measured with a bucket limit. Two style points (a doc
  comment's place in `robust.rs`, unused names in the table script)
  fixed. Build `work/bin/s93-a/` (`gunfinger-eval` `fa68e330dea8...`).

## Registrations (step 3), before any screening result

- **R0. The screening** (`gunfinger-eval --work work/s93/screen
  event-survival --seed 2026 --files 24 --variants v0,<each variant>`,
  every variant beside version 0 on the same renders: 24 recordings,
  30 s lossless excerpts, the 15 turntable speeds, the 9 key-locked
  tempos and the three damages at 0.95 and 1.03). The measure is true
  hits per second of query (query hashes meeting their reference at the
  true alignment), averaged within six groups of conditions: whole-bin
  turntable speeds (the sweep's 9), half-bin speeds (6), key lock (9),
  high-pass at 1 kHz, broadcast, the equal-level blend (2 each). Beside
  it: postings per second of reference, and from `invariant-stats` on
  the library the postings a lookup reads when the library's own
  fingerprints are formed and kept as a query's (version 0: about 56).
- **R1. A variant passes the screening** when all four hold: (1) its
  hits per second rise by at least 5% over version 0's in the group or
  groups it targets (below); (2) they fall by no more than 5% in the
  whole-bin turntable group; (3) its postings per second of reference
  stay within 5% of version 0's; (4) a lookup reads at most 3 times
  version 0's postings. A variant that fails is reported as failed and
  goes no further; its code leaves the tree at the end.
- **3a. The magnitude bits.** `magnitude-none`: the three comparisons
  removed. Target: every group (the mean of the six). Expected: more
  hashes meet everywhere (0299: the magnitude order differs in 10.6% of
  turntable twins, 13.4% under key lock), a lookup reads more postings
  (up to the 8 times of a field that never varies; likely 2-4 times,
  since two of the eight order values cannot occur). Failing: R1.
  `magnitude-only-XY`: the single comparison that the screening's own
  version 0 rows show differing least often over all undamaged
  conditions pooled (turntable and key lock), chosen from the v0 run's
  per-bit counts before any variant's numbers are read, and screened in
  a second run with the same seed and files. Same target and bar.
- **3b. The low octaves.** `quota-octave`: 4 of the 20 fingerprints per
  second per octave of the anchor. `rank-octave`: partners and the
  quota's energy by level against the mean of the octave's event points
  within 1 s. Target: high-pass and broadcast (the mean of the two).
  Expected: both keep more where the low octaves are cut; clean audio
  loses little. Failing: R1.
- **3c. Finer frequency, first half.** `neighbours-intervals`: an
  interval at a class edge also reads the next class.
  `neighbours-band`: those, and an anchor within 9 bins of a band edge
  also reads the next band. Target: the half-bin group for the first;
  the half-bin and whole-bin turntable groups (mean) for the second, as
  the band moves under a speed of several bins. Expected: half-bin
  speeds rise towards whole-bin ones, at the price of 1.5-3 times the
  postings read. Failing: R1. The second half (event points refined
  below a bin, a store of its own) is not attempted (D2).
- **3d. Partners and density.** `partners-3`: three partners, every
  pair a triplet, the same quota. Target: the three damage groups
  (mean). `query-dense`: no quota on the query side. Target: every group
  (mean); its lookups per second of query rise with its fingerprints
  (reported beside it), and R1 (4) reads postings per lookup. Expected:
  more true hits per second, most under damage. Failing: R1.
- **The combination.** Every variant that passes, together (where two
  set one value, the one with the larger gain in its target), screened
  once more against version 0 in the same way, then run through the
  protocol (step 4) whatever its screening shows. If none passes, the
  combination is empty and step 4 reports version 0's reproduction
  alone, with the variant of largest mean gain run as a check if time
  allows.
- **R2. The criterion for version 1 (step 5), before step 4's runs.** A
  profile is recommended as version 1 when, under its own rule derived
  by the protocol (D5), all three hold against version 0's protocol run
  of this session (`work/s93/p-v0`, expected to reproduce session 91's
  4,950, none and 149): (1) more confident right answers on the panels
  with exact truth (the sweeps of seeds 2026-2029, the half-bin speeds,
  key lock, `robust`, the generated mixes' plays and the three scans);
  (2) no confident wrong answer on an unrelated recording on those
  panels; (3) no more shared-panel queries naming a related version
  confidently with the played file left out (both panels' development
  halves). Of several that meet it, the one with the most confident
  right answers; at equal counts, the fewer related versions. If none
  meets it, version 0 stays the recommendation, and that is the result.

- **R3. The single magnitude comparison (16:42, from version 0's rows of
  the first screening only).** Of version 0's undamaged twins (234,508,
  turntable and key lock pooled), `m3 > m2` differs in 8.32%, `m3 > m1`
  in 2.67%, `m1 > m2` in 2.09%. The steadiest is `m1 > m2`:
  `magnitude-only-12` is screened in a second run with the same seed and
  files (`--variants v0,magnitude-only-12`), under 3a's target and R1.
- **D8. A run stopped by an edit (16:41).** `scripts/invariant-protocol.sh`
  was rewritten (the setup's copies, D7's follow-up: `set -e` is
  ignored on the left of `||`, so a failed copy did not stop it; seed
  2029's render cache does not exist, and the sweep makes it) while
  `sh` was reading it for `work/s93/p-v0`; that run ended with exit 1
  after its fourth step. It was started again at 16:42 and skipped the
  four finished steps (resumable by design). No measurement is affected.
  The rewrite is reviewed with the next code.
- **D9. The screening's outcome (16:45; `work/s93/screen`, R1).** Pass:
  `magnitude-none`, `neighbours-intervals`, `neighbours-band`,
  `query-dense`. Fail: `quota-octave` (bars 1 and 2), `rank-octave`
  (1 and 2), `partners-3` (1). `magnitude-only-12` runs at 16:42
  (`work/s93/screen2`). The passing variants' protocol runs start at
  16:45, three at a time at 8 threads each beside version 0's at 12
  (`work/s93/p-<name>`, tmux `s93-p-<name>`, logs
  `work/s93/logs/p-<name>.log`); `neighbours-intervals` and the
  combination follow.

- **D10. The combination (16:47).** `magnitude-only-12` passes (+17.4%,
  below `magnitude-none`'s +20.6%), and `neighbours-band` (+23.9%) beats
  `neighbours-intervals` (+22.4%) for the same value, so the combination
  is `magnitude-none+neighbours-band+query-dense`. Its screening
  (`work/s93/screen3`) fails R1 (4): a lookup reads 218.8 postings, 3.9
  times version 0's. As registered, it runs the protocol anyway
  (`work/s93/p-combination`, started 16:47), as does
  `neighbours-intervals` (6 threads). `magnitude-only-12` waits for a
  free slot. Experiment 0340.

- **D11. A check outside the registration (18:00).** The registered
  combination holds `magnitude-none`, whose protocol (0343) names 166
  related versions against version 0's 149 and so fails R2 (3), while
  `neighbours-band` (141) and `query-dense` (147) meet R2. Their pair,
  `neighbours-band+query-dense`, was not registered before these data
  were read, and no fresh panel exists for it (the validation halves stay
  unsearched), so it runs the protocol as a labelled check
  (`work/s93/p-check-band-dense`) that informs the next step and cannot
  be recommended in this session.

- **D12. The losing variants leave the tree (18:20).** After 0344,
  `magnitude-none`, `magnitude-only-*`, `neighbours-intervals`,
  `quota-octave`, `rank-octave` and `partners-3` are removed from the
  code; their results stay in 0340 and 0343, reproducible from commit
  `3a53312`. `neighbours-band` and `query-dense` stay as opt-in values,
  so that adoption and the check of D11 can be repeated. Version 0's code
  paths return to `d175434`'s.

- **D13. The final check of the experiments' numbers (19:00; Codex
  `gpt-6.2-sol`, high).** No mismatch in 0341 or 0345, and the
  recommendation stands. Corrected: 0342's upper bound (174 with the 55
  `robust` queries neither engine finds, not 119), its plays' range
  (22.0-37.5 s) and names, its sweep note (10 right detections of
  confident queries have 40 hits in 2 windows), and its measure, named
  a minimum span (0136's variant A), since the reports do not save
  supported time; 0343's combination at a common 40 (5,264, not 5,263:
  `common_rule.py` read only a play's best detection) and its claim
  about chance hits (the calibration shows false candidates gaining
  hits, not why); 0340's count of passing variants (five) and two
  ranges; two denominators labelled (0342, 0344).

## Running now

- 18:20: `work/s93/p-check-band-dense` (D11; `scripts/invariant-protocol.sh
  neighbours-band+query-dense work/s93/p-check-band-dense work/bin/s93-a 12`,
  tmux `s93-p-check`, log `work/s93/logs/p-check-band-dense.log`), at the
  shared panels; and the review of D12's code and the protocol script's
  setup rewrite (Codex).
- 18:26: the final checks (`work/s93/final.sh`, tmux `s93-final`, logs
  `work/s93/logs/final-*.log`): both regressions with `work/bin/s93-final`
  (code of `7993740`, toolchain 1.98.0) under the shared lock, version 0's
  sweep 2026 and two scans in `work/s93/final`, then `scripts/check.sh`.
