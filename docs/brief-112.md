# Session 112 brief: the union "A58 or T3-44" in the harness, and reproducible reports

Written on 2026-12-15, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-112-checklist.md` (progress).
3. `docs/calibration.md` ("A58 or T3-44"); experiments 0485-0487; the
   notes "Session 108"; the outside report's sections named in the
   prompt (`docs/research/2026-12-15-outside-advice.md` once step 6 has
   copied it).
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 112 of Gunfinger: build the union "A58 or T3-44" into the harness as an opt-in rule that reproduces session 108's numbers exactly, and repair what makes the invariant engine's results hard to reproduce. It belongs to tonight's run of the invariant-engine work (ADR 0026), which follows an outside review of the record. It spends no fresh seed: everything here is engineering and replay on seen data.

Where the work stands (notes "Session 102", "Session 105" and "Session 108"; `docs/calibration.md`; experiments 0450-0453 and 0480-0487): the invariant engine's version 1 (`query-dense`, quota 20) is the default profile with a rule of 50 hits in 3 windows; `query-dense+quota-40` is an opt-in base with rules of 100 (262 tracks) and 128 (NAS scale). A58 (hits x 20 / quota of at least 58, on a chain with hits in 3 windows) is the common statement of the rule. The union "A58 or T3-44" (a detection is also confident when at least 3 windows hold at least 5 scaled hits each and those windows sum to at least 44 scaled hits) met its registration in session 108 and is the candidate statement, but it exists only in `scripts/analysis/window_rule.py`, which scores reports written with `--chain-windows`. No report says which rule scored it.

What the outside review found, and what this session is for. An outside adviser (another model, read-only) read the record on 2026-12-15; its report is `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-15.md` (untracked; read the executive summary, "The union trades specificity for recovery", "Ranked sessions" item 2, and in "Registration, statistical power and audit findings" the paragraphs "Margins" and "Reproducibility fixes before another confirmation"). Its counts marked "replay" are exploratory: reproduce each before you rest anything on it, and treat its claims about the code as a reading to check. Its findings for you:
- A design other than version 1's, the quota of 40 among them, falls back to version 0's rule of 40 hits unless `--invariant-rule` is given (`crates/gunfinger-eval/src/invariant/variant.rs`, `choose` and `rule_of_design`), and a report's record of how it was made (`Made`) holds the profile and the rule and omits the range of speeds; `external-mixes` records no structured configuration at all.
- `window_rule.py` credits a same-title detection as right in sweeps and joins the mixes' truth by cluster alone, where the Rust scoring credits titles in mixes too; a scan replay that keeps only the strongest credited detection cannot certify a window rule in general; `scripts/analysis/rule_candidates.py` depends on `work/s96/classes.py`, which is unversioned and holds local paths; `work/s107/scripts/joint.py` can read a missing join as no ladder evidence and `unmix_joint.py` pairs rows by order.
- In `ladder_count.rs` a decoy's `exact` count is filtered to the windows inside the file while its `near` count is copied unfiltered.
- On the shared development panels with the played file absent, the union names a related version on 159 of 419 queries for version 1 and 124 for the quota of 40, against 120 and 65 under A58 and 147 and 87 under the profiles' own rules: a cost of the union that session 108's bars could hardly see.
- The factor that set 44 (38 x 38 / 33) rests on one jump, and the strongest fresh detection with no known relation scored 27, so the setting has not been tested hard.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s112-union-in-harness`, made from master at `f1c6c8d` (sessions 104 to 108 merged). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 105 to 108 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s112/`; builds go to your worktree's own `target/` and to `work/bin/s112-*/` there. Three other sessions work tonight in their own worktrees and will merge before or after you: session 109 (a NAS-scale panel of new recordings; it owns the NAS command's new arm, `commands/invariant_scale.rs` and `invariant/scale.rs`), session 110 (the two engines' agreement on file and timing; it owns the detection fields the sweep summaries gain and the agreement scoring, and it may touch `ladder_count.rs`: make your decoy fix there as small as it can be), and session 111 (search cost with identical output; it owns every file under `crates/gunfinger-core/src/invariant/` and `crates/gunfinger-core/src/invariant.rs`). You own `crates/gunfinger-eval/src/invariant/variant.rs`, the rule (`confidence.rs` as far as the invariant rule goes), what reports record of their configuration, and `scripts/analysis/window_rule.py` and `rule_candidates.py`. Keep out of the others' files where you can; leave their scratch directories and tmux sessions (`s109-`, `s110-`, `s111-`) alone. You may read the saved reports under `work/s96/` to `work/s108/`.

The machine and its load: Fedora Linux 45, AMD Ryzen 9 5950X (16 cores, 32 threads; CPU n and n+16 share a core), 64 GB RAM. The cores are split tonight so that session 111 can time searches: CPUs 12-15 and 28-31 are for session 111's timed runs alone. Start every build, check and run of yours as `taskset -c 0-11,16-27 nice -n 15 ...`, with at most 8 jobs, and keep at most 1 NAS-scale run going at a time; prefer rescoring saved reports to rerunning searches. Timings of yours are indicative only.

Time box: started about 02:55 on 2026-12-15. Aim to have everything written up by about 09:00; everything, the merge included, ends by 11:00. The deadline is soft for a step in progress; if time runs short, cut from the end of step 4's list first, then step 5, and record what you cut.

Environment (check each; the handoffs of sessions 106 to 108 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (other sessions take the same lock).
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten.
- No fresh seed is yours. Every panel you search is seen: session 108's seeds 2074 to 2077 for the replay, the calibration sets, the shared panels' development halves.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s112-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).

First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`'s wording rule and layout, `docs/session-rules.md`, `docs/calibration.md`, `docs/brief-108.md` (the setting's procedure and the registration), the notes "Session 102", "Session 105" and "Session 108", experiments 0480-0487, the adviser's sections named above, and the code you own). Write `docs/brief-112.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-112-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0540-0549.

Steps:

1. The acceptance test, written in the brief before the code. The rule as a named opt-in setting of `--invariant-rule` for any quota: A58 on the chain's total, or T3-44 on its windows, in whole-number arithmetic with no rounding of a scaled value (for a quota q a window qualifies when 4 x its hits is at least q; a scaled sum is compared by cross-multiplication); say what the "possible" tier is under the union, and that it never overrides a confident result. The harness computes the windows itself, so the rule needs no `--chain-windows` file; reports record, per detection, the total, the number of windows with hits, the number of qualifying windows and their sum. The bars: with the setting off, every report is byte for byte what the base build writes, apart from fields that record time (show it on a 262-track sweep and on a `robust` run); with it on, every detection's level agrees with `window_rule.py`'s predicate on session 108's fresh reports for both profiles at both sizes (sweeps 2074 and 2075, `robust` 2076, mixes 2077) and the totals equal experiment 0486's; unit tests cover a scaled sum of 43 against 44 and 57 against 58, two qualifying windows, windows with a gap between them, windows that are not consecutive, and the quota of 40; rescoring a saved report and `seconds` give the levels of the live run; a report that lacks what the rule needs fails with an error and is never scored as if the rule had passed or failed.

2. The code, reviewed before commit (below), then the replay of step 1's bars. A difference from 0486 is investigated until explained: either the script or the harness is wrong, and the experiment says which.

3. What a report says of how it was made. Every report of the invariant engine records the effective profile, quota, range of speeds, playback, rule and the panel's identity, `external-mixes` included; older reports still read, with what they lack shown as unknown and never guessed. For a design with no rule of its own, replace the silent fallback to version 0's rule of 40 by the conservative choice you can defend from the record (an error asking for `--invariant-rule`, or a named default per design), keeping version 0's and version 1's present behaviour and the protocol script's runs identical; record the choice in the brief.

4. The scoring scripts, each change with a unit test and reviewed before its numbers are used:
   - `window_rule.py`: mixes credit titles as the Rust scoring does; a lower-total chain that passes the window rule beside a higher one that fails is scored right (add that test); say what a scan replay can and cannot certify.
   - The classes of session 96 move from `work/s96/classes.py` into `scripts/analysis/` with their inputs named as arguments (no local path in the code), so that `rule_candidates.py` and `window_rule.py` run from a clean checkout plus the reports; check that the moved code gives the saved classes.
   - Session 107's joint scoring (`work/s107/scripts/joint.py`, `unmix_joint.py`): move what 0503 and 0504 rest on into `scripts/analysis/` with joins by key that fail on a missing or duplicate row, and confirm 0503's and 0504's totals; state any number that moves.
   - `ladder_count.rs`: the decoy's `near` count filtered as its `exact` count is, with a test of a decoy partly outside the file; confirm that no number of 0500-0505 rests on the unfiltered value, or state which does.
   - `scripts/invariant-protocol.sh`: a resumed run is accepted only if its report is complete (the expected rows present) and was made by the same binary and options; a partial report is never scored.

5. The union's cost on related versions, reproduced: the table of queries naming a related version on the shared development panels with the played file absent (both panels' development halves; version 1 and the quota of 40; the own rule, A58, the union, T3-38), from session 105's saved chains, with the ladder's count beside. If it reproduces, `docs/calibration.md` states it beside the union's gains, and says that the union is a candidate whose cost on related versions is measured and whose setting awaits a harder test (session 109 runs one tonight on new recordings; do not wait for it).

6. The adviser's report in the record. Copy it to `docs/research/2026-12-15-outside-advice.md` as an outside document: unchanged in substance, with a short header saying what it is, who asked (the orchestrating thread, on the user's instruction), that its "replay" counts are exploratory, and which sessions acted on which part (109 to 112); remove only the absolute paths of the local machine and anything the corpus's privacy forbids. `docs/research/2026-11-05-external-review.md` is the precedent for form. Its punctuation is the outside author's and stays, apart from em dashes if it has any.

7. The outcome: the roadmap's "The invariant engine" item, the design note (a new section 22; sessions 109, 110 and 111 take 19, 20 and 21), `docs/calibration.md`. The default rule does not change; whether the union becomes a default is the user's decision, to be entered in `docs/decisions-queue.md` as a new item with the evidence for and against.

8. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the rule in the harness and its replay; the configuration record and the scripts (what moved, which totals were confirmed); the cost on related versions.

9. Documents: a "Session 112" section at the end of `docs/session-notes.md` with its index line and a handoff (how to run and rescore under the union; what every later session must pass to get a reproducible report); a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch; both `regress --strict` runs identical under the `flock`; the invariant default's identity reports equal to session 98's as sessions 104 to 106 checked them; `git status` clean.

10. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s112/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s112/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to are resolved by keeping all, in the order of the session numbers, with no conflict marker left (renumber your design-note section if needed); conflicts in code keep both sides' behaviour and are shown to the reviewer; run `scripts/check.sh`, both `regress --strict` runs and step 1's replay once more on the merged build; then write `/home/razorjack/Projects/opensource/gunfinger/work/s112/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared by 10:35, merge what master holds then, do the same checks, write the file and say so.

Your final message: how the rule is switched on and what reports now record; each bar of step 1 with its result; every total of an earlier experiment you confirmed and every one that moved, with the cause; the table of step 5; the choice made for designs without a rule; what you cut; and what you would do next.

The review (the standing rule): when a step's code is written (the scoring scripts included) and before it is committed or its numbers are used, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff and `docs/brief-112.md`; never open anything under `corpus/` or `work/panako/`; look for any input on which the harness's rule and the script's predicate could disagree (rounding, the order of windows, gaps, the quota's scaling, a chain with more than one run of windows), for a report that could be scored under a rule other than the one it records, for a change in any existing report's bytes with the setting off, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- Neither engine's default behaviour changes; the invariant engine's default profile and rule do not change. No new crates, no SIMD, no `unsafe`.
- Long runs start detached under tmux with their own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s112-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change. `corpus/` is private and never committed.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## State at the start (02:57)

- Branch `s112-union-in-harness` at `f1c6c8d`, clean. The tmux server
  is up with `keepalive` and sessions of 109 (`s109-panel`), 110
  (`s110-nas`, `s110-nas4`) and 111 (`s111-idAnas`, `s111-profile`);
  load average about 40.
- The rules: version 1 50 hits in 3 windows (`INVARIANT_RULE`, the
  default), version 0 40 (`INVARIANT_RULE_VERSION_0`), quota 40 100
  (262 tracks) and 128 (NAS scale) given by `--invariant-rule`; any
  named design other than version 1's falls back to version 0's 40
  without `--invariant-rule` (`variant.rs`, `rule_of_design`). The
  union "A58 or T3-44" exists only in `window_rule.py` (`AT`).
- Session 108's fresh reports and chain lines: `work/s108/fresh/`
  (`reports/`, `chains/`, `mixes/`), its configuration
  `work/s108/fresh.json`, output `fresh.txt`; queues `fresh-262.sh`,
  `fresh-nas.sh` (build `work/bin/s108-a/`, a copy of `s105-final`).
  Session 105's protocol reruns with chains: `work/s105/p-v1`,
  `p-q40` (the shared panels' development halves among them).
- A base build of this branch's head (`f1c6c8d`, unchanged code) is
  under way to `target/`, to be copied to `work/bin/s112-base/` for
  the byte-identity bar.

## Plan with times (indicative)

| Time | Step |
|---|---|
| 02:55-03:30 | Reading; brief with the acceptance test; checklist; CLAUDE.md; commit |
| 03:30-05:00 | Step 1's code: the union in `confidence.rs`, windows counted in the harness, the setting in `variant.rs`, report fields, rescoring checks, unit tests; step 3's fallback choice |
| 05:00-05:40 | Review (Codex) of steps 1 and 3's code; meanwhile step 4's scripts and step 5's table code |
| 05:40-07:00 | Fixes, commit; the replay (262-track runs, then the NAS runs one at a time) and the byte-identity runs; step 4's review and commit |
| 07:00-08:00 | Scoring of the replay; step 5; experiments 0540-0542 |
| 08:00-09:00 | Step 6 (the outside report), step 7, documents, the numbers check (review), `check.sh`, both `regress --strict`, identity reports |
| 09:00-11:00 | WORK-DONE; wait for MERGE-NOW; merge; checks again; READY-TO-MERGE |

## Step 1: the acceptance test (written before any code)

**The setting.** `--invariant-rule a58-or-t3-44` (a name, not a
number, so that it cannot be read as a count of hits). For a profile
whose reference keeps a quota of q triplets per second (version 0 and
version 1: 20; `quota-N`: N), and a detection whose chain holds lines
with hits h_1 ... h_n in n windows (n = the report's `windows`, the
sum H = the report's `hits`):

- a window **qualifies** when 4 x h_i >= q (h_i x 20 / q >= 5 scaled
  hits, without dividing); C is the number of qualifying windows and
  S their hits' sum;
- **A58 holds** when n >= 3 and 20 x H >= 58 x q;
- **T3-44 holds** when C >= 3 and 20 x S >= 44 x q;
- **confident** when A58 or T3-44 holds; otherwise **possible** when
  20 x H >= 45 x q (version 1's possible tier of 45 hits in quota-scaled
  hits, the tier the default profile has; quota 40: 90 hits); otherwise
  weak. The possible tier is checked only after both confident clauses
  fail, so it never overrides a confident result and never makes a
  detection confident; possible detections are scored apart and never
  identify (ADR 0006).

All arithmetic is in whole numbers (u64), so no scaled value is
rounded. The windows are those of the chain's lines in window order;
a gap (a window without hits between two with hits) and windows that
are not consecutive change nothing: only the windows' hits count. This
is `window_rule.py`'s `AT` predicate (`passes('AT', 44, ...)`), whose
floats agree with the whole-number form exactly for q = 20 and q = 40
(every scaled value there is a multiple of 0.5).

**Where it is computed.** The harness computes C and S for every
invariant detection from the lines the core's `search_traced` returns
with it (`chain_windows::record`, where `--chain-windows` already reads
them), at the profile's quota; no `--chain-windows` file is needed.
`Evidence` (core `confidence.rs`) gains an optional record of the
counted windows (C, S); the union, when chosen, levels `Pass::Invariant`
evidence; every other pass and rule is unchanged. With the setting on,
every report entry of an invariant detection (sweep and NAS sweep
`queries[].detections[]`, scan `detections`, mixes and external-mixes
detections, `robust` detections where the report lists them, `shared`)
records `counted: {windows: C, hits: S}` beside its `hits` (the total)
and `windows` (the windows with hits); with it off, no such field is
written.

**The bars.**

- **B1, nothing changes with the setting off.** The build of step 1's
  code writes, without the setting, reports byte for byte equal to the
  base build's (`f1c6c8d`) apart from fields that record time: shown on
  a 262-track sweep (version 1, seed 2074, session 108's panels) and on
  a `robust` run (version 1, seed 2076). Also the ladder: both
  `regress --strict` identical (step 9).
- **B2, the levels agree with the script.** With the setting on, the
  replay of session 108's fresh runs (sweeps 2074 and 2075 at 262 tracks
  and at NAS scale, `robust` 2076, mixes 2077; version 1 and
  `query-dense+quota-40`), each with `--chain-windows`: (a) the
  detections (asset, hits, windows, times, speeds) equal session 108's
  reports; (b) every detection's level in the new reports equals
  `window_rule.py`'s `AT` predicate at 44 on session 108's chain lines
  (sweeps, scans and mixes per detection; `robust` per query: own
  confident, same-title and wrong confident counts, since `robust`
  reports list no detections without `--verify` or `--ladder-count`);
  (c) the totals equal 0486's: sweeps 1,072 and 1,077 at 262 tracks,
  1,077 and 1,080 at NAS scale; class (iii) 0; class (ii) at NAS scale
  16 and 18; `robust` 1,797 and 1,815; mix plays 143 and 145, brief 63
  and 65; wrong entries 0.
- **B3, unit tests** of the rule: a scaled sum of 43 against 44 and a
  total of 57 against 58 (version 1 and quota 40), two qualifying
  windows (T3 fails whatever their sum), qualifying windows with a gap
  between them, windows that are not consecutive, a window at exactly
  the floor (4 x h = q) and one below, the quota of 40, the possible
  tier under a confident result, and evidence without counted windows.
- **B4, rescoring.** `rescore` of the replay's saved mixes report and
  `seconds` on it give the live run's levels (every detection).
- **B5, refusal.** Under the setting, a saved report that lacks the
  counted windows of an invariant detection, or that records another
  rule or profile, fails with an error naming what is missing; it is
  never scored as if the rule had passed or failed. `seconds
  --min-span` and `calibrate --engine invariant`, which state a rule
  in hits, refuse the union.

## Decisions

- **D1 (03:40): the base build is `work/bin/s106-final/`.** It was
  built from `eb04b16`, whose crates equal `f1c6c8d`'s (`git diff
  eb04b16 f1c6c8d -- crates` is empty); B1 compares with it. A build of
  the branch head started at 03:00 overlapped the first edits of
  `confidence.rs` in the same `target/`, so it is not used.
- **D2 (04:10): the union's code (step 1).** `Evidence` gains `counted:
  Option<Counted>` (core `confidence.rs`); `Union { quota }` levels
  `Pass::Invariant` evidence when `--invariant-rule a58-or-t3-44` is
  given (`InvariantRule::Union`, chosen once per process beside a rule
  in hits). `chain_windows::record` counts every invariant detection's
  windows at the front end's quota, with or without `--chain-windows`.
  Reports write `counted` only under the union (`scoring::counted_record`),
  so no report under another rule gains a field from the union (step 3
  adds `invariant` to invariant reports, D5). `Pass::rule()`
  keeps its signature: under the union it returns `INVARIANT_RULE` for
  the invariant pass, which levels nothing (`Evidence::confidence` takes
  the union first); the two harness uses of a rule in hits for this
  engine, `calibrate --engine invariant` and `seconds --min-span`,
  refuse the union, and the reports' `rule` strings name the union
  (`invariant_rule()`).
- **D3 (04:10): `rescore` checks how an invariant report was made.**
  It levelled an invariant mixes report under the process's default
  rule whatever the report recorded (a quota 40 report made under 100
  would have been rescored at 50). It now takes `--engine invariant`
  and refuses a report whose recorded profile or rule differs from the
  options', as `seconds` does (`made_as_now`); under the union both
  also refuse a report with an invariant detection lacking `counted`.

- **D4 (03:45): step 1's review (Codex `gpt-6.2-sol`, high), six
  findings, all taken before commit and before any replay.** (1)
  `rescore` and `seconds` checked one read of a report and scored
  another: each now checks and scores the same read. (2) `gaps`,
  `self-match` and `calibrate --engine invariant` would relevel a
  report the union levelled under a rule in hits: they refuse it
  (`variant::made_under_union`). (3) The counted check trusted the
  `invariant` flag it was protecting: under the union every detection
  of an invariant report must record `counted`, and counted windows or
  hits above the detection's totals are refused. (4) `seconds` names its
  rule `a58-or-t3-44` under the union, `robust`'s stereo entries record
  `counted`; the missing configuration of `external-mixes`, `robust` and
  `shared` reports is step 3's. (5) The products are taken in `u128`
  and the counted sum saturates, so no quota a `usize` holds overflows.
  (6) `window_rule.py` decides A58 and T3 in exact rationals (`reaches`),
  as the harness does, with the harness's unit cases and a long chain
  where floats drift as tests. The reviewer found no rounding
  disagreement at quotas 20 and 40, gaps and several runs of windows
  counted correctly, and no change of any report's bytes with the
  setting off by reading. Build `work/bin/s112-a/` (`gunfinger-eval`
  `bbe3b09f...`).
- **D5 (04:10): what invariant reports record of their configuration
  (step 3).** `variant::Made` keeps `profile` and `rule` and gains
  `quota`, `speeds` (the design's range, or the ladder's 0.92..1.08),
  `playback` (how the queries were played: `sweep --speeds NAME`,
  robust's conditions and `--only`, `mixes --kind K [--playing L]`, the
  truth file's mixes, the set's recording) and `panel` (its name and,
  for a file, its SHA-256: the sweep's `panels/sweep-seed-N.json`, the
  truth file, the shared plan). Sweep, scan, `robust`, `mixes`,
  `external-mixes` and `shared` reports under `--engine invariant` write
  it; the new fields are optional, so reports made before still parse.
  Whether one can be levelled again is a separate matter: `seconds` and
  `rescore` need its profile and rule, which `external-mixes`, `robust`
  and `shared` reports from before session 112 do not record, so those
  are refused. `seconds` and `rescore` level a report when its profile and
  rule match the options' (`Made::levels_as`); the other fields describe
  the run and are shown in the refusal (`Made::describe`). No ladder
  report and no report of the default engine changes.
- **D6 (04:10): designs without a rule of their own.** Version 1's
  design is measured under the default (50/45) and version 0's under
  `INVARIANT_RULE_VERSION_0` (40/35), as before. Any other design (quota
  40 among them) used to borrow version 0's 40/35 silently; a command
  that levels its detections now fails and asks for `--invariant-rule`,
  naming the rules measured so far, because quota 40's rule differs with
  the library's size (100 at 262 tracks, 128 at NAS scale; 0411, 0413).
  Commands that level nothing (`query-cost`, `invariant-nas` other than
  `sweep` and `scan`, ladder commands) are unaffected.
  `scripts/invariant-protocol.sh` passes `--invariant-rule 40,35` for
  such designs in its calibration steps, which is the rule they ran
  under before, so its reports keep their numbers.
- **D7 (04:10): the scripts (step 4).** `window_rule.py` credits a mix's
  play found under a file judged to carry its title, as the harness
  does; on session 108's fresh reports the table is unchanged (the
  mixes rows stay 143 and 145 indexed plays, 63 and 65 brief, 0 wrong).
  Session 96's classes moved to `scripts/analysis/relation_classes.py`;
  `rule_candidates.py table work/s102/stage1.json` reproduces every
  value of session 102's `work/s102/stage1.txt` (later additions
  beside: 4 rows "against 50", `by_run` in 11 NAS rows), and `window_rule.py table` reproduces session 108's
  `work/s108/fresh.txt` byte for byte. Session 107's `joint.py` and
  `unmix_joint.py` became `scripts/analysis/joint_rule.py`, whose every
  join is by key and fails on a missing or duplicate row or a count list
  of another length; its eight JSON outputs on 0503's reports equal the
  old script's byte for byte, and the UnmixDB table equals 0504's,
  with the band "past 8%, within 0.80-1.30" counted directly (86 plays,
  pair 21, as 0504 states; the old script banded by distance from 1).
  `ladder_count.rs`: a decoy's `near` count now leaves out the windows
  outside the recording, as its `exact` count does; the aligned counts
  and every decoy's `exact` are unchanged, and no number of 0500-0505
  reads a decoy's `near`. `scripts/invariant-protocol.sh` writes each
  step's command beside its log and skips a step only when its log ends
  `exit 0` under the same command, and checks that every report the
  table reads exists and records the profile and rule before it scores
  (`invariant_protocol.py --check-complete`).

- **D8 (04:40): steps 3 and 4's review (Codex `gpt-6.2-sol`, high).**
  Taken before commit:
  - The protocol's completeness check: it read the expected draws from
    the report itself. It now holds the protocol's fixed sizes (80 draws
    per sweep, its queries 80 times the report's own count of speeds,
    each file, start and speed once, without checking the speeds
    against a list; `robust` 65 rows of 50 queries with 650 held out,
    each once; each scan's tracks; each shared panel's results per
    index), checked against session 105's
    reports of both profiles. Sweeps and scans from before session 112
    are checked on their top-level profile and rule. The seconds must
    have been made with `--invariant-rule RULE` (read from the step's
    `.cmd`). The check writes each report's SHA-256 to `checked.sha256`,
    and the table refuses a report that changed since.
  - The calibration rule of the protocol for a profile spelled other than
    `v1` (for example `query-dense`, version 1's design) would have been
    forced to 40,35. The shell now asks the build: it passes 40,35 only
    when the harness refuses the design without a rule (a probe:
    `calibrate --set no-such-set`, which writes no file), so an older
    build runs as before. On build `s112-b` the probe is refused for
    `query-dense+quota-40` alone among `v1`, `v0`, `query-dense`,
    `query-dense+quota-20` and `query-dense+quota-40`.
  - `joint_rule.py`: both reports of a panel must have the same seed and
    the same queries or plays (an extra ladder query, a duplicate
    invariant query, another file or held-out flag under the same key,
    a mix's play at another time, a mix missing from both reports are
    refused); `robust` refuses a detection of 10 hits or more without
    its ladder count. The ladder counts stay joined by position, which
    the report format requires; the docstring says so, and names 0503's
    two crediting conventions it keeps. The band's ends are inclusive
    (1.08 was "past 8%" in floating point; no UnmixDB play lies on an
    end, so nothing moves). On 0503's reports the eight outputs are
    unchanged byte for byte; on 0504's the table is as before this
    review (the speed rows past 8% by range, 0504's counts).
  - `window_rule.py` reads `docs/same-titles.txt` as `titles.rs` does
    (comments, blank lines, the keyword trimmed, a malformed or repeated
    judgment an error). Its note on scans now states what a scan replay
    reads (the strongest credited detection per track; wrong entries on
    every unmatched detection).
  - Mixes reports record a stereo fault and, for kinds that draw on the
    shared-material panel, that panel's file and SHA-256 in `playback`.
  - Both test files call `unittest.main()` at their end.
  Not taken, with the reason:
  - Panel digests are taken by reading the file again after it was
    parsed. The panels and truth files are never rewritten during a run
    (committed panels do not change; the sweep panels are written once
    per work directory), so the two reads agree in practice; hashing the
    parsed bytes would touch every loader.
  - Pre-existing and outside this session's acceptance test: `gaps` and
    `self-match` level an invariant report made under one rule in hits
    with the process's rule, `calibrate` selects samples with today's
    rule, and a detection whose `invariant` flag was lost would be
    levelled as ladder evidence. Recorded for a later session.
  - The decoy test exercises `counted` with a window mask; the mask that
    `count` passes is `inside`, the same vector that filters `exact`.

- **D9 (06:10): the numbers check (Codex `gpt-6.2-sol`, high).** Every
  count in 0540-0542 and the documents matches its source. Eight
  wording findings, all taken: B2 checked the levels the reports record
  (per sweep detection, per mix play and wrong count, per `robust`
  query), not every detection's; the chain files are equal as sets of
  lines, not line for line; `seconds` in B4 runs under the union and is
  not compared detection by detection; B1 is two reports of step 1's
  code; the old UnmixDB script's speed rows past 8% differ from the new
  ones while 0504's published counts match; the joins' and the sweep
  check's scope stated exactly; the stage-one command and its later
  additions named; a panel digest applies to file panels only.

- **D10 (07:15): the merge's review (Codex `gpt-6.2-sol`, high).** Every
  field conflict keeps both parents' values; the documents keep both
  sides in session order, and item 14's session 109 sentence matches
  0511-0514. Two findings in session 109's panel arm, both taken in a
  commit after the merge: its report's `rule` named the default 50/45
  under the union (it now states `invariant_rule()`, the same string as
  before for every rule in hits), and `invariant-nas panel
  --render-only`, which searches nothing, no longer needs
  `--invariant-rule` for a design without a rule. The build of the merge,
  `s112-final`, predates this commit; the replay, the regressions and the
  identity runs do not reach the panel arm, so they stand for it.

## Running now

03:47: queues `s112-q262` (B1 identity runs, done at 04:54; then the
262-track replay) and `s112-qnas` (the NAS replay), log
`work/s112/logs/queue.log`, reports in `work/s112/off-*` and
`work/s112/replay`. 05:05: a background wait runs `work/s112/b45.sh`
(B4 and B5, build `s112-b`) after the replay's mixes, log
`work/s112/logs/b45.log` (done 05:06, B4-B5 hold). 05:21: `cargo test`
of the steps 3-4 code in tmux `s112-test`, log
`work/s112/logs/test-b.log` (a first run in the background reached the
30-minute limit in the end-to-end tests and was stopped). 06:10: the
replay is done (B2 holds, `work/s112/b2.txt`); final checks with build
`s112-b` in tmux `s112-final` (`work/s112/final.sh`: both regressions
under the lock, the identity reports, store digests), log
`work/s112/logs/final.log`; the numbers check (Codex) running. 06:42:
all final checks pass (notes "Session 112"); nothing runs. 06:43:
`WORK-DONE` holds `419a56e`; waiting for `MERGE-NOW` (a background
wait in this session, until 10:35). 06:59: `MERGE-NOW`; master
(sessions 109 and 110) merged in `eca09bc`; build
`work/bin/s112-final/` (`work/s112/build-final.txt`). 07:04:
`work/s112/merged.sh` runs step 1's replay on it into
`work/s112/replay-merged` (tmux `s112-m262`, then `check.sh` as
`check-2`; tmux `s112-mnas`, then both regressions,
`merged-regress.sh`), logs `work/s112/logs/` (`m262.log`, `mnas.log`,
`queue.log`); B2 on it afterwards (`work/s112/b2-merged.txt`). The
merge's conflict resolutions are under review (Codex). 08:59: the checks
after the merge pass (notes "Session 112"); nothing runs.
