# Session 95 brief: the confirmation pass as a revised candidate, registered again

Written on 2026-12-05, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-95-checklist.md` (progress).
3. `docs/brief-94.md` (the pass's design, R0-R5, D1-D11), experiments
   0304 and 0360-0365, the notes' "Session 94".
4. Never open the source code of a fingerprinting implementation, and
   never read anything under `work/panako/`.
5. `work/s95/logs/queue.log` and the section "Running now" at the end of
   this file.

## The prompt (verbatim)

> Start session 95 of Gunfinger: the invariant engine's confirmation pass as a revised candidate, registered again and tested on panels its first run did not use. Session 94 (tonight; `docs/brief-94.md`, notes "Session 94", experiments 0360-0365) built a second pass that counts, for each detection, the reference's event points the query confirms at the detection's alignment, less what four decoy alignments confirm. It failed its registration on one bar: at NAS scale the weakest right answer held 2.68 times the strongest other detection's evidence, against a bar of 3 (the hash count gives 1.09, the ladder 7.0), and by the house rule its code left the tree (`7f161e5`); it is kept whole in commit `83645db`, and the tree's code has not changed since. Everything else in its registration held, and its data showed three things that were read off after the fact and so prove nothing yet: (1) the share of eligible points confirmed nearly separates plays from related versions on the shared panels' development halves (plays at 0.5 or above in 98% of detections, related versions below 0.5 in 95%; 0364), and the detections that set the NAS bar are related recordings by their names; (2) a rule on the confirmed count in 2 windows, without the 3-window condition, made 12 of the 14 brief mix plays that only the ladder found confident, and 71 of 80 needle skips, with no wrong answer (0363); (3) the pass costs 5% of the search time or less (0365). The session rules say what follows: a revised candidate gets a new registration and data the first run did not use. This session does exactly that, and nothing else.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; default jobs (32). No other session runs while you run.
>
> Time box: started about 20:40 on 2026-12-05. Aim to finish everything by about 21:55. That is short: read what the steps need and no more, start long runs early and write while they run. The deadline is soft: scale steps down to fit and record what you cut (step 3's panels are in priority order), but do not abandon a run or a step in progress to meet it.
>
> Environment (check each; session 94's handoff has the commands):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Master at `d633ca9`, clean; build `work/bin/s94-final/` (byte-identical to session 94's start build). Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`. `scripts/check.sh` takes 13 to 19 minutes on an idle machine.
> - The invariant stores: `work/invariant/peaks-262/` (265 records) and `work/invariant/peaks-nas/` (40,666 records), never rewritten. A NAS-scale index builds in about 140 s; `invariant-nas` runs sweeps and scans at that size. Session 94's reports and scripts are under `work/s94/`.
> - tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s95-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
> - The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times today. Before each long wait, write into the brief what is running and where its log is.
> - Never read anything under `work/panako/` (source code the engine's sessions must not see); leave `work/s90/` and `work/datasets/` alone. Engine code comes from papers and our own code only (ADR 0026).
>
> First:
> 1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, `docs/brief-94.md` in full (the pass's design, its registration R0-R5, its decisions), experiments 0304 and 0360-0365, the notes "Session 94". Read the pass's code as it was (`git show 83645db`).
> 2. Write `docs/brief-95.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-95-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0380-0389.
> 3. The start regressions follow docs/session-rules.md (skipped when the start build is byte-identical to `s94-final`; record the digests).
>
> Steps:
>
> 1. The candidate, frozen in the brief and committed before any fresh panel is rendered or searched. Its form is given: a detection is confident when its confirmed evidence (session 94's statistic, the confirmed count less the decoys' median) reaches the threshold of experiment 0360's rule in at least 2 windows, and its share of eligible points confirmed is at least 0.5. Fix the details from session 94's saved reports only, which are data already seen, and say for each why: the threshold's value under the 2-window form (0360 derived 585 with 3 windows; derive it again by 0304's procedure for 2 windows if the procedure gives another value); whether the share is taken over the chain or must hold in each window; the bound on first-pass evidence a detection needs to enter the pass (session 94 used 10 hits); what a possible tier is, if any. Do not open any new data to choose them. Then register what the candidate must do on the fresh panels, with numbers, before any of their runs. At least:
>    - no confident detection of a recording unrelated to what plays, on any fresh panel at either size; every confident detection of another recording is listed by name, with what the ladder and version 0 say on the same query, and counted against the candidate unless the files are in one cluster or carry a same-title judgment;
>    - at NAS scale, no more confident detections of another recording than the ladder has on the same queries;
>    - on each fresh panel, at least as many confident right answers as version 0 under experiment 0304's rule, and none of version 0's lost;
>    - on the fresh generated mixes, more plays confident than version 0, with the brief plays named.
>    Say in the registration which earlier findings each bar tests (the share for related versions, the 2-window rule for brief plays).
>
> 2. The code: bring the pass back from `83645db` (the tree's code has not changed since its removal, so the removal's reverse applies), add the candidate's rule (the 2-window form and the share condition) as the pass's registered acceptance, opt-in as before, with the option off every output byte-identical. Tests for the rule's arithmetic. Review before the commit (below): the restored code was reviewed in session 94, so the review's subject is what you add or change.
>
> 3. The fresh panels, none of whose queries any invariant-engine run has searched, in this order. Each with the candidate, beside version 0 under 0304's rule and the ladder on the same queries:
>    a. Sweep seeds 2030 and 2031 at 262 tracks (rendered now, in your scratch directory): right, wrong, held-out.
>    b. The same two seeds at NAS scale (`invariant-nas sweep`): the main result. Right answers, and every confident detection of another recording by name.
>    c. Generated mixes of a fresh seed (2030) at 262 tracks: plays confident, wrong entries, the brief plays.
>    d. If time allows: `robust` on a fresh seed's excerpts, for the needle skips and the damaged queries.
>    The three development mixes and the shared panels' development halves are data session 94 looked at with the pass: you may run them for the record, labelled as seen, and they decide nothing. The validation halves of the panels stay unsearched: using them is the user's decision and has not been made.
>
> 4. The outcome, by the registration as written. If the candidate meets every bar, the pass stays in the tree, opt-in, with no default changed: adopting it (the evidence a detection reports, the rule, the possible tier, an ADR) is a later session's work and the user's decision; say what that adoption would need. If it fails a bar, report it as a failure with the numbers and the names, remove the code again as session 94 did (reviewed), and say what the failure rules out. Do not adjust the candidate after seeing a fresh panel.
>
> 5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration; the sweeps at both sizes; the mixes (and `robust`); the outcome.
>
> 6. Documents and wrap-up: the roadmap's "The invariant engine" item and active queue item 12; `AGENTS.md`'s module map if the pass stays; a "Session 95" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s95-final/`), each under the `flock`; version 0's invariant reports without the option identical to session 94's; `docs/pair-verdicts.txt` and the stores unchanged; `git status` clean. Commit. Your final message: the frozen candidate, each bar with its number and whether it held, every confident detection of another recording by name, and what you would do next. Also list, for the user to hear, the pairs of files whose relation decided anything (session 94's Karma Sutra and Hazey Bass among them): agents do not judge them.
>
> The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff against `83645db`'s code, `docs/brief-95.md` and `docs/brief-94.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the rule's arithmetic (windows counted, the share's numerator and denominator, the threshold's comparison), for any way the candidate could have been shaped by the fresh panels, for any path by which an output could change with the option off, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - The ladder engine's behaviour does not change. Version 0's fingerprint, its first pass and its registered rule do not change; the pass is opt-in.
> - No new crates, no SIMD, no `unsafe`.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s95-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. Name every development set explicitly.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (a `systemd-inhibit` the user may run among them).
> - Scratch data goes under `work/s95/`; delete renders and builds you no longer need.
> - Commit after each step that changes tracked files.

## The state at the start

- Master at `d633ca9`, clean; its code is that of `2d99e9c` (session 94
  removed the pass in `7f161e5`; later commits change documents only).
- Start build: `work/bin/s94-final/` itself (`gunfinger`
  `a67c1f642c11...`, `gunfinger-eval` `aba922d575a8...`), the build of
  this code; the store revisions are unchanged since session 94's final
  checks. By `docs/session-rules.md` the start regressions are skipped
  (D2).
- Started 20:33 by the machine's clock.

## Plan with times (soft end 21:55)

| Time | Work |
|---|---|
| 20:33-21:05 | Reading; the pass restored and the acceptance coded; this brief, the candidate and the registration; commit |
| 21:05-21:15 | Review of the code (Codex); meanwhile version 0 and the ladder on the fresh panels with `s94-final` |
| 21:15-21:40 | The candidate on the fresh panels (262-track sweeps, NAS sweeps, mixes; `robust` if time allows); experiments 0380-0383 as results arrive |
| 21:40-22:10 | Outcome; documents; final checks (`scripts/check.sh`, both regressions) |

## Decisions

- D1 (20:45). **Fresh seeds: 2031 and 2032 for the sweeps, 2031 for
  the generated mixes and `robust`.** The prompt names seeds 2030 and
  2031 and requires panels none of whose queries any invariant-engine
  run has searched. Session 94 smoke-tested its development build on
  sweep seed 2030 and one generated mix of seed 2030 (brief 94, D5; only
  exit codes were looked at). That breaks the condition as written, so
  2030 is replaced by the next seed, 2032, for the sweeps, and the
  mixes' and `robust`'s seed 2030 by 2031. The ladder sessions' earlier
  use of 2031 (sessions 57 and later, ladder only) does not touch the
  condition.
- D2 (20:45). Start regressions skipped: master's code is `2d99e9c`'s,
  whose build is `work/bin/s94-final/` (digests above), and the stores
  are unchanged. The final regressions run.
- D3 (20:50). The pass was restored with `git show 83645db -- crates |
  git apply`, which applied cleanly (the removal's reverse).
- D4 (20:55). How the acceptance is coded. Reports store a detection's
  hits and windows, and the scorers recompute confidence from them, so a
  per-detection share cannot reach the rule through the reports.
  `--invariant-accept` (needs `--invariant-confirm`, takes the place of
  `--invariant-rule`) therefore does two things: it chooses
  `confirm::ACCEPTED_RULE` as the invariant engine's rule (585 in 2
  windows, no possible tier) and it leaves a detection whose chain
  confirms less than half its eligible points out of the answer, as the
  pass already leaves out detections below 10 first-pass hits. The log
  `confirmations.jsonl` keeps every check, the left-out ones included,
  so every detection of another recording is still listed by name.
  Reports go to `confirmed/accepted/`. Without the option nothing
  changes, and without `--invariant-confirm` nothing of the pass runs.

- D5 (20:45). The review (Codex `gpt-6.2-sol`, high) of the code
  added since `83645db`: no finding in the calibration's reasoning (585
  reproduced from 0360's data), none suggesting the fresh panels shaped
  the candidate (the registration's commit `f3a66d8` precedes the first
  fresh run in the queue log), none in the option checks, report
  directories or scoring paths, and no output change with the option off
  apart from `--help`, which lists the new flag (unavoidable for any
  option). Taken: the share test sums its totals in `u64` (they summed
  in `u32` before, which a synthetic chain could overflow); the flag's
  help and the rule's comment say "confirmed evidence of 585", not "585
  confirmed points"; a test comment's 0.9 corrected to 0.68. Recorded:
  `robust`'s report keeps a wrong answer's evidence but not its file,
  and the in-place commands log no query name (brief 94, D6), so on F4 a
  confident detection of another recording is counted, and named where
  the log can be joined to the report; C5's 1-window example cannot
  occur, since the search keeps no chain of one line.
- D6 (20:41). The sweep writes the panel it draws to
  `docs/panels/sweep-seed-<seed>.json` when none exists, as for seeds
  2027-2029: the new panels of seeds 2031 and 2032 are committed with
  the session's documents (new files; no committed panel changes). The
  first mixes run read the panel while the sweep was writing it and
  failed at once; it was started again (the queue log).

- D7 (21:03). D6 revised. `regress --strict` digests `docs/panels/`,
  so the two new panels made the final 262-track regression fail on
  provenance alone (every report identical). The panels were moved to
  `work/s95/panels/` and are not committed (each sweep draws them again
  from its seed); the final checks were started again.
- D8 (21:00). **The outcome: the candidate fails B1, B2 and B3.** At NAS
  scale it names Bad Company - The Nine (Evol Intent VIP), a pair with a
  listening verdict `different`, confidently on 7 queries per seed
  (B1); the ladder has 0 and 1 confident detections of another
  recording on those queries (B2); the mixes lose 9 of version 0's
  plays and `robust` 224 queries (B3). B4 holds (141 mix plays against
  139). By the house rule and step 4, the code leaves the tree again:
  `git show 7020743 -- crates | git apply -R` leaves the code of
  `d633ca9` (`git diff d633ca9 -- crates` empty), and `s95-final` is
  byte-identical to `s94-final`. The candidate was not adjusted.

- D9 (21:10). The review of the removal and the experiments' numbers
  (Codex `gpt-6.2-sol`, high): the removal is exact (the reverse of
  `7020743`, no diff against `d633ca9`, both binaries identical to
  `s94-final`), and every registered outcome reproduced. Corrections
  taken: distinct recordings counted with duplicate clusters joined (132
  for the sweeps, 128 for the mixes); the VIP's shares 0.62-0.73; B2's
  convention stated (same-title credits count as right, as the reports
  score them; counting seed 2032's 8 China Cup credits as well, 7 and 15
  against the ladder's 0 and 9, still a failure); the 262-track margins;
  the gained plays' lengths; `robust`'s blend partner confident on a
  held-out query (it plays there, so no wrong answer); the share's role
  in `robust`'s losses stated as likely, not established (the log names
  no query); 0364's panels described as the shared panels' development
  halves.

## The candidate (step 1), frozen before any fresh panel is rendered or searched

Build `work/bin/s95-a` (the commit that records this brief's code),
store `work/invariant/peaks-262` and `work/invariant/peaks-nas`, FFmpeg
9.0.2, `--invariant-confirm --invariant-accept`.

- **C0, the statistic: unchanged from session 94.** A detection's
  confirmed evidence: confirmed reference event points less the chance
  count its four decoys give (each line's median decoy share times its
  eligible points), summed over the chain's lines, with its first-pass
  windows (brief 94, "The design"; tolerance ±2 steps and ±1 bin, decoys
  -6.2, -5.0, +5.0, +6.2 s).
- **C1, the threshold: 585 points.** 0304's procedure doubles the
  strongest false candidate whatever its windows, so the 2-window form
  changes nothing in it: in 0360's data
  (`docs/experiments/data/0360-confirmed-calibration.txt`) every false
  candidate already has 2 windows (the strongest 291, the Stakka remix
  of Clockwork), twice 291 rounded up to a multiple of 5 is 585, and the
  weakest identifying detection stays 768 (a 30 s sweep query in 3
  windows; an identifying detection is a query's strongest confident
  right one, so allowing 2 windows cannot make it weaker). 585 lies below
  768, so the procedure holds. The procedure is applied without the
  share condition: restricting the false candidates to shares of 0.5 or
  more would lower the threshold, a less conservative rule chosen after
  seeing session 94's shares.
- **C2, the windows: 2 or more**, counted as the first pass counts them
  (the 10 s windows of query time in which the chain has hits), as
  0363's script counted them.
- **C3, the share: over the chain.** Summed confirmed points over summed
  eligible points of the chain's lines, at least 0.5 (in integers:
  `2 x confirmed >= eligible`, and no eligible point fails). This is the
  quantity 0364 measured; a share in each window was never measured, and
  would fail plays whose one window holds a transition or damage.
- **C4, entry to the pass: 10 first-pass hits**, as session 94: every
  number seen used it, and a chain in 2 windows of 5 hits reaches it.
- **C5, no possible tier.** Session 94's two forms of it disagreed (580
  and 100, brief 94 D8) and no bar used it. The rule's possible tier
  starts at 585 (a detection of 585 points in 1 window would show as
  possible; no bar counts possible detections).
- In code: `confirm::ACCEPTED_RULE` (585, 2 windows, possible 585) and
  `Check::meets_share`, under `--invariant-accept`.

## The registration (step 1), committed before any fresh panel's run

Fresh panels (D1): F1 sweep seeds 2031 and 2032 at 262 tracks; F2 the
same seeds at NAS scale (`invariant-nas sweep`, session 92's index
protocol); F3 generated mixes of seed 2031 at 262 tracks (`mixes --seed
2031 --count 16`); F4, if time allows, `robust --seed 2031`. Each with
the candidate, version 0 under 0304's rule (40 hits in 3 windows) and
the ladder on the same queries. "Another recording": a confident
detection whose file is not the one that plays (an indexed query naming
another file, or any confident detection on a held-out query or a
held-out mix play).

- **B1, no confident detection of an unrelated recording** on F1-F4 at
  either size. Every confident detection of another recording is listed
  by name with the ladder's and version 0's answer on the same query,
  and counts against the candidate unless the two files lie in one
  duplicate cluster or carry a same-title judgment (ADR 0022). One such
  detection fails B1. *Tests finding (1), the share against related and
  unrelated material, and that the 2-window form (finding 2) adds no
  wrong answer.* Expectation: none, apart from a pair in one cluster.
- **B2, at NAS scale (F2), no more confident detections of another
  recording than the ladder** on the same queries (both seeds summed,
  and each seed). *Tests finding (1) where session 94 failed: the
  related recordings at NAS scale.* Expectation: the candidate at most
  the ladder's count; on seed 2026 both had 7 (the Cool Rock remix),
  which a fresh seed draws only by chance.
- **B3, on each fresh panel (F1 each seed, F2 each seed, F3, F4), at
  least as many confident right answers as version 0** under 0304's
  rule, and **none of version 0's confident right answers lost** (by
  query, or by mix play). *Tests that the share condition costs no play
  (0364's 2% of play detections below 0.5) and that 585 is not too high
  for fresh queries.* Expectation: F1 and F2 equal or one or two more
  than version 0 (0361 gained 2 of 1,980); F3 more; F4 more (0363: the
  2-window form gains needle skips and speech inserts), with the risk
  that the 0 dB blends and pink noise, where the pass lost to version 0
  in 0363 (13, 10 and 2 against 22, 20 and 12), lose answers here and
  fail B3 on F4.
- **B4, on F3, more mix plays confident than version 0**, with every
  play the candidate makes confident that version 0 does not named
  (its title, length and the candidate's evidence and windows), and the
  brief plays (shorter than 40 s) counted apart. *Tests finding (2), the
  2-window rule for brief plays.* Expectation: about 8 to 12 more than
  version 0 of about 150 indexed plays (0363: 133 to 144 of 154), with
  no wrong entry.
- Described, without a bar: the margin (weakest right answer over the
  strongest detection of another recording, all detections) at both
  sizes, with the strongest detections the share left out read from the
  log; the strongest other detection the candidate keeps at NAS scale.
- The candidate meets its registration when B1-B4 all hold on every
  panel that runs. If F4 does not run for time, B3 is judged on F1-F3
  and the cut is recorded. The development mixes and the shared panels'
  development halves, if run, are labelled as seen and decide nothing.

## Running now

Nothing: every run of the session has ended (logs in `work/s95/logs/`).
