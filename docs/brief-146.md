# Brief for session 146: what each part of the ladder buys, measured by taking it away

Session 146 runs on the night of 2026-12-19 to 20, unattended, on the
Linux machine, beside other sessions of that night. The rules shared by
that night's sessions are in `work/night-2026-12-19/common.md` (main
checkout, not tracked); they bind this session where the file below
does not differ. The session's own file follows verbatim.

## The session's file

### Session 146 (publication): what each part of the ladder buys, measured by taking it away

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then CLAUDE.md's item 18 (the literature notes: what earlier work measured and what it left open), the ADRs on the speed ladder, key lock, the second pass, the confidence rule and `--under`, the roadmap's item lines for them, and session 109's notes on the query ledger (recordings never used as queries).

- NN is 146. Branch `s146-ladder-ablation`, made from `night-2026-12-19`. Experiments 0890-0899. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
- Yours: scripts in `scripts/analysis/` with tests, and harness flags in `crates/gunfinger-eval` only where an arm cannot be expressed with existing options (sessions 144 and 148 work in the core and product crates tonight: do not edit them).
- CPU: 6 threads until the orchestrating thread says more (session 137's panel holds 22 until about 03:30), so do the design, the code and the renders first and start the NAS-scale arms after 03:30; NAS slots: up to two. Time: registered within 90 minutes; WORK-DONE within 4.5 hours and by 06:45 at the latest.

#### Why

The product's ladder engine is a known method (pairs of spectral peaks, after Wang 2003) with parts added for DJ mixes over 130 sessions: a ladder of 41 speeds, the same ladder with key lock, a second pass, a confidence rule (240 hits in 3 windows of 10 s), set-aside of over-common hashes, the search under a confident play (`--under`), and tonight's second grid. Each was adopted on development material against the full system of its day. A reader of a publication asks a different question: with the final system in hand, how much does each part contribute, on recordings none of them was tuned on, and at what cost? No single experiment answers that; the answers are spread over experiments with different materials and baselines, and some parts were never measured against the final system.

#### Steps

1. **The arms.** List the parts that can be switched off or replaced with existing options, and those that need a flag. At least: no speed search (one rung at the original speed); the turntable ladder without key lock; both ladders (the default); the default without the second pass; the default with hits alone as the rule (a threshold chosen on development material to name the same number of related versions, since a looser rule must not be credited with recall bought by wrong names: use session 138's method, `scripts/analysis/risk_curves.py`); the default plus the second grid; the default with windows counted every 5 s on one search (session 137's V3 at 200, by replay of saved evidence); the default plus `--under` where the material has plays under plays. For each arm the exact command.
2. **The material**, registered before any arm runs: recordings the ledger shows were never used as queries, at NAS scale, enough for intervals a table can carry (a few hundred present recordings, absent ones, and ones with related versions in the collection, as session 109 and 135 drew them); conditions that exercise each part: speed from 0 to +-8% on the turntable and with key lock, a pitch ride, plays of 15, 30 and 60 s, noise and an equaliser, a blend. Extend the ledger with what you use. Say how many queries per cell and why that suffices.
3. **Run** all arms on the same queries (save per-query evidence so arms that differ only in the rule are replayed, not searched again, where the harness allows: session 137's `--ladder-evidence` and `scripts/analysis/window_rules.py` are in your base, from its registration commit `fa91108f`). Record CPU seconds per query minute for each arm on one alternating series.
4. **The table**: per arm and condition, recall with paired intervals against the default (bootstrap over recordings), related versions named, other wrong names, cost. Then per part, one line a paper can print: what is lost without it, where, and what it costs. Parts that buy nothing measurable on this material are a result: say so and say what material would show them (for example key lock buys nothing where nothing is key-locked).
5. Compare with what the adopting experiments claimed for each part; where today's number differs, explain (other material, other baseline) or say it is unexplained.

The reviewer should look for: arms compared at different rates of wrong names without saying so, a part switched off in a way that also disables another, recordings that the ledger shows were used before, cells too small for the claim made on them, and costs taken under different loads.

Your final message: the table per part (what it buys, where, at what cost), the differences from the adopting experiments, and what a publication can state from it.

## State at the start (01:35)

Branch `s146-ladder-ablation` from `night-2026-12-19` at `e64e1ced`.
Session 137 holds 22 threads until about 03:30; this session has 6
threads and up to two NAS slots. The NAS share's connection used the
cable (local address 192.168.88.250) at 01:48.

## Plan (times indicative)

1. 01:35-02:45: the arms and their commands; two harness options
   (`--ladder original`, `--first-pass-only`); the ledger extended; the
   draw; a timed pilot on seen recordings; the calibration search of the
   shared panels' development halves with `--first-pass-only`;
   `scripts/analysis/ladder_ablation.py` with tests; review 1.
2. 02:45-03:05: registration 0890, committed before any scored query is
   searched; renders of the registered panels (6 threads).
3. 03:30-05:15: the arms on block 1, then block 2 if threads allow; the
   alternating timing series.
4. 05:15-06:15: scores, experiments 0891 and up, numbers review,
   documents, checks, WORK-DONE.

## Decisions

- **D1** (01:50, the arms). Searched: the default (with
  `--ladder-evidence`), `--ladder original` (new: the turntable rung at
  speed 1.000 alone), `--ladder turntable`, `--first-pass-only` (new: the
  default's first pass, set-aside of the fullest 1% of lists and links
  unchanged, no second pass; ADR 0021's second suppression belongs to
  the second pass and goes with it; detections judged on the first
  pass's scale, `Pass::Ladder`). `--single-pass` was not used for the
  second pass because it also removes the set-aside and the links.
  Replayed from the default's evidence (session 137's `window_rules`):
  hits alone (`T1`), the second grid (`L+S`), windows every 5 s (V3 at
  200). Thresholds of the two arms that change the rule's scale
  (`first-pass`, `hits-alone`) are matched to the default's count of
  related versions on the shared panels' development halves, as 0790
  matched its rules to the second grid's.
- **D2** (01:55, arms not run). No set-aside arm: `--set-aside-share`
  refuses 0, an option that empties the cut would be a third harness
  change, and a first pass over every list costs several times the
  default (0027, ADR 0008); the brief's minimum list does not name it.
  No `--under` arm: the harness's panel does not have it, and no play of
  this material lies under another indexed play (blend partners and
  surroundings are absent excerpts); 0273-0284 hold its material.
- **D3** (02:00, plays of 45 s, not 60 s). The harness's plays between
  passages reach 45 s (`MOST_AMID_TENTHS`); a change of the render code
  for 60 s is not worth its review tonight. Plays of 15, 30 and 45 s.
- **D4** (02:00, speeds). Damage conditions and plays at -3%, off the
  rungs, as 0712 and 0790; turntable and key lock at -8, -5, -1, +2 and
  +6% (on and off rungs). The harness has no speed 0 for its own-speed
  conditions; -1% is the nearest.
- **D5** (02:02, relatives). No cluster with an indexed relative is new
  to the ledger (as 0790 found): the relatives arm (40) is drawn from
  seen clusters by `short_plays.with_seen_relatives` and marked; it
  enters the cost column only. The present and absent arms are new to
  the extended ledger (checked: 0 of 180 and 0 of 120 exposed).
- **D6** (02:03, size). The pilot (seen, `s146-pilot-2469`, 132 queries,
  6 jobs on a machine loaded to 35 on 32 threads, indicative): 12.6,
  6.6, 3.5 and 0.3 CPU s per query for the default with evidence,
  first-pass, turntable and original. Three blocks of 60 present, 40
  absent and 12-14 relatives (1,404, 1,404 and 1,392 queries), about 90
  minutes each at 6 threads; block 1 first, blocks 2 and 3 only if
  threads are granted, decided on time alone.
- **D7** (02:05, primary). The second pass at an equal count of related
  versions, on all 18 present conditions (0890).
- **D8** (02:10, review 1). Review 1 (Codex `gpt-6.2-sol`, high) of the
  harness options, the scorer and the draft registration found: the
  calibration recursed into itself (fixed); the speed search was read
  against the default, which also counts key lock (now against
  `turntable`); 35 of the 40 relatives are related by measured passages
  only, which the frozen verdicts leave in group (d) (their detections
  are now counted beside group (c) as relatives by the draw); gains of
  the grid rules came without their wrong names per condition group
  (added; the registration says that V3 at 200 was matched to the
  second grid's 108, not the default's 105); per-query search seconds
  are elapsed time under load, and the harness's second grid is not the
  product's shared first pass (cost now from each run's CPU time, the
  second grid's product cost cited from 0812); an interval of [0, 0]
  over 60 recordings was read as no difference (the rule of three now
  bounds that reading); report checks took rule prefixes and an
  unchecked calibration file (exact rules, the first-pass report's
  detections must all be unfitted, the calibration's SHA-256 checked);
  no control at the original speed (a third file per block, `control@0`).
- **D9** (03:34, the pause). Every session was paused by the usage limit
  from about 02:05 to 03:30. The orchestrating thread gave 10 threads
  and two NAS slots, moved the end to 07:15, and asked for fewer
  conditions with enough queries per cell, keeping the arms without the
  speed search, key lock and the second pass and hits alone. The
  conditions were cut from 18 to 14 (turntable -1%, key lock -8% and
  -1%, the high-pass filter, the 45 s play dropped; plays up to 30 s;
  the left-out arms' conditions from 6 to 4) and the panels drawn again
  at the same seed before any search. The alternating timing series was
  dropped for the runs' own CPU time.
- **D10** (03:40, calibration). On the shared panels' development
  halves (419 queries), the default at 240 names 105 related versions;
  `hits-alone` matches at 241 (105) and `first-pass` at 178 (104)
  (`work/s146/calibration.json`, SHA-256 `1674aa60...`). Blocks 1 and 2
  run at once, 5 jobs each; block 3 only if both end before 05:45.
- **Running** (03:36): `work/s146/render.sh 8` (tmux `s146-render`),
  then `work/s146/queue.sh` starts `block.sh 1 5` and `block.sh 2 5`
  (tmux `s146-b1`, `s146-b2`); logs in `work/s146/logs/` (`queue.log`,
  one log per run), reports in `work/s146/runs/<arm>/`. Registered at
  `298cf571` (`work/s146/registered.txt`).
- **D11** (04:46, block 3 and the stray panel file). The default's runs
  took 51 and 60 minutes per block (the pilot's rate on a lighter load
  suggested about 35); blocks 1 and 2 end near 05:20, so block 3 cannot
  end before 05:45 and is not run, as registered (decided on time alone,
  no score read). From 03:36 to 04:45 the main checkout held another
  session's untracked `docs/panels/sweep-seed-1441.json`; this session
  ran no regression in that window and compares no report's provenance.
- **D12** (05:12). Block 1 was scored alone once to check that the
  scorer runs on real reports (`work/s146/score-b1-check.json`), after
  D11 and while block 2 ran; nothing was changed after it, and the
  registered score reads both blocks.
- **D13** (05:25, after the registered score). Two readings added to the
  scorer and labelled as added: group (d) files that are relatives by
  the draw of the recording heard around a play (the surroundings or a
  blend's partner), because hits alone's two extra pairs looked like
  them (they are); and a check that each play hits alone gains holds 241
  hits or more in 2 windows (all 69). The registered numbers do not
  change.
- **D14** (05:22, cost). The default ran only with the evidence of both
  grids, so its CPU time alone was not measured by the registered runs;
  an alternating series after them (not registered; `work/s146/timing.sh`,
  block 1's left-out file at 10 jobs, default, first-pass, turntable,
  then back) gives the default alone. The registered runs' CPU time is
  reported beside it; the two series ran under different loads and only
  ratios within one compare.
- **D15** (05:50, numbers review). The numbers review (Codex
  `gpt-6.2-sol`, high) of 0891-0893 reproduced the tables, intervals and
  timing arithmetic and asked for: the grid rows' counts in the right
  order; key lock's all-condition difference; wrong names per condition
  group beside the gains and with units; the bound that zero wrong names
  on 80 absent recordings leaves; the calibration's attained counts
  beside the publication statement; the timing's limits (one workload,
  elapsed against CPU in 0812); the indexed count (40,502); the D13
  check marked as added; and tighter historical comparisons. All
  applied. On D11: blocks 1 and 2 ended at 05:09 and 05:17; block 3 was
  dropped at 04:46 because it could not itself end by 05:45, a stricter
  reading than 0890's wording (both blocks ending before 05:45), taken
  before any score.
