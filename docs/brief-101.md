# Session 101 brief: the invariant engine's partners and finer event points

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-101-checklist.md` (progress).
3. ADR 0026; the roadmap's "The invariant engine"; the design note
   `docs/research/2026-12-05-invariant-engine-design.md` (O11, O12, §4
   items 1, 6 and 7, §8, §9); experiments 0340, 0343, 0392, 0410-0413;
   the notes "Session 93" and "Session 98".
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 101 of Gunfinger: more true aligned hits per right answer for the invariant engine, by the choice of partners and by event points read finer than a bin. It is the sixth session of tonight's run of the invariant-engine work (ADR 0026).

Where the work stands (roadmap, "The invariant engine"; notes "Session 96" and "Session 98"): session 96 measured that the engine's thin bar at the NAS collection's size comes from how few aligned hits a right answer gathers (58-77 against the ladder's 527-704), not from more chance hits (0392). Session 98 then showed that density is a lever: a reference quota of 40 triplets per second in place of 20 raised clean true hits per second by 81% and the NAS-scale margin over detections with no known relation from about 1 to 2.1 on seen seeds and 3.3 on fresh ones, at twice the postings (0410-0413); it is recommended, opt-in (`--invariant-variant query-dense+quota-40`; rules of 100 hits at 262 tracks and 128 at NAS scale), and the default is still version 1 (`query-dense`, quota 20). Two things that decide how many of a reference's triplets a query forms again have not been measured. (a) Which partners an anchor takes: version 0 takes the 2 loudest later event points in its box (128 steps, ±63 bins), a choice the papers leave open; loudness moves under EQ, bass boost and distortion, which is where the engine loses most (0307, 0401-0402); session 93 tried a third partner and rankings by octave, which lost at a fixed quota (0340), and never tried a choice by position. (b) Event points sit on whole bins and steps, with differences quantised after that: the design note's first candidate, the ladder's refinement below a bin with differences quantised after subtraction, was never built; session 93's `neighbours-intervals` worked around the same loss by extra lookups (+22% at half-bin speeds).

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s101-partners`, made from master at `06dc3f0`. Session 100 works on master in the main checkout at the same time: it widens the range of speeds in which the search fits lines, and it changes the search, not the event points, the hash or the index format. Keep your changes out of the search and the lines, so that the two merge cleanly. Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 92 and 97, which worked the same way, say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s101/`; builds go to your worktree's own `target/` and to `work/bin/s101-*/` there. Leave alone `work/s100/` and every tmux session whose name starts with `s100-`.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Session 100 uses the processor and memory too (NAS-scale indexes of 2.4 to 4.8 GB): your timings are indicative only, so say so wherever you print one. Session 98 needed 76 minutes for one run of the 262-track protocol at 10 threads beside other work: plan the protocol runs first and run few of them.

Time box: started about 05:10 on 2026-12-06. Aim to have every run finished and written up by about 07:40, and the branch ready to merge by about 08:10 (below). The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress; step 3 (finer frequency) is the one to cut back first, to its screening. Start long runs early and write while they run.

Environment (check each; session 98's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 100 takes the same lock).
- `scripts/check.sh` fails one test in a worktree, `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`, because an error message wraps at 80 columns and the worktree's path is longer; it passes with `NO_GRAPHICS=1`. Session 100 fixes that test on master tonight: do not fix it yourself (it would conflict); run the check with `NO_GRAPHICS=1` until you have merged master, and plainly afterwards.
- The invariant stores: `work/invariant/peaks-262/` (265 records) and `work/invariant/peaks-nas/` (40,666 records), never rewritten. The partners and the quota are applied when an index is built, so these stores serve any choice of partners. Finer frequency changes the event points, so it needs stores of its own: build one of the 262-track collection under `work/invariant/peaks-262-<name>/`; do not build one of the NAS collection tonight (it takes hours): if the 262-track results justify it, leave the exact command in the handoff.
- Session 93's tools: `event-survival --variants` (true hits per second under speed and damage, with no search) and `scripts/invariant-protocol.sh` (the whole 262-track protocol for a named profile, with its rule derived by 0304's procedure). Session 98's data on the quota: `work/s98/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s101-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone. Engine code comes from papers and our own code only (ADR 0026); Sonnleitner and Widmer (2016), which the design note cites, is a paper and may be consulted from memory or the design note, never from an implementation.

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, the roadmap's "The invariant engine", the design note (what the papers say and leave open on partners; version 0's choices; the candidates, items 1, 6 and 7; §8 and §9), experiments 0299-0303, 0340, 0343, 0392, 0410-0413, the notes "Session 93" and "Session 98".
2. Write `docs/brief-101.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-101-checklist.md`. In CLAUDE.md, do not edit the sentence that names the current session (session 100 edits it): add your documents to item 16's list of sessions instead. Commit on your branch. Experiments number 0440-0449.

Steps:

1. The registration, in the brief and committed before any run of a candidate. The base every candidate is measured on is `query-dense+quota-40`, named in every command, with version 1 beside it where a table needs the default. For the partners, three or four candidates by position, defined exactly (for example: the 2 nearest later points beyond a minimum gap; the loudest and the nearest; the 2 loudest among the k nearest), each forming the same number of triplets per second as the base so that density is not what is compared. For finer frequency, one candidate: event points refined below a bin (and below a step if the same refinement gives it), the differences quantised after subtraction, the hash's layout unchanged. What is measured for each: clean true hits per second; their survival under speed (whole-bin and half-bin speeds) and under the damages `event-survival` has, with EQ, bass or high-pass and clipping or distortion among them; then, for those that pass the screening, the 262-track protocol under the candidate's own derived rule. The criteria, with numbers: what a candidate must gain in the screening to go on (name the conditions that count most: the damaged ones, where the base loses), what it may not lose on clean audio, and at the protocol what it must gain in right answers and may not lose in wrong answers or related versions named, against the base's row from 0411. Say what result would show that the choice of partners does not matter at a fixed density.

2. The partners: the code (a value of the hash design, named in the design text that names an index, so that an index built under one choice is never read under another; the default unchanged and byte-identical), tests, the review (below), the commit; then the screening of every candidate and the protocol of the best one or two.

3. Finer frequency: the code (a profile value with its own store; nothing changes for the existing stores), tests, the review, the commit; the 262-track store; the screening; the protocol if it passes and time allows.

4. The outcome by the registration. A candidate that meets its criteria stays as an opt-in value, recommended, with what a NAS-scale test of it needs (for finer frequency: the store's command and its likely time). Candidates that fail leave the tree (reviewed) and are reported with their numbers and what they rule out.

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration; the partners' screening and protocol; finer frequency; the outcome.

6. Documents: the roadmap's "The invariant engine" item; the design note (the candidates' list and what was learnt about the open points); `AGENTS.md` if the module map changes; a "Session 101" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist.

7. The merge. When your work is committed, wait until session 100 has finished (its build `work/bin/s100-final/` exists in the main checkout and master's `docs/session-notes.md` holds a "Session 100" section; it is asked to finish at about 07:45). Then merge master into your branch. Conflicts in the documents both sessions append to (`docs/session-notes.md`, `docs/status.md`, the roadmap, CLAUDE.md, `AGENTS.md`, the design note) are resolved by keeping both, session 100's text first; a conflict in code goes to the reviewer before the merge is committed, with both sessions' briefs. After the merge, on your branch: `scripts/check.sh` green without `NO_GRAPHICS`; both `regress --strict` runs identical with the merged build (`work/bin/s101-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; session 100's option still gives its reports where you can check one cheaply; the stores of the private collections and `docs/pair-verdicts.txt` unchanged; `git status` clean. Then write the file `/home/razorjack/Projects/opensource/gunfinger/work/s101/READY-TO-MERGE` holding your branch's head commit, and end with your final message. The orchestrating thread fast-forwards master. If session 100 has not finished by 08:20, merge what master holds then, do the same checks, write the file and say so.

Your final message: the candidates' table (screening and protocol, gains and losses), each criterion with its number and whether it held, what stays in the tree, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-101.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in how partners are chosen and counted against the quota, in the refinement's arithmetic and the quantising after subtraction, for any way an index or store made under one choice could be read under another, for any path by which the ladder's or the default profile's output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 stay reproducible by name; the default profile and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s101-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## State at the start

- Branch `s101-partners` at `06dc3f0` (master: session 99 merged), clean.
  Session 100 works on master in the main checkout at the same time.
- The base: `query-dense+quota-40` (0411: whole-bin, half-bin and key
  lock 1.81-1.85 times version 1's 10.86, 7.89 and 9.68 true hits per
  second; high-pass, broadcast and blend 1.89, 1.71 and 1.42 times
  version 1's 1.80, 2.06 and 2.37; 39.24 postings per second at 262
  tracks; 88.4 postings per query lookup; protocol under its rule of
  100 hits: 5,018 right, 0 wrong, 77 + 10 = 87 related of 419).
- How the harness reaches the data (as sessions 92, 97 and 98 did): every
  `gunfinger-eval` command runs with the main checkout
  (`/home/razorjack/Projects/opensource/gunfinger/`) as its working
  directory and this worktree's build, so that `work/`, `corpus/`,
  `docs/panels/` and the verdicts are the main checkout's (read only;
  the panels and verdicts are equal to this branch's). The protocol
  script changes to the directory above its own, so it runs from a copy
  at `work/s101/invariant-protocol.sh` whose `cd` names the main
  checkout (D1).

## Plan, with times (indicative)

| Time | Work |
|---|---|
| 05:10-05:35 | reading; this brief, the checklist, the registration (R0-R4); commit |
| 05:35-06:05 | step 2's code: `hash::Partners` and two damages added to `event-survival`; tests; review (Codex) |
| 06:05-06:30 | step 3's code written in a second worktree while step 2 is reviewed; step 2 committed |
| 06:20-06:35 | the partners' screening (one `event-survival` run, base, version 1 and the four candidates) |
| 06:35-07:50 | the protocol of the best one or two partners candidates (tmux, 10-12 threads each) |
| 06:35-07:05 | step 3: review, commit, the 262-track store, the screening |
| 07:05-07:40 | experiments 0441-0443, the documents; finer frequency's protocol only if it passes and starts by 07:00 |
| 07:40-08:20 | removal of failed candidates (reviewed), the merge, the final checks, `READY-TO-MERGE` |

## The registration (step 1; committed before any run of a candidate)

**R0. What is compared.** The base is `query-dense+quota-40`, named in
every command. Version 1 (no option) runs beside it in the screening for
the default's row. Every candidate keeps the base's quota (40 per whole
second of anchor time, the reference only) and its dense query.

**R1. The partners candidates.** Each changes one value of the hash's
design, the partners an anchor takes; the box (1-128 steps later,
within ±63 bins of the anchor), `t3 - t1` of at least 16 steps, the
quota and the hash are the base's. Each takes at most two partners, so
an anchor forms at most one triplet, as under the base, and the quota
keeps at most 40 per second: density is the base's by construction. "In
the box" is as today: later than the anchor's step, at most 128 steps
later, within 63 bins. "Earliest" orders by step, then by distance in
bins from the anchor, then by bin.

- `partners-nearest`: the two earliest points of the box at least 32
  steps (0.26 s) after the anchor. The gap keeps `t3 - t1` long enough
  for one step of error to stay within the ratio's window (about 46
  steps on average at 50 points per second, against 7 for the nearest).
- `partners-loudest-nearest`: the loudest point of the box (the base's
  first choice, the earlier then the lower of equals) and the earliest
  point of the box at least 32 steps after the anchor other than it.
- `partners-loudest-of-8`: the two loudest of the 8 earliest points of
  the box at least 16 steps after the anchor (fewer when the box holds
  fewer).
- `partners-halves`: the loudest point of each half of the box: 16-63
  steps after the anchor, and 64-128 steps after it. An anchor with
  either half empty forms no triplet.

**R2. Finer frequency, one candidate (`refined`).** A value of the
front-end profile, written in its identifier (` refine=parabola`), so
its records go to a store of their own
(`work/invariant/peaks-262-refined/`) and no record of version 0's is
current for it, nor the reverse. Tile maxima and the 3 x 3 move are
version 0's; then the point's place is refined below a bin and below a
step by the vertex of the parabola through the logarithms of the 3 x 3
sums (the quantity the move maximises) at the point and its two
neighbours in bins, and in steps, as the ladder refines its peaks
(`peaks::vertex_offset`), each offset clamped within ±31/64 and stored
to 1/64 as the store keeps every peak. A point's whole step and bin
(rounding the stored place) are then version 0's, so the partners, the
quota, the postings' fields (`t1`, `f1`, `t3 - t1`) and the alignment
are unchanged. The hash's fields are computed from the refined places
and quantised after subtraction: `floor(|f3 - f2| / 4)`,
`floor(|f2 - f1| / 4)`, the band `floor(8 f1 / 360)`, `t3 - t2 > t2 - t1`,
`f3 > f1`, `f3 > f2`, `f1 > f2` and `round(63 (t2 - t1)/(t3 - t1))`
(clamped to 0-63), all on the refined values; the magnitudes as today.
The layout of the hash and the posting is unchanged. It runs on the base
(`refined+query-dense+quota-40`).

**R3. What is measured.** The screening: `event-survival --seed 2026
--files 24 --variants v0,query-dense,query-dense+quota-40,...` (0340's
24 recordings and renders): true hits per second of query (query hashes
meeting their reference at the true alignment) at the sweep's 9
turntable speeds (whole-bin), the 6 half-bin speeds and the 9 key-locked
tempos, and under damage at 0.95 and 1.03: high-pass 1 kHz, broadcast,
the equal-level blend, and two damages added for this session as
`robust` makes them, bass boost (`bass=g=12:f=100`, the shelving EQ) and
12 dB of hard clipping (the distortion). `invariant-stats
--invariant-variant NAME`: postings per second of reference and the
postings a lookup reads at 262 tracks. Then `scripts/invariant-protocol.sh`
(copy, D1) for the candidates that pass, each under its own rule by
0304's procedure.

**R4. Criteria.**

| | Bar |
|---|---|
| S1 gain where the base loses | the mean of the relative gains in true hits per second over the five damaged groups at least +10% |
| S2 no loss on clean audio | no clean group (whole-bin, half-bin, key lock) more than 5% below the base |
| S3 density | postings per second of reference at 262 tracks within ±5% of the base's; outside it, every gain is divided by the candidate's postings over the base's before S1 and S2 |
| S4 specificity | the postings a lookup reads at most 1.5 times the base's |
| S5 finer frequency | S2-S4, and the half-bin group at least +10% (where whole bins lose most: 0340, 0.72 of the whole-bin rate) or S1 |
| Protocol: P1 right | at least 5,038 (the base 5,018 plus 20) |
| P2 wrong | 0 |
| P3 related | at most 92 of 419 (the base 87 plus 5) |

- To the protocol go at most the two partners candidates with the
  largest S1 gain among those passing S1-S4 (ties: the larger mean clean
  gain), and `refined` if it passes S5 and its protocol can start by
  07:00. A candidate meeting P1-P3 is recommended over the base, opt-in;
  if two do, the one with more right answers, then fewer related.
- **Partners do not matter at a fixed density** if every partners
  candidate's true hits per second lie within ±5% of the base's in each
  of the eight groups. Position loses to loudness if no candidate passes
  S1 and at least one loses more than 5% in a clean group.
- **Cuts, registered.** The protocol of a second partners candidate is
  cut first, then `refined`'s protocol; the screening of every candidate
  is not cut. If a protocol cannot finish by 07:50 it is stopped and
  reported as incomplete, its finished panels named.

## Decisions

- **D1 (05:08; amended in D3). Where commands run.** Every `gunfinger-eval` command runs
  in the main checkout's directory with this worktree's build
  (`work/bin/s101-*`); the protocol script runs from a copy,
  `work/s101/invariant-protocol.sh`, identical to this branch's but for
  its `cd` line, which names the main checkout. The script reads
  `scripts/analysis/invariant_protocol.py` from the main checkout, equal
  to this branch's at the start; if session 100 changes it, the copy is
  pointed at this worktree's.
- **D2 (05:08). The two damages.** `event-survival` had three damages
  (high-pass, broadcast, blend), none of them a bass boost or a
  distortion; the prompt asks for both among the conditions. Two of
  `robust`'s conditions are added to the screening, with `robust`'s
  filter and clipping applied to the screening's own lossless renders
  (`bass-boost-12db`, `clipping-12db`), after the three
  existing ones, so the existing conditions' renders and numbers do not
  change. Plain `event-survival` (no `--variants`) renders no damage and
  is unchanged.

- **D3 (05:16). Step 2's review** (Codex `gpt-6.2-sol`, high), three
  findings. (1) The protocol script, run from the main checkout, would
  read the main checkout's `invariant_protocol.py`, whose profile check
  ignores the partners: taken; the copy `work/s101/invariant-protocol.sh`
  calls this worktree's script by absolute path (D1 amended). (2) The
  core's search and census check the index against the profile, but the
  fingerprints carry no design, so a caller could pass fingerprints made
  under other partners (or, with a capped query, another quota): a risk,
  not taken. No harness path does it (the reviewer found none), the same
  holds for the quota since session 98, and a check would change the
  search's signature, which session 100 changes tonight. (3) `Partners`'
  comment said the choices compare at one density; they share the
  quota's ceiling but may form fewer triplets in sparse seconds: the
  comment now says so (S3 measures it), and a comment that repeated the
  code was removed. No defect in the choices, the quota, version 0's
  partners or the existing survival conditions.

- **D4 (05:24). No partners protocol; `refined`'s protocol moves up.**
  The screening (0441, 05:17-05:20, 3:12 with the index statistics) put no partners
  candidate through S1 (best `partners-halves`, +2.1% over the damages),
  so by R4 none runs the protocol. The registered cut said `refined`'s
  protocol runs if it passes S5 and can start by 07:00; with no partners
  protocol it can, at 16 threads. For it the protocol copy
  `work/s101/invariant-protocol-refined.sh` differs from D1's copy only
  in naming the refined stores: `--invariant-peaks-dir
  work/invariant/peaks-262-refined` and `--invariant-other-peaks-dir
  work/s101/invariant-other-refined` (the other library's 109 files that
  the shared panels add, built by `invariant-store --sources-from
  work/s85/stores/other` under `refined`, read from the NAS).
- **D5 (05:24). Start digests.** The stores and the verdicts
  (`work/s101/digests-start.txt`) equal session 98's end digests.

- **D6 (05:29). Step 3's review** (Codex `gpt-6.2-sol`, high), seven
  findings. Taken: (1) points were sorted by refined time, so two points
  of one whole step could swap and a quota's tie could keep another
  triplet than version 0's; points are now ordered by whole step, then
  whole bin, then refined place (`events::by_whole_place`), so the
  partners, the quota and the postings are version 0's exactly (R2);
  (3) where the parabola through the three log sums is not concave (the
  3 x 3 move stopped beside a larger sum), the offset along that axis is
  0, not a step toward lower energy; (4) `invariant-nas` refuses
  `refined` (no NAS store of refined points exists, so every NAS record
  would be left out); (7) `check_quota`'s comment names every value it
  checks. Answered: (2) the protocol needs both refined stores, which
  D4's copy names; (5) `invariant::Index::build` trusts the profile it
  is given over the records' headers, and (6) two store builds into one
  empty directory at once could interleave: risks, not taken; every
  harness loader matches the whole profile identifier, `invariant-store`
  refuses a store holding another front end's points, and no two builds
  share a directory tonight.

- **D7 (05:31). A stale build stopped.** The first start of
  `refined.sh` (05:30) ran a `s101-b` copied before step 3's review fixes
  were built (the build command had failed to find `cargo`). It was
  stopped after 82 s, during the store's first build; the partial
  `work/invariant/peaks-262-refined` was deleted and its log kept as
  `store-262-refined.stopped.log`; `s101-b` was rebuilt from `21e4a7a`
  (`gunfinger-eval` `6b086238ddeb43b6...`) and the run started again at
  05:31. No scored output came from the stale build.
- **D8 (05:38). `refined` to the protocol.** It met S5 (0442: half-bin
  +28.4%, worst clean -1.0%, postings +0.0%, lookups 0.89 times);
  `work/s101/invariant-protocol-refined.sh refined+query-dense+quota-40
  work/s101/p-refined work/bin/s101-b 16` started at 05:38 in tmux
  `s101-proto-refined`. Its derived rule: 85 hits (weakest identifying
  255, strongest false 42, the Stakka remix of Clockwork in 2 windows).
- **D9 (05:40). The partners candidates leave the tree** (R4, step 4):
  `hash::Partners`, the index's partners and the search's check, the
  `partners-*` names and the protocol script's mapping. The two damages
  of D2 stay (they are the screening's, not a candidate). Review (Codex
  `gpt-6.2-sol`, high): version 0's partners and design text are
  byte-identical to `06dc3f0`'s, `refined` and the damages intact; one
  finding, taken: the profile check now refuses a report whose partners
  are not `2/loudest`, so a report of a removed choice is never taken for
  the base's.

- **D10 (06:26). `refined` fails P3 and leaves the tree.** Its protocol
  (0443, 05:38-06:22) gave 5,100 confident right answers (P1 holds), 0 wrong (P2 holds) and
  141 of 419 queries naming a related version (P3, at most 92: fails), under its
  derived rule of 85. By R4 it is not recommended, and the prompt's step 4
  removes a failed candidate (reviewed). An analysis after the data were
  read, labelled as such (`work/s101/at_rule.py`): at the base's rule of
  100 it would answer 5,044 with 92 related; that is a revised candidate
  (a fixed or differently derived rule), which needs a new registration
  and unused data, so it is left to the next session. The removal
  restores every file under `crates/` and `scripts/` to master's
  `06dc3f0` but the two damages of D2, so the branch's code differs from
  master by those alone. The refined stores (`work/invariant/peaks-262-refined`,
  26 MB, and `work/s101/invariant-other-refined`) are kept for that
  registration; they need `21e4a7a`'s code to be read.

- **D11 (06:28). `refined`'s removal reviewed** (Codex `gpt-6.2-sol`,
  high): against `06dc3f0` the branch's code holds only the two damages,
  their test and `robust`'s shared definitions; no path changes a
  search's output. Two findings. Taken: the damages' test also checks
  each damage's filter and speeds. Answered, not taken: the protocol
  script's profile check, now master's again, would accept a report of
  a removed variant copied into the base's directory; no build of this
  branch writes such labels any more, the removed variants' reports sit
  under their own `variant-*` directories, and keeping the script equal
  to master's avoids a conflict with session 100.

- **D12 (06:45). The numbers check** (Codex `gpt-6.2-sol`, high), 23
  findings, all taken: one wrong figure (the common-rule rows at 110 and
  120 counted every scan track; `at_rule.py` now counts the scan tracks
  at the rule: 4,966 and 5,004, 4,928 and 4,968), and wording where the
  documents said more than the data (pooled groups named, inferences
  marked, units of P1 and P3, the rule's fall put down to the strongest
  false candidate, the refined NAS store's time labelled an estimate,
  the screening renders described as the screening's own), and decision
  times corrected to the commits'. The decision times before D12 are
  those of the commits that recorded them.

- **D13 (07:48). Master merged** (`0614f9e`, session 100's final state)
  with `--no-ff`. Document conflicts (`AGENTS.md`, `CLAUDE.md`, the design
  note, the roadmap, the session notes, the status) are resolved by
  keeping both, session 100's text first; this session's design-note
  section becomes §11 and its references follow; the roadmap's "Next"
  line names the decisions queue's items 12 and 13 (session 100) and
  `refined`'s new registration. Code merged without a textual conflict;
  the one interaction is this session's damages test, which now calls
  `renders(&PROFILE, Speeds::Sweep, ...)` because session 100 added the
  `Speeds` argument. That adaptation and the damages' interaction with
  `Speeds::Wide` went to Codex `gpt-6.2-sol` (high) with both briefs
  before the merge commit. It found no functional defect: against master
  the staged code holds this session's damages alone, both `Speeds`
  values append the five damages in `MEASURED` order at 0.95 and 1.03,
  the source margins cover them, the report pools by damage name, and
  the ladder and the default profile are unchanged; 11 survival tests
  pass. One low finding, taken: `event-survival --help` still said three
  damages (this branch's omission, not the merge's); it now says five
  (briefs 93 and 101). The merged tree passes fmt, clippy and the
  workspace tests, except one run of the listening tool's stall test
  (`a_window_whose_decode_writes_nothing_fails_after_the_stall_timeout`,
  a 5 s limit; load average about 30 with the review's build beside it),
  which neither session touched and which passed three times alone.
  Committed as `8cff221`. Master then gained session 100's final checks
  (`29fc7c8`, the session notes alone), merged as `467a6c0` with that
  text before this session's section. The final build `s101-final` is
  `8cff221`'s, whose code equals `467a6c0`'s.

- **D14 (08:12). The final regressions run again.** The first runs of
  both `regress --strict` (07:56-08:05) changed no detection but failed
  on provenance: `docs/panels` held an untracked `sweep-seed-2044.json`
  that session 102's `mixes --seed 2044` wrote at 07:24 without
  `--panels` (session 102 told this session so and moved the file to
  `work/s102/panels/` at about 08:07). Their logs are kept as
  `final-regress-262.panels.log` and `final-regress-nas.panels.log`, and
  both regressions run again under the lock.

## Running now

- Nothing (08:20). The final checks passed (the notes, "Session 101",
  "Final checks"); `work/s101/READY-TO-MERGE` names the head commit.
