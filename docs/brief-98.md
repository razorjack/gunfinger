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

- **D4 (03:12): start regressions identical.** `regress
  session-78-linux --strict` (1:08) and `regress session-78-linux-nas
  --strict` (5:15) with `s98-start`, each under the lock: every report
  equal to its baseline's apart from timing.

## The registration (step 2; committed before any run with another quota)

Written at 03:20, before any run with a quota other than 20. Version 1's
numbers below are from session 96's reports, already seen, recomputed by
`work/s98/margins.py` (session 96's classes, `work/s96/classes.py`,
imported unchanged).

**R0. Candidates and what each run measures.** Quotas of 30, 40 and 60
fingerprints per second of anchor time in the reference, each with
version 1's query side: `--invariant-variant query-dense+quota-N`.
Version 1 (quota 20) is the baseline; its runs are session 96's (the
protocol `work/s96/p-v1`; NAS scale `work/s96/nas`, `work/s96/fresh`),
since the default's code path is unchanged (the final checks compare
its reports with session 96's).

1. *Screening*: `event-survival --seed 2026 --files 24 --variants
   query-dense,query-dense+quota-30,query-dense+quota-40,query-dense+quota-60`
   (0340's draw, speeds and damages; version 0 beside, as the command
   does) in `work/s98/screen`: true hits per second of query by group,
   and the survival shares. `invariant-stats --invariant-variant NAME`
   for each in `work/s98/stats-NAME`: postings per second of audio,
   index bytes at 262 tracks, the postings a query's lookup reads.
2. *262 tracks*: `scripts/invariant-protocol.sh query-dense+quota-N
   work/s98/p-quota-N work/bin/s98-b JOBS`: the rule from the
   candidate's own calibration set by 0304's procedure, then every panel
   under it; right, wrong and related as 0343 counts them.
3. *NAS scale* (`invariant-nas`, the candidate's index built under its
   quota, `--invariant-rule 50,45` so that the reports' flags use
   version 1's rule; the margins below do not read the flags) on the seen
   sweep seeds 2026, 2031, 2032, 2033, 2034 (panels `work/s96/panels/`),
   then `invariant-nas stats`, then the scans of
   `stakka-skynet-knowledge`, `razorjack-2003-03-29` and
   `nocny-trans-vertical-2002-08-23`, in `work/s98/nas`. Per run, by
   `margins.py`: the weakest right answer (per indexed sweep query the
   strongest right detection in 3 windows or more, whatever the rule;
   the weakest over queries; queries without one are misses; scans per
   referenced track), the strongest class (ii) and class (iii) detection
   (session 96's classes, any windows), both margins (weakest right over
   each), the null. Costs: postings per second of audio and index bytes
   (`stats`), postings read per query-second (the census: fingerprints
   per second times postings per lookup), search seconds per query
   (indicative only: session 99 shares the machine).

Version 1 at NAS scale (quota 20), seen seeds 2026 / 2031 / 2032 / 2033
/ 2034: weakest right 58 / 77 / 74 / 77 / 62 (misses 1, 0, 0, 0, 1);
strongest class (iii) 46 / 77 / 44 / 56 / 42; **margin over class (iii)
1.26 / 1.00 / 1.68 / 1.38 / 1.48, smallest 1.00**; over class (ii) 0.38
to 0.58. Scans: weakest right 742, 521, 66; class (iii) 28, 25, 37. At
262 tracks (0390): 5,000 right, 0 wrong, 147 related of 419. Costs:
19.89 postings per second of audio, 160 bytes per second; at NAS scale
302.6 million postings, 247,500 postings read per query-second (0392).

**R1. Cuts, registered before the runs (the time box).** The full chain
for three candidates does not fit before 05:30: a protocol takes about
40 minutes of the machine and a NAS-scale run about 4-8, with session 99
beside. So: (1) all three candidates are screened; (2) the protocol and
the NAS runs go to 40 and 60 first, which bracket the range (60 keeps
nearly every triplet that forms, 40 about four in five), and to 30 only
if both of theirs have finished by 04:50; a larger quota only adds
triplets (D2), so 30's reference lies between 20's and 40's; (3) after
the screening, the protocols and the NAS runs run at the same time, not
one after the other; no result of one is read before the choice, and
nothing is changed between them; (4) at NAS scale the scans run after
every sweep and `stats`, and are cut first if time runs short; (5) the
confirmation's ladder and version 1 runs on seeds 2035 and 2036 start
once this registration is committed, since they do not depend on the
candidate, and are not read until the candidate's own fresh runs have
finished.

**R2. The criterion for a candidate to be recommended over 20.** All of:

1. *NAS margin.* Over the five seen sweep seeds, the smallest margin of
   the weakest right answer over the strongest class (iii) detection is
   at least 1.25 (version 1: 1.00), and on no seed is the margin below
   version 1's on that seed; and no more misses in all than version 1's
   (2). A gain of a quarter is what 0393's failure needed: its rule (67)
   sat 8% above a right answer of 62, and a quarter clears that with
   room.
2. *262 tracks, under the candidate's own derived rule.* At least 4,990
   confident right answers on the panels with exact truth (version 1:
   5,000; at most 0.2% lost), no confident wrong answer, and at most 152
   shared-panel queries naming a related version confidently with the
   played file left out (version 1: 147; five more at most).
3. *Cost.* At most 47 postings per second of audio (376 bytes per
   second: the ladder's index is 377 bytes per second, and the second
   engine may not need a larger one), and at most 2.5 times version 1's
   postings read per query-second at NAS scale (618,750). Search time is
   reported, not a bar.

Of several that meet all three, the one with the largest smallest
margin; at equal margins (to 0.05), the cheaper. If none meets them, the
candidate with the largest smallest margin is "the best by the margin"
for R3, labelled as not recommended.

**What would show that density is not the lever 0392 names.** If the
densest candidate (60) raises the screening's true hits per second by a
half or more over quota 20 but its smallest NAS margin over class (iii)
rises by less than a tenth (below 1.10), then chance aligned hits and
true ones grow together and density is not the lever. If the screening's
true hits rise by less than a fifth at 60, the reference already holds
most surviving triplets and density has no room to act.

**R3. The confirmation on fresh data** (step 4), for the candidate R2
names (or the best by the margin, labelled as such). Its NAS rule by
0391's procedure from its seen runs (`margins.py`'s last line: twice the
strongest class (iii) detection over the seen sweeps and scans, rounded
up to a multiple of 5, in 3 windows; when that reaches the weakest right
answer, the geometric mean of the two, rounded; possible 5 hits below).
Sweep seeds 2035 and 2036, panels drawn by the ladder's 262-track sweep
into `work/s98/panels/`, in `work/s98/fresh`: the ladder at NAS scale
(default matcher), version 1 (no option; its rule, 50), and the
candidate under its NAS rule (`--invariant-rule`), all on the same
renders. Bars, by `work/s98/confirm.py` (written before the candidate's
fresh runs; it applies each rule to hits and windows):
- C1: no confident class (iii) detection of the candidate on either seed;
- C2: on each seed, at least version 1's confident right answers on the
  same indexed queries, and none of version 1's lost;
- C3: every confident class (ii) detection of the candidate named, with
  the ladder's and version 1's hits on the same pair and query.
The confirmation holds when C1 and C2 hold on both seeds. Nothing is
changed after the fresh runs.

**R4. The outcome** follows the prompt's step 5: a candidate meeting R2
and R3 stays as an opt-in value, recommended, with what adopting it
would need; the default does not change. If none meets R2, the option
stays only if a value is worth keeping for a later registration, else
it leaves the tree with a review.

- **D5 (03:26): the NAS queue scaled down.** The first NAS-scale sweep
  of quota 40 took 13:17 (index 134 s, 11.8 s of search per query, 14 GB
  resident) with both protocols and session 99 beside it (load 81). At
  that pace the queue (10 sweeps, 2 `stats`, 6 scans) would end after
  07:00. Cuts, in R1's order and decided before any NAS result of a
  candidate was read: (1) the scans are cut; (2) the NAS `stats` runs are
  cut: the index's postings and bytes at NAS scale are estimated from
  each candidate's postings per second at 262 tracks (screening) times
  version 1's NAS index (302.6 million postings, 19.73 per second;
  `work/s92/w`), labelled as estimates; R2.3's bars read postings per
  second and postings read per query-second, which do not need them;
  (3) seeds 2026, 2031 and 2032 run for both candidates; 2033 and 2034
  run for quota 40 first, since quota 60 already exceeds R2.3's cap of
  47 postings per second at 262 tracks (48.67, screening) and so cannot
  be recommended whatever its margin; quota 60 runs them only if time
  allows. R2.1 for quota 40 keeps its five seeds; for quota 60 the
  margin is reported on the seeds it ran, beside version 1's on the same
  seeds. Quota 30 runs no protocol and no NAS run (R1.2: both protocols
  will not finish by 04:50).
  Carrying it out killed quota 60's sweep of seed 2026 in its first
  minute (the index was being built; nothing was written): stopping the
  first queue's shell closed its tmux session and the run with it. The
  queue was restarted as `work/s98/nas3.sh` (tmux `s98-nas3`), with that
  run first; the logs of the killed runs (`nas-quota-60-sweep-2026`,
  `nas-quota-40-sweep-2031`) were overwritten by their reruns.

- **D7 (04:33): the choice by R2, and the confirmation's rule.** Read at
  04:29-04:33, after both protocols and every required NAS run had
  ended (`work/s98/p-quota-N/table.md`, `work/s98/margins-seen.txt`,
  `work/s98/costs.py`). Quota 40 meets R2: (1) smallest NAS margin over
  class (iii) 2.10 (seeds 2026 / 2031 / 2032 / 2033 / 2034: 4.43 / 2.10 /
  3.38 / 2.61 / 2.50, each above version 1's 1.26 / 1.00 / 1.68 / 1.38 /
  1.48), 1 miss (DJ Hidden - Skektics at -8% of seed 2034, 223 hits in 2
  windows); (2) 5,018 right, 0 wrong, 87 related; (3) 39.24 postings per
  second, 485,953 postings read per query-second. Quota 60 meets (1)
  (1.99 on four seeds) and (2) (5,051; 0; 91) and fails (3) on its
  postings: 48.67 per second against 47 (its reading, 621,812 per
  query-second on the two seeds read at 04:30, is 610,794 over its four
  seeds, within the cap; corrected at 04:45). So
  **quota 40 is the candidate for R3**. Its NAS rule by 0391's procedure
  from its five seen sweeps (the scans were cut, D5): twice the strongest
  class (iii) detection (105, Bad Company - Bullet Time (Maldini VIP)
  [CUT] on The Nine at +3% of seed 2031) is 210, above the weakest right
  answer (155, Ryme Tyme - Payback Pt. 1 at -8% of seed 2034), so the
  geometric mean: **confident at 128 hits in 3 windows, possible 123**.
  Quota 60's optional sweep of seed 2034 was stopped at 04:33 to free a
  NAS slot for the confirmation (the final NAS regression holds the
  other); quota 60 has four seeds.

- **D8 (04:52): the confirmation and the outcome.** Read after both
  fresh candidate runs ended (`work/s98/confirm.txt`): C1 holds (no
  confident class (iii) detection of quota 40 on either seed), C2 holds
  (539 and 540 right against version 1's 532 and 539, none lost), C3:
  8 and 14 confident class (ii) detections, all The Nine's Evol Intent
  VIP on The Nine's queries. By R4, quota 40 stays as an opt-in value,
  recommended (decisions queue item 12); the option `quota-N` stays; the
  default does not change. No code changes after `8f63147`, so the
  final build `s98-final` is `s98-b` copied.

- **D9 (05:00): the numbers check** (Codex `gpt-6.2-sol`, high, child
  thread "Numbers check: session 98 experiments"). No total was wrong;
  corrections taken: quota 60's half-bin gain (+122%), labels of the
  postings figures (0340's 19.89 against this build's 19.86; the NAS
  estimate's formula; reading as a mean over seeds), the job counts
  behind the timings, the gains stated per seed (2.15-3.59 times under
  quota 40) instead of a general claim about shared audio, quota 60's
  four seeds against R2.1's five, the fresh runs' asset counts (40,550
  and 40,555), and version 1's class (ii) detections on seed 2036 (14 of
  The Nine's VIP, 6 of Cool Rock Shook Ones).

## Running now

- 03:12: the protocols for quotas 40 and 60 (`work/s98/proto.sh 40 10`,
  `proto.sh 60 10`; tmux `s98-p40`, `s98-p60`; logs
  `work/s98/p-quota-N/logs/` and `work/s98/logs/proto-quota-N.log`), the
  NAS queue (`work/s98/nas.sh`, tmux `s98-nas`, logs
  `work/s98/logs/nas-*.log`), and the confirmation's ladder and version 1
  runs (`work/s98/fresh-base.sh`, tmux `s98-fbase`, logs
  `work/s98/logs/fresh-*.log`; not read until the candidate's fresh runs
  finish). Queue log `work/s98/logs/queue.log`. The screening finished
  at 03:11 (`work/s98/screen_table.py`).
- 03:56: the confirmation's ladder and version 1 runs ended; a second
  NAS queue (`work/s98/nasB.sh`, tmux `s98-nasB`: quota 40 on seeds 2034
  and 2033) runs beside `nas3.sh`, so that two NAS indexes are in memory
  at once (D6).
