# Session 142 brief: do the shifted windows name more wrong versions, and do they hold under small changes of the library?

Written on 2026-12-19 at 23:30, so the plan survives context compaction.
Work unattended and never stop to ask. Where a decision is needed, take
the conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md`.
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`
   (not copied here).
3. This file and `docs/session-142-checklist.md` (progress).
4. Experiments 0142, 0146-0148, 0285, 0760-0763, 0780-0783 and ADR 0027.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 142 (product): do the shifted windows name more wrong versions, and do they hold under small changes of the library?

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session.

- NN is 142. Branch `s142-shifted-windows-safety`, made from `base-2026-12-19`, which holds `identify --shifted-windows` and the harness's `--ladder-second-grid ... --ladder-grid-shifted` (session 136; ADR 0027, proposed; 0780-0783). Experiments 0830-0839. Add your documents to CLAUDE.md's item 10.
- Yours: one scorer in `scripts/analysis/` with tests, and what `crates/gunfinger-eval` needs for the runs below, kept small: session 137 works in the same crate (`--ladder-evidence`), session 139 in `crates/gunfinger-core/src/search*` and `crates/gunfinger/` (it shares the two grids' first pass and promises byte-identical output). Do not edit the core or the product crate. Use the base's build for every run.
- CPU: 2 threads until 00:15, then 4. Everything here is at 262 tracks; no NAS-scale run and no NAS slot. Time: start about 23:30; registered by about 00:30; WORK-DONE by about 02:00.

#### Why

The user has to decide whether `identify --shifted-windows` enters the product, off by default (decisions queue item 1). The option searches a second time with the 10 s windows shifted by 5 s and accepts a play that either set of windows makes confident. What it gains is measured (776 of 900 generated plays of 15 to 25 s against 636; no new file on 120 absent recordings; 0781). Two things it could cost are not:

1. **Wrong versions where records share material.** In 0148, on the first shared-material panel, the wrong answers of today's rule depend on where the windows fall: 168 over 10 offsets of the passage, 11 of them at offset 0. A window border that today keeps a remix's shared passage out of a third window is moved by the option. An outside adviser computed from 0148's saved rows, by accepting a result when it or its partner 5 s away was accepted, 182 instead of 168, with no passage newly wrong (`work/advice/astra-2026-12-19.md`, item 2 of "What I checked"). That is arithmetic on silence-led trials, not a run of the option.
2. **Stability.** 0285 found that a short play's hits and speed move far more than a long play's when unrelated files are added to or removed from the library. Today short plays near the rule fail on windows, so hits do not decide them; with the option more of them are decided near the threshold.

#### Steps

1. Reproduce 0148's count for today's rule on the first and second shared panels' development halves with the base's build (the offsets as 0148 made them; `scripts/analysis/span_offsets.py`, experiments 0142, 0146-0148). The validation halves stay unsearched. If the old renders are gone, make them again and show that today's rule gives 0148's numbers; explain any difference before going on.
2. Register, then run the same passages and offsets with the product's shifted windows (the harness's `--ladder-grid-shifted` path, which holds exactly what the product's merge adds). Count wrong answers per passage and offset, as recording-file pairs and as passages newly wrong at any offset, in both directions, and name them. Compare with the adviser's 182. State beforehand what counts as "no worse than today's rule over a uniform start" (the count over all 10 offsets is the measure a user meets, since a mix does not start on a border) and what counts as worse.
3. The same for true plays on the panels' queries that hold the played recording, so that the gain and the cost are read on one material.
4. Stability: 0285's perturbation panel (`scripts/analysis/perturbation.py`, the notes "Session 81") on plays of 10 to 25 s with and without the option: how often a confident answer changes when unrelated files are added or removed, for today's rule and for the option. A confident answer that flips is the event; report it per play and per perturbation.
5. The outcome for item 1, in a few lines the user can decide from: what the option finds, what it costs in wrong versions on shared material, whether it is stable, and your recommendation (merge opt-in; merge with a named caveat in its help text; not yet). Update ADR 0027's "What was measured" and "What is missing". Change no default and no threshold.

The reviewer should look for: offsets made differently from 0148's without saying so, wrong answers counted per query in one place and per pair in another, the option's detections added to the first grid's instead of merged as the product merges them, and a recommendation that the numbers do not carry.

Your final message: the reproduction, the table of wrong answers and true plays by offset with and without the option, the stability counts, and the recommendation.

## State at the start (23:24)

- Worktree `/home/razorjack/.t3/worktrees/gunfinger/s142-shifted-windows-sa-733d9a794d6770af`,
  branch `s142-shifted-windows-safety` at `ce14e84e` (`base-2026-12-19`),
  `git status` clean.
- Frozen snapshot: `docs/pair-verdicts.txt` `100bc83d...`,
  `docs/same-titles.txt` `b5e49fe1...`, NAS clusters
  `work/reports/library-nas-dnb-peaks/duplicate-clusters.json`
  `4c2c8d4f...` (checked 23:28).
- The NAS share is mounted over the cable (`ss -tn`: local address
  192.168.88.250, 23:26).
- Session 29's material is gone: it ran on the Mac (`work/s29/`, the
  variant worktree `s29-span` and its commit `583bfe3` are not on this
  machine). What remains is `span_offsets.py`, 0148's text and its
  committed data (`docs/experiments/data/0148-...json`: per rule, wrong
  answers by offset and index, and each passage's offsets).

## Decisions

- **(23:35) The index: 262 tracks and the other library's 109 files.**
  0146-0148 searched "corpus plus NAS store at 40,126 records" on the
  Mac. This session's file allows no NAS-scale run, so the shared
  queries run at 262 tracks with `--other-peaks-dir work/s85/stores/other`
  (the NAS store's records of the 109 files the panels name; sessions
  91, 94, 104, 134 used the same index). Two differences follow and are
  to be explained in the reproduction: the strangers of the NAS
  collection are absent, and an index "source left out" exists only for
  scenarios whose played recording has another file among these 371
  records, so the index counts can differ from 0148's 1,120 and 760
  results.
- **(23:35) The offsets, rebuilt from 0146's description.** A new opt-in
  `shared --silence-offsets` makes each scenario's only queries its
  `alone` cuts (10, 20 and 30 s, no longer than the passage) after 0, 1,
  ..., 9 s of digital silence, named `<scenario>-silence-<o>s-alone-<L>s`
  and rendered as 0142 and 0146 describe: `render_samples` of the cut at
  native speed, zeros prepended, MP3 at 128 kbps (offset 0 is rendered
  the same way, with no zeros). Session 29's code is lost, so this is a
  reconstruction from the text; the reproduction tests it.
- **(23:35) The base's build.** The session's file says to use the base's
  build for every run. The runs need the two harness options this
  session adds (`--silence-offsets`; the shifted grid for `grid`), so
  every run uses this branch's build, whose core and product crates are
  the base's unchanged; the first grid's detections are checked against
  the base's harness where both can run (the grid's reports of session
  81 and the shared reproduction).
- **(23:35) Stability on `grid` seed 2026.** 0285's panel is `grid` seed
  2026 at 262 tracks: base, `added` (`--other-peaks-dir` the NAS peak
  store, `--other-sample 400`) and `removed` (`--other-sample 300`),
  each compared with its base (added with base, removed with added). It
  reads the NAS peak store on the local disk, not the share, and indexes
  at most 662 records: not a NAS-scale run. `grid` gets
  `--ladder-second-grid PATH --ladder-grid-shifted` through the search
  every `mixes` and `grid` render takes (`mixes::search_rendered`), a
  call that does nothing while the option is off.

- **(23:50) Reproduction (0830).** 1,120 + 760 results and 112 + 76
  passages as 0148; today's rule 169 wrong (0148: 168) and 388 + 286
  right (388 + 287), each difference one detection within 35 hits of the
  threshold. 169 is today's count from here on.
- **(23:50) Review 1** (Codex `gpt-6.2-sol`, high): taken. An identity
  change now includes a played file answered by a wrong one; blend
  partner detections are counted apart and fail N2 when newly named; the
  recommendation covers an added pair of role `other` (not yet); the
  scorer stops on duplicated or incomplete runs; the grid's search builds
  no label while the option is off. Not taken: rounded cut names could
  collide for a passage just over 20 or 30 s (none of the panels' cuts
  does, 46 + 29 distinct names).

- **(00:05) Threads.** The orchestrating thread lifted the limit: up to 8
  threads from 00:05, end time unchanged. The grid's runs start at once
  with 6 jobs beside the shared queue's 2.

- **(00:55) Results and outcome.** 0832 (179 against 169; bars hold),
  0833 (no flip), 0834 (merge opt-in, by 0831's rule). Experiment
  numbers became 0830-0834 (the outcome is 0834, not 0835).

## Plan (times indicative)

| Step | What | Until |
|---|---|---|
| 0 | reading, this brief, the checklist | 23:45 |
| 1a | harness: `shared --silence-offsets`, `grid` with the shifted grid; tests; build (2 jobs) | 00:20 |
| 1b | reproduction: both panels, first grid only, `span_offsets.py`; 0830 | 00:45 |
| 2a | scorer `scripts/analysis/shifted_safety.py` with tests; registration 0831; review (Codex `gpt-6.2-sol`, high); fixes; commit | 01:15 |
| 2b | registered runs (4 jobs): both panels at each index with the shifted grid; the grid's three runs with it | 01:45 |
| 3 | scoring; experiments 0832-0835; ADR 0027; decisions queue item 1 | 02:15 |
| 4 | numbers review; notes, status, roadmap, CLAUDE.md; checks; WORK-DONE | 02:40 |

If time runs short, step 4 (stability) shrinks to the `added` comparison
alone.

## Running now

Nothing. The registered runs, the scoring, the regression (identical
apart from timing) and both reviews are done; see the session notes,
"Session 142".
