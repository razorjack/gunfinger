# Session 105 brief: an acceptance rule for the invariant engine stated window by window

Written on 2026-12-14, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-105-checklist.md` (progress).
3. ADR 0026; `docs/calibration.md` (the invariant engine's rules); the
   roadmap's "The invariant engine" and "A minimum span instead of 3
   windows"; experiments 0304, 0342, 0391-0393, 0450-0453, 0461-0462;
   the notes "Session 102" and "Session 103"; `docs/brief-102.md`.
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 105 of Gunfinger: an acceptance rule for the invariant engine that states its evidence window by window. It belongs to a second overnight run of the invariant-engine work (ADR 0026); sessions 96 to 103 were the first (2026-12-06).

Why this (roadmap, "The invariant engine"; notes "Session 96", "Session 102" and "Session 103"; experiments 0391-0393, 0450-0453, 0460-0462): the rule is a total of hits on one chain, with a condition that the chain has hits in 3 windows of 10 s. Three findings point at the windows.
- Session 102 (0453): every pooled derivation of a common threshold collided on one case, version 1 at the NAS collection's size, where a detection with no known relation holds 77 hits against a weakest right answer of 43; but that detection has hits in 2 windows only, and in 3 windows the strongest is 41 (62 for the quota of 40, 31 scaled). Experiment 0304's procedure doubles the strongest false detection whatever its windows, so the one condition that separates these classes does not enter the threshold. A statistic per window was dropped from that session because the reports do not hold hits per window.
- Session 103 (0461-0462): a lookup that gained answers beyond 8% of speed failed its registration because some answers kept 50 hits or more but fell from 3 windows to 2, which today's rule rejects.
- Sessions 91, 93 and 95: 13 of 14 mix plays the engine loses against the ladder are brief plays with hits in 2 windows; a count on 2 windows made most of them confident without a wrong answer, with another statistic (0342, 0363, 0382).
The common statement of the rule that held across density and size is A58 (hits x 20 / quota of at least 58, in 3 windows; `docs/calibration.md`). The question for this session: with hits per window known, is there a rule on the windows themselves (how much each must hold, how many must hold it, over what span) that keeps detections with no known relation out with a lower total than today's, and that makes brief plays and answers on 2 strong windows confident without a wrong answer?

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s105-window-rule`, made from master at `391faeb`. Session 104 works on master in the main checkout at the same time: it brings refined event points back (commit `21e4a7a`'s code) and builds a store of the NAS collection for them, which loads the machine for about 3 hours; it changes event points and stores, not how evidence is scored. Keep your changes to the scoring of evidence and to what the harness writes beside its reports. Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 97 and 102 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s105/`; builds go to your worktree's own `target/` and to `work/bin/s105-*/` there. Leave alone `work/s104/`, `work/invariant/peaks-nas-refined/` and every tmux session whose name starts with `s104-`.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; it was restarted tonight, so check that the NAS share is mounted (`/mnt/atlas`, an automount) if a step reads it. Timings are indicative only.

Time box: started about 02:40 on 2026-12-14. Aim to have every run finished and written up by about 05:40, and the branch ready to merge by about 06:10 (below). The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress; in step 4 the `robust` panel is the first thing to cut, the NAS-scale sweeps the last. Start long runs early and write while they run.

Environment (check each; the handoffs of sessions 98 and 102 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 104 takes the same lock). The test that failed in worktrees was fixed in session 100: `scripts/check.sh` runs plainly.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten. Saved reports, read only: sessions 96, 98, 100, 102 and 103 under `work/s96/`, `work/s98/`, `work/s100/`, `work/s102/`, `work/s103/` (session 102's `scripts/analysis/rule_candidates.py` reads them and scores candidates; session 96's `work/s96/classes.py` gives the classes of other detections by record). UnmixDB's open half: session 97's stores, truth and lists under `work/s97/`; its kept half (sets 123, 230 and 275) stays zipped and unsearched.
- Fresh seeds for every kind of panel (sweeps, generated mixes, `robust`): yours are 2070 to 2079; session 104 takes 2063 to 2069. New panel files stay out of `docs/panels/` (`regress --strict` digests that directory) and out of the main checkout's tracked directories altogether: keep them under `work/s105/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s105-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit at times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, `docs/calibration.md`, the roadmap's "The invariant engine" and "A minimum span instead of 3 windows" (the ladder's history with the same question, and decisions queue item 1), the design note's sections on the rule and section 12, experiments 0304, 0342, 0391-0393, 0450-0453 and 0461-0462, the notes "Session 102" and "Session 103", `docs/brief-102.md`.
2. Write `docs/brief-105.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-105-checklist.md`. In CLAUDE.md, do not edit the sentence that names the current session (session 104 edits it): add your documents to item 16's list of sessions instead. Commit on your branch. Experiments number 0480-0489.

Steps:

1. The data: hits per window of each detection's chain (and the chain's first and last aligned hit, if a span is among your candidates), written by the harness beside the existing reports, in a new file or behind an opt-in flag, so that every existing report stays byte-identical and no detection, default or rule changes. Tests. Review before the commit (below). Then rerun, with the flag, the seen panels that stage one needs and no others: at least the sweeps of the seen seeds at NAS scale and the calibration panels and generated mixes at 262 tracks, for version 1 and for `query-dense+quota-40`; the reruns' detections must equal the saved ones.

2. The candidates, defined exactly in the brief and committed before any of them is scored. All in quota-scaled hits, so that one statement serves both densities. The baseline is A58 (a total, in 3 windows). Against it, rules on the windows, for example: each of the 3 strongest windows holds at least w; the weakest of the windows that count holds at least w and the total at least T; at least w in each of 2 windows together with a total or a span that 2 chance windows do not reach; a span of supported time in place of the count of windows. Keep the list short enough to finish; say for each what it is meant to gain (a lower total at NAS scale; brief plays; answers on 2 strong windows) and what could go wrong with it.

3. Stage one, on seen data only, without UnmixDB: for each candidate one setting for all four configurations (version 1 and the quota of 40, at 262 tracks and at NAS scale), derived by a procedure you write down first (0304's idea, applied to the candidate's own statistic: the strongest detection with no known relation under that statistic sets the level). The table, for each configuration: right answers kept, gained and lost against that configuration's own registered rule and against A58; confident detections with no known relation; related versions named on the shared panels' development halves; generated-mix plays confident, the brief ones apart. State plainly whether any candidate beats A58 and where each breaks.

4. Stage two: freeze the best candidate with its setting (or the best two, labelled) in the brief and commit, with bars and numbers, before any fresh data is rendered. On fresh panels (sweeps of two fresh seeds at 262 tracks and at NAS scale; generated mixes of a fresh seed, which hold the brief plays; `robust` of a fresh seed, which holds the needle skips), for version 1 and the quota of 40: no confident detection with no known relation and no wrong entry; right answers at least A58's on the same queries less a stated number; and what the candidate must gain where it is meant to gain (brief plays, needle skips), with the ladder's counts beside. Run each once. Do not adjust anything afterwards.

5. Two checks after the freeze, labelled as seen data: UnmixDB's open half under the frozen rule for both densities, beside A58 and each density's own rule (0452); and session 103's saved reports of the band lookup (`work/s103/`), to count how many of the answers it lost by falling from 3 windows to 2 the frozen rule would have kept, if those reports hold what the rule needs (otherwise say what a rerun would take; the lookup's code is in `971b29e`, not in the tree, so do not rebuild it).

6. The outcome, by the registration. A rule that meets its bars is recorded in `docs/calibration.md` as a candidate statement beside A58, and built as an opt-in form of the invariant rule in the harness if that is small (the engine's default rule does not change), with what adopting it needs. One that fails is reported with numbers and what it rules out. Either way, say how later variants should be registered.

7. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the data and the candidates; stage one; the registration and the fresh runs; the two checks; the outcome.

8. Documents: the roadmap's "The invariant engine" item; the design note; `docs/calibration.md`; a "Session 105" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist.

9. The merge. When your work is committed, wait until master's `docs/session-notes.md` holds a "Session 104" section and `work/bin/s104-final/` exists in the main checkout (session 104 is asked to finish at about 05:30). Then merge master into your branch. Conflicts in the documents several sessions append to (`docs/session-notes.md`, `docs/status.md`, the roadmap, CLAUDE.md, `AGENTS.md`, the design note, `docs/calibration.md`) are resolved by keeping all, in the order of the session numbers; a conflict in code goes to the reviewer before the merge is committed. After the merge, on your branch: `scripts/check.sh` green; both `regress --strict` runs identical with the merged build (`work/bin/s105-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; the stores of the private collections and `docs/pair-verdicts.txt` unchanged; `git status` clean. Then write the file `/home/razorjack/Projects/opensource/gunfinger/work/s105/READY-TO-MERGE` holding your branch's head commit, and end with your final message. The orchestrating thread fast-forwards master. If session 104 has not finished by 06:30, merge what master holds then, do the same checks, write the file and say so.

Your final message: the candidates, stage one's table, the frozen rule, each bar with its number and whether it held, the two checks, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-105.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in which hits are counted in which window and how a chain's windows are numbered, in each statistic's arithmetic, for any way a setting could have been shaped by the fresh data or by UnmixDB, for any path by which an existing output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour and its rule do not change (its minimum span is the user's open decision, item 1 of the decisions queue: this session's rule is for the invariant engine only). Versions 0 and 1 stay reproducible by name; the default profile and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s105-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half. Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` among them).
- Delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## State at the start (02:40)

- Branch `s105-window-rule` at `391faeb` (master after session 102's
  merge). `/mnt/atlas` mounted; tmux server up (`keepalive` only).
  Session 104 runs on master beside this session (`work/s104/`).
- The rules in use: version 1 `INVARIANT_RULE` 50 hits in 3 windows (262
  tracks, 0343); quota 40 100 at 262 tracks (0411) and 128 at NAS scale
  (0413), given with `--invariant-rule`; version 1's NAS rule 67 was
  registered and failed (0393). A58 (hits x 20 / quota at least 58, in 3
  windows) is a candidate statement in `docs/calibration.md` (0451-0453).
- What the reports hold per invariant detection: asset, `hits`,
  `windows`, speed, the scorer's flags; spans in mixes, scans and the
  shared panels; `robust` only the best detection's hits and windows and
  the strongest wrong detection's hits. No report holds hits per window.
- In the code, a detection's chain takes one line per window
  (`search/chains.rs`: a link needs a later window), so `windows` is the
  number of lines on the chain and `hits` their sum; `start_seconds` and
  `end_seconds` are the first and last aligned hit. The invariant
  engine's windows are counted from the start of the query
  (`invariant.rs` `windows_of`: step over the steps of 10 s).

## Plan with times (indicative)

| Time | Step |
|---|---|
| 02:40-03:05 | Reading; the code of step 1 and its tests; identity check |
| 03:05-03:25 | Brief, checklist, CLAUDE.md; review of step 1's code (Codex); fixes; commits |
| 03:25-04:30 | Reruns with the flag: the 262-track protocol for both profiles; NAS sweeps 2026, 2031-2036 for both, version 1's three NAS scans. Meanwhile the scoring script (reviewed before it scores) and experiment 0480 |
| 04:30-04:50 | Stage one; experiment 0481 |
| 04:50-05:00 | The registration committed; fresh runs start |
| 05:00-05:35 | Fresh runs: sweeps 2070 and 2071 (262, NAS), mixes 2072, `robust` 2073 (262) |
| 05:35-05:55 | Scoring; experiment 0482; the two checks (UnmixDB rerun with the flag, session 103's reports); 0483; outcome 0484 |
| 05:55-06:30 | Documents; numbers check (review); merge of master after session 104; final checks; READY-TO-MERGE |

## Step 1: the data (the code)

`--chain-windows PATH` (global, with `--engine invariant` or
`invariant-nas`): every invariant search writes one JSON line to PATH
with its label (the audio file searched, set by the command on the
searching thread) and every detection in the order the search returns
it: asset, `hits`, `windows`, `start_seconds`, `end_seconds`, speed,
and per line of the chain `[window, hits, first, last]` (the window
counted from the start of the query, the line's hits, query time of its
first and last hit). The core's `invariant::search_traced` returns each
detection with its chain's lines; `search_with` is `search_traced` with
the lines dropped, so detections are the same values in the same order
whether or not the flag is given. Reports do not change.

## The candidates (step 2; fixed before any is scored)

Notation, for a detection d of profile with quota q (20 for version 1,
40 for the quota of 40): its chain's lines i = 1..n (n = `windows`), with
hits h_i; scaled hits a_i = h_i x 20 / q; the total A = sum of a_i (A58's
statistic); a_(1) >= a_(2) >= ... the scaled hits of its windows sorted
from the strongest; the span P = `end_seconds` - `start_seconds` (first to
last aligned hit, in query seconds).

- **A58, the baseline**: A >= 58 and n >= 3.
- **W3, three strong windows**: a_(3) >= w (so n >= 3). Statistic
  s = a_(3), 0 when n < 3. Meant to gain: a lower total at NAS scale,
  if detections with no known relation in 3 windows reach their total
  with one or two strong windows and a scrap in the third. Could go
  wrong: a right answer with one quiet window (a breakdown, a play that
  ends early in a window) is lost; no gain for brief plays, which still
  need 3 windows.
- **T3, the total over the windows that count**: a window counts when
  a_i >= 5 (fixed here: a line needs 3 hits to exist, so 5 scaled hits
  is a little above the weakest line of version 1 and 10 hits of the
  quota of 40); confident when at least 3 windows count and the total of
  the counting windows is at least T. Statistic s = sum of a_i over
  windows with a_i >= 5 when at least 3 count, else 0. Meant to gain: the
  same exclusion as W3 while keeping a total, so that one weak window
  does not cost a right answer whose other windows are strong. Could go
  wrong: the floor of 5 is not derived; a chance detection whose third
  window holds 5 scaled hits passes as before.
- **W2, two strong windows over a span**: a_(2) >= w and P >= 15 s
  (0136's and 0342's minimum span; n >= 2 is implied). Statistic
  s = a_(2) when P >= 15, else 0. Meant to gain: brief plays and answers
  on 2 strong windows (session 103's lost answers, 0342's mix plays).
  Could go wrong: session 102's strongest detection of no known relation
  at NAS scale has 2 windows (77 hits); if both its windows are strong,
  w is set high and little is gained, or the derivation collides and
  lets it through; related versions sharing a passage of 15-20 s in 2
  windows are named more often.
- **U, either**: T3 or W2, each with its own derived setting, nothing
  derived again for the union. Meant to gain: both. Could go wrong:
  both.

### The derivation (0304's idea on each statistic, pooled)

Over the four configurations' calibration sets at once (session 102's,
`work/s102/stage1.json`: at 262 tracks 0304's set for each profile,
sweep 2026, the Stakka scan and its leave-outs 3 and 11; at NAS scale
sweeps 2026 and 2031-2036 for both profiles and version 1's scans of
`stakka-skynet-knowledge`, `razorjack-2003-03-29` and
`nocny-trans-vertical-2002-08-23`), the same files rerun with the flag:
- S, the strongest false: the largest s(d) over detections of class
  (iii) (session 96's classes, `work/s96/classes.py`, unchanged, with the
  same ladder witnesses as session 102), counting only detections with
  s > 0.
- W, the weakest identifying: per indexed sweep query, the largest s
  over its right detections; per referenced scan track, s of its
  credited detection; the smallest of these over queries and tracks,
  counting only values s > 0.
- The setting: 2 S rounded up to a whole scaled hit for W3 and W2, to a
  multiple of 5 for T3; if that reaches W (a collision), the geometric
  mean of W and S rounded to a whole scaled hit (0391's clause), and the
  collision noted.

### Stage one's table (step 3)

Per configuration and candidate, under its pooled setting: right answers
(kept, gained and lost) against the configuration's own rule (50; 100;
67, with 50 beside; 128) and against A58; at NAS scale confident class
(iii) and class (ii) detections; at 262 tracks confident wrong answers on
the panels with exact truth (`robust`'s wrong detections now with their
windows), queries of the shared panels' development halves naming a
related version (played file left out), and generated-mix plays
confident, the brief ones apart. A play is brief when its truth spans
less than 40 s of the mix (fixed here: under 40 s a play holds hits in
3 windows only at some places on the window grid). The 262-track
evaluation is the whole protocol of 0390 and 0411.

## The registration (step 4; frozen before any fresh render)

Stage one (0481): T3 alone kept every configuration free of wrong
answers and confident class (iii) detections, and beat A58 (+147 and
+161 answers at 262 tracks, +2 at NAS scale; 16 and 18 lost); W3, W2 and
U made class (iii) detections confident at NAS scale (2, 12 and 3, 12
and 3), so T3 is frozen alone.

**Frozen rule T3-38**: a detection is confident when at least 3 windows
of its chain hold each at least 5 scaled hits (hits x 20 / quota: 5 hits
for version 1, 10 for the quota of 40) and the scaled hits of those
windows sum to at least **38** (version 1 38 hits, quota 40 76). One
setting for both profiles and both sizes.

Fresh data, each run once (D2): sweep seeds 2070 and 2071 at 262 tracks
and at NAS scale, panels drawn by the ladder's 262-track sweep into
`work/s105/panels/` (`work/s105/fresh-262.sh`, `fresh-nas.sh`);
generated mixes of seed 2072 (16 mixes) and `robust` of seed 2073 at 262
tracks for version 1, quota 40 and the ladder. Every invariant run with
`--chain-windows`; the counts by `window_rule.py table
work/s105/fresh.json T3=38` (`make_fresh.py`; the configuration is
marked fresh with these settings registered, so nothing can be derived
from it). Classes: session 96's, with the fresh ladder reports as
witness.

Bars, for each profile:
- **R1, the null**: no confident class (iii) detection under T3-38 on
  either fresh sweep seed at 262 tracks or at NAS scale; no wrong entry
  in the mixes of seed 2072 (a confident detection overlapping no play
  of its cluster); no confident detection of role other in `robust`
  2073.
- **R2, sweeps**: right answers under T3-38 at least A58's on the same
  queries less 2, per configuration over both seeds (stage one lost
  none in the sweeps).
- **R3, mixes**: plays confident under T3-38 at least A58's less 4 for
  version 1 and less 8 for quota 40 (stage one lost 3 and 7 of 135 and
  138).
- **R4, the gain**: `robust` 2073's right answers under T3-38 at least
  A58's plus 60 for each profile (stage one's net gain was 131 and 143),
  with at most 20 lost against A58.

T3-38 holds as a candidate statement of the rule if R1-R4 hold for both
profiles. Reported beside the bars, not bars: each configuration's own
rule, brief plays and needle skips under T3-38, A58 and the own rule
with the ladder's counts, confident class (ii) detections, gains at NAS
scale.

## The two checks (step 5; registered with the freeze)

- **UnmixDB's open half (seen data)**: version 1 and quota 40 rerun with
  `--chain-windows` (`work/s105/unmix.sh`, the commands of 0401 and
  0434), whose reports must equal the saved ones; whole plays and wrong
  entries under T3-38, A58 and each profile's 262-track rule (50; 100).
  Counts as carrying over: no wrong entry under T3-38 for either
  profile, and whole plays under T3-38 at least A58's for each.
- **Session 103's band lookup**: its lost answers fell from 3 windows to
  2, and T3-38 needs 3 windows, so it keeps none of them by its
  definition, whatever the windows hold; the count is reported from
  0461's reports with that reason. A rule that could keep them is one on
  2 windows (W2), which failed stage one's null.

## Decisions

- **D1 (03:00): the flag writes every search's detections, not only
  those the reports keep**, so that statistics of detections the report
  summarises (`robust` keeps only the best and the strongest wrong
  detection's hits) can be computed; the analysis joins a report's query
  to its line by the label and checks that the detections agree.
- **D2 (03:00): fresh seeds.** Sweeps 2070 and 2071, generated mixes
  2072, `robust` 2073; every fresh run takes `--panels work/s105/panels`.

- **D3 (03:00): step 1's review (Codex `gpt-6.2-sol`, high), six
  findings, before the commit.** Taken: the sidecar opens only a new
  file, so a report or an input is never truncated (1); a failed write
  no longer panics: the first error is kept, nothing more is written and
  the command fails at its end naming it (2); the flag is refused for
  commands that do not label their searches (`query-cost`, `calibrate`,
  `seconds`, `invariant-nas` other than `sweep` and `scan`; 3); a test
  of exact hits per window with a competing line, and one that an
  existing file is never overwritten (6). Answered: `shared` searches
  one file against several indexes under one label, and the analysis
  joins its reports, and those of `external-mixes`, by their detections
  (asset, hits, windows, span), refusing two lines that hold the same
  detections with different windows (4); with the flag the timings
  include writing the lines, said in the module's comment, and every
  identity comparison leaves timings out (5). Version 1's sweep 2026 and
  Stakka scan, with and without the flag, equal session 98's identity
  reports apart from timings (`work/s105/idcheck.txt`).

- **D4 (03:20): the scoring script's review (Codex `gpt-6.2-sol`,
  high), eight findings, before anything was scored with it.** Taken:
  `robust` keeps every own detection (a file of the own cluster with
  windows [25, 25, 25] counts when the strongest by hits has [95, 5]),
  and the reconstruction must reproduce the report's best hits, strongest
  wrong hits and confident flag under the run's rule (1); a configuration
  marked fresh needs registered settings equal to those given (2); the
  joins refuse two `robust` lines for one query, lines of another seed,
  sweep detections whose speeds differ, and a scan line lacking any
  reported detection (3); windows must increase along a chain (4);
  `kept` against each baseline is printed (5); a calibration with no
  class (iii) or no identifying detection under a statistic stops the
  script, and A58 is fixed at 58 (6); the mix pool is session 102's
  (the mix's list with the score's false candidates, each detection
  once), and `robust`'s wrong detections are counted apart (7); tests of
  these joins (8). Answered: a scan track is compared through its
  credited detection only, as in session 102, so a scan track gained
  by a window rule that the saved rule did not credit is not counted
  (stated in the table); same-title credit in generated mixes is as in
  session 102 (none in the saved mixes).

- **D5 (03:16): each NAS queue split in two.** Under the shared load
  (session 104's store and runs, load average about 60) version 1's NAS
  sweep of seed 2026 took 10 minutes and quota 40's longer, so a second
  queue per profile (`work/s105/nas-b.sh`, tmux `s105-nas-v1b`,
  `s105-nas-q40b`) runs seeds 2036, 2035 and 2034 into
  `work/s105/nas-v1b` and `nas-q40b`; the first queue's logs for those
  seeds hold a line saying so and an exit line, so it skips them. The
  reports and chain lines are the same runs' wherever they are written.
  At 03:59 the protocol's `shared` panel 2 was started beside panel 1
  for both profiles in the same way (`work/s105/shared2.sh`, logs
  `v1-shared-2p`, `q40-shared-2p`; tmux `s105-sh2-v1`, `s105-sh2-q40`).

- **D6 (03:40): `robust` per condition.** `window_rule.py` also prints
  `robust`'s right answers per condition (needle skips are a target of
  step 4), a reporting field added after D4's review and before anything
  was scored; it is covered by the numbers check at the end.

- **D7 (04:25): no run that reads the NAS share before 04:50**, at the
  orchestrating thread's request (session 104 lets the share's automount
  go idle so that it returns over the wired link). The NAS-scale fresh
  queue waits until 04:50; the 262-track queue reads only `work/` and
  `corpus/`.
- **D8 (04:25): T3-38 frozen alone** (above); W2 is not registered,
  having let class (iii) through on seen data.

- **D9 (04:35): the UnmixDB scoring's review (Codex `gpt-6.2-sol`,
  high), four findings, before it scored anything.** Taken: a mix's
  chain line is found by its label (the audio file's stem is the mix's
  name) and must hold the report's detections, the content join only
  when no label matches (1); every mix and play of the truth must be in
  the report, the first missing named (2, 4); A58 is printed beside a
  frozen rule (3). The reviewer found the version 1 report identical to
  the saved one and session 102's 4,785 scoring queries reproduced.

- **D10 (05:06): runs beside the fresh queues; nothing adjusted.** The
  UnmixDB rerun of step 5 (registered with the freeze) ran from 04:27 to
  04:33, beside the fresh 262-track runs, since it reads only
  `work/s97/`; it was scored after the review of D9. The NAS-scale fresh
  sweeps were split at 05:05 as in D5: seed 2071's three runs in
  `work/s105/fresh-nas-b.sh` (tmux `s105-freshnas-b`), the first
  queue's logs for them marked so. The 262-track fresh results were
  read at 04:55 (R4 fails for quota 40: 22 `robust` answers lost against
  A58, the bar 20); no setting, bar or count was changed afterwards.
- **D11 (06:30): the numbers check and two corrections.** The NAS
  fresh sweeps ended at 06:04; version 1 failed R1 there (one class
  (iii) detection at exactly 38), and the outcome was rewritten for two
  failed bars. The merge `dab16e4` had left a stray conflict line
  (`||||||| 391faeb`) at the end of the design note; it is removed in
  the final commit (no other marker in the tree). The numbers check
  (Codex `gpt-6.2-sol`, high) found no wrong count in the fresh tables
  and 13 findings on wording, verdict descriptions and one baseline
  label; all taken. One concerns the registration's text, which stays
  as committed: R4's rationale cites stage one's net gains over the
  whole 262-track protocol (131 and 143); in `robust` alone they were
  124 and 147. The bar itself (+60, at most 20 lost) is unaffected.

## Running now

06:10: nothing of this session's runs; every log ends `exit 0`. Only
`scripts/check.sh` (tmux `s105-check`) and the numbers check (review)
were left before the final commit.
