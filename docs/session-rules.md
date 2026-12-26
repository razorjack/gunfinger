# Running a session

## Start or resume

At a fresh start and after every compaction follow the same route.
[AGENTS.md](../AGENTS.md) and the [immutable brief](brief.md) take
precedence. The original checkout is complete. Session 161 retired
the parallel guide. Keep §3's reading and recording obligations here.

1. Read AGENTS.md, the brief, this file and the active assignment. Apply its
   branch, access limits and named exceptions to standing rules. Before any
   command check the restrictions below. Read all of [status](status.md)
   and the newest numbered [experiment](experiments/) in this checkout
   (the note alone). Select the filename first, then read that file.
   A four-character wildcard also matches the closed test ledger.
   From the root, use

   ```sh
   git ls-files 'docs/experiments/[0-9][0-9][0-9][0-9]-*.md' | LC_ALL=C sort | tail -1
   ```

   Check local status, branch and recent commits for
   changes since the handoff, including later decisions and merges.
2. **Fresh session.** Use the assigned number N. Create `docs/brief-N.md`
   and `docs/session-N-checklist.md` with base revision, scope, plan,
   checks and open questions. If present read both and verify the branch
   and assignment. Without a named task take the first actionable
   [queue item](roadmap.md#the-active-queue-2026-11-05) within access.
3. **Resume.** Read your brief and checklist, any dated progress outside status and
   any [handoff](session-notes.md#index) for this branch. Recover the
   job name, log, exit line, registration and next step before restarting
   work. Check uncommitted changes. Never select by largest number or
   last heading. Leave other branches and their jobs alone.
4. **Master takeover.** Also follow [integration](integration.md).
   Reconcile the last integrated work with outstanding assignments
   before planning. An old assignment grants no access today.
5. Read the [task route](reading.md) and the records it requires.
   For ongoing work read the latest applicable handoff and log entries,
   including any intervening decisions. Follow the [decision procedure](../AGENTS.md#before-changing-a-decision)
   before revisiting a choice. Preserve any still-applicable instruction
   from an older procedure here when relying on it. Old commands can
   select different inputs.

## Data that sessions never touch

A reading list, path in a report or default argument never grants access.

- **Private audio.** `corpus/` is read-only, copyrighted and never
  committed. Its sole permitted setup file is `corpus/.gitignore`
  containing `*`. Never edit a manifest or committed panel. Name
  [development sets](evaluation.md#development-sets) explicitly.
  Never glob `corpus/sets/*`. Exclude all candidate mixes in 0065
  (including mixed CDs and `sety/vertical.mp3`) and NAS live sets.
- **Test set.** Never open the manifest or reports of
  `ed-rush-optical-essential-mix`, pass it to a command, or identify
  it. Never decode, identify or index the possible NAS copy
  `EM_1999_02_07_-_Ed_Rush_Optical.mp3`. ADR 0004 permits at most five
  evaluations after `poc-freeze-1`, each logged in
  `docs/experiments/test-set-ledger.md`. Four have been used. Do not
  run evaluation five. Leave the ledger closed unless explicitly assigned.
- **Panels.** Never search, score or inspect detections of the validation
  halves of recall or either shared-material panel. A confirmation needs
  a rule frozen in a commit and an explicit assignment. Both shared
  halves wait for the user's decision on two windows and a single
  registered test of the final rule.
- **Public datasets.** Keep the following material for the user's
  registered final tests with the systems frozen. No extraction,
  decoding, fingerprinting, indexing or searching on the reserved side.

  | Collection | Development only | Reserved |
  |---|---|---|
  | UnmixDB | 044, 222, 281 | 123, 230, 275 |
  | JKU Mixotic | 044, 222, 281 | 123, 230, 275, 278, 282, 285, 286 and references exclusive to them |
  | Break the Mixter | volume 1 | volumes 2 and 3 and their source tracks |
  | Toucan Music presents | 2010 | 2017 and its source tracks |

- **Stores.** Never write the NAS, including its `.gunfingerignore`, or
  `work/peaks`. Never run `index` or `prune` with the NAS configuration
  or replace or rebuild the NAS clusters without the user's approval
  of the specific operation for this session. Keep shared stores, indexes
  and clusters intact. New experiments use scratch paths.
- **Judgments.** Agents never answer, write verdicts, add same-title
  entries or write real answer logs. Leave trial and frozen labels
  alone. List questions for the user. An approved answer can still be
  pending application to the scoring snapshot.
- **Disclosure.** Keep private material, keys and derived data local,
  even where names are obscured. Follow the [website release rules](website.md).
  When reading historical records or checking private inputs, filter
  identifying details locally before printing output for agents or reviewers.
  Never send material to an external service or deploy the site.
- **Other work.** Leave every process you did not start and the untracked
  root file `yafc20261031.log` alone. A clean checkout may contain that file.

## Runs

Follow [session storage](session-storage.md) on startup, resume and
completion. The integrator creates `work/sN/ACTIVE` in the primary checkout
before launch. Keep it until the last job and review finish. Check each
destination's free space before a large job. Record the budget and paths
in the checklist.

Keep scratch under `work/sNN/`, including logs, derived audio and reports.
In a separate checkout follow the assignment's paths to shared data
and use absolute paths. Write long output to logs and read summaries or
tails. Keep large files out of the conversation. Keep the last two final
builds in `work/bin/`. Sign off the final commit for
automatic cleanup at integration. Remove other per-session builds and
renders only after checking no saved report or active job needs them.

For jobs likely to exceed about 20 minutes, start detached under tmux.
Give each a distinct name that is no other job's prefix, a log, resource
figures (`/usr/bin/time -v` on Linux, `/usr/bin/time -l` on macOS) and a
final line with the exit status. Record where to resume and verify the
exit line. Budget workers across builds, tests and runs together. For
timing, use an otherwise idle machine and run A B B A. Label shared
timings as indicative and keep them out of product performance claims.

## Experiments and decisions

Use release builds for every experiment. Follow the
[evaluation guide](evaluation.md) for regression, including its start
exception, the mandatory final comparisons and attribution after a prune.
Commit the registration before scored runs. Specify material, primary
comparison, scoring program, acceptance criteria and controls. Check the
query ledger and subsequent draws before claiming fresh recordings.
Compare engines or rules at matched counts of related versions named. Calibrate on
development data, freeze the code and rule, then test on independent
recordings. A failed criterion remains a failure. A revised candidate
needs a new registration and unused data. Never lower confidence on
the strength of a false maximum that excludes same-title credits added
in this session.

Write `docs/experiments/NNNN-slug.md` before the next experiment. In at
most 40 lines give the question, change, material, command, result, limits
and conclusion. Name distinct recordings or relation families beside
query counts. Fresh seeds on old recordings measure repeatability.
Keep measured detail here. Cite the number and at most the headline
elsewhere. Only approved evaluation extracts belong in
`docs/experiments/data/` (file names only for evaluation JSON, no audio).
The user decides adoption and defaults.

## The invariant engine

ADR 0026 applies to work on `invariant` and to benchmarks of Panako,
the authors' software.

- Derive the engine from Six & Leman (2014), Six (2021), constant-Q
  literature and textbooks. Record choices the papers leave open.
  Never inspect external fingerprinting code locally, online, in search
  results or in demos (including Panako, Olaf, Gaborator, JGaborator,
  audfprint and Qfp). Stay out of `work/panako/`. A separately assigned
  unmodified benchmark may use operating instructions and read results.
  Write no engine code in that session and commit nothing from Panako.
- Keep downloads under `work/` only (papers, authorised benchmark and
  dependencies, public data in `work/datasets/`). Install nothing and
  keep writes out of the home directory outside `work/`, including
  Java preferences (`-Djava.util.prefs.userRoot`).
- Require identical strict ladder regressions at both scales. Never
  write ladder stores, indexes or clusters. A permitted engine session
  may build its own invariant store from the read-only collection.
  Name the separate directories in the handoff.
- Before each code commit obtain one read-only review using the model
  assigned for that step. No further agents and no corpus access. For a
  usage limit use only the assigned fallback if any, then return to the
  first model next time. Fix findings, commit, then score. Record the
  reviewer per commit in the handoff. Document-only commits are exempt
  unless the assignment requires review. Stop a failed variant at its
  registered limit.

## Record and commit

- Update the brief and checklist as work proceeds. At each milestone
  update one dated [status](status.md) paragraph with the result, pointers
  to commands and numbers, and next step. Keep job and log paths in the
  checklist. Append a `## Session N` [handoff](session-notes.md) and
  an index line with date, subject and branch. Aim for at most 60 lines
  covering changes, checks, baselines, store revisions, builds, data
  paths, open questions and where to resume.
- Update the relevant [roadmap](roadmap.md) item in place. Keep bold
  names, state, one next step, essential numbers and evidence. Record
  only moves in the active queue and one line per closed item. Follow
  [record maintenance](integration.md#maintaining-the-record) for
  decisions, changes of state and archiving.
- Commit each step that changes tracked files, including code experiments,
  on local `master` unless assigned a branch. No remotes, push, history
  rewrites or licence file. Use the configured identity. Keep AI
  attribution, co-author lines and mentions of assistants or models out
  of commit messages. Inspect `git status`, working and staged diffs and
  both diffs of `docs/pair-verdicts.txt` before committing. Verdict diffs
  must be empty and the real log must contain only listening answers.
  Stage explicit paths, never `git add -A`.
