# Session 98 brief: a denser reference for the invariant engine

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-98-checklist.md` (progress).
3. ADR 0026; the roadmap's "The invariant engine" and active queue item
   12; the design note `docs/research/2026-12-05-invariant-engine-design.md`
   (O11, O12, §8); experiments 0304, 0340, 0343, 0390-0393; the notes
   "Session 93" and "Session 96".
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 98 of Gunfinger: more true aligned hits per right answer for the invariant engine, by a denser reference. It is the third session of tonight's run of the invariant-engine work (ADR 0026).

Where the work stands (roadmap, "The invariant engine"; notes "Session 96" and "Session 97"): version 1 (`query-dense`) is the default profile since session 96; version 0 runs by `--invariant-variant v0`. Session 96 measured why the engine's bar at the NAS collection's size is thin (0391-0393): aligned chance hits are of the same order for both engines (the per-query strongest detection of a recording with no known relation: median 6-7, 99th percentile 28-32, largest 44-77 for the invariant engine; 9-10, 50-74, 64-100 for the ladder), but a right answer gathers 58-77 hits where the ladder's gathers 527-704. Its conclusion: a wider hash or a stricter first filter would not help; more true aligned hits per right answer would. A rule at NAS scale (67 hits in 3 windows, derived against detections with no known relation) failed its registration by one query on fresh seeds (0393), so the NAS-scale rule is open. The reference side still keeps version 0's quota of 20 triplets per second, a value session 89 chose and nobody has varied; the quota is applied when the index is built from the event points, so the stores serve any value.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Another session (99, the authors' software on a public dataset) runs at the same time in its own git worktree and uses the processor and memory too: your timings are indicative only, so say so wherever you print one. Leave alone its worktree, its branch, `work/s99/`, `work/s97/`, `work/datasets/` and every tmux session whose name starts with `s99-`. Two NAS-scale indexes of yours in memory at once are fine; more may not be, so queue NAS-scale runs one after another.

Time box: started about 03:00 on 2026-12-06. Aim to finish everything by about 05:30. The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress. Start long runs early and write while they run.

Environment (check each; session 96's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Master at `0de1eff` (session 96's work and session 97's merged), clean; build `work/bin/s97-final/`. Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`. `scripts/check.sh` takes 13 to 19 minutes on an idle machine.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/` (40,666 records), never rewritten. A NAS-scale index builds in about 140 s at the quota of 20. Session 96's data: `work/s96/nas` (version 1 on seeds 2026, 2031, 2032 and the three scans), `work/s96/fresh` (all three engines on seeds 2033 and 2034), `work/s96/classes.py` (the classes of other detections, by record), `work/s96/panels/`. The next fresh sweep seeds are 2035 and up. New panel files stay out of `docs/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s98-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, the roadmap's "The invariant engine", the design note (the quota, the partners, §8 "Version 1"), experiments 0304, 0340, 0343, 0390-0393, the notes "Session 93" and "Session 96".
2. Write `docs/brief-98.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-98-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0410-0419.
3. The start regressions follow docs/session-rules.md (skipped when the start build is byte-identical to `s97-final`; record the digests).

Steps:

1. The code: the reference's quota per second as a value of the profile that a run can choose (20 stays the default; the design text that names an index carries it, so that an index built under one value is never read under another). If the way the quota is applied matters at higher values (which second a triplet counts in, ties), say what you kept. With the default, every output is byte-identical. Tests. Review before the commit (below).

2. The registration, in the brief and committed before any run with another quota. The candidates: quotas of 30, 40 and 60 per second beside 20, each with `query-dense`'s query side (add or drop a value only with a reason written before the runs). What is measured for each: true hits per second and their survival under speed and damage (`event-survival`); at 262 tracks the protocol's counts under the candidate's own rule derived by 0304's procedure (`scripts/invariant-protocol.sh`); at NAS scale on the seeds already seen (2026, 2031-2034) the weakest right answer, the strongest detection with no known relation and of a related recording (session 96's classes, unchanged), both margins; and the costs: postings per second of audio, index bytes at both sizes, postings read per query-second, search time (indicative). The criterion, with numbers, for a candidate to be recommended over 20: at least what it must gain at NAS scale in the margin against detections with no known relation, what it may not lose at 262 tracks (right answers, wrong answers, related versions named), and the cost it may not exceed. Say also what result would show that density is not the lever 0392 says it is.

3. The runs, in this order, each candidate once: the screening; the protocol at 262 tracks; NAS scale on the seen seeds. Then the choice by the criterion as written.

4. One confirmation on fresh data, registered before it runs: for the chosen candidate (or, if none meets the criterion, for the best by the margin, labelled as such), a NAS-scale rule derived by 0391's procedure from the seen seeds, and on fresh sweep seeds 2035 and 2036 at NAS scale the same bars 0393 used (no confident detection with no known relation; at least version 1's right answers under its own rule on the same queries, none lost; every confident related detection named beside the ladder's hits), with the ladder and version 1 on the same queries. Do not adjust anything after the fresh runs.

5. The outcome. A candidate that meets the criterion and the confirmation stays as an opt-in value, recommended, with what adopting it as the default would need (it changes the index, not the stores); the default does not change tonight. Candidates that fail are reported with their numbers; the option itself stays if any value is worth keeping, and leaves the tree (reviewed) if none is.

6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration; the screening and the 262-track protocol; NAS scale with the costs; the confirmation and the outcome.

7. Documents and wrap-up: the roadmap's "The invariant engine" item and active queue item 12; the design note; `AGENTS.md` if the module map changes; a "Session 98" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s98-final/`), each under the `flock`; the default profile's reports identical to session 96's apart from timings; `docs/pair-verdicts.txt` and the stores unchanged; `git status` clean. Commit. Your final message: the table of candidates (gains and costs), each bar with its number and whether it held, every confident detection of another recording on the fresh seeds by name, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-98.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in how the quota is applied, for any way an index built under one quota could be read under another, for any path by which the ladder's, version 0's or the default's output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 stay reproducible by name; the default profile and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s98-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Scratch data goes under `work/s98/`; delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## The state at the start

- Master at `0de1eff`, clean apart from the untracked log the standing
  rules name. Build `work/bin/s97-final/`. Baselines `session-78-linux`
  and `session-78-linux-nas`.
- The invariant engine's default is version 1 (`Profile::VERSION_1`:
  version 0's event points and reference, a query that hashes every
  triplet it forms), under `INVARIANT_RULE` (50 hits in 3 windows,
  possible 45; 0343, 0390). Version 0 runs by `--invariant-variant v0`
  under `INVARIANT_RULE_VERSION_0` (40, 35).
- The reference's quota is a constant, `hash::FINGERPRINTS_PER_SECOND`
  (20), applied by `hash::within_quota` per whole second of anchor time
  (the anchor's step over 125, truncated), ranked by the sum of the
  three levels converted to linear energy, the earlier of equals kept.
  `Design::id()` writes it as `quota=20/s`. A query of version 0 applies
  the same quota; version 1's query applies none.
- The invariant index lives only in memory: every command builds it
  from the store's event points with a profile. `invariant::scale::build`
  (`invariant-nas`) builds with `invariant::PROFILE` (version 0's design)
  whatever `--invariant-variant` names; with every design so far that
  gave the same postings, since no design changed the reference. A
  reference quota changes that, so step 1 must make the NAS index
  follow the chosen profile.
- Version 1 at 262 tracks forms about 50 triplets per second of audio
  (0340: 50.3 query hashes per second without the quota), so a quota of
  60 keeps nearly every triplet and 40 about four in five; the screening
  measures the reference's postings per second for each value.
- Data already seen at NAS scale: version 1 on seeds 2026, 2031, 2032 and
  the three scans (`work/s96/nas`), and on seeds 2033, 2034
  (`work/s96/fresh`); the ladder and version 0 on the same queries
  (`work/s96/seen.json`, `fresh.json` name every report).
- Machine: session 99 runs beside this one; every time printed in this
  session is indicative only.

## Plan with times (soft end 05:30)

| Time | Work |
|---|---|
| 03:00-03:15 | Reading, this brief, checklist, `CLAUDE.md`; commit. Start build of master, compared with `s97-final` |
| 03:15-03:45 | Step 1's code and tests: the quota a value of the design, carried in its text and in the index; the NAS index built under the chosen profile; names `quota-30`, `quota-40`, `quota-60` |
| 03:45-04:00 | Review (Codex) in the background; meanwhile step 2's registration; fixes; commit the code, then the registration |
| 04:00 | Final checks started on the committed code (`check.sh`, both `regress --strict` under the lock), since no later code is planned; the screening (`event-survival`) |
| 04:10-05:00 | The 262-track protocol for the candidates, concurrently |
| 05:00-05:30 | NAS scale on the seen seeds, one index at a time per candidate |
| 05:30-06:00 | The choice; the confirmation's runs on seeds 2035 and 2036 |
| 06:00-06:20 | Experiments, documents, numbers check, final commit |

The plan overruns the soft end; the cuts are registered in step 2
(below) before any run.

## Decisions

- **D1 (02:55): start regressions run.** The start build (master
  `0de1eff`, toolchain 1.98.0, `work/bin/s98-start/`) is not
  byte-identical to `s97-final`, which was built in session 97's
  worktree: `gunfinger` `b2199f06f606...` (equal to `s96-final`'s)
  against `69a1bdce66eb...`, `gunfinger-eval` `df46bf86443d...` against
  `5f2e27d383a7...` (`work/s98/start-binaries.txt`). So both start
  regressions run with `s98-start` under the lock
  (`work/s98/start-regress.sh`, logs `work/s98/logs/start-regress-*.log`).
  Store listings and `docs/pair-verdicts.txt` digested in
  `work/s98/digests-start.txt`.

- **D2 (03:15): step 1's code.** `hash::Design` gains `quota` (the
  fingerprints the reference keeps per whole second of anchor time; a
  query too under `query_quota`); versions 0 and 1 keep
  `FINGERPRINTS_PER_SECOND` (20). `Design::id()` writes the value in
  place of the constant (`quota=20/s` unchanged for both versions), so
  every report's design text and an invariant `mixes` report's recorded
  profile carry it. The index lives only in memory, so "never read under
  another value" is a check in the code: `invariant::Index` records the
  quota it was built under (`Index::quota`), and `invariant::search_with`
  and `invariant::census` panic when the profile's quota differs.
  `invariant-nas` built its index with `invariant::PROFILE` (version 0's
  design) whatever profile was chosen; it now builds with
  `variant::profile()`, which for versions 0 and 1 gives the same
  postings as before. The harness names the value `quota-N` (`N` a whole
  number from 1, no sign or leading zero, so that one value has one
  report directory), combined as `query-dense+quota-40`; such a design
  is not version 1's, so without `--invariant-rule` it runs under
  version 0's rule, as every variant of brief 93 did, and the protocol
  script derives its own rule.
  How the quota is applied is kept as version 0's: per whole second of
  anchor time (the anchor's step over 125, truncated), the triplets
  ranked by the sum of their three linear energies, the earlier of
  equals kept, and kept in anchor order. At higher values these choices
  matter less, not more: a second with no more candidates than the
  quota keeps all of them, so a larger quota only adds triplets (tested),
  and ties and the second's boundary decide only which of a crowded
  second's triplets are dropped. About 50 triplets form per second, so a
  quota of 60 drops triplets only in crowded seconds.

- **D3 (03:10): the review of step 1** (Codex `gpt-6.2-sol`, high, child
  thread "Review: session 98 step 1 (quota)"). It found no defect in how
  the quota is applied and no path that changes the ladder's, version
  0's or the default's output. Five findings: (1) defect, taken:
  `invariant_protocol.py --check-profile` ignored the quota, so a report
  of another quota could pass; `label_matches` now compares the
  label's `quota=N/s` with the profile's (20 where the label has no
  design text), tested. (2) risk, answered: a second `event-survival
  --variants` run in one work directory overwrites the first's report,
  and `robust`, `shared` and the cost reports name their profile by
  directory only, as every variant's have since brief 93; this
  session runs each screening in a work directory of its own and copies
  no report out of its directory without its name. (3) risk, answered:
  the core's check compares the index with the profile passed, not with
  the profile the fingerprints were made with; every caller makes both
  from one profile, and the documented contract ("the index and the
  fingerprints must come from `profile`") stands. (4) taken: a test of
  the second's boundary (steps 124 and 125), of equal energies and of
  the query side at a quota of 1, capped and dense. (5) taken: a comment
  removed.
