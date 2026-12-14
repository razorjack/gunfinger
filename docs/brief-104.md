# Session 104 brief: refined event points registered again with a fixed rule, and their store of the NAS collection

Written on 2026-12-14, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-104-checklist.md` (progress).
3. ADR 0026; the design note
   `docs/research/2026-12-05-invariant-engine-design.md`, sections 9, 11
   and 12; experiments 0392, 0411-0413, 0440-0444 and 0450-0453; the
   notes "Session 101" (its handoff, item 4: the NAS store's command)
   and "Session 102"; `docs/brief-101.md`, R2 and D6-D10.
4. Running work: the section "Running now" at the end of this file.

## The prompt (verbatim)

Start session 104 of Gunfinger: the invariant engine's refined event points, registered again with their rule fixed before the run, and a store of the NAS collection for them. It opens a second overnight run of the invariant-engine work (ADR 0026); sessions 96 to 103 were the first (2026-12-06).

Where the work stands (roadmap, "The invariant engine"; notes "Session 101" to "Session 103"; the design note's sections 9 to 13): version 1 (`query-dense`) is the default profile; a reference quota of 40 (`query-dense+quota-40`; rules of 100 hits at 262 tracks and 128 at the NAS collection's size) is recommended and opt-in, and is the base that candidates are measured on. Session 101 built `refined` (event points read finer than a bin, differences quantised after subtraction; commit `21e4a7a`): 28% more true hits at half-bin speeds, 5-12% elsewhere, the widest calibration margin of any profile (6.07 times). It failed its registration on one bar only, because experiment 0304's procedure, applied anew, lowered its rule to 85 hits and related versions named rose to 141 against a limit of 92; under the base's rule of 100 its saved detections give 5,044 right with 92 related, read after the fact (0443-0444). Its code left the tree. Session 102 then showed that fixing the rule before the run is how variants should be registered (0453): each configuration's own rule, or the common statement A58 (hits x 20 / quota of at least 58, in 3 windows). Session 96 showed that the engine's thin bar at NAS scale comes from too few true hits per right answer (0392), which is what `refined` adds; whether it widens the NAS-scale margin has never been measured, because no refined store of that collection exists.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM; it was restarted tonight, so check that the NAS share is mounted (`/mnt/atlas`, an automount) before anything reads it. Another session (105, a rule that weighs each window) runs at the same time in its own git worktree, on branch `s105-window-rule`: timings are indicative only, so say so wherever you print one. Leave alone its worktree, its branch, `work/s105/` and every tmux session whose name starts with `s105-`. It changes how evidence is scored and what the harness writes beside its reports; you change the event points and their stores. Keep your changes out of the acceptance rule and the reports' layout, so that the two merge cleanly.

Time box: started about 02:40 on 2026-12-14. Aim to finish your own steps by about 05:30. The store of the NAS collection (step 2) takes about 3 hours and will probably outlive your session: that is intended, and a later session (106) uses it. The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress.

Environment (check each; the handoffs of sessions 101 and 103 have the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Master at `391faeb` (sessions 96 to 103 merged), clean. Builds `work/bin/s103-final/` and `work/bin/s102-final/` are of the same code; build your start build from master and record its digests. Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 105 takes the same lock). `scripts/check.sh` takes 13 to 19 minutes on an idle machine, longer tonight.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/` (40,666 records), never rewritten. Session 101 left `work/invariant/peaks-262-refined/` (the refined store of the 262-track collection; check that it is the one `21e4a7a`'s code writes, and rebuild it beside if not) and its handoff, item 4, gives the command for the NAS store and what `invariant-nas` needs to accept `refined`.
- Fresh seeds for every kind of panel (sweeps, generated mixes, `robust`): yours are 2063 to 2069; session 105 takes 2070 to 2079. New panel files stay out of `docs/panels/` (`regress --strict` digests that directory): keep them under `work/s104/panels/`.
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`, created again tonight after the restart) with `tmux new-session -d -s s104-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit at times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` and `work/s99/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, `docs/calibration.md`, the roadmap's "The invariant engine", the design note's sections 9, 11 and 12, experiments 0392, 0411-0413, 0440-0444 and 0450-0453, the notes "Session 98", "Session 101" (its handoff) and "Session 102", and `docs/brief-101.md` on `refined` (its registration and decisions D9, D10).
2. Write `docs/brief-104.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-104-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0470-0479.
3. The start regressions follow docs/session-rules.md.

Steps:

1. The code, first, because the store waits on it: `refined` back in the tree from `21e4a7a` (a cherry-pick or the reverse of its removal, fitted to the tree as it is now), opt-in as before, the default and every existing profile byte-identical; `invariant-nas` accepting a refined store of the NAS collection, with the guard that kept a whole-grid store from being read as a refined one, and the reverse, kept in another form. Tests. Review before the commit (below): `21e4a7a` was reviewed in session 101, so the review's subject is what you add or change against it.

2. The store of the NAS collection, started as soon as step 1 is committed: `work/invariant/peaks-nas-refined/`, by session 101's command, detached under tmux as `s104-nas-store`, with its log (`work/s104/logs/nas-store.log`), `/usr/bin/time -v` and an exit line. It reads the NAS and writes only its own directory. Write into the brief and the handoff how to tell that it has finished, how to resume it if it stops, and the build that runs it (keep that build). Do not wait for it beyond your time box.

3. The registration, in the brief and committed before any fresh run. The candidate is `refined+query-dense+quota-40`; the base is `query-dense+quota-40`. The rule is fixed now and never derived from the candidate's own data: at 262 tracks the base's 100 hits in 3 windows, at NAS scale the base's 128; the common statement A58 is reported beside, as a count. The bars, with numbers:
   - at 262 tracks, on fresh panels (sweeps of two fresh seeds with the half-bin speeds among them, generated mixes of a fresh seed, `robust` of a fresh seed), against the base on the same queries: at least what the candidate must gain in right answers, plays and damaged queries, nothing of the base's lost beyond a stated number, no wrong answer and no confident detection of a recording with no known relation (session 96's classes, unchanged);
   - on the shared panels' development halves (seen data; a check that the fixed rule does what the reading after the fact said): related versions named no more than the base's 92;
   - at NAS scale, written now and run by whoever has the store (you, if it finishes in time; otherwise session 106, which may not change them): on the seen sweep seeds the margin of the weakest right answer over the strongest detection with no known relation against the base's (0412: 2.10), stating what gain counts as widening it; on two fresh seeds, no confident detection with no known relation and at least the base's right answers under 128, with every confident detection of a related recording named beside the ladder's hits on the same pair.
   Say what result would show that finer places do not help where the work needs it.

4. The runs at 262 tracks, once each, and the outcome of that part by the registration. Whatever it is, the code stays in the tree until the NAS-scale bars have been run, since the store is being built for them; the handoff says so, and says what session 106 must do with the code under each outcome (keep it opt-in and recommended, or remove it, reviewed).

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration; the fresh panels at 262 tracks; the shared panels' check; the outcome so far.

6. Documents and wrap-up: the roadmap's "The invariant engine" item; the design note; `AGENTS.md` if the module map changes; a "Session 104" section at the end of `docs/session-notes.md` with its index line and a handoff (the store's state and commands first); a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s104-final/`), each under the `flock`; the default profile's and the base's reports identical to session 98's apart from timings; `docs/pair-verdicts.txt` and the existing stores unchanged; `git status` clean. Commit. Your final message: what is in the tree, the store's state, each bar with its number and whether it held, and what session 106 has to do.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff against `21e4a7a`'s code and against master, `docs/brief-104.md` and `docs/brief-101.md`; never open anything under `corpus/` or `work/panako/`; look for defects in the refinement's arithmetic and the quantising after subtraction, for any way a store or index made under one kind of event point could be read under the other, for any path by which the ladder's, the default's or the base's output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the store and the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Versions 0 and 1 and the base stay reproducible by name; the default profile and its rule do not change.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s104-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root (the store's command reads the files the ladder's NAS store holds records of; check that this file is not among them before the build starts). Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched, and so does UnmixDB's kept half (sets 123, 230 and 275). Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` among them).
- Scratch data goes under `work/s104/`; delete renders, indexes and builds you no longer need, apart from the build that runs the store.
- Commit after each step that changes tracked files.

## The state at the start (02:36)

- Master `391faeb`, clean. Toolchain 1.98.0, FFmpeg 9.0.2. The machine
  was restarted at about 02:30; load average below 1 at 02:34 (session
  105 not yet started), so every time printed later is indicative only.
- The NAS share is mounted (`//swarmhost.local/atlas` on `/mnt/atlas`,
  CIFS, through the automount).
- tmux: the standing server holds `keepalive` alone.
- The start build `work/bin/s104-start/` (from `391faeb`): `gunfinger`
  `028097a1cf65...`, `gunfinger-eval` `d59235f978c6...`,
  byte-identical to `work/bin/s103-final/` (D1).
- Store digests (`work/s104/digests-start.txt`, by session 103's method:
  each store's sorted list of path, size and modification time, hashed)
  equal session 103's end digests for `work/peaks`,
  `work/invariant/peaks-262`, `work/invariant/peaks-nas`, the ladder's
  NAS store and `docs/pair-verdicts.txt`; `work/invariant/peaks-262-refined`
  added (`2c5458880b57...`; 265 records, 27 MB).
- The ladder's NAS store (`~/.local/share/gunfinger/nas-dnb-peaks`,
  83,160 files, records and tags) names `EM_1999` in none of its files
  (`grep -rl EM_1999`: 0), so `invariant-store --sources-from` that store
  never reads the test set's broadcast. Records hold paths relative to
  the NAS root.
- `refined`'s code is in `21e4a7a`; its removal is `df3aa09` on branch
  `s101-partners`. The reverse of the removal (`git diff df3aa09
  df3aa09^ -- crates scripts`, `work/s104/unremove.patch`) applies to
  master with a three-way merge, with conflicts in
  `crates/gunfinger-eval/src/commands.rs` and
  `crates/gunfinger-eval/src/invariant/variant.rs`.
- On seen data, at the base's rule of 100 (an analysis of sessions 98's
  and 101's protocol reports, `work/s104/seen_breakdown.py`): the sweeps,
  half-bin and key-lock panels give both profiles every query; `robust`
  1,793 for the base and 1,821 for `refined` (38 gained, 10 lost); the
  mixes 138 and 136 (1 gained, 3 lost). The registration's numbers below
  are set from these.

## The plan (02:40)

| Time | Work |
|---|---|
| 02:35-02:55 | Reading; brief, checklist, `CLAUDE.md`; commit |
| 02:55-03:20 | Step 1: `refined` back, fitted to the tree; `invariant-nas` takes a refined NAS store, with the guard in another form; tests; build `s104-a` |
| 03:20-03:45 | Review (Codex); meanwhile the registration (step 3) written; fixes; commit the code; commit the registration (0470) |
| 03:45 | Step 2: the NAS store starts under tmux `s104-nas-store` (about 3 hours) |
| 03:45-04:00 | Check that `work/invariant/peaks-262-refined` and `work/s101/invariant-other-refined` are what the code writes (rebuilt beside, compared) |
| 04:00-04:50 | Step 4: fresh panels at 262 tracks, base and candidate (sweeps 2063 and 2064 with their half-bin speeds, mixes 2065, `robust` 2066), the shared panels' development halves under rule 100; the ladder's NAS sweeps and the base's on fresh seeds 2067 and 2068 for session 106 if the machine allows |
| 04:50-05:30 | Experiments 0471-0473; documents; final checks (`check.sh`, both `regress --strict`, identity reports); numbers check (Codex); commit |

Cut order if time runs short (each cut written here before it is made):
the base's and the ladder's NAS sweeps of the fresh seeds (left to
session 106); the check of `work/s101/invariant-other-refined` (rebuilt
by the shared runs' needs only); the second sweep seed's half-bin run.

## The registration (committed before any fresh run)

Written at 02:50, before any run of the candidate on data it has not
seen. Nothing below is derived from the candidate's own data; the
numbers come from the base's rules (0411, 0413), the base's margin
(0412), the shared panels' bar of 0440 and the seen breakdown at rule
100 under "The state at the start".

**Candidate and base.** The candidate is `refined+query-dense+quota-40`
(R2 of brief 101, the code of `21e4a7a` restored), with the stores
`work/invariant/peaks-262-refined` (262 tracks),
`work/s101/invariant-other-refined` (the other library's 109 files, for
`shared`) and `work/invariant/peaks-nas-refined` (NAS scale, step 2).
The base is `query-dense+quota-40` on the whole-grid stores. Both run
from the same build on the same renders and panels.

**The rule, fixed.** At 262 tracks confident at 100 hits on one chain
in 3 windows, possible from 95 (`--invariant-rule 100,95`), for both.
At NAS scale confident at 128 in 3 windows, possible from 123
(`--invariant-rule 128,123`), for both. Every count below is levelled
at that rule from the saved detections. Beside each count, A58 (hits x
20 / 40 at least 58, so 116 hits in 3 windows) is reported as a count
only; it decides no bar.

**Fresh panels at 262 tracks** (seeds named in no document or report
before: brief seeds 2063-2069). Sweeps of seeds 2063 and 2064 at the
sweep's speeds and at the half-bin speeds (`sweep --speeds half-bin`);
generated mixes of seed 2065 (`mixes --seed 2065 --count 16`); `robust`
of seed 2066. The ladder's sweeps of the same four panels at 262 tracks
are the witness for session 96's classes (`work/s96/classes.py`,
imported unchanged). Panels in `work/s104/panels/`. Each run once.

| Bar | Measure (candidate against the base, same queries) | Holds when |
|---|---|---|
| B1 damaged | `robust` 2066: indexed queries confidently right | candidate at least base + 15 |
| B2 plays | mixes 2065: indexed plays confidently right | candidate at least base - 2 |
| B3 sweeps | sweeps 2063 and 2064, sweep and half-bin speeds pooled: indexed queries confidently right | candidate at least base |
| B4 lost | over B1-B3 pooled: queries or plays right under the base and not under the candidate | at most 15 |
| B5 wrong | every candidate run: confident wrong answers and held-out queries or plays confident (the harness's counts, levelled at the rule); in the sweeps, confident detections of class (iii) | 0 and 0 and 0 |

Why these numbers: on seen data at rule 100 the candidate gained 28
`robust` queries net (38 gained, 10 lost), lost 2 mix plays net (3 lost,
1 gained) and changed no sweep answer; B1 asks for about half the seen
net gain, so that a real gain shows on 2,600 fresh queries; B2 allows
the seen loss and no more; B4 allows the seen 13 lost and 2 more.

**The shared panels' development halves** (seen data, a check of the
fixed rule): `shared` on `docs/panels/shared-material-seed-2026-development.json`
and `docs/panels/shared-material-2-seed-2026-development.json` under
the candidate at rule 100. **S1:** queries naming a related version
confidently with the played file left out, panels 1 and 2 together, at
most 92 (0440's bar: the base's 87 and 5). The validation halves stay
unsearched.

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

## Decisions

- **D1 (02:36). Start regressions skipped.** The start build's binaries
  are byte-identical to `work/bin/s103-final/` (`028097a1cf65...`,
  `d59235f978c6...`), and the store digests equal session 103's end
  digests (`work/s104/digests-start.txt` against
  `work/s103/digests-end.txt`), so the standing rule's condition for a
  skip holds.
- **D2 (02:42). Step 1's code.** The reverse of `df3aa09` applied with
  a three-way merge; hand changes: `choose_invariant_variant` keeps
  master's `--invariant-speeds` and chooses a whole profile
  (`profile_of`); `invariant/variant.rs` keeps both sides' imports and
  tests; `invariant/survival.rs` keeps master's damages test (the
  reverse patch would have dropped the assertions D11 of brief 101
  added) and takes only `EventPoint::whole`. `invariant-nas`'s blanket
  refusal of a refined profile is replaced by `scale::check_front_end`,
  called in `Collection::open`: a collection store holding any record of
  another front end than the chosen profile's is refused, so a
  whole-grid store is never read under `refined`, nor the reverse (with
  a test). The 262-track refined store rebuilt by build `s104-a` from
  this code (`work/s104/check/peaks-262-refined`, 12 jobs) equals
  `work/invariant/peaks-262-refined` byte for byte in its records (the
  `.peaks` files' contents, hashed in path order: `4ddc6d9a853f...`
  for both), and so does the other library's 109 files
  (`work/s104/check/invariant-other-refined` against
  `work/s101/invariant-other-refined`: `10965a3d49c3...`), so session
  101's refined stores serve this session unchanged.
- **D3 (02:47). Step 1's review** (Codex `gpt-6.2-sol`, high), six
  findings. Taken: (2) the core's search now refuses a profile that
  both refines its event points and looks neighbouring classes up
  (`invariant::check_profile`, renamed from `check_quota`, with a test):
  the flags come from whole bins and the classes from refined places,
  so a flag could name a class below 0; the harness already refused the
  combination by name; (4) `invariant-nas` refuses a collection store
  from which no current record loads under the chosen profile (a store
  of tags alone, or of unreadable records), where it would have searched
  the corpus alone; (6) `search_with`'s documentation names every check.
  Answered, not taken: (1) the core's `Builder::add` does not check the
  records' headers, and query fingerprints carry no profile (D6 of
  brief 101 recorded the first): every harness loader matches the whole
  profile identifier, including the refinement, before records reach
  the builder; (3) two `invariant-store` runs into one empty directory
  at once could interleave (D6 of brief 101): no two builds share a
  directory tonight, and the NAS store's directory is new; (5) the guard
  surveys the whole store, tags included, on one thread (the reviewer's
  record-only probe of `work/invariant/peaks-nas` took 19 s): a cost
  per `invariant-nas` run of seconds against sweeps of minutes; the
  probe found every record of that store under version 0's front end.

- **D4 (02:48). The NAS store runs on 16 jobs at `nice 5`**, not
  session 101's 32: session 105 and this session's 262-track runs share
  the machine, and the store's records do not depend on the jobs.

- **D5 (02:58). The fresh NAS runs of the base and the ladder are cut**
  (the first item of the cut order), and the store's competitors are
  lowered. At 02:54 the store wrote about 31 records a minute, and 39
  from 02:55 to 02:58 (about 17 hours for 40,666 records at that rate),
  with the machine's load at 40-60 on 32 threads: this session's two
  queues, session 105's renders and other programs shared it. This
  session's queues were reniced to 12 on every thread at 02:54 (the
  store runs at 5); `s104-qnas-fresh` was stopped at 02:58 during the
  ladder's NAS sweep of seed 2067 (log kept as
  `work/s104/logs/ladder-nas-2067.stopped.log`; no report was read).
  Session 106 runs `work/s104/qnas-fresh.sh` (the ladder's and the
  base's NAS sweeps of seeds 2067 and 2068 on this session's panels)
  before the candidate's. The panels of 2067 and 2068 were drawn by the
  ladder's 262-track sweeps (`work/s104/panels/`), whose renders stay in
  `work/s104/w262/sweep/`.

- **D6 (03:07). The store is limited by the NAS link, which this
  session leaves alone.** After the cut of D5 the store still wrote 36
  records a minute (02:58-03:03, 300 s), with a third of
  the processor idle; its threads waited in CIFS (`wait_for_response`)
  and on page reads, and its decoders used 3-5% of a core each. A plain
  read of one 15 MB file on the share took 8.8 s beside the store's 16
  readers. The route to the NAS (192.168.88.2) runs over Wi-Fi
  (`wlp80s0`); the wired interface `enp9s0` is up at 1,000 Mb/s with
  no IPv4 address since the restart. Changing the machine's network is
  not this session's to do. At 36 records a minute the store needs
  about 19 hours; it keeps running, and session 106 runs the NAS bars
  when its log ends in `exit 0`. If the wired link is restored, the
  store may be stopped and started again (`sh work/s104/nas-store.sh`)
  so that it reads over that link; it keeps what it has written.

- **D7 (04:45). The store restarted over the wired link**, on the
  orchestrating thread's instruction. Since D6 the wired interface had
  an address again (192.168.88.250) and new connections to the NAS
  routed over it, but the share's CIFS connection still ran from the
  Wi-Fi address, and the store wrote about 64 records a minute. The
  store was stopped at 04:26:46 (log kept as
  `work/s104/logs/nas-store.043902.log`, ending `exit 130`), with 4,517
  records written and no other process of this session holding a file
  on the share (read from `/proc`, without touching it); the 262-track
  queue had ended at 04:26:10. Nothing of this session touched
  `/mnt/atlas` until the automount's idle timeout unmounted the share
  at 04:38:54 (watched in `/proc/mounts` only). `sh
  work/s104/nas-store.sh` started again at 04:39:02; the new connection
  runs from 192.168.88.250. From 04:39:54 to 04:44:54 the store wrote
  174 records a minute (4,664 to 5,538 records; load average 53-57,
  with this session's `scripts/check.sh` and session 105 beside it):
  35,128 left, so it should end about 08:10, later if the machine stays
  as busy. No network setting was changed and nothing ran as root.

- **D8 (05:00). The numbers check** (Codex `gpt-6.2-sol`, high), eight
  findings, all taken: `robust` rests on 50 files of seed 2066's panel
  (40 indexed), not 80, and the mixes on 130 files (127 recordings by
  the duplicate clusters); the `robust` and mix times were swapped in
  0471; the seen conditions that gained most at rule 100 differ in part
  from the fresh ones (0471 now says so); the seen NAS seeds rest on 203
  distinct recordings, not 167 (a descriptive count in 0470, corrected
  after its commit; no bar changed); A58's count added to 0472 (70); the
  store comparison names build `s104-a`; 0473 and the design note state
  what the fresh runs showed rather than a general inference; the
  notes' end digests are asserted only after `final.sh` writes them;
  "with the played file left out" added to the 92-query summaries.

## Running now

- `s104-nas-store` (started 02:48, stopped 04:26:46, started again
  04:39:02 over the wired link; D7): `sh work/s104/nas-store.sh`, build
  `work/bin/s104-b/` (`gunfinger-eval` `06ebb08ce1bd...`; keep it),
  writing `work/invariant/peaks-nas-refined/`; log
  `work/s104/logs/nas-store.log`. Finished when the log's last line is
  `exit 0` (and `work/s104/logs/queue.log` has `end nas-store exit 0`);
  the JSON line above `/usr/bin/time`'s output gives `files`,
  `extracted` and `failed`. If it stops: run `sh work/s104/nas-store.sh`
  again under tmux; `invariant-store` keeps the records it has written
  and continues, and the script keeps the unfinished log aside.
- `s104-qnas-fresh` was stopped (D5).
- `s104-q262` (started 02:48): `sh work/s104/q262.sh` (build `s104-b`,
  12 jobs): the ladder's sweeps of seeds 2063, 2064, 2067 and 2068 (and
  2063, 2064 at half-bin speeds), then base and candidate at rule 100
  on the fresh panels, then the candidate's shared runs. Logs
  `work/s104/logs/*.log`, queue `work/s104/logs/queue.log`; reports in
  `work/s104/w262/`. Scored by `work/s104/score262.py`.
