# Session 96 brief: the invariant engine's version 1, and what sets its bar at NAS scale

Written on 2026-12-06, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. This file, and `docs/session-96-checklist.md` (progress).
3. ADR 0026; the roadmap's "The invariant engine" and active queue item
   12; the design note `docs/research/2026-12-05-invariant-engine-design.md`;
   experiments 0304, 0330-0335, 0340-0345, 0362, 0381; the notes
   "Session 92" (its open questions), "Session 93" and "Session 95".
4. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

Start session 96 of Gunfinger: the invariant engine's version 1, and a registered account of what sets its bar at the NAS collection's size. It is the first session of an overnight run of the invariant-engine work (ADR 0026).

Where the work stands (roadmap, "The invariant engine"; notes "Session 93" to "Session 95"): version 0 answers like the ladder at 262 tracks and at NAS scale, but at NAS scale its weakest right answer holds barely more hits than the strongest other detection (47 against 43 on sweep seed 2026; 0.40 and 0.65 times on seeds 2031 and 2032; the ladder 7.0, 2.28 and 2.72). Sessions 92, 94 and 95 each noted that the detections at the top are related recordings (a VIP, a remix, the same producer's track), and that tying the pitch to the speed removes four in five chance detections but not those. Nobody has measured the two apart under a definition fixed in advance. Session 93 recommended `query-dense` as version 1 (0344); it is still an opt-in value. A second pass over the event points failed its registration twice (sessions 94 and 95) and is out of the tree; this session does not bring it back.

You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.

The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Another session (97, a public-dataset evaluation) runs at the same time in its own git worktree and uses the processor too: your timings are indicative only, so say so wherever you print one, and run no cost experiment. Leave alone its worktree, its branch `s97-unmixdb`, `work/s97/`, `work/datasets/` and every tmux session whose name starts with `s97-`.

Time box: started about 00:55 on 2026-12-06. Aim to finish everything by about 04:05. The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress. Start long runs early and write while they run.

Environment (check each; session 95's handoff has the commands):
- Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
- Master at `08e1c9f`, clean; build `work/bin/s95-final/`. Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 97 takes the same lock). `scripts/check.sh` takes 13 to 19 minutes on an idle machine, longer tonight.
- The invariant stores: `work/invariant/peaks-262/` and `work/invariant/peaks-nas/` (40,666 records), never rewritten; `query-dense` changes no event point, posting or index, so they serve version 1. A NAS-scale index builds in about 140 s; `invariant-nas` runs sweeps and scans at that size. Session 95's reports of all three engines on sweep seeds 2031 and 2032 at both sizes are under `work/s95/w`, its panels under `work/s95/panels/` (new panel files stay out of `docs/panels/`, because `regress --strict` digests that directory).
- tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s96-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
- The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
- Never read anything under `work/panako/`; leave `work/s90/` alone. Engine code comes from papers and our own code only (ADR 0026).

First:
1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0026, the roadmap's "The invariant engine", the design note, experiments 0304, 0330-0335, 0340-0345, 0362 and 0381, the notes "Session 92" (its open points), "Session 93" and "Session 95".
2. Write `docs/brief-96.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-96-checklist.md`; point CLAUDE.md's reading list at them. Commit. Experiments number 0390-0399.
3. The start regressions follow docs/session-rules.md (skipped when the start build is byte-identical to `s95-final`; record the digests).

Steps:

1. Housekeeping, three open points from the notes of session 92 ("Session 92", near "The duplicate" and the review's open findings on session 93's code): (a) `seconds` names its output directory from the current flags; (b) plain `event-survival` prints pooled sections for conditions that did not run; (c) `invariant-other-store` and `invariant-store --sources-from` are two routes to one thing with different checks: keep one mechanism with the stricter checks. Small fixes, each with a test where one fits.

2. Version 1. `query-dense` becomes the invariant engine's default profile (a query hashes every triplet it forms; the reference keeps its quota), with the rule its own calibration gave at 262 tracks (0343: confident at 50 hits in 3 windows; its possible tier as 0343 derived it). Version 0 stays selectable by name, because its results are the record's baseline; the constants, `docs/calibration.md`, the design note (a "Version 1" section: what changed and why, by which experiment) and `AGENTS.md` say which is which. Before the commit, with the option off and on as it applies: the default now reproduces 0343's `query-dense` row exactly (5,000 right, 0 wrong, 147 related; run `scripts/invariant-protocol.sh` or the parts of it that give those counts), and version 0 selected by name reproduces its own reports byte for byte apart from timings. The ladder engine and the product do not change. Review before the commit (below), together with step 1.

3. What sets the bar at NAS scale: a registration, then the runs.
   a. Define, in the brief, before any run of this step, three classes of detection of a recording other than the one played, by rules a program applies with no judgment: (i) credited (one cluster, a same-title credit: already counted right); (ii) related by record: the pair has an entry in `docs/pair-verdicts.txt` or in a shared panel, or the ladder itself holds at least a fixed number of hits on that pair for the same query at NAS scale (the ladder as an independent witness that audio is shared; fix the number from the reports already seen and say why); (iii) no known relation. The classes are bookkeeping, not verdicts: say so, and list every class (ii) pair by name for the user to hear.
   b. On the data already seen (sweep seeds 2026, 2031 and 2032 at NAS scale; the three development mixes' scans at NAS scale), for the ladder, version 0 and version 1: the weakest right answer; the strongest detection of class (ii) and of class (iii); both margins; how the strongest class (iii) detection per query is distributed (the null), with the held-out queries apart. Then derive version 1's rule at NAS scale by 0304's procedure against class (iii) only, and say what that rule does to class (ii).
   c. Register, before any fresh run, what must hold on two fresh sweep seeds at NAS scale (2033 and 2034; render them in your scratch directory, panels under `work/s96/panels/`) under the rule from (b), with numbers. At least: no confident detection of class (iii); at least as many right answers as version 0 under its rule on the same queries, and none of its lost; every confident class (ii) detection named, beside the ladder's hits on the same pair. Then run both seeds once, with the ladder and version 0 on the same queries, and report by the registration. Do not adjust the rule or the classes after the fresh runs.
   d. The outcome. If the bars hold, the NAS-scale rule is recorded in `docs/calibration.md` as version 1's rule at that size, with its evidence; no product default changes. If one fails, report the failure with names and numbers; version 1 stays the default profile with its 262-track rule, and the NAS-scale rule stays open.

4. Why the bar is where it is (an analysis, no bar): the hash's specificity at NAS scale, beside the ladder's. For the invariant index: how many of the 2^25 hash values are used, how full the buckets are (the distribution of postings per hash value, and the share of all postings in the fullest 1% and 10%), the entropy of the hash over the collection's postings in bits, and from the postings a query-second reads, the chance hits one (asset, window) pair should expect; compare that expectation with the measured null of step 3. For the ladder: the same numbers for its pair hash, from its saved NAS index or store, read only. One experiment, with a table: bits per hash on paper, bits in effect, postings read per query-second, expected and measured chance hits. Say what the numbers imply for the candidates in the design note (a wider hash, finer frequency, a stricter first filter).

5. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on.

6. Documents and wrap-up: the roadmap's "The invariant engine" item and active queue item 12; `AGENTS.md`'s module map; a "Session 96" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. Final checks: `scripts/check.sh` green; both `regress --strict` runs identical with the final build (`work/bin/s96-final/`), each under the `flock`; `docs/pair-verdicts.txt` and the stores unchanged; `git status` clean. Commit. Your final message: what changed in the tree, each bar with its number and whether it held, the table of step 4, every class (ii) pair by name, and what you would do next.

The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-96.md` and the notes it points to; never open anything under `corpus/` or `work/panako/`; look for defects, for any path by which the ladder's or version 0's output could change, for ways the classes or the rule could have been shaped by the fresh seeds, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.

Rules for this session:
- `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
- No push. Commit on master with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
- The ladder engine's behaviour does not change. Version 0's fingerprint, first pass and rule stay reproducible by name.
- No new crates, no SIMD, no `unsafe`.
- Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s96-`.
- The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched. Name every development set explicitly.
- Agents never write verdicts or listening answers; manifests and committed panels do not change.
- Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
- Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
- Scratch data goes under `work/s96/`; delete renders and builds you no longer need.
- Commit after each step that changes tracked files.

## The state at the start

- Master at `08e1c9f`, clean apart from the untracked log the standing
  rules name. Build `work/bin/s95-final/` (the code of `d633ca9`).
  Baselines `session-78-linux` and `session-78-linux-nas`.
- The invariant engine's default is version 0 (`Profile::VERSION_0`,
  `INVARIANT_RULE`: 40 hits in 3 windows, possible 35). `query-dense`
  and `neighbours-band` are opt-in values of `--invariant-variant`.
- `invariant-nas` refuses `--invariant-variant` and `--invariant-rule`
  (`commands.rs`, `check_global_options`), and its index, census and
  cost runs use `invariant::PROFILE` (version 0) directly; the sweep's and
  scans' queries go through `variant::profile()`. So no variant has
  run at NAS scale yet, and version 1 needs `invariant-nas` to take the
  profile before step 3 can run.
- Data already seen at NAS scale: version 0's sweep of seed 2026 and
  three scans (`work/s92/w`), its sweeps of seeds 2031 and 2032
  (`work/s95/w`); the ladder's sweep of seed 2026 and three scans
  (`work/baselines/session-78-linux-nas/`), its sweeps of 2031 and 2032
  (`work/s95/w/reports/library-nas-dnb-peaks/`). The ladder's saved NAS
  index: `work/indexes/library-nas-dnb-peaks.index` (read only).
- Machine: session 97 runs beside this one; every time printed in this
  session is indicative only.

## Plan with times (soft end 04:05)

| Time | Work |
|---|---|
| 00:50-01:05 | Reading, this brief, checklist, `CLAUDE.md`; commit. Start build of master and compare with `s95-final` |
| 01:05-01:45 | Code of steps 1, 2 and the measurements step 4 needs (one review for all): `invariant-nas` takes the profile; version 1 the default; version 0 by `--invariant-variant v0`; the hash-value statistics for both engines |
| 01:45-02:45 | Review (Codex) in the background; meanwhile the reproduction checks (the protocol for the default, version 0 by name on the 262-track sweep and scans and at NAS scale), and step 3a's classes written from the data already seen |
| 02:45 | Fixes, commit of steps 1, 2 and 4's code |
| 02:45-03:10 | Step 3b: version 1 at NAS scale on seeds 2026, 2031, 2032 and the three scans; the table, the rule; 3c's registration committed |
| 03:10-03:35 | Step 3c: render seeds 2033 and 2034; the ladder, version 0 and version 1 at NAS scale on them |
| 03:35-04:05 | Step 4's runs and experiment; documents; final checks (`check.sh`, both `regress --strict`) started early, at about 03:30 |

If time runs short, cut in this order: step 4's ladder half (record it as
not measured), then one of the two fresh seeds (record it), never the
final checks.

## Decisions

- **D1 (00:55): start regressions skipped.** The start build (master
  `08e1c9f`, toolchain 1.98.0) is byte-identical to `s95-final`:
  `gunfinger` `a67c1f642c11eb09...`, `gunfinger-eval`
  `aba922d575a86bff...`. Store listings and `docs/pair-verdicts.txt`
  digested at the start in `work/s96/digests-start.txt` (compared again
  at the end).

- **D2 (01:00): step 1's three fixes.** (a) `seconds --engine invariant`
  refuses a report that does not lie in the directory these options make
  `mixes` write to (`Harness::reports()`), since the saved mixes report
  records neither its profile nor its rule and `seconds` levels its
  detections under the current rule; a check, not a rename, so that no
  score is written under another profile's name (test
  `a_report_is_read_only_from_the_directory_these_options_write`). (b)
  `event-survival` pools and prints only the kinds of playback that ran
  (`survival::pooled_kinds`, tested). (c) `invariant-other-store` and
  `in_place::build_other_store` leave the tree; `invariant-store
  --sources-from` with `--invariant-peaks-dir` naming the destination is
  the one route (it refuses a destination inside the ladder's store or the
  library, refuses a store holding ladder records, and re-checks each file
  after decoding). The existing `work/s91/invariant-other` keeps serving
  the protocol's shared runs: its records are the same format and
  identifier.
- **D3 (01:00): how version 1 becomes the default.** Core:
  `hash::Design::VERSION_1` (version 0 with `query_quota: false`),
  `invariant::Profile::VERSION_1`, `confidence::INVARIANT_RULE` now 50
  hits in 3 windows, possible 45 (0343), and version 0's rule kept as
  `INVARIANT_RULE_VERSION_0` (40, 35). `invariant::design(&Design)`
  replaces `hash::design()`; its text for version 0 is unchanged, and for
  version 1 it is the text `query-dense`'s reports carried. Harness:
  `variant::profile()` defaults to version 1; `--invariant-variant v0`
  names version 0. The names of brief 93 still change version 0's design
  (so `query-dense` alone is version 1's design, `neighbours-band` is
  version 0 with neighbours). A named design other than version 1's is
  measured under version 0's rule unless `--invariant-rule` is given, so
  every command line of sessions 89-95 that named a variant or `v0`
  without a rule keeps its rule; the one command line whose meaning
  changes is `--invariant-variant query-dense` without a rule (rule 40
  before, 50 now). The plain `event-survival` keeps measuring version 0's
  hashes (a front-end measurement since 0299; conservative). The ladder
  engine and the product's code paths do not change; the product binary
  changes only because the core's invariant constants did.
- **D4 (01:00): `invariant-nas` takes the profile.** It used to refuse
  `--invariant-variant` and `--invariant-rule`. Now it takes both: reports
  go to `engine-invariant/[variant-NAMES/]library-NAME/` (as
  `Harness::reports()` orders them), and its census and cost runs hash the
  query with the chosen profile (they used version 0's directly; the sweep
  and scans already did). The index is built from the records as before
  (the reference side is the same for every design).
- **D5 (01:00): step 4's measurement is code, reviewed with steps 1-2.**
  `invariant-nas specificity [--ladder-index FILE]`
  (`invariant::specificity`): values of the 25-bit triplet hash used
  (a bucket's run of one ratio is one value), postings per value, the
  share in the fullest 1% and 10% of used values, Shannon and collision
  entropy, and the expected postings of an exact lookup (`sum n^2 / N`);
  with `--ladder-index`, the same for the ladder's 21-bit pair hash from
  its saved index, loaded read-only with `saved::load(path,
  &saved::provenance(path))`. A separate report (`hash-specificity.json`)
  so that `index-stats.json` does not change.
- **D6 (01:04): reproduction checks started before the review** (they
  do not feed back into the code): the protocol for the default
  (`scripts/invariant-protocol.sh v1 work/s96/p-v1 work/bin/s96-a 16`,
  which now takes `v1` for the default and passes `--invariant-variant v0`
  for `v0`), and version 0 by name (`work/s96/v0-check.sh`: the
  262-track sweep of seed 2026 and three scans, and the NAS sweep of seed
  2031 against session 95's report). If a review fix changes any output
  path, they run again.

- **D7 (01:12): the review of steps 1, 2 and 4's code** (Codex
  `gpt-6.2-sol`, high reasoning effort, read-only), eight findings:
  1. `invariant-nas` with a design of neighbouring lookups and
  `--set-aside-fullest` reached the core's assertion: now refused before
  the index is built. 2. `seconds` could level an old version 0 mixes
  report (in `reports/engine-invariant/`, now version 1's place) or one
  made under another `--invariant-rule` under the current rule, and the
  ladder's `seconds` read invariant reports: the directory check is
  replaced by a record, `mixes --engine invariant` now writes the profile
  and rule it was made under (`invariant`: `variant::Made`), `seconds
  --engine invariant` scores only a report whose record equals its own
  options' (a report from before session 96 is refused), and the ladder's
  `seconds` refuses an invariant report. Version 0's mixes reports
  therefore gain this one field; their detections and scores are
  unchanged. 3. `calibrate` reads every sweep report in its directory:
  step 3 derives nothing with `calibrate`; `work/s96/classes.py` takes
  its inputs by name, and the fresh seeds' reports go to a directory of
  their own (`work/s96/fresh`). 4. The protocol labelled a run of an old
  build `v1`: the script now checks the calibration sweep's recorded
  profile against PROFILE (`invariant_protocol.py --check-profile`), and
  the table checks both columns. 5. The specificity report now names the
  ladder's index file and both indexes' asset counts, and lists the
  collection's files without an invariant record. 6. The empty mean is 0,
  and the quantiles take the nearest rank (documented, tested). 7.
  `invariant-stats --invariant-variant v0` adds the postings a query
  lookup reads, as it did before this session: kept (it is the named
  variant's measure). 8. Two misplaced doc comments and the design note's
  claim about `event-survival`: fixed.
- **D8 (01:13): the reproduction checks.** The protocol for the default
  ran on `s96-a` (the code before the review's fixes, which change no
  detection, posting or rule). Version 0 by name on `s96-a`: the
  262-track sweep of seed 2026 and the Stakka and Nocny scans equal session
  95's final reports (`work/s95/final`), the 2003 scan equals session 93's
  (`work/s93/p-v0`), and the NAS sweep of seed 2031 equals session 95's
  (`work/s95/w`), each apart from timings (`work/s96/same.py`). With
  `s96-b` (after the fixes): `work/s96/b-check.sh`.

- **D9 (01:17): two slips and an order.** The protocol stopped after
  key lock because `scripts/invariant-protocol.sh` was edited (the
  profile check of D7) while `sh` read it, as in brief 93's D8; it was
  started again on the same build, the finished steps skipped. Its nine
  finished reports already equal session 93's `query-dense` reports
  (`work/s93/p-query-dense`) apart from timings. Step 3b's runs of
  version 1 at NAS scale (`work/s96/nas-v1.sh`, build `s96-b`, the code to
  be committed) start before the commit, while the protocol finishes:
  they derive the rule and score nothing against a registration, and they
  run again if the protocol's remaining reports call for a fix.

- **D10 (02:12): the outcome by 3d.** On seeds 2033 and 2034, run once
  with build `s96-b` (`work/s96/registration.txt`): R1 held (no confident
  class iii on either seed, at 67 or at 50); R2 failed on seed 2034
  (version 1 538 against version 0's 539: Bad Company - The Fear at -8%,
  62 hits in 3 windows, below 67); R3: every confident class (ii)
  detection is The Nine's Evol Intent VIP on The Nine's queries (9 and 7;
  the ladder 246-314 and 168-237 on the same queries). So, as fixed in
  advance, version 1 stays the default under its 262-track rule, the
  NAS-scale rule stays open, and `docs/calibration.md` records the failure
  rather than a rule (experiment 0393). Nothing was changed after the
  runs.
- **D11 (02:13): experiment numbers.** 0392 is the hash's specificity
  (step 4; its data was gathered at 01:36, before the fresh runs) and
  0393 the fresh seeds' outcome, so that each experiment was written
  before the next one's runs began.

- **D12 (02:20): the numbers check** (Codex `gpt-6.2-sol`, high
  reasoning effort, read-only) of 0390-0393, the notes and the status
  entry against the reports. It reproduced the headline results (5,000,
  0, 147; R1 holds, R2 fails by one query; the chronology of the classes
  and the registration before the runs). Corrections, all taken: 0390's
  identity excludes the four first calibration reports (run under 50, 45
  where session 93 ran them under 40, 35; one flag differs); class (iii)
  reaches about the weakest right answers (version 0 seed 2031: 66
  against 64), not below them, and on the fresh seeds one reached 41
  hits in 3 windows; 0391's 3-window figures (28 in exactly 3, 35 and 37
  in 4, Nocny), the same Bullet Time pair's other queries (67, 64) and
  twice 77 (154); 0392's census comparison restated (the census mean
  shares its total with the expectation, so it shows only that 99.5% of
  all pairs have a hit; the pass rates are among pairs with hits), its
  rounded reads (247,500, 536,400) and the ladder's figures labelled
  estimates, not bounds; 0393's asset count (40,555) and the weakest
  confident answers (77, 71; 62 is the lost detection); the notes'
  ladder figures are the strongest on the pair in any query; the fresh
  runs' times; these two headings' times (the commits' times).

## Step 3a: the classes, fixed before any run of step 3 (committed 01:07)

Written before any run of step 3: version 1 has not run at NAS scale,
and sweep seeds 2033 and 2034 have not been drawn, rendered or searched.
The only data read to fix them are the ladder's NAS-scale sweeps of
seeds 2026, 2031 and 2032 (`work/baselines/session-78-linux-nas/`,
`work/s95/w/reports/library-nas-dnb-peaks/`), for the number N below.

**The classes are bookkeeping, not verdicts.** They sort detections by
what is on record about the pair; none says whether two recordings share
audio, which only listening settles.

A detection is *of another recording* when it is not right by the
report's own scoring:
- in a sweep: a detection of an indexed query with neither `correct`
  (the played file's cluster) nor `same_title` (ADR 0022), and every
  detection of a held-out query;
- in a scan: a detection among the scorer's wrong identifications and
  false candidates whose file lies in the cluster of no file credited to
  a referenced track of that mix (so the played recording found at
  another time is not counted).

Clusters are the NAS clusters (`work/reports/library-nas-dnb-peaks/duplicate-clusters.json`);
a file in no cluster is its own. The *pair* of a detection is the played
file's cluster and the detected file's cluster (in a scan, the detected
file and the tracks of the mix: the pair is recorded if it is recorded
with any referenced track's credited file).

- **Class (i), credited**: right by the report (one cluster, or a
  same-title credit). Already counted as right; not a detection of
  another recording.
- **Class (ii), related by record**: of another recording, and either
  (a) `docs/pair-verdicts.txt` holds a line (either verdict) for a file
  of one cluster and a file of the other; or (b) the two clusters hold
  files of two different recordings of one family of a shared panel
  (`docs/panels/shared-material-seed-2026.json`,
  `shared-material-2-seed-2026.json`: the families' recording lists only,
  no detections of any half); or (c), for the invariant engine's
  detections only, the ladder at NAS scale holds at least **N = 60 hits**
  on a detection of a file of the detected cluster for the same query (a
  sweep: the same file, start and speed; a scan: the same mix, with a
  time span that overlaps the invariant detection's).
- **Class (iii), no known relation**: of another recording and not class
  (ii).

For the ladder's own detections, clause (c) does not apply (the ladder
cannot witness itself): its class (ii) is (a) or (b) only.

**Why N = 60.** It is the ladder's possible tier (`MIN_POSSIBLE_HITS`,
ADR 0006), the level at which the ladder shows evidence at all, set at
262 tracks as about twice its strongest unrelated false candidate. In the
seen NAS-scale sweeps (2,160 queries), the ladder's strongest detection
of another recording without a record relation (a or b) has a median of
9-10 hits per query and a 99th percentile of 39-66; it reaches 40 hits on
53 queries, 60 on 16, 100 on 1 and 200 on none. So 60 lies in the top 1%
of what the ladder finds on a query without a recorded relation, where
chance alone rarely reaches. The conservative direction is a higher N
(more detections stay in class iii, so the rule derived against class iii
can only be higher); 200 (the ladder's confident rule) would leave clause
(c) nearly empty, and 40 would admit a twentieth of chance's top. 60 is
the ladder's own documented threshold, not one tuned to these data.

**Measures for 3b and 3c**, per engine and run: the weakest right
answer (per indexed query its strongest right detection, the weakest over
queries with one; misses counted apart); the strongest class (ii) and
class (iii) detections (hits, windows, names); the margins weakest right
over each; the null: per query, the strongest class (iii) detection
(0 if none), its distribution (median, 90th and 99th percentiles,
largest), indexed and held-out queries apart.

**Version 1's rule at NAS scale (3b)**, by 0304's procedure against class
(iii) only, from version 1's runs on the seen data (sweeps 2026, 2031,
2032 and the three development scans at NAS scale): confident at twice the
strongest class (iii) detection (whatever its windows), rounded up to a
multiple of 5, in 3 windows; if that reaches the weakest right answer,
the geometric mean of the two, rounded, and the collision noted
(`scripts/analysis/invariant_protocol.py`'s rule); possible tier 5 hits
below. Then what it does to class (ii): which class (ii) detections it
makes confident. The script is `work/s96/classes.py`.

## Step 3b's rule and step 3c's registration (committed 01:38), before any fresh run

Sweep seeds 2033 and 2034 have not been drawn, rendered or searched.
Version 1's runs on the seen data (`work/s96/nas`, build `s96-b`; table
`work/s96/seen-table.txt` from `work/s96/classes.py table
work/s96/seen.json`) give, against class (iii) only by 0304's procedure:
strongest class (iii) detection **77 hits in 2 windows** (the query of
`extra/A-Bad_Company-The_Nine-dmz.mp3` at +3%, seed 2031, naming
`Bad Company - Bullet Time (Maldini VIP) [CUT]`, which the ladder holds
at 64 hits on the same file's query at 0% but below 60 on this one);
weakest right answer **58 hits** (Cause 4 Concern - Abduction at +8%,
seed 2026, as at 262 tracks). Twice 77 reaches 58, so the procedure takes
the geometric mean: **version 1's rule at NAS scale, as registered:
confident at 67 hits in 3 windows, possible from 62**
(`work/s96/nas-rule.txt`). On the seen data every class (iii) detection
of 44 hits or more has 2 windows (in 3 windows the strongest is 37, the
Nocny scan), so the 262-track rule (50) already admits none of them; the
procedure ignores windows and so sets the rule by a 2-window detection.

**The registration (R1-R3)**, for sweep seeds 2033 and 2034 at NAS scale
(each 720 queries, 540 indexed at nine speeds and 180 held out; panels
drawn by the ladder's 262-track sweep into `work/s96/panels/`; all three
engines on the same renders in `work/s96/fresh`, `work/s96/fresh.sh`),
version 1 under 67 hits in 3 windows, classes as fixed in step 3a:

- **R1.** No confident class (iii) detection on either seed (indexed or
  held-out queries): 0.
- **R2.** On each seed's indexed queries, version 1's confident right
  answers are at least version 0's under its rule (40 hits in 3 windows)
  on the same queries, and no indexed query that version 0 answers
  confidently right is left without a confident right answer by version
  1 (0 lost).
- **R3** (named, no number). Every confident class (ii) detection of
  version 1 on either seed, with its hits and windows, beside the
  ladder's hits on the same pair for the same query and version 0's.

Expected from the seen data, stated before the runs: R1 holds on all six
seen runs; R2 holds on seeds 2031 and 2032 but would fail on seed 2026,
where 67 loses 3 of version 0's answers (Subwave - Digital Symphony at
-8%, 2 windows; Cause 4 Concern - Synergy at +8%, 64 hits; Cause 4
Concern - Abduction at +8%, 58 hits); the rule sits above the weakest
right answers, so R2 is at risk on fresh seeds. Reported beside the
registration, not registered: the same counts under the 262-track rule
(50), the margins and the null as in 3b, and the ladder's and version 0's
confident detections of another recording.

**The outcome (3d)**, fixed now: if R1 and R2 hold on both seeds, 67 in
3 windows is recorded in `docs/calibration.md` as version 1's rule at the
NAS collection's size, with this evidence; no default changes. If either
fails, the failure is reported with names and numbers, version 1 stays
the default profile under its 262-track rule, and the NAS-scale rule stays
open. The rule and the classes do not change after the fresh runs.

## Running now

Nothing: every run of the session has ended (its tmux sessions exited on
their own).
