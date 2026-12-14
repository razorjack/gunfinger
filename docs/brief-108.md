# Session 108 brief: the union "A58 or T3" registered on fresh seeds

Written on 2026-12-14, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-108-checklist.md` (progress).
3. `docs/calibration.md`; experiments 0480-0484; the notes "Session
   105"; `docs/brief-105.md` ("The registration", "Decisions").
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 108 of Gunfinger: a short session that registers the follow-up session 105 named, on fresh seeds. It belongs to tonight's run of the invariant-engine work (ADR 0026).

Where the work stands (notes "Session 105"; experiments 0480-0484; `docs/calibration.md`): the invariant engine's common statement of its rule is A58 (hits x 20 / quota of at least 58, on a chain with hits in 3 windows). Session 105 wrote hits per window beside the reports (`--chain-windows`, scored by `scripts/analysis/window_rule.py`) and tested rules on the windows. Its frozen rule T3-38 (at least 3 windows hold at least 5 scaled hits each, and those windows sum to at least 38), used in place of A58, gained 104 and 112 answers on a fresh `robust` panel and 112 and 135 whole plays on UnmixDB's open half, and failed its registration twice: at NAS scale one detection with no known relation was confident at exactly 38 (a query of The Nine named Bullet Time (Maldini VIP); windows of 10, 19 and 9), and for the quota of 40 it lost 22 of A58's `robust` answers against a limit of 20, each with fewer than 3 windows of 5 scaled hits. Session 105's proposal: the union, "A58 or T3", cannot lose an answer A58 gives on the same detections, and T3's setting should be fixed in advance above every detection with no known relation seen so far. It also read, after the fact and so as no evidence, that a setting of 40 would have kept most of the gains.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s108-union-rule`, made from master at `8eb3918` (sessions 104 and 105 merged). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (session 105's notes say how it pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s108/`; builds go to your worktree's own `target/` and to `work/bin/s108-*/` there. Leave alone `work/s104/`, `work/s105/` (read its reports and scripts only), `work/s107/`, `work/invariant/peaks-nas-refined/` and every tmux session whose name starts with `s104-`, `s106-` or `s107-`.

The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (32 threads), 64 GB RAM. A refined store of the NAS collection is being built under tmux (`s104-nas-store`) and must finish tonight, and session 107 runs NAS-scale work in another worktree. So: start every run of yours under `nice -n 15`, keep at most one NAS-scale run and one 262-track run going at a time, and never touch another session's process. Timings are indicative only and need not be reported beyond a line.

Time box: started about 06:25 on 2026-12-14. Aim to have every run finished and written up by about 08:20. This is short: read what the steps need and no more, start the renders first, and cut step 3's UnmixDB check before anything else. The deadline is soft: record what you cut before you abandon a run or a step in progress.

Environment (check each; session 105's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock). If you change no file under `crates/`, say so and skip the regressions; `scripts/check.sh` still runs once at the end.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten. Session 105's reports with their chain lines, on seen and fresh panels at both sizes, are under `work/s105/`; they are seen data now, seeds 2070 to 2073 among them.
- Fresh seeds for every kind of panel: yours are 2074 to 2079. New panel files stay out of `docs/panels/` and out of the main checkout's tracked directories: keep them under `work/s108/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s108-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).

First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, `docs/calibration.md`, `docs/brief-105.md`, experiments 0480-0484, the notes "Session 105"). Write `docs/brief-108.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-108-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0485-0489.

Steps:

1. The registration, in the brief and committed before any fresh panel is rendered. The rule: a detection is confident when A58 holds, or when T3 holds at a setting fixed now. Derive the setting by a procedure written down first and applied to seen data only, session 105's fresh panels now among it: it must lie above the T3 statistic of every detection with no known relation seen so far (session 96's classes, unchanged), by a margin you state and justify, and it may not be chosen by looking at how many answers it keeps. State the rule for both densities (version 1 and `query-dense+quota-40`) in scaled hits. The bars, with numbers, on fresh panels (sweeps of two fresh seeds at 262 tracks and at NAS scale; `robust` of a fresh seed; generated mixes of a fresh seed), for both densities: no confident detection with no known relation and no wrong entry; no answer of A58's lost (by construction: check it); what the union must gain on `robust` and in mix plays to count as worth having; every confident detection of a related recording that A58 does not make, named, with the ladder's hits on the same pair where a saved report has them. Say what would show that the window rule adds nothing safe.

2. The fresh runs, once each, with `--chain-windows`, scored by `window_rule.py` (extend the script if the union needs it; a change to it is reviewed before its numbers are used).

3. After the freeze and the runs, labelled as seen data: UnmixDB's open half under the union for both densities, from session 105's saved reports and chain lines if they hold what is needed (no rerun then), beside A58 and T3-38.

4. The outcome by the registration: if the union meets its bars it is recorded in `docs/calibration.md` as the candidate statement of the rule, in place of A58 alone, with its evidence and limits and what building it into the harness as an opt-in rule would take (do not build it tonight unless it is a few lines and reviewed); the engine's default rule does not change. If it fails, say which bar and by which detection, and what that rules out.

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration; the fresh runs; the outcome (with UnmixDB if it ran).

6. Documents: the roadmap's "The invariant engine" item; the design note; `docs/calibration.md`; a "Session 108" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; `git status` clean.

7. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s108/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s108/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left; run `scripts/check.sh` (and both `regress --strict` runs under the `flock` if you changed anything under `crates/`); then write `/home/razorjack/Projects/opensource/gunfinger/work/s108/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:20, merge what master holds then, do the same checks, write the file and say so.

Your final message: the rule and how its setting was derived, each bar with its number and whether it held, every newly confident related detection by name, UnmixDB's numbers, and what you would do next.

The review (the standing rule): if you write or change code (the scoring script included), start one reviewing agent before its numbers are used, with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-108.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the union's arithmetic, for any way the setting could have been shaped by the fresh data, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- Neither engine's behaviour changes; the invariant engine's default profile and rule do not change. No new crates, no SIMD, no `unsafe`.
- Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s108-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## State at the start (06:16)

- Branch `s108-union-rule` at `8eb3918`, clean. The tmux server is up
  with `keepalive`, session 104's `s104-nas-store` and session 107's
  `s107-*` sessions; load average about 50.
- No file under `crates/` changes between `c4bdbf3` (session 105's final
  build) and `8eb3918`, so the build `work/bin/s108-a/` is a copy of
  `work/bin/s105-final/` (`gunfinger` `5d77292e...`, `gunfinger-eval`
  `fc04106b...`, `work/s108/build-a.txt`). This session plans no change
  under `crates/`, so the regressions are skipped (the prompt's rule).
- The rules: version 1 50 hits in 3 windows (262 tracks), quota 40 100
  (262 tracks) and 128 (NAS scale), A58 the candidate common statement
  (`docs/calibration.md`); T3-38 failed (0482, 0484).
- The data: `work/s105/stage1.json` (session 102's calibration sets with
  chains, the 262-track protocol, the NAS sweeps 2026 and 2031-2036 and
  version 1's NAS scans), `work/s105/fresh.json` (sweeps 2070 and 2071
  at both sizes, mixes 2072, `robust` 2073), `work/s105/unmixdb.json`.

## Plan with times (indicative)

| Time | Step |
|---|---|
| 06:16-06:45 | Reading; brief; the setting's procedure, then the setting from seen data; the registration committed |
| 06:45 | Fresh runs start: 262-track queue (ladder sweeps 2074 and 2075 draw the panels, then version 1 and quota 40 sweeps, mixes 2077, `robust` 2076), and the NAS queue (one run at a time, after the panels) |
| 06:45-07:30 | The scoring script's union and named lists; review (Codex); fixes; commit; experiment 0485 |
| 07:30-08:45 | NAS queue (about 2 hours of runs one at a time under the load); scoring of the 262-track runs as they end; UnmixDB from saved data |
| 08:45-09:30 | Scoring; experiments 0486 and 0487; documents; numbers check; `check.sh`; WORK-DONE; merge |

## The setting's procedure (written before any statistic was computed)

The union "A58 or T3": a detection is confident when A58 holds (scaled
hits a_i = h_i x 20 / quota summed over the chain's windows, at least
58, with at least 3 windows), or when T3 holds: at least 3 windows each
hold at least 5 scaled hits, and the scaled hits of those windows sum to
at least S. T3's statistic is never above A58's, so the union adds
detections only when S < 58; at S >= 58 it equals A58.

S is derived from seen data only, without counting answers:

1. **The seen sets.** Every set with session 96's classes in
   `work/s105/stage1.json` (session 102's calibration sets of the four
   configurations; the NAS evaluation sweeps 2026 and 2031-2036 of both
   profiles; version 1's three NAS scans) and in `work/s105/fresh.json`
   (sweeps 2070 and 2071 at 262 tracks and at NAS scale, both profiles),
   with the ladder witnesses as saved.
2. **M**: the largest T3 statistic of any class (iii) detection in those
   sets, over both profiles and both sizes. As a conservative addition,
   M also covers the strongest detection of role other in the seen
   `robust` panels (seeds 2026 and 2073) and the strongest wrong entry
   in the seen generated mixes (seeds 2026 and 2072), each a detection
   that its panel credits to no relation; if either is above the class
   (iii) maximum, M takes it.
3. **The margin.** The maximum over chance detections grows as more
   queries are searched. The record has one measure of that growth: M
   computed over stage one's sets alone (`stage1.json`; call it M0)
   against M with session 105's fresh sweeps added. Let g = M / M0
   (at least 1). S = ceil(M x g), a whole scaled hit, and at least
   M + 2. The fresh panels of this session are of the same kinds and
   sizes as session 105's, so a relative jump as large as the last one
   is the largest the record supports; the floor of 2 scaled hits keeps
   the setting off M when g is close to 1.
4. **No reading of answers.** The derivation reads the statistics of
   class (iii), role-other and wrong-entry detections only. Counts of
   right answers at any setting are not computed before the freeze.

The computation uses only configuration files and `window_rule.py
derive` (whose `strongest` field is the class (iii) maximum), with no
code change. The role-other and wrong-entry detections are bounded
from their reports without code: a T3 statistic is never above the
detection's hits x 20 / quota, so the largest `strongest_wrong_hits`
of each `robust` report and the largest hits among each mixes report's
`false_candidates` give upper bounds. Only if a bound exceeds the class
(iii) maximum is the exact statistic computed (that would be new code,
reviewed first).

## The setting (06:40, from seen data by the procedure above)

`work/s108/m0.json` and `m.json` (every classed set as calibration;
outputs `m0.txt`, `m.txt`, `window_rule.py derive`):

- **M0 = 33**: stage one's sets alone, session 102's calibration sets
  with the NAS evaluation sweeps 2026 and 2031-2036 and version 1's NAS
  scans; the strongest class (iii) is Terminal Outkasts - Deadlock
  (version 1, NAS scale; windows 11, 8, 14, 4).
- **M = 38**: with session 105's fresh sweeps 2070 and 2071 added; the
  strongest class (iii) is Bad Company - Bullet Time (Maldini VIP)
  (version 1, NAS scale, sweep 2071; windows 10, 19, 9).
- Role other and wrong entries: the largest `strongest_wrong_hits` in
  `robust` 2026 and 2073 bound T3 at 15.0 (version 1) and 14.5 (quota
  40); the largest hits among the mixes' `false_candidates` (2026,
  2072) at 16.0 and 8.5. All below 38, so M stays 38.
- g = 38 / 33 = 1.152. **S = ceil(38 x 1.152) = ceil(43.8) = 44**
  (above M + 2 = 40). The `derive` output also prints each statistic's
  weakest identifying value and 0304's setting; neither was used.

## The registration (frozen before any fresh panel is rendered)

**Frozen rule "A58 or T3-44" (the union)**: a detection is confident
when A58 holds (at least 3 windows, scaled hits summed at least 58), or
when at least 3 windows each hold at least 5 scaled hits and those
windows sum to at least **44** scaled hits. In hits: version 1 (quota
20) A58 58 hits, T3 windows of at least 5 hits summing to at least 44;
`query-dense+quota-40` A58 116 hits, T3 windows of at least 10 hits
summing to at least 88. One setting for both profiles and both sizes.

Fresh data, each run once with `--chain-windows`, with build
`work/bin/s108-a/`: sweep seeds **2074 and 2075** at 262 tracks
(version 1 under 50, quota 40 under 100) and at NAS scale (version 1,
quota 40 under 128, `invariant-nas` on the stores `peaks-262` and
`peaks-nas`), panels drawn by the ladder's 262-track sweep into
`work/s108/panels/`, the ladder's NAS sweeps as the classes' witness;
`robust` of seed **2076** and generated mixes of seed **2077** (16
mixes) at 262 tracks for both profiles. Seeds 2078 and 2079 are spare.
Scored by `window_rule.py table work/s108/fresh.json T3=44` (the
configuration marked fresh with T3 44 registered). Classes: session
96's, with the fresh ladder reports as witness.

Bars, for each profile (version 1; quota 40):

- **U1, the null**: no class (iii) detection confident under the union
  on either fresh sweep seed at 262 tracks or at NAS scale; no wrong
  entry in the mixes of seed 2077 (a confident detection overlapping no
  play of its cluster); no confident detection of role other in
  `robust` 2076. A failure through a detection that A58 alone also
  makes confident is reported as A58's, and the union fails the bar
  all the same.
- **U2, no loss**: no right answer that A58 gives is lost under the
  union in any fresh configuration (sweeps, mixes, `robust`): 0 lost.
  It holds by construction; the count is checked.
- **U3, worth having**: `robust` 2076's right answers under the union
  at least A58's plus **40** for each profile (2% of the panel's
  2,000 queries, and about a third of the 115 and 134 that T3-38 gained
  on fresh `robust`, since a higher setting keeps fewer). Mix plays: no
  gain is required (T3 gained no mix play net on seen or fresh mixes,
  0481 and 0482, and U2 keeps A58's); the plays gained are reported.
- **U4, related detections named**: every class (ii) detection on the
  fresh sweeps (both sizes) and every `robust` detection of role same
  title that the union makes confident and A58 does not, named with its
  hits, windows and the ladder's hits on the same pair in the fresh
  ladder report. Reported, not a bar.

The union holds as the candidate statement of the rule if U1-U3 hold
for both profiles. **What would show that the window rule adds nothing
safe**: a failure of U1 through a detection A58 does not make (the
setting the record supports is then not safe, and a safe one would sit
closer to 58), or a gain under U3's 40 for either profile (what is
safe adds too little to be worth a second clause). Either way A58
stays.

## Decisions

- **D1 (06:40): no ladder runs of the mixes and `robust`.** No bar
  needs them (session 105 reported them beside its bars), and the
  262-track queue is short of time; the ladder's 262-track sweeps run
  because they draw the panels and witness the classes.
- **D2 (06:35): the times above.** The setting's heading and D1 say
  06:40; both were written at about 06:20 (the registration's commit is
  06:21:24). The text stays as committed.
- **D3 (06:35): the scoring script's union.** `window_rule.py` gains
  `AT` ("A58 or T3") and, under it, the list `newly` (detections other
  than right answers that the union makes confident and A58 does not);
  `robust`'s same-title detections are kept apart for that list. Review
  (Codex `gpt-6.2-sol`, high) started at 06:33, before any number of
  the script is used.

- **D4 (06:55): the script's review (Codex `gpt-6.2-sol`, high), four
  findings, all taken before any of its numbers is used.** (1) The
  per-seed class (iii) count skipped held-out queries (session 105's
  code; the configuration's total did not): it now counts them. (2) The
  `newly` entries carry the query's start and speed (sweeps) and speed
  (`robust`), so each can be checked against its report. (3) The
  procedure says the derivation reads only statistics of detections
  with no known relation; `window_rule.py derive` also computes and
  prints the weakest identifying statistic and 0304's setting from it.
  S was computed from the class (iii) maxima alone (M0, M) and the
  report bounds, as "The setting" says; the printed identifying values
  were not used. (4) The docstring names the rows that carry `newly`.
  The reviewer found no defect in the union's arithmetic, reproduced
  M0 = 33, M = 38 and S = 44, and found no sign that fresh data or
  right-answer counts shaped S. A smoke run of the reviewed script on
  session 105's 262-track fresh data (seen) printed `newly` and 0 lost
  against A58 in every configuration (`work/s108/smoke-s105-262.txt`).

- **D5 (07:00): step 3 run early, from saved data.** UnmixDB's open
  half under the union came from session 105's saved reports and chain
  lines (`work/s108/unmixdb-seen.json`, the configuration not marked
  fresh, output `unmixdb-seen.txt`; seen data, no rerun), while the
  fresh runs were going. It reads nothing of the fresh seeds.

- **D6 (07:45): U3's rationale.** The registration calls 40 "2% of
  the panel's 2,000 queries"; `robust` 2076 has 2,600 scoring queries
  (40 indexed draws), so 40 is 1.5% of them. The bar itself (+40 for
  each profile) stays as committed; both profiles cleared it (83 and
  112, 0486).
- **D7 (07:45): the fresh runs are done and scored.** Every log ends
  `exit 0` (the NAS queue ended at 07:38, earlier than planned); every
  bar holds for both profiles (0486).

- **D8 (07:55): the numbers check (Codex `gpt-6.2-sol`, high), six
  findings.** It found every bar's count, the derivation (M0 33, M 38,
  the bounds) and UnmixDB's totals correct, and every run's log ending
  `exit 0`. Taken: the recording counts (0485's classed sets; 0486 and
  0487 now give recording families: sweeps 131, `robust` 39 scoring
  families, mixes 120) (1, 2); the union adds no brief play on the
  fresh mixes but 55 and 79 on UnmixDB (seen), now said wherever
  brief plays are named (3); the setting written as ceil(38 x 38 /
  33) and T3's windows as "at least 5" (4); UnmixDB was scored at
  06:30, not 07:00 as D5's heading says (D5 stays as committed), and
  the notes say the fresh runs spanned 06:21-07:38 (5). Answered (6):
  the verbatim prompt is the orchestrating thread's text, which the
  prompt itself requires verbatim; it holds none of the user's words.

- **D9 (08:50): the merge.** MERGE-NOW appeared at 08:25; master
  (`5ad19dc`, session 107) merged in `80f5d42` with the documents kept
  all in session order; `scripts/check.sh` passed on the merged head.

## Running now

08:50: nothing; READY-TO-MERGE written.
