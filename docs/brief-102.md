# Session 102 brief: one statement of the invariant engine's acceptance rule

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-102-checklist.md` (progress).
3. ADR 0026; `docs/calibration.md` (the invariant engine's rules); the
   roadmap's "The invariant engine"; experiments 0304, 0391-0393,
   0411-0413, 0434, and session 101's 0443-0444 (branch
   `s101-partners`, `git show s101-partners:docs/experiments/<file>`);
   the notes "Session 96" and "Session 98".
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 102 of Gunfinger: whether the invariant engine's acceptance rule can be stated once, instead of being derived again for every density, library size and kind of material. It is the last session of tonight's run of the invariant-engine work (ADR 0026).

Why this, tonight's results in one place (roadmap, "The invariant engine"; notes "Session 96" to "Session 101" as far as they are on master; experiments 0390-0393, 0410-0413, 0430-0434, and session 101's 0440-0444 on branch `s101-partners`, readable with `git show s101-partners:docs/experiments/<file>`):
- The rule is a hit count on one chain in 3 windows, derived by experiment 0304's procedure from a calibration set, and it has been derived again each time something changed: 40 hits for version 0 and 50 for version 1 (`query-dense`) at 262 tracks; 67 for version 1 at the NAS collection's size, which failed its registration by one query (0393); 100 at 262 tracks and 128 at NAS scale for the reference quota of 40, confirmed (0413).
- Session 101's refined event points gave more true hits everywhere and the widest calibration margin of any profile, and still failed their registration, because the same procedure lowered their rule to 85 and related versions rose with it; at the base's 100 they would have passed (read after the fact; 0443-0444).
- On UnmixDB's open half the quota of 40 under its 262-track rule finds fewer plays than version 1 under its own (2,644 against 2,789; 0434): a rule set on drum and bass at 262 tracks costs plays on other material.
- The ladder engine has one rule (240 hits in 3 windows) at every size.
- Session 96 measured the chance hits an (asset, window) pair should expect from the postings a query reads (0392), and found that detections with no known relation above the rule had hits in 2 windows only on the seen seeds.
So the derivation of the rule, more than the fingerprint, now decides which variant passes. The question for this session: is there a statement of the evidence, relative to something the search already knows, under which one threshold serves all of these configurations?

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s102-rule`, made from master while session 100 (a search over a wider range of speeds, `--invariant-speeds`) is finishing there; its code is committed, its last documents are not. Session 101 (branch `s101-partners`) is finished and will be merged into master by about 08:10; it leaves no engine change. Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 92 and 97 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s102/`; builds go to your worktree's own `target/` and to `work/bin/s102-*/` there. Leave alone `work/s100/`, `work/s101/` and every tmux session whose name starts with `s100-` or `s101-`, and read their data only.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Sessions 100 and 101 run their final checks on it for part of your time: timings are indicative only.

Time box: started about 07:05 on 2026-12-06. Aim to have every run finished and written up by about 09:50, and the branch ready to merge by about 10:20 (below). The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress; in step 3 the generated mixes are the first thing to cut, the NAS-scale sweeps the last. Start long runs early and write while they run.

Environment (check each; the handoffs of sessions 96 and 98 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (the other sessions take the same lock).
- `scripts/check.sh` fails one test in a worktree (`catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`, an error message that wraps at 80 columns); session 100 fixes it on master. Run the check with `NO_GRAPHICS=1` until you have merged master, and plainly afterwards.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten. Saved reports, read only: session 96's (`work/s96/p-v1`, the protocol of version 1; `work/s96/nas` and `work/s96/fresh`, version 1 at NAS scale on seeds 2026 and 2031-2034; `work/s96/classes.py`, the classes of other detections by record), session 98's under `work/s98/` (the quota of 40 and 60: the protocol, NAS scale on the seen seeds, the fresh seeds 2035 and 2036), session 100's under `work/s100/`. UnmixDB's open half: session 97's stores, truth and lists under `work/s97/`, scored by `gunfinger-eval external-mixes` and `scripts/analysis/unmixdb_tables.py`; its kept half (sets 123, 230 and 275) stays zipped and unsearched.
- Fresh seeds: sweep seeds up to 2037 have been used; check the notes for which seeds of the generated mixes and of `robust` are unseen, and record what you take. New panel files stay out of `docs/panels/` (`regress --strict` digests that directory): keep them under `work/s102/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s102-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, `docs/calibration.md`, the roadmap's "The invariant engine", the design note's sections on the rule and on versions 1 and the quota, experiments 0304, 0391-0393, 0411-0413, 0434 and 0443-0444, the notes "Session 96" and "Session 98".
2. Write `docs/brief-102.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-102-checklist.md`. In CLAUDE.md, do not edit the sentence that names the current session: add your documents to item 16's list of sessions instead. Commit on your branch. Experiments number 0450-0459.

Steps:

1. The candidates, defined exactly in the brief and committed before any of them is scored on any data. The baseline is today's practice: a raw hit count with a threshold per configuration. Against it, statements of the evidence that could carry one threshold, for example: (a) hits scaled by the reference's quota; (b) hits as a share of the triplets the query formed in the detection's windows, what the query had to offer; (c) hits against the chance expectation for that query and index, 0392's model computed per query, as a ratio or as a distance in standard deviations; (d) hits against the same query's strongest detection of a recording outside the best one's cluster, alone or with a floor; and the window condition as it is, or as a requirement on the statistic in each window. Add or drop candidates with a reason; keep the list short enough to finish. Say for each what it needs that reports do not hold today. Where a statistic needs a new field, the harness may write it beside the existing output (a new file or an opt-in flag), so that every existing report stays byte-identical; the engine's detections and its default rule do not change.

2. Stage one, on data already seen and only on it, without UnmixDB (whose reports stay closed until step 4): the configurations are version 1 and the quota of 40, each at 262 tracks (the protocol's panels) and at NAS scale (the sweeps of the seen seeds). For each candidate, one threshold for all configurations at once, derived by 0304's procedure pooled over them, against detections with no known relation (session 96's classes, unchanged). The table: for each configuration, right answers kept and lost against that configuration's own registered rule, confident detections with no known relation, related versions named. The result to state plainly: does any candidate with a single threshold do as well as the rules derived per configuration, and where does each break (density, size, the kind of panel)? If reruns are needed to get a new field, rerun the seen panels only.

3. Stage two, the registration and the fresh runs. Freeze the best candidate and its threshold (or, if none comes close, the best two, labelled) in the brief and commit, with bars and numbers, before any fresh data is rendered: on fresh sweep seeds at 262 tracks and at NAS scale, for version 1 and for the quota of 40, no confident detection with no known relation, and right answers within a stated distance of each configuration's own rule; on fresh generated mixes at 262 tracks, plays confident and wrong entries against the same. Run each once. Do not adjust anything afterwards.

4. The check on other material, after step 3's freeze and runs: UnmixDB's open half, for version 1 and the quota of 40 under the frozen common rule, beside each under its own 262-track rule (0401, 0434). The open half has been searched before, but no rule was ever set on it and step 2 did not look at it; label it so. Register before the run what would count as carrying over: at least that the quota of 40 no longer finds fewer plays than version 1, and no wrong entry.

5. The outcome, by the registration. If a common rule holds, it is recorded in `docs/calibration.md` as a candidate statement of the rule with its evidence, and what adopting it needs (the engine computing it, an ADR if the product ever uses this engine); no default changes. If none holds, say which dimension breaks each candidate, with numbers: that is a result too, and it tells later sessions how to register variants (for example with the rule fixed in advance, as session 101's outcome suggests).

6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the candidates and stage one; the registration and the fresh runs; UnmixDB; the outcome.

7. Documents: the roadmap's "The invariant engine" item; the design note; `docs/calibration.md`; a "Session 102" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist.

8. The merge. When your work is committed, wait until master's `docs/session-notes.md` holds both a "Session 100" and a "Session 101" section (the orchestrating thread fast-forwards session 101's branch into master at about 08:10). Then merge master into your branch. Conflicts in the documents several sessions append to (`docs/session-notes.md`, `docs/status.md`, the roadmap, CLAUDE.md, `AGENTS.md`, the design note, `docs/calibration.md`) are resolved by keeping all, in the order of the session numbers; a conflict in code goes to the reviewer before the merge is committed. After the merge, on your branch: `scripts/check.sh` green without `NO_GRAPHICS`; both `regress --strict` runs identical with the merged build (`work/bin/s102-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; the stores of the private collections and `docs/pair-verdicts.txt` unchanged; `git status` clean. Then write the file `/home/razorjack/Projects/opensource/gunfinger/work/s102/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If master does not hold both sections by 10:00, merge what it holds then, do the same checks, write the file and say so.

Your final message: the candidates, stage one's table, the frozen rule, each bar with its number and whether it held, UnmixDB's numbers, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-102.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in each statistic's arithmetic (numerators, denominators, which windows and which triplets are counted), for any way a threshold could have been shaped by the fresh data or by UnmixDB, for any path by which an existing output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 stay reproducible by name; the default profile and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s102-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half. Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## State at the start (07:05)

- Branch `s102-rule` at `4466a07` (session 100's last commit on master;
  its documents after that are not on the branch). Session 101's branch
  `s101-partners` ends at `e7ec8f1` and is not merged yet.
- The rules in use: version 1 `INVARIANT_RULE` 50 hits in 3 windows
  (262 tracks, 0343); quota 40 100 at 262 tracks (0411) and 128 at NAS
  scale (0413), given with `--invariant-rule`; version 1 at NAS scale 67,
  registered and failed (0393), so version 1 keeps 50 at every size.
- What the saved reports hold, per detection: asset, `hits`, `windows`,
  speed, `correct` or `same_title`, `confident`; in mixes, scans and the
  shared panels also its span or role. No report holds hits per window,
  the triplets the query formed per query or per window, or the postings
  read per query. The NAS-scale sweeps hold a census per run (postings
  read, fingerprints, (asset, window) groups), the 262-track sweeps none.
  `robust` holds per query only `best_hits`, `best_windows` and
  `strongest_wrong_hits`.
- Seeds taken (D2): sweep seeds 2042 and 2043 and generated-mix seed 2044
  are named in no document or saved report; seeds 2036-2041 had panels
  drawn in session 65 and 2037 was session 100's, so they are skipped.

## The candidates (step 1; fixed before any is scored)

Notation: a detection d of a query has hits h(d) on one chain and w(d)
windows; q is the reference's quota (20 for version 1, 40 for the quota
of 40). Every candidate keeps the window condition as it is: a detection
can be confident only with w(d) >= 3. The engine's detections and its
default rule do not change; the candidates are computed from saved
reports by `scripts/analysis/rule_candidates.py`.

- **B, the baseline**: raw hits h(d) >= T_c with a threshold per
  configuration c, the registered rules: version 1 at 262 tracks 50,
  quota 40 at 262 tracks 100, version 1 at NAS scale 67 (registered in
  0391, failed in 0393; 50 is reported beside it), quota 40 at NAS scale
  128.
- **B1, raw hits with one threshold**: h(d) >= T, T derived pooled (the
  control: what pooling alone does).
- **A, hits scaled by the quota**: a(d) = h(d) x 20 / q >= T.
- **D, hits against the query's runner-up**: r(d) = h(d) / max(R(d), F)
  >= T, where R(d) is the hits of the query's strongest detection (any
  windows) of an asset outside d's duplicate cluster (the run's own
  `duplicate-clusters.json`), and F = 10 x q / 20 hits, a floor fixed
  here so that a query with no other detection has a finite ratio. "The
  query" is the excerpt for sweeps, `robust` and the shared panels; in
  mixes, scans and UnmixDB, the detections of the same mix whose spans
  overlap d's. `robust` holds no list: R is `strongest_wrong_hits` for
  the best detection, and a wrong detection's R is `best_hits` when the
  played file's best detection exists.
- **DA, the runner-up with a floor**: r(d) >= T and a(d) >= 25 (half of
  version 1's 262-track rule in quota-scaled hits, fixed here, not
  derived).

Dropped, with the reason:
- (b), hits as a share of the query's triplets in the detection's
  windows: no report holds the triplets per window, so it needs a new
  field and reruns of every seen panel at both sizes, which do not fit
  the time box beside step 3's runs; and version 1's query has no quota,
  so the query's triplets are the same under both quotas and the share
  would not remove the density's factor of about 1.8 (0411). It bears on
  material (UnmixDB's sparser excerpts, 0402), not on density or size.
- (c), hits against 0392's chance expectation per (asset, window): the
  postings a query reads grow with the index in proportion to its
  assets, so the expectation per pair does not grow with the library,
  while every derived rule rose with it (50 to 67, 100 to 128); what
  grows with size is the largest of many pairs, which 0392's mean does
  not model. The 262-track reports hold no census, and the per-query
  form needs a new field. A distance in standard deviations would need a
  model of that maximum, fitted on the same data.
- The window condition as a requirement on the statistic in each window:
  no report holds hits per window; it needs a new field and reruns.
  0391 and 0393 already show its likely value (detections with no known
  relation above 40 hits had 2 windows, once 3); it is the first
  candidate for a later session with the field.

### The derivation (0304's procedure, pooled)

For a statistic s, over the four configurations' calibration sets at
once:
- S, the strongest false: the largest s(d) over detections of class
  (iii) (session 96's classes, `work/s96/classes.py`, imported
  unchanged), any windows, as in 0304 and 0391.
- W, the weakest identifying: per indexed sweep query, s of its strongest
  right detection in 3 windows or more (whatever the rule), the smallest
  over queries; per referenced scan track the same over its credited
  detections. For D and DA, the right detection with the largest s.
- T = 2 S, rounded up to a multiple of 5 for hit statistics (B1, A) and
  to a multiple of 0.1 for ratios (D, DA); if T >= W (a collision), T is
  the geometric mean of W and S (0391's clause), rounded to a whole hit
  or to 0.01.
- For DA, S and W are taken over the detections that pass the floor.

Calibration sets (all seen): at 262 tracks 0304's (sweep 2026, the
Stakka scan and its leave-outs 3 and 11) in `work/s96/p-v1/cal` and
`work/s98/p-quota-40/cal`; at NAS scale the sweeps of seeds 2026 and
2031-2036 for both profiles (`work/s96/nas`, `work/s96/fresh`,
`work/s98/nas`, `work/s98/fresh`) and version 1's three scans
(`work/s96/nas`; quota 40 has none at NAS scale). Classes need the
ladder's report of the same panel as witness: at NAS scale the reports
`work/s98/seen-all.json` names and session 98's of seeds 2035 and 2036;
at 262 tracks the baseline `session-78-linux`.

### Stage one's table (step 2)

Per configuration and candidate: confident right answers, kept and lost
against the configuration's own rule (B); confident detections with no
known relation (NAS: class iii; 262 tracks: confident wrong answers on
the panels with exact truth, of any relation, the stricter count);
related versions named (NAS: confident class ii; 262 tracks: shared
panels, played file left out). At 262 tracks the whole protocol of 0390
and 0411 (`work/s96/p-v1`, `work/s98/p-quota-40`), counted as
`work/s101/at_rule.py` counts it; at NAS scale the seen sweeps and
version 1's scans.

## The registration (step 3; frozen at 07:19, before any fresh render)

Stage one (0450): no candidate with one threshold did as well as the
rules per configuration; A came closest (no wrong answer and no class
(iii) detection confident in any configuration; 61 and 78 answers lost
at 262 tracks, none at NAS scale). D and DA failed on seen data (a wrong
scan entry at 262 tracks, 4 class iii detections at NAS scale under D,
16-18 mix plays lost), so A is frozen alone.

**Frozen rule A58**: a detection is confident when its hits on one chain
times 20 over the reference's quota reach **58** and it has hits in 3
windows or more: version 1 (quota 20) 58 hits, quota 40 116 hits. One
threshold for both profiles and both sizes.

Fresh data, each run once (D2): sweep seeds 2042 and 2043 at 262 tracks
and at NAS scale, panels drawn by the ladder's 262-track sweep
(`work/s102/fresh-262.sh`, `fresh-nas.sh`); generated mixes of seed 2044
(16 mixes) at 262 tracks. Version 1 runs under 50 at 262 tracks and at
NAS scale, quota 40 under 100 and 128; A58 is applied to the saved hits
and windows by `rule_candidates.py table work/s102/fresh.json A=58`
(a configuration marked fresh, so no threshold can be derived from it).
Classes: session 96's, with the fresh ladder reports as witness.

Bars, for each profile:
- **F1**: no confident class (iii) detection under A58 on either fresh
  sweep seed, at 262 tracks or at NAS scale.
- **F2**: at NAS scale, no right answer lost against the profile's own
  NAS rule (67; 128) on either seed, and for version 1 at most 2 lost
  per seed against 50, the rule it keeps.
- **F3**: at 262 tracks, at most 5 right answers lost against the own
  rule (50; 100) over both seeds' 1,080 indexed queries (stage one: 5
  and 2 of 3,060 indexed sweep queries).
- **F4**: on the mixes of seed 2044, plays confident under A58 at least
  those under the own rule minus 3, and no wrong entry (a confident
  detection overlapping no play of its cluster).

A58 holds as a candidate statement of the rule if F1-F4 hold for both
profiles. Reported beside the bars, not bars: right answers gained,
confident class (ii) detections, related versions named.

## UnmixDB's open half (step 4; registered at 07:21, before its reports are read)

Seen data: both profiles have searched sets 044, 222 and 281 (0401,
0434), and no rule was ever set on them; nothing in stage one or in
A58's derivation read them. No new search: A58 is applied to the saved
hits and windows of version 1's report of 0401
(`work/s97/runs/dense`, made under 50) and quota 40's of 0434 without
the wider range (`work/s100/unmix/q40-off`, made under 100), beside each
under its own 262-track rule (B), by `rule_candidates.py table
work/s102/unmixdb.json A=58`: a whole play (unmixdb_tables's truth) is
found when a detection of its file overlapping it passes; a wrong entry
is a detection that passes and overlaps no play of its file. Before
A58 is applied, B must reproduce 0401's and 0434's counts (2,789 and
2,644 whole plays, 0 wrong); otherwise the counting is fixed first and
said so.

What counts as carrying over (both):
- **U1**: under A58 quota 40 finds at least as many whole plays as
  version 1 (B: 2,644 against 2,789).
- **U2**: no wrong entry under A58 for either profile.
Reported beside them: each profile's whole plays under A58 against B.

## Plan with times

| Time | Step |
|---|---|
| 07:05-07:55 | Reading; brief, checklist, CLAUDE.md; commit |
| 07:55-08:25 | `scripts/analysis/rule_candidates.py` and its test; review (Codex); fixes; commit |
| 08:25-08:45 | Stage one; experiment 0450 |
| 08:45-08:55 | The registration (freeze) committed; experiment 0451 |
| 08:55-09:40 | Fresh runs: sweeps 2042, 2043 at 262 tracks and NAS scale (ladder, version 1, quota 40); mixes 2044 at 262 tracks |
| 09:15-09:45 | Merge master when it holds sessions 100 and 101; `check.sh` |
| 09:40-09:55 | Scoring; experiment 0452; UnmixDB registration, run, 0453; outcome 0454 |
| 09:55-10:20 | Documents; numbers check (review); final checks; READY-TO-MERGE |

## Decisions

- **D1 (07:10): candidates from fields the reports hold.** Every
  candidate scored tonight is computed from fields the saved reports
  already hold, so no harness code changes, no existing output can
  change and no seen panel is rerun; (b), (c) and the per-window
  condition need new fields and reruns at both sizes (above), which do
  not fit beside step 3's fresh runs, and are left to a later session
  with what each needs. The scoring script is committed under
  `scripts/analysis/` and reviewed as code.
- **D2 (07:10): fresh seeds.** Sweep seeds 2042 and 2043, generated-mix
  seed 2044 (state at the start). `robust` is not part of step 3.
- **D3 (07:10): the configuration's own rule at NAS scale for version 1
  is 67**, the rule derived and registered for that size (0391), with
  50, the rule version 1 kept, reported beside it.

- **D4 (07:17): step 1's review (Codex `gpt-6.2-sol`, high), nine
  findings, before the commit; none of the candidates had been scored.**
  Taken: the shared panels' runner-up now uses the other library's
  clusters (defect 1); the 262-track scans' wrong answers are the
  scorer's false candidates alone, no longer filtered by the clusters
  credited elsewhere in the mix nor joined with the wrong
  identifications (4); mixes use each mix's whole detection list for the
  plays, the runner-up and the wrong entries, not the score's shortlist
  of false candidates (5); `robust`'s strongest wrong detection, whose
  windows the report does not hold, is counted apart as a bound, never
  as a wrong answer (3, 9); the table gives kept and version 1 at NAS
  scale under 50 beside 67 (6); a configuration marked fresh is
  evaluated only under frozen thresholds (7); no bytecode is written (8).
  Answered as a limit (2): an invariant scan report holds one credited
  detection per track (the strongest by hits), so for the scans the
  identifying detection is that one under every candidate. The baseline
  still reproduces 5,000, 0, 147 and 5,018, 0, 87.

- **D5 (07:24): the second review (Codex `gpt-6.2-sol`, high) of the
  mixes and UnmixDB scoring, seven findings, before any fresh report or
  UnmixDB report was read.** Taken: per-seed counts of right, lost,
  gained and class (iii), and rows of each candidate against the other
  rule (50) a configuration names, so F2 is judged per seed; the UnmixDB
  configuration names the expected baseline (2,789 and 2,644, 0 wrong)
  and the script stops before any A58 row if B does not reproduce it;
  the whole-play join checks each play's file and that every play of a
  scored mix is present, as `unmixdb_tables.py` does; a configuration
  marked fresh is evaluated only under the thresholds it registers
  (`A=58`); mix detections are joined on asset, span, hits and windows.
  Answered: F4 counts a confident detection of another cluster's
  same-title file overlapping a play as a wrong entry, as registered,
  where the harness's scorer would credit it; any such entry is named.
  Stage one's numbers are unchanged by the fixes.

- **D6 (08:07): a panel file written into the main checkout.** The
  generated-mix runs of seed 2044 (07:24) were started without
  `--panels`, so the harness wrote their held-out draw to the main
  checkout's `docs/panels/sweep-seed-2044.json` (untracked). `regress
  --strict` digests that directory, and session 101's two final
  regressions (07:59, 08:05) failed on it ("provenance (panels)
  incomparable", every detection identical). Found in session 100's
  notes during the numbers check; the file (SHA-256 `b4109193b0e9...`)
  was moved to `work/s102/panels/` at 08:07 and session 101 was told by
  message. The mixes' reports do not depend on where the panel lies.
- **D7 (08:10): the numbers check (Codex `gpt-6.2-sol`, high)**
  reproduced every table and the ad-hoc figures; corrections taken: the
  collision's evidence named per candidate (0450), two wrong scan
  entries under D (one under DA), the related counts named as queries,
  the quota-40 figure in 3 windows as 62 hits (31 scaled), the NAS
  comparison against 50 (one seen answer), the registration times as
  commit and run times, the ratio analysis labelled as not isolating its
  cause, "removes the density" replaced by "brings the rules close",
  F3's seen denominator 3,060, the handoff's seed 2044 seen by the two
  invariant profiles only.

- **D8 (08:22): the merge waits for session 103.** The orchestrating
  thread changed step 8: master (`5064dfc`, sessions 100 and 101) was
  merged at 08:19 (`6b66d82`; documents only in conflict, kept in the
  order of the session numbers; no code conflict), but the final merge
  waits until master's notes hold a "Session 103" section and
  `work/bin/s103-final/` exists (session 103 works on master, scratch
  `work/s103/`, tmux `s103-`, left alone); if not by 10:40, master as it
  then stands is merged and that is said. The checks of step 8 then run
  on that merge, and `work/s102/READY-TO-MERGE` follows. The checks
  started at 08:20 on `6b66d82` (build `work/bin/s102-final/`) are an
  early run and are repeated after the last merge.

## Running now

- 08:46: the early final checks passed (notes, "Final checks"). A
  background watch waits for master's "Session 103" section and
  `work/bin/s103-final/` (or 10:40); then merge, rebuild
  `work/bin/s102-final/`, rerun `work/s102/final.sh` and
  `final-check.sh`, write `work/s102/READY-TO-MERGE`.
