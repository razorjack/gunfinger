# Session 106 brief: the NAS-scale bars of refined event points

Written on 2026-12-14, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-106-checklist.md` (progress).
3. `docs/brief-104.md` (the registration, decisions D4-D8), experiments
   0392, 0411-0413 and 0470-0473; the notes "Session 98" and "Session
   104" (its handoff).
4. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

Start session 106 of Gunfinger: the four NAS-scale bars that session 104 registered for the invariant engine's refined event points, run now that their store exists. It closes tonight's run of the invariant-engine work (ADR 0026). You run bars another session wrote: you may not change them.

Where the work stands (notes "Session 104"; `docs/brief-104.md`, its registration and decisions D4 to D8; experiments 0470-0473): the candidate is `refined+query-dense+quota-40` (event points read finer than a bin, differences quantised after subtraction), the base `query-dense+quota-40`, the rule fixed in advance at the base's values: 100 hits in 3 windows at 262 tracks, 128 at the NAS collection's size. At 262 tracks, on fresh panels, all five bars held and so did the shared-panel check (0471-0473); two sit exactly at their limits. Bars N1 to N4 are at NAS scale and waited for the store. The store is finished: `work/invariant/peaks-nas-refined/`, 40,666 records, 3.8 GB, built by `work/bin/s104-b` in 3:45:12 with exit 0 (`work/s104/logs/nas-store.log`), part of it over a slow link, so its time says nothing about cost. The question this work has aimed at since experiment 0392: does a profile that gathers more true aligned hits widen the margin at NAS scale, where the base holds 2.10 times over detections with no known relation on the seen seeds (0412)?

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

Where you work: a git worktree on branch `s106-refined-nas`, made from master at `5ad19dc` (sessions 104, 105 and 107 merged; session 108, a rule on windows, is merging into master now and changes documents and a scoring script only). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 105 and 107 say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s106/`; builds go to your worktree's own `target/` and to `work/bin/s106-*/` there. Leave alone `work/s104/` (read its registration data, scripts and reports only), `work/s105/`, `work/s107/`, `work/s108/` and every tmux session whose name starts with `s108-`.

The machine: Fedora Linux 45, AMD Ryzen 9 5950X (32 threads), 64 GB RAM. Session 108 runs one `scripts/check.sh` at the start of your time; otherwise the machine is yours. A NAS-scale index of the quota of 40 takes about 4.8 GB: run NAS-scale work one index at a time unless memory clearly allows two. Timings are indicative where another run shared the machine; say which.

Time box: started about 08:30 on 2026-12-14. Aim to have every run finished and written up by about 10:00 and the branch ready to merge by about 10:30 (below). The deadline is soft: the registered bars are run whole, whatever the time; what may be cut, and recorded, is step 3.

Environment (check each; session 104's handoff has the commands, its item on the store first):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>`.
- The stores, all read only: `work/invariant/peaks-262/`, `work/invariant/peaks-262-refined/`, `work/invariant/peaks-nas/` (the base's), `work/invariant/peaks-nas-refined/` (the candidate's), the ladder's NAS store and saved index. `invariant-nas` reads a refined store through `--collection-peaks-dir` and refuses a store of the other front end (session 104, step 1). The NAS share (`/mnt/atlas`) is mounted over the wired link.
- Seen NAS sweeps of the base, with their reports: `work/s98/` (seeds 2026, 2031-2034 and the fresh 2035, 2036), session 96's classes of other detections by record (`work/s96/classes.py`). Session 104 cut the fresh NAS runs of the base and the ladder (its D5), so you run them.
- Fresh seeds for every kind of panel: yours are 2080 to 2089. New panel files stay out of `docs/panels/` and out of the main checkout's tracked directories: keep them under `work/s106/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s106-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`. Engine code comes from papers and our own code only (ADR 0026).

First: read CLAUDE.md and what this session needs from its reading list (`AGENTS.md`, `docs/session-rules.md`, ADR 0026, `docs/calibration.md`, `docs/brief-104.md` in full, experiments 0392, 0411-0413 and 0470-0473, the notes "Session 98" and "Session 104"). Write `docs/brief-106.md` (this prompt verbatim, the state at the start, bars N1 to N4 copied word for word from the registration, the plan with times, each decision as you take it) and `docs/session-106-checklist.md`; in CLAUDE.md, add your documents to item 16's list of sessions without editing the sentence that names the current session. Commit on your branch. Experiments number 0490-0499.

Steps:

1. The store, checked before it is used: its record count against the ladder NAS store's sources, that every record carries the candidate's profile, that the held-out file named in the rules below is not among its sources, and a digest of its listing for later sessions. Build your build from the worktree and record its digests; the start regressions follow docs/session-rules.md.

2. Bars N1 to N4, exactly as session 104 registered them, each run once: on the seen sweep seeds the candidate's margin of the weakest right answer over the strongest detection with no known relation, against the base's; on two fresh seeds (2080 and 2081) under the rule of 128, the candidate, the base and the ladder on the same queries: confident detections with no known relation, right answers, and every confident detection of a related recording named beside the ladder's hits on the same pair. Run the invariant sweeps with `--chain-windows` as well, so that later counts under other statements of the rule need no rerun; that flag changes no report. Where the registration leaves a detail open, take the reading that is harder on the candidate and say so.

3. Beside the bars, labelled as counts that decide nothing: the candidate's and the base's fresh sweeps under the common statement A58 (`scripts/analysis/window_rule.py` or session 102's `rule_candidates.py`); the costs at NAS scale (index bytes and build time, postings read per query-second, search time per query, candidate against base, under the same load); and the hits a right answer gathers, candidate against base (median and weakest), which is the quantity experiment 0392 said mattered.

4. The outcome by the registration, 262 tracks and NAS scale together. If N1 to N4 hold: `refined` stays in the tree, opt-in, and `refined+query-dense+quota-40` is recorded as the recommended candidate for the next version in the roadmap, `docs/calibration.md` and the decisions queue (item 12, which already holds the quota's decision for the user), with what adopting it needs (both stores rebuilt as refined, which this run did; an index of that size; the user's decision). No default changes. If a bar fails: report it with numbers and names, say what it shows about true hits and the margin, and remove `refined` from the tree as session 101 did (reviewed before the commit; the commit that holds its code named in the notes); the store stays on disk until the user decides, and the handoff says how large it is and how to delete it.

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the store and the seen seeds (N1); the fresh seeds (N2 to N4); the counts and costs; the outcome.

6. Documents: the roadmap's "The invariant engine" item and active queue item 12; the design note; `docs/calibration.md`; the decisions queue; `AGENTS.md` if the module map changes; a "Session 106" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist.

7. The merge. When your work is committed, write `/home/razorjack/Projects/opensource/gunfinger/work/s106/WORK-DONE` holding your branch's head commit, then wait for the file `/home/razorjack/Projects/opensource/gunfinger/work/s106/MERGE-NOW`, which the orchestrating thread writes when master is at rest. When it exists, merge master into your branch; conflicts in the documents several sessions append to (`docs/session-notes.md`, `docs/status.md`, the roadmap, CLAUDE.md, `AGENTS.md`, the design note, `docs/calibration.md`, the decisions queue) are resolved by keeping all, in the order of the session numbers, sections renumbered where two took the same number and references to them followed, with no conflict marker left; a conflict in code goes to the reviewer before the merge is committed. After the merge, on your branch: `scripts/check.sh` green; both `regress --strict` runs identical with the merged build (`work/bin/s106-final/`), each under the `flock`; the default profile's reports identical to session 98's apart from timings; every store and `docs/pair-verdicts.txt` unchanged; `git status` clean. Then write `/home/razorjack/Projects/opensource/gunfinger/work/s106/READY-TO-MERGE` holding your branch's head commit, and end with your final message. If `MERGE-NOW` has not appeared 30 minutes after your `WORK-DONE`, merge what master holds then, do the same checks, write the file and say so.

Your final message: the store's check, each of N1 to N4 with its number and whether it held, the outcome for `refined` over both sizes, the counts and costs, every confident detection of a related recording by name, and what you would do next.

The review (the standing rule): if you write or change code (a removal included), start one reviewing agent before the commit, with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-106.md` and `docs/brief-104.md`; never open anything under `corpus/` or `work/panako/`; look for defects, for any difference between the bars as run and as registered, for any path by which an existing output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the reports, and of the bars as run against the registration's text, before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 and the base stay reproducible by name; the default profile and its rule do not change. No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s106-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start. Delete renders, indexes and builds you no longer need. Commit after each step that changes tracked files.

## The state at the start (08:31)

- Branch `s106-refined-nas` at `5ad19dc`, clean. Toolchain 1.98.0,
  FFmpeg 9.0.2. Load average about 24 at 08:32 (session 108's
  `scripts/check.sh`, tmux `s108-check2`, started 08:27); every time
  this session prints is indicative only, since its own queues share
  the machine with each other.
- tmux: `keepalive` and `s108-check2`. Memory: 53 GB available.
- The store (`work/s106/store-check.txt`, by
  `work/s106/scripts/store_check.py`, which parses each record's header:
  magic, version, profile, source path): 40,666 records and 40,666 tag
  files, the same file names as the ladder's NAS store
  (`~/.local/share/gunfinger/nas-dnb-peaks`, 40,666 records) and as the
  base's `work/invariant/peaks-nas`; every record carries the
  candidate's profile (`events-v0 rate=8000 step=64 cq=72/oct
  from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3
  refine=parabola`); every record's source path, and the 16 bytes after
  it (the source's size and whole-second modification time), equal
  those of the ladder record of the same name; no source names `EM_1999` or `Ed_Rush_Optical.mp3`.
  3,756,269,984 bytes in 81,333 files. The listing's digest (sorted
  name and size of every file): `41d836a087b8...`
  (`41d836a087b84025837e96b6868fda4681871ef91bb631ee9fad20a00efee1fb`).
  Its log ends `exit 0` with `files` 40,666, `failed` [].
- Store digests (`work/s106/digests-start.txt`, by session 107's method:
  each store's sorted list of path, size and modification time, hashed)
  equal session 107's end digests for `work/peaks`,
  `work/invariant/peaks-262`, `work/invariant/peaks-nas`, the ladder's
  NAS store and `docs/pair-verdicts.txt`;
  `work/invariant/peaks-262-refined` equals session 104's
  (`2c5458880b57...`); `work/invariant/peaks-nas-refined` added
  (`cca19690980d...`).
- The start build `work/bin/s106-a/` (the worktree at `5ad19dc`):
  `gunfinger` `293fcfc45c0f...`, `gunfinger-eval` `9dbb96f8de6d...`.
  The code equals `s107-final`'s (no change under `crates/`, `scripts/`
  or `Cargo.lock` since `447d60b`), but the binaries differ (D1).

## Bars N1 to N4 (copied word for word from the registration, `docs/brief-104.md`, commit `7fe7013`)

**At NAS scale** (written now; run by whoever has the store: this
session if it finishes in time, otherwise session 106, which may not
change these bars). Both under `--invariant-rule 128,123`, with
`invariant-nas --collection-peaks-dir work/invariant/peaks-nas-refined`
and `--invariant-peaks-dir work/invariant/peaks-262-refined` for the
candidate.

| Bar | Measure | Holds when |
|---|---|---|
| N1 margin (seen) | sweep seeds 2026, 2031, 2032, 2033 and 2034 (panels `work/s96/panels`): per seed, the weakest right answer (per indexed query its strongest right detection in 3 windows or more, whatever the rule) over the strongest class (iii) detection (any windows), by `work/s98/margins.py`; the smallest over the five seeds | at least 2.31 (the base's 2.10, 0412, times 1.10), with at most 1 miss (the base's) |
| N2 class (iii) (fresh) | sweep seeds 2067 and 2068 (panels drawn by the ladder's 262-track sweep into `work/s104/panels/`): confident class (iii) detections | 0 on each seed |
| N3 right (fresh) | the same: indexed queries confidently right | candidate at least the base on each seed |
| N4 related (fresh, a listing) | every confident class (ii) detection of the candidate, named with the ladder's hits on the same query and recording (the ladder's NAS sweeps of 2067 and 2068) | listed in the experiment (no threshold) |

The base's N1 figures are session 98's reports (`work/s98/nas`, made
under 50,45; the margin does not depend on the rule) and its N2-N3
figures fresh runs on the same renders. A gain in N1 between 2.10 and
2.31 is reported as "wider, below the registered gain", which fails N1.

**What would show that finer places do not help where the work needs
it:** N1's smallest margin at or below the base's 2.10, or the weakest
right answer at NAS scale rising by no more than the strongest class
(iii) detection on most seen seeds, while the true hits per second rose
in session 101's screening (0442). That would mean the extra true hits
do not reach the answers that set the NAS-scale margin.

**The outcome and the code.** The candidate is recommended (opt-in,
as the base's successor; decisions queue) only if B1-B5, S1 and N1-N3
all hold. Whatever the outcome at 262 tracks, the code stays in the
tree until N1-N4 have been run, since the store is built for them. Then,
if any bar has failed (at 262 tracks or at NAS scale), the variant ends
and session 106 removes the code (reviewed), keeping the stores as data
until the user decides; if all hold, it stays opt-in and recommended.
Session 106 runs N1-N4 first, before any other use of the store.

## The plan (08:35)

| Time | Work |
|---|---|
| 08:26-08:32 | Reading; the store's check; build `s106-a`; start digests |
| 08:32 | Three queues under tmux (D3): `s106-seen` (N1, the candidate on the seen seeds, 12 jobs), `s106-fresh` (N2-N4, the base and the candidate on 2067, 2068, 2080, 2081, A B B A, 12 jobs), `s106-ladder` (the ladder's 262-track sweeps of 2080 and 2081 for their panels, the start regressions, then the ladder's NAS sweeps of the four fresh seeds, 8 jobs) |
| 08:35-09:00 | This brief, the checklist, `CLAUDE.md`; commit; the scoring scripts (`work/s106/scripts/`), written before any report is read |
| 09:00-09:50 | Runs end (estimate: an invariant NAS sweep took 10-14 minutes in session 98 on 16 jobs under load); N1 scored, experiment 0490; N2-N4 scored, 0491 |
| 09:50-10:10 | Counts and costs (0492, step 3), the outcome (0493), documents; numbers check (Codex); commit; `WORK-DONE` |
| 10:10-10:40 | The merge when `MERGE-NOW` appears; `s106-final`; `check.sh`, both `regress --strict`, identity reports, digests; `READY-TO-MERGE` |

If a bar fails, the removal of `refined` (as session 101 did, reviewed)
comes before the documents. Cut order for step 3 (each cut written here
before it is made): the A58 counts of 2080 and 2081; the costs beyond
what the reports already hold (A B B A order is in the queue already).

## Decisions

- **D1 (08:31). The start regressions run.** The standing rule allows
  a skip only when the start build's binaries are byte-identical to the
  previous session's final build; `s106-a` differs from `s107-final`
  (`e9005ec25c0e...`, `8cc5cf2d524a...`) although the code is the same
  (by inference the build directory, which the release profile's debug
  information records, differs between worktrees). Both `regress
  --strict` runs go in the ladder's queue under the shared lock.
- **D2 (08:32). The fresh seeds: the registered 2067 and 2068, and the
  prompt's 2080 and 2081, all four.** The registration (N2-N4, commit
  `7fe7013`) names seeds 2067 and 2068, with panels drawn by session
  104's ladder sweeps at 262 tracks; no invariant profile has searched
  them (session 104 stopped its ladder NAS sweep of 2067 before any
  report, D5 of brief 104). The prompt names 2080 and 2081. The bars may
  not change, and the prompt wins for this session, so both pairs run:
  N2 and N3 hold only if they hold on each of the four seeds (stricter
  than the registration, which names two), each pair is reported
  separately, and N4 lists all four. Session
  104's panels and renders of 2067 and 2068 are copied into
  `work/s106/panels/` (same digests) and `work/s106/fresh/sweep/`, so
  that nothing under `work/s104/` is written. The panels of 2080 and
  2081 are drawn by the ladder's 262-track sweeps into
  `work/s106/panels/`, as session 104 drew its.
- **D3 (08:32). The queues started before this brief's commit.** The
  bars were registered and committed in session 104 (`7fe7013`) and do
  not change, so nothing this brief adds decides a bar; the runs take
  most of the time box. No report is read before the scoring scripts
  are written. Memory allows two invariant NAS indexes at once (session
  98's runs peaked at 13.5-15.3 GB resident each; 53 GB were available)
  beside the ladder (about 5.5 GB).
- **D4 (08:35). Details the registration leaves open, read the harder
  way for the candidate.** (a) N1's miss count: "at most 1 miss (the
  base's)" is read as at most 1 miss over the five seeds together, as
  the base's 1 (seed 2034). (b) N1's class (iii) detections are counted
  at any windows and any hits, as `margins.py` does. (c) N3 counts
  the base's right answers under the same rule from its own fresh run,
  and a seed where the candidate answers fewer fails N3, whatever the
  other seeds give. (d) N2 counts confident class (iii) detections of
  held-out queries as well as indexed ones (`confirm.py`'s C1 counts
  every query). (e) The base's N1 figures are session 98's reports, as
  registered, not session 105's reruns of them (equal apart from
  timings, its notes say).

- **D5 (08:58). N1 fails on seed 2031, so the variant ends.** The
  candidate's seed 2031 (`work/s106/logs/seen-cand-2031.log`, exit 0)
  gives the weakest right answer 210 hits against the strongest class
  (iii) detection 125 hits in 3 windows (Bad Company - Bullet Time
  (Maldini VIP) [CUT] on The Nine at +3%): 1.68, below the base's 2.10
  on the same seed and the registered 2.31, so N1's smallest margin over
  the five seeds is 1.68 or less whatever seeds 2032-2034 give. The
  registered runs continue whole (seen 2032-2034, the fresh seeds), as
  the prompt says; they decide nothing more about the code, since any
  failed bar ends the variant (0470). The removal is prepared beside
  them (D6), so that it can be reviewed while they run; the scored runs
  use build `s106-a`, which the removal does not touch.
- **D6 (09:05). The removal.** `git revert --no-commit f994921` (session
  104's step 1), one conflict in the core's `invariant.rs` resolved by
  keeping session 105's `search_traced` with the quota check of before
  session 104 (`check_quota`). The core's `invariant/` and `peaks.rs`
  then equal `391faeb`'s (before session 104). Kept, as the conservative
  choice while the refined store stays on disk: `scale::check_front_end`
  (now against the engine's one front end, `PROFILE.id()`), which
  refuses a collection store of other event points, and the refusal of
  a collection store from which no record loads; without them
  `invariant-nas` given the refined store would search the corpus with
  none of the collection and report it (its test now writes a refined
  header as text). `AGENTS.md`'s module map follows. Build, `cargo
  fmt --check`, clippy on all targets and the invariant tests of both
  crates pass; review below.

- **D7 (09:25). The removal's review** (Codex `gpt-6.2-sol`, high), six
  findings, all taken: (1) `invariant-store` again refuses a store
  holding records of another front end (it would have written whole-grid
  records over the refined ones); (2) `invariant_protocol.py` again
  refuses a report label with `refine=` or partners other than the
  loudest two, with both tests; (3) `work/s106/scripts/score_nas.py`
  prints N2 and N3 separately for the registered seeds, for the
  prompt's seeds and for all four (D2), and marks a seed without reports
  as incomplete, not failed; (4) `scale::check_front_end` looks only at
  the records of the files the collection indexes, so a stale record of
  another file does not stop a run that worked before session 104; (5)
  `invariant-store` keeps accepting `--invariant-variant` (session 104's
  invocations with whole-grid profiles stay valid; the parser no longer
  knows `refined`); (6) the guard's comment states why it exists and its
  error names a file and its profile. The reviewer reproduced N1's 1.68
  on seed 2031 and found no change to successful reports of the ladder,
  version 0, version 1 or the base on their own stores.

- **D8 (09:29). The index statistics** for both profiles
  (`invariant-nas stats`, `work/s106/stats.sh`, tmux `s106-stats`) ran
  after the seen queue, one after the other, beside the fresh queue: a
  count for step 3 only (0492). Nothing of step 3 was cut.

- **D9 (10:15). The numbers check** (Codex `gpt-6.2-sol`, high), ten
  findings. Taken: (1) N4 left out eight confident detections of
  ƆƐI3C - China Cup on Bad Company - China Cup's held-out queries of
  seed 2067 (verdict `different`; also confident under the base and
  the ladder), because session 96's classes count a same-title credit
  as a right answer even on a held-out query; `score_nas.py` now lists
  them and 0491, 0493 and the notes name three pairs and 19 detections
  (N2 is unaffected: the classes, unchanged as registered, leave these
  out of class (iii) as well); (2) the hits per query beside each
  speed; (3) the related counts in 0492 (18 and 19 at 128, 22 each
  under A58) and "eight of nine bars with a threshold" in 0493; (4)
  this brief's D2 and D4(a) are stated as the stricter readings, which
  they are, and the status entry says the registered runs used the
  registered criteria; (5) the claims on seed 2031 state the two
  measurements (the weakest right answer, Drumsound & Future Tech -
  Apocalypse, 221 to 210; Bullet Time 105 to 125) and the paired counts
  (1,955 of 2,700 seen and 1,563 of 2,160 fresh indexed queries gain
  hits), and no longer claim what bounds future profiles; (6) the
  postings read per query-second are labelled as session 98's
  estimate, with the census-only figures beside; (7) the store check
  compares sizes and whole-second times (the reviewer also found the
  version field and nanoseconds equal); (8) distinct recordings beside
  file counts; (9) the queues' overlap and the Skektics +1% detail in
  0491; (10b) the notes' digests stay "pending" until the final checks.
  Answered, not taken: (10a) the prompt is the orchestrating thread's
  text, not the user's words, and every brief records its prompt
  verbatim; nothing the user said is quoted.
- **D10 (10:15). The removal's build checked before the merge.** Build
  `s106-b` (`dbd3e1f`'s code): version 1's and version 0's sweep 2026
  and Stakka scan at 262 tracks and version 1's NAS sweep 2031 (through
  the kept guard) equal session 98's identity reports apart from
  timings (`work/s106/identity-s106-b.txt`, 5 SAME); store digests
  unchanged (`work/s106/digests-end-s106-b.txt`).

## Running now

At 09:51 nothing of this session runs: every queue ended with `exit 0`
(`work/s106/logs/queue.log`), and the tmux sessions `s106-seen`,
`s106-fresh`, `s106-ladder` and `s106-stats` have ended. Next: the
numbers check, `WORK-DONE`, then the merge when `MERGE-NOW` appears
(step 7).
