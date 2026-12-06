# Session 100 brief: the invariant engine's reach beyond 8% of speed

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-100-checklist.md` (progress).
3. ADR 0026; the roadmap's "The invariant engine" and "Public DJ-mix
   datasets"; the design note `docs/research/2026-12-05-invariant-engine-design.md`
   (§3 "Matching", O11, O20, O21, O25, §5 "The option weighed");
   experiments 0299, 0303, 0306, 0332, 0401, 0402, 0421, 0422; the notes
   "Session 96" to "Session 99".
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 100 of Gunfinger: how far the invariant engine's hashes reach beyond 8% of speed, and a search that uses that reach. It is the fifth session of tonight's run of the invariant-engine work (ADR 0026).

Where the work stands (roadmap, "The invariant engine" and "Public DJ-mix datasets"; notes "Session 96" to "Session 99"): the invariant engine looks each hash up once, whatever the speed, but its search then fits lines only at the ladder's 41 speeds, 0.92 to 1.08, so it finds nothing outside them. This is the design's own ground: the ladder engine pays one lookup per rung, so a wider range costs it in proportion, while hashes that a change of speed leaves alike should cost little more. Nobody has measured it here. On UnmixDB's open half (session 97, 0401-0402) 208 whole plays run more than 8% from native speed (the labels' speeds span 0.45 to 2.10); our version 0 finds 14 of them, and Panako 2.1, the authors' software, 40-42, most of them inside its documented factor range of 0.8 to 1.2 (session 99, 0421-0422). Version 1 (`query-dense`) is the default profile; session 98 recommended a reference quota of 40 (`--invariant-variant query-dense+quota-40`, rules of 100 hits at 262 tracks and 128 at NAS scale; 0410-0413), opt-in, the user's decision to adopt.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Another session (101, partner selection and finer frequency for the same engine) runs at the same time in its own git worktree, on branch `s101-partners`, and uses the processor and memory too: your timings are indicative only, so say so wherever you print one, and where a cost matters compare runs made under the same load, one after the other. Leave alone its worktree, its branch, `work/s101/` and every tmux session whose name starts with `s101-`. It changes how triplets are formed and how event points are stored; you change the search. Keep your changes out of the event points, the hash and the index format unless this prompt asks for it, so that the two merge cleanly.

Time box: started about 05:10 on 2026-12-06. Aim to finish everything by about 07:45. The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress. Start long runs early and write while they run.

Environment (check each; session 98's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Master at `06dc3f0` (session 98's work, and session 99's documents and scoring script merged by the orchestrating thread; no crate changed in that merge, so the code is that of `work/bin/s98-final/`), clean. Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 101 takes the same lock). `scripts/check.sh` takes 13 to 19 minutes on an idle machine, longer tonight.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/` (40,666 records), never rewritten. UnmixDB's open half: session 97's stores, truth and lists under `work/s97/` (its notes and `docs/research/2026-12-06-unmixdb-reproduction.md` give the commands; `gunfinger-eval external-mixes` scores it). The open half has been seen by both engines: runs on it are labelled as such. Its kept half (sets 123, 230 and 275) stays zipped and unsearched.
- Fresh sweep seeds are 2037 and up. New panel files stay out of `docs/panels/` (`regress --strict` digests that directory): keep them under `work/s100/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s100-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone apart from what the repository's experiments say. Engine code comes from papers and our own code only (ADR 0026): the two papers in `work/papers/` say how the authors derive a time factor and a frequency factor from a match, and what range they claim.

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, the roadmap's "The invariant engine", the design note (the search, the lines, the candidates on tying pitch to speed), the two papers' sections on matching and on the range of speeds, experiments 0299-0303, 0306, 0332, 0401-0402, 0421-0422, the notes "Session 96" to "Session 99".
2. Write `docs/brief-100.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-100-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0430-0439.
3. The start regressions follow docs/session-rules.md (skipped when the start build is byte-identical to `s98-final`; record the digests).

Steps:

1. The reach of the hashes, with no search (`event-survival` or its like, on the 262-track collection's recordings): true hits per second, as a share of the hits at native speed, at speeds from 0.70 to 1.40 in steps you choose (finer near 1), for pitch and tempo moving together (a turntable; resampling) and for tempo alone (time stretching, key lock), for version 1 and for the quota of 40. Say what bounds the reach in each direction and which part of the fingerprint sets it (the band's edges, the box in which partners are sought, the quantised ratios, the near-exact lookup), with counts. This step needs no code beyond a wider list of speeds; write its experiment before step 2's runs.

2. The search over a wider range, as an option of the search that is off by default (with it off, every output is byte-identical): the range in which lines are fitted, chosen by the run. How the candidate speeds come about is yours to design from the papers and our own code: more slopes on a grid, or the factor each hit implies through the interval its posting stores, gathered per asset; say what you chose and why, and what the papers do. The acceptance rules and the chains do not change. Also, a small fix on the way: the test `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records` depends on the length of the checkout's path (an error message wraps at 80 columns; sessions 92 and 99 met it in worktrees): make it independent of the path. Tests. Review before the commit (below).

3. The registration, in the brief and committed before any scored run with the wider range. With numbers, at least:
   - inside 0.92 to 1.08 nothing is lost: on the sweeps already seen at 262 tracks and at NAS scale, the same right answers and no new confident detection of another recording, for the profile you test;
   - the null does not rise: the strongest detection of a recording with no known relation (session 96's classes, unchanged), per query, with the wider range against without, at NAS scale;
   - outside it, on a fresh sweep rendered at speeds beyond 8% in both directions (seed 2037; the speeds fixed before rendering, out to where step 1 says hashes survive), how many queries must be right for the option to count as working, and no wrong answer;
   - the cost: search time with the wider range against without, under the same load, and what the ladder engine would pay for the same range (measured if the harness can run a wider ladder without a change to the ladder engine, otherwise computed from its lookups per rung and labelled as computed).
   Fix the range the option is tested at (one range, or two) before the runs. Test on version 1 (the default) and on the quota of 40, each under its own rule.

4. The runs, once each, at 262 tracks and at NAS scale; then UnmixDB's open half with the option (seen data, labelled): the 208 plays beyond 8%, the plays within 8% (none lost), wrong entries, beside the numbers of 0401 and 0421 for the ladder, version 0 and Panako. Then the outcome by the registration: an option that meets its bars stays, opt-in, with what making it the default would need; one that fails is reported and leaves the tree (reviewed), with what the failure shows.

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the reach without search; the registration; the sweeps inside and outside the old range at both sizes, with the null and the cost; UnmixDB; the outcome.

6. Documents and wrap-up: the roadmap's "The invariant engine" item and active queue item 12; the design note; `AGENTS.md` if the module map changes; a "Session 100" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s100-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; `docs/pair-verdicts.txt` and the stores unchanged; `git status` clean. Commit. Your final message: the reach by speed, what you built, each bar with its number and whether it held, the cost beside the ladder's, UnmixDB's table, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-100.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in how candidate speeds are formed and lines fitted outside the old range, for any path by which an output could change with the option off, for anything that touches the ladder engine, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 stay reproducible by name; the default profile, its range and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s100-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half. Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Scratch data goes under `work/s100/`; delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## The state at the start (05:05)

- Master `06dc3f0`, clean. Toolchain 1.98.0, FFmpeg 9.0.2. Load near
  idle at 05:02 (session 101 starting).
- The start build `work/bin/s100-start/` is byte-identical to
  `s98-final`: `gunfinger` `e0091d25d912...`, `gunfinger-eval`
  `34b6d9958bda...`. No crate changed between `8f63147` and `06dc3f0`.
  By `docs/session-rules.md` the start regressions are skipped. The
  store listings and `docs/pair-verdicts.txt` digest as at session 98's
  end (`work/s100/digests-start.txt` equals `work/s98/digests-end.txt`).
- What the code does now: `invariant::search_with` takes the ladder's
  41 speeds (`speed::ladder()`, 0.92 + k 0.004) as slopes and, per asset
  and window, tries every one (`invariant/lines.rs`, `best_alignment`).
  A hit already carries its own time factor: the reference's `t3 - t1`
  (8 bits in the posting) over the query's; `alignment_among` admits a
  hit at a slope only when the two spans agree within 2 steps. The
  lookup reads the same postings whatever the slopes, so a wider range
  changes only the line fitting. The chains have no speed bound (their
  link tolerance is 4 frames + 0.4% of the time between lines).
- The harness can run the ladder on a wider ladder without a change to
  the ladder engine: the global `--extra-rungs K` adds K rungs at each
  end of both ladders (0.4% apart; `speed::ladder_with_extra_rungs`).
- What the papers do (read in full for this session). Six & Leman 2014,
  §2.6 step 6: each match gives a time factor `(t3 - t1)/(t3' - t1')`
  and an offset from it; matches are aligned when `f1' - f1` and the
  offset are constant; the pitch factor follows from `f1' - f1`. §3: the
  evaluation varies speed by -16% to +16% in steps of 2%, and "the
  performance decreases severely above eight percent" of time-scale
  modification; §4 names the time parameters of the hash as the reason
  and redesigning them as the remedy, at a cost in discrimination.
  Six 2021, §2: a linear regression of the time difference from the
  first matches to the last, with a small margin, accepts linear
  time-stretching and speed changes; figure 2 shows queries modified by
  84% to 116%. Neither paper states a search range; the 0.8-1.2 factor
  range of session 99 is the software's documented configuration, not
  the papers'.

## The plan (05:10)

| Time | Work |
|---|---|
| 05:10-05:25 | Brief, checklist, CLAUDE.md; commit |
| 05:25-05:45 | Step 1's code: a wider list of speeds for `event-survival`; build `s100-a`; run (about 5 min); then 0430 |
| 05:45-06:20 | Step 2's code and tests (the search option, the sweep's wide speeds, the path-length test); review (Codex); fixes; commit; build `s100-b` |
| 06:20-06:30 | Registration (0431), committed before any scored run |
| 06:30-07:15 | Runs: 262 inside and outside (seed 2037), NAS inside and outside, cost (A B B A), UnmixDB |
| 07:15-07:45 | Experiments 0432-0434, documents, final checks (`check.sh`, both `regress --strict`, identity), numbers check, commit |

## Decisions

- **D1 (05:05): start regressions skipped.** The start build is
  byte-identical to `s98-final` and the store digests are unchanged
  (above).

## Running now

Nothing yet.
