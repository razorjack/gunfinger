# Session 103 brief: the band field's lookup and the invariant engine's reach in speed

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-103-checklist.md` (progress).
3. ADR 0026; the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, sections 1, 4
   (item 5), 8 and 10; experiments 0340, 0343 and 0430-0435; the notes
   "Session 100" (its handoff has the commands).
4. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

Start session 103 of Gunfinger: a short session on the one thing session 100 found to bound the invariant engine's reach in speed, the band field of its hash. It closes tonight's run of the invariant-engine work (ADR 0026).

Where the work stands (notes "Session 100" and "Session 101"; experiments 0430-0435): the engine's hashes survive from about 0.80 to 1.30 of speed, and the opt-in search over that range (`--invariant-speeds 0.80..1.30`) met its registration for version 1 (`query-dense`, the default profile): on a fresh sweep beyond 8% it answers 450 of 480 queries at 262 tracks and 455 at NAS scale on a turntable, 414 and 417 under key lock, with nothing lost inside the old range and no wrong answer, at 1.21 and 1.44 times the search time. Experiment 0430 measured what limits the reach on a turntable: first the band field `f̃1`, the coarse place of the anchor's frequency, which changes for 18% of matching triplets at 0.92, 49% at 0.80 and 1.25 and 76-81% at 0.70 and 1.40; second the box in which partners are sought. Under key lock the pitch does not move, so the band field is not the limit there. Session 93 built `neighbours-band` (the band field also looked up in the neighbouring band when the anchor lies within 9 bins of an edge; opt-in, 0340, 0343) for speeds within 8%, where 8 bins is the largest shift; at 0.80 the shift is 23 bins. On UnmixDB's open half version 1 with the wider range finds 57 of the 86 whole plays between 0.80 and 1.30, and none of the 122 outside it (0434).

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Another session (102, the acceptance rule) runs at the same time in its own git worktree, on branch `s102-rule`, and uses the processor and memory: your timings are indicative only, so say so wherever you print one, and compare costs only between runs made one after the other under the same load. Leave alone its worktree, its branch, `work/s102/` and every tmux session whose name starts with `s102-`. It takes fresh sweep seeds from 2038 up: yours are 2060 and up. It works on how evidence is scored; keep your changes to the lookup of the band field.

Time box: started about 08:25 on 2026-12-06. Aim to finish everything by about 10:15. This is short: read what the steps need, start the final check early enough (it takes 13 to 19 minutes on an idle machine, longer tonight), and cut step 4's UnmixDB run before anything else. The deadline is soft: record what you cut before you abandon a run or a step in progress.

Environment (check each; session 100's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Master at `5064dfc` (sessions 100 and 101 merged), clean; build `work/bin/s101-final/`. Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 102 takes the same lock).
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/`, never rewritten; the band field's lookup is a matter of the query, so they serve every candidate. Session 100's data and scripts: `work/s100/` (the wide sweeps of seed 2037 at both sizes, `sweep --speeds wide|wide-key-lock`, `event-survival --speeds wide`, the UnmixDB queue `qunmix.sh`). New panel files stay out of `docs/panels/` (`regress --strict` digests that directory): keep them under `work/s103/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s103-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and what this session needs from its reading list: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, the design note's sections on the hash's layout, on `neighbours-band` and on the wider range, experiments 0340, 0343 and 0430-0435, the notes "Session 100".
2. Write `docs/brief-103.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-103-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0460-0469.
3. The start regressions follow docs/session-rules.md (skipped when the start build is byte-identical to `s101-final`; record the digests).

Steps:

1. The registration, in the brief and committed before any candidate is run. The base is version 1 with `--invariant-speeds`, under version 1's own rule of 50 hits at both sizes, as session 100 ran it; the rule is fixed and not derived again (session 101's lesson: a rule derived anew can sink a candidate that gains hits). The candidates, two or three, defined exactly: `neighbours-band` as it is; the band field looked up in as many neighbouring bands as the range of speeds can move it; the band field left out of the lookup. For each, with no search first (`event-survival --speeds wide`): true hits kept by speed from 0.70 to 1.40, and the postings a lookup reads. Then the bars, with numbers, on a fresh wide sweep (seed 2060, turntable and key lock, at 262 tracks and at NAS scale) and on a fresh sweep inside the old range (seed 2061): how many more queries beyond 8% must be right than the base's on the same queries; nothing lost inside 0.92 to 1.08; no confident detection of a recording with no known relation (session 96's classes, unchanged), and the strongest such detection per query against the base's; the search time against the base's (state the bar). Fix the ranges tested before the runs: 0.80..1.30, and one wider range if the screening says hashes survive there.

2. The code: the candidates as values of the query's lookup, opt-in, the default byte-identical; a candidate that changes nothing stored needs no new index. Tests. Review before the commit (below).

3. The runs, once each: the screening; the base and the candidates that pass it on the fresh sweeps at both sizes.

4. If time allows, UnmixDB's open half (seen data, labelled) for the best candidate: the 86 whole plays between 0.80 and 1.30, the 122 outside, the plays within 8% (none lost), wrong entries, beside 0434's columns.

5. The outcome by the registration: a candidate that meets its bars stays, opt-in, with what it would need to become part of a default; one that fails leaves the tree (reviewed) and is reported with what it rules out. `neighbours-band` itself stays as it is whatever the outcome.

6. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration and the screening; the sweeps; the outcome (with UnmixDB if it ran).

7. Documents and wrap-up: the roadmap's "The invariant engine" item; the design note; `AGENTS.md` if the module map changes; a "Session 103" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s103-final/`), each under the `flock`; the default profile's reports identical to session 100's apart from timings; `docs/pair-verdicts.txt` and the stores unchanged; `git status` clean. Commit. Your final message: the candidates' reach by speed, each bar with its number and whether it held, the cost, what stays in the tree, and what you would do next.

The review (the standing rule): when the code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-103.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects in which bands are looked up and how often a posting can be counted, for any path by which an output could change with the option off, for anything that touches the ladder engine, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 stay reproducible by name; the default profile, its range and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s103-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Scratch data goes under `work/s103/`; delete renders, indexes and builds you no longer need.
- Commit after each step that changes tracked files.

## The state at the start (08:30)

- Master `5064dfc`, clean. Toolchain 1.98.0, FFmpeg 9.0.2. Load average
  over 100 at 08:22 (session 102's final checks were running), so every
  time this session prints is indicative only.
- The start build `work/bin/s103-start/` (from `5064dfc`): `gunfinger`
  `028097a1cf65...` (equal to `s100-final`'s), `gunfinger-eval`
  `d59235f978c6...`; it is not byte-identical to `s101-final`, so the
  start regressions run (D1).
- What the code does now (`invariant/hash.rs`): the hash's band field is
  `f̃1 = floor(8 f1 / 360)`, bands of 45 bins over 110-3,520 Hz at 72
  bins per octave. A turntable at speed `s` moves every bin by
  `72 log2 s` (-23.2 bins at 0.80, +27.3 at 1.30, -37.1 at 0.70, +35.0
  at 1.40), less than one band, so a matching triplet's band is the
  query's or one of its two neighbours. `Neighbours::IntervalsAndBand`
  (`neighbours-band`) flags, above the hash's 25 bits, the next interval
  class at a class's edge and the next band when the anchor lies within
  9 bins of its band's edge; `TripletHash::buckets` reads each
  combination once (at most 8, `index::NEAR_BUCKETS`), and
  `Index::near` returns each bucket's run of postings within the ratio's
  window. Distinct buckets hold distinct postings, so a posting is
  counted at most once per lookup.
- The search (`lines.rs`) admits a hit at a slope by its own time factor
  and groups hits by their shift `f1' - f1`; neither depends on the band
  field.

## The plan (08:30)

| Time | Work |
|---|---|
| 08:25-08:45 | Reading; brief with the registration, checklist, `CLAUDE.md`; commit |
| 08:45-09:05 | Code (the two lookups, `sweep --speeds wider`), tests; build `s103-a` |
| 09:05-09:20 | Review (Codex); fixes; commit; build `s103-b` |
| 09:20-09:30 | Screening (no search), then 0460 |
| 09:25-10:00 | Sweeps at 262 tracks, then NAS scale; the cost at 262 tracks |
| 09:45-10:15 | Final checks (`check.sh`, both `regress --strict`, identity) beside the NAS runs; experiments 0461-0462; documents; numbers check; commit |

Cut order if time runs short (each cut written here before it is made):
UnmixDB (step 4); the wider range; the NAS sweep of seed 2061 for the
second candidate; the NAS key-lock sweep for the second candidate.

## The registration (committed before any candidate is run)

**The base.** Version 1 (`query-dense`, the default profile) with
`--invariant-speeds 0.80..1.30`, under version 1's rule, confident at 50
hits on one chain in 3 windows, possible from 45, at both sizes, as
session 100 ran it (0431-0433). The rule is fixed and is not derived
again for any candidate: every candidate runs under 50/45
(`--invariant-rule 50,45`).

**The candidates.** Each is version 1 with one change to which buckets a
query's lookup reads; none changes a posting, the index or the stores.

- **C1, `neighbours-band+query-dense`**, session 93's lookup as it is:
  the next interval class at a class's edge, and the next band when the
  anchor lies within 9 bins of its band's edge (fewer than 9 bins above
  the band's first bin, or at most 9 bins below the next band's first).
- **C2, `band-reach-L-U+query-dense`**: the band field looked up in the
  neighbouring band as far as the range of speeds can move the anchor.
  The band below is read when the anchor lies fewer than `L` bins above
  its band's first bin, the band above when the next band's first bin
  lies at most `U` bins above the anchor; no interval class is added.
  `L = ceil(72 log2 fastest)` and `U = ceil(-72 log2 slowest)`, the
  largest shift each way rounded up, as `neighbours-band` rounds 8.66 to
  9. For 0.80..1.30, `band-reach-28-24` (27.25 and 23.18 bins); for the
  wider range 0.75..1.35, `band-reach-32-30` (31.17 and 29.88 bins); for
  the screening over 0.70..1.40 also `band-reach-35-38` (34.95 and
  37.05 bins). A shift of less than one band (45 bins) can cross at
  most one edge, so no second neighbour is needed.
- **C3, `band-any+query-dense`**: the band field left out of the
  lookup: all 8 bands' buckets are read, each once, with the other
  fields the query's. The postings keep their band, so the index is
  unchanged.

**The screening (S), no search.** `gunfinger-eval --work work/s103/screen
event-survival --seed 2026 --files 24 --speeds wide --variants
query-dense,neighbours-band+query-dense,band-reach-28-24+query-dense,band-reach-35-38+query-dense,band-any+query-dense`
(0430's draw: 24 recordings, one 30 s excerpt each, 23 speeds, turntable
and key lock), and `invariant-stats --invariant-variant NAME` for the
postings a lookup reads. The `query-dense` rows must equal 0430's
version 1 rows (a check of the build). A candidate passes S when, pooled
over the turntable speeds beyond 8% within 0.80-1.30 (0.80, 0.84, 0.88,
0.90, 1.10, 1.12, 1.16, 1.20, 1.25, 1.30), its true hits per second are
at least 1.20 times the base's, and, pooled over the key-lock speeds,
at least 0.98 times. At most two candidates go to the sweeps: if all
three pass, the two with the most pooled turntable hits beyond 8% go.
C2 runs as `band-reach-28-24` on 0.80..1.30.

**The wider range.** Tested only if the best candidate that passes S
keeps a share of 0.18 or more of its native turntable hits at both 0.75
and 1.35 (0430's criterion). Then 0.75..1.35, turntable only (under key
lock the band field does not move), at 262 tracks only, with a new
sweep list `sweep --speeds wider` (-25, -22, +32, +35%, all outside
0.80-1.30), seed 2062: the base with `--invariant-speeds 0.75..1.35`
and that candidate (C2 as `band-reach-32-30`). Bar W1: the candidate
answers at least 10 more of the 240 indexed queries than the base, with
no wrong answer. W1 informs; it does not decide the outcome on
0.80..1.30.

**The sweeps** (base and the candidates that pass S, same build, same
queries): seed 2060 `--speeds wide` (turntable) and `--speeds
wide-key-lock`, 640 queries each (480 indexed), and seed 2061 at the
sweep's speeds (inside 0.92-1.08), at 262 tracks and at NAS scale
(`invariant-nas`, the padding protocol, as `work/s100/qnas.sh`). Panels
in `work/s103/panels/`. Scoring by session 100's `registered.py`
(copied to `work/s103/scripts/`), detections levelled at 50 hits in 3
windows; session 96's classes unchanged; with no ladder report of these
seeds the ladder witness is 0, so class (iii) is conservative (as 0433).

| Bar | Data | Holds when |
|---|---|---|
| B1 gain | seed 2060 turntable, 262 and NAS | right of the 480 indexed at least the base's + 10, at each size |
| B2 key lock | seed 2060 key lock, 262 and NAS | no query the base answers right is lost, at each size |
| B3 inside | seed 2061, 262 and NAS | no query the base answers right is lost; no new confident detection of another recording |
| B4 wrong | every run of the candidate | 262: no confident wrong answer; NAS: no confident class (iii), every other confident detection named |
| B5 null | NAS, seeds 2060 (both playbacks) and 2061 | strongest class (iii) detection at most 1.10 times the base's; per query, the difference of the strongest class (iii) detection from the base's: median at most 1 hit, 99th percentile at most 10 |
| B6 cost | 262 `query-cost --seed 2026 --queries 10`, one thread, A B B A against the base with the same range | search time per query at most 1.5 times the base's |

A candidate meets its registration when every bar holds at both sizes.
The NAS search time is read from the sweeps' logs and reported as
indicative only (the machine is shared); it is no bar. A candidate that
meets its registration stays opt-in; one that fails leaves the tree,
reviewed. `neighbours-band` stays as it is whatever the outcome. A bar
that is not measured (a cut) counts as not shown, and the candidate is
then not recommended.

## Decisions

- **D1 (08:26): start regressions run.** `s101-final` was built in
  session 101's worktree (`fff92f5c12a0...`, `baa4afd4c467...`), so its
  binaries embed another path and differ from `s103-start`'s although
  the code of `8cff221` equals `5064dfc`'s. The rule's condition for a
  skip does not hold, so both start regressions run under the lock
  (`work/s103/start-regress.sh`); the store digests go to
  `work/s103/digests-start.txt`.
- **D2 (08:35): the code.** `hash::Neighbours` gains `BandReach { below,
  above }` and `AnyBand`; `band_flags` takes the reach, and
  `IntervalsAndBand` keeps 9 and 9 through it; `AnyBand` sets one flag,
  bit 31, and `TripletHash::buckets` then reads the own band first and
  the other seven in ascending order. Harness names `band-reach-L-U`
  (L and U from 1 to 44) and `band-any`, each setting the same value as
  `neighbours-band`, so they do not combine with it. `sweep --speeds
  wider` (-25, -22, +32, +35%) for the conditional wider range. Build
  `s103-a`; review by Codex `gpt-6.2-sol` (high) started 08:37.
- **D3 (08:45): the review's findings, all taken.** (1, medium) `sweep
  --speeds wider` was accepted by the ladder engine: now refused there.
  (2, low) a hash built by hand with `BAND_ALL` and another band flag
  could read a bucket twice and lose one past `NEAR_BUCKETS`: under
  `BAND_ALL` the other band flags are now ignored, with a test. (3, low)
  the speed example in the band-reach test floored where
  `EventPoint::from` rounds: rewritten with rounded places and
  `Profile::bins_shifted`; `band_flags`' comment now explains the edge
  convention. The reviewer checked all 360 anchor bins against the
  three registered reaches and found them correct.
- **D4 (08:46): start regressions equal.** Both ended "every report
  equal to its baseline's apart from timing" (262: 08:26-08:32; NAS:
  08:32-08:39).

- **D5 (08:46): the screening's outcome, by the registration.** All
  three candidates pass S (0460). `band-reach-28-24` and `band-any` give
  the same true hits at every speed within 0.80-1.30 (pooled beyond 8%
  1.499 times the base's), `neighbours-band` 1.407 times, so the two
  with the most go to the sweeps and `neighbours-band` stops at the
  screening. `band-reach-35-38` and `band-any` keep 0.31 and 0.48 of their native
  turntable hits at 0.75 and 1.35, so the wider range runs; of the two,
  which tie on S, it runs with C2 (`band-reach-32-30`), as the
  registration names, since C2 reads fewer postings. The base's
  262-track sweeps ran from 08:41, before the screening ended: they are
  the base's, not a candidate's, and the registration was committed.
- **D6 (08:46): a fault in the queue helper, fixed.** `run` set the
  shell variable `name` that `q262.sh`'s `sweeps` and `cost` also used,
  so the base's key-lock and 2061 logs were misnamed (renamed by hand;
  the reports went to the right paths). `run` now uses `_n`.
- **D7 (08:58): both candidates fail at 262 tracks; the code leaves
  the tree.** On seed 2060 past 8% each answers 476 of 480 turntable
  queries against the base's 459 (B1 holds, +17), but under key lock
  each loses one query the base answers (B2) and inside the old range
  (seed 2061) one more (B3); the same two queries for both, each with
  the right recording's detection falling from 3 windows to 2 (104 to
  77 hits; 84 to 64). A candidate meets the registration only when
  every bar holds at both sizes, so neither can. The NAS sweeps, the
  cost and the wider range keep running, for the report. The
  candidates' code and `sweep --speeds wider` are removed by restoring
  the five source files and `AGENTS.md` from `5123664`; the code is in
  `971b29e`. Review of the removal: Codex `gpt-6.2-sol` (high), no
  findings. `work/bin/s103-final/` is byte-identical to `s103-start`
  (`028097a1cf65...`, `d59235f978c6...`).
- **D8 (09:16): cuts.** The NAS runs take 10-25 minutes each under
  the load of three NAS indexes, session 102 and the final checks.
  `band-any`'s NAS sweeps of seed 2061 and seed 2060 under key lock are
  cut: its NAS run of seed 2060 on a turntable continues (B1 and B5 at
  NAS scale), and the tmux session `s103-nasany` is killed as soon as
  that run ends. The outcome no longer depends on them (D7), and
  `band-any` searches 7.4 times as long as the base (B6). UnmixDB
  (step 4) ran, for `band-reach-28-24`, in 4:28 elapsed (indicative).
- **D9 (09:55): the outcome and the numbers check.** Both candidates
  fail B2, B3 and B6 (0462). B5, registered over the three NAS runs
  pooled, holds for C2 (54 against 54; 99th percentile 9), though the
  turntable run alone rises from 37 to 42 hits; an earlier draft read
  that run alone as B5 and was corrected before any commit. `band-any`'s
  NAS turntable run ended at 09:52 (1:05:55); its other two NAS runs
  were cut as D8 set out. UnmixDB ran for C2 (0462). The numbers check
  of 0460-0462 and the notes by Codex `gpt-6.2-sol` (high) started
  09:56 and reported after the documents' commit `e3f2060`; every
  finding was taken in the final commit (D10).
- **D10 (10:05): the numbers check's findings, all taken.** The
  screening's shares at 0.75 and 1.35 are `band-reach-35-38`'s and
  `band-any`'s (`band-reach-28-24`: 0.27, 0.44); key lock gains 0.3%
  of true hits, not none; 139 is the distinct source files of seeds
  2060 and 2061 (180 with seed 2062, 172 after duplicate clusters);
  C2's search 0.1325 s; the six losses are C2's, of four distinct
  queries; the four UnmixDB plays found outside 0.80-1.30 are effect
  variants of one recording at 0.79268; both lost UnmixDB plays keep
  more than 50 hits; the bar tables show B3's and W1's second
  conditions and which candidate each verdict covers; UnmixDB took
  4:28; the 0.70 shift is -37.0 bins.

## Running now

- Nothing: every run ended, and tmux sessions `s103-*` ended or were
  killed by name.
