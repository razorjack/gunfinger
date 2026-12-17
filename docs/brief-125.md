# Session 125 brief: the ladder's pooling across a break, on the real material we may search

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md` (first part, and
   "Register the ladder test in two parts").
3. This file and `docs/session-125-checklist.md` (progress).
4. Experiments 0660-0663 (session 124), 0581 and 0614.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 125: the ladder's pooling across a break, on the real material we may search

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 125. Branch `s125-ladder-pooling-real`. Fresh seeds 2250-2259 (probably unused). Experiments 0670-0679. Design-note section 35. Ledger `exposed-125.json`.
- Yours: `crates/gunfinger-eval/src/ladder_lines.rs`, `scripts/analysis/matched_pooling.py`, `scripts/analysis/breaks.py`, and the checks of `--ladder-lines` in `crates/gunfinger-eval/src/commands.rs`. `gunfinger-core` should not need a change.
- Time: start about 02:40; WORK-DONE by about 06:30.

#### Why

Pooling two locally aligned segments across one break gave the ladder 57 more answers of 400 on 30 s excerpts (0661-0663): all of them from cuts at 9-21 s, none from the 184 cuts near an excerpt's ends, because there one side is enough for the ladder alone. A real play usually lasts minutes, so a break matters only when no single side fills three windows. The user approved a registered test on real mixes. New mixes have no role yet (decisions queue item 6; the user will release some later, not tonight, and knows of no own mix with a remembered skip). So tonight measures two things on permitted, seen material: how often an opportunity for pooling occurs in real mixing, and which errors pooling adds there. It cannot measure the yield on unseen mixes; say so.

#### Steps

1. Write the ladder's first-pass lines for whole scans and for the shared panels' queries, as `--ladder-lines` does for the panel; detections with the option on and off are equal. Never cut a mix into separate 30 s queries: that removes the evidence by which the ladder already identifies long plays.
2. Make the pooled rule list every passing pair per file and occurrence; today `breaks.py`'s `pooled` returns the best pair per file over the whole input. Keep 0661's rule exactly (lines of 20, sides of 80, total 240, gap 5 s, slopes 0.004, jump 0.5-30 s, the shared window counted once, replayed time discounted, no pair inside a confident span of the same file). Show that it reproduces 0662 at file level.
3. Register, then run once, at NAS scale: the three development mixes intact, and each again with all of its referenced clusters left out together (other versions stay indexed), which is the null in real mixing; both shared panels' development halves with the played recording left out. Score with today's manifests and scoring; a manifest is never changed.
4. Count, per mix and per hour: all qualifying pairs; those outside a confident span of the file; those outside any known play of its cluster (the bound on new plays). Report the strongest weaker side and the strongest total that failed, per mix, empty sets included, so that the distance to the rule is known.
5. Bars: baseline detections identical; no play or file lost; no wrong or unresolved file occurrence added on any arm, counted per query and per recording-file pair in both directions.
6. Opportunity in long plays, from saved or generated data, no new role needed: on generated mixes (`mixes`, 262 tracks, a few seeds) cut each play once at a random place and once with a needle skip, and report how often the ladder loses the whole play without pooling, by the play's length. This gives the probability that a break costs a play of 30, 60, 120 and more seconds. If the harness cannot cut plays inside a mix cheaply, derive it from the ladder's confident chains: for each play, the share of cut places that leave neither side confident. State which one you did.
7. The outcome for decisions queue item 18: the expected number of plays gained per hour as a product of the measured parts and the unknown break rate, how many hours of new mixes a test needs to say anything, and a protocol for that test, ready to register when the user releases mixes (drawing the sets by seed, what the user hears, the bars). Recommend plainly whether the product code is worth it.

The reviewer should look for: detections changed by the trace, a pair counted as new although a known play covers it, the null given fewer chances than the claim, and seen material presented as a yield.

Your final message: the opportunity counts per hour, the errors by arm, the loss by play length, the recommendation and the protocol.

## The state at the start (02:45)

- Branch `s125-ladder-pooling-real` at `e278355` (master: sessions
  115-124 merged, the decisions and listening of 2026-12-17).
- `--ladder-lines` exists for `invariant-nas panel --ladder-index` only
  (session 124, `ladder_lines.rs`); `matched_pooling.py` scores
  session 124's panel with `breaks.pooled`, which keeps the furthest
  pair per file over the whole query.
- Session 124's saved ladder lines and reports of its registered panel
  are on disk (`work/s124/panel/`), so 0662 can be reproduced at file
  level; its renders were deleted.
- Session 118's untraced ladder scans of the three development mixes at
  NAS scale (build `s114-final`) are in `work/s118/nas/reports/`; each
  took under 2 minutes.

## The plan

| Time | Step |
|---|---|
| 02:45-03:40 | code: `--ladder-lines` for `scan` and `shared`; every passing pair per occurrence (`matched_pooling.py`); the cut renditions of generated mixes (step 6) |
| 03:40-04:00 | review (Codex `gpt-6.2-sol`, high); fixes; registration 0670 committed |
| 04:00-05:00 | the registered NAS runs (one at a time); generated mixes and their cuts at 262 tracks beside them |
| 05:00-05:45 | scoring; experiments 0671-0674 |
| 05:45-06:30 | numbers review; documents; WORK-DONE |

## Decisions

- D1. The trace for whole mixes and shared queries is
  `ladder_lines::search_audio`: with `--ladder-lines` it runs
  `search::trace_with` on the query's one channel with the run's jobs
  (the scan's 8; the shared queries' 1), the same `Search::samples` as
  the untraced search, so the detections are the same by construction;
  the check refuses a search over the gaps, the invariant engine and
  `shared --harmonic`, and a two-channel query fails the run at the end.
  One record per scan (labelled with the set) and per shared query and
  index (labelled `path | index`). The bar B1 still compares a traced
  and an untraced run of every search, in two work directories.
- D2. Step 2: `breaks.pairs_of` lists every eligible pair with its stage
  (the same pairs `pooled` walks; a segment that meets a confident span
  of the file is dropped first, which leaves the same pairs);
  `occurrences` groups a file's passing pairs by overlapping query span.
  The reproduction on session 124's saved panel names the same files on
  all 1,344 queries (`work/s125/reproduce-0662.json`).
- D3. "Known play of its cluster" is the conservative union of two
  things: a play of any file of the cluster on the same scan with a
  confident segment, over its whole span (review 1: a grouped play can
  bridge a gap), or a tracklist entry whose references' clusters hold
  the file, within the window the scan's scoring credits (`scoring.rs`,
  90 s either side). An occurrence counts toward the bound on new plays
  only outside both.
- D4. The null: the left-out arm removes the clusters of every manifest
  slot (`--leave-out-slots 1-N`), so every played recording is absent
  while other versions stay; the shared panels are run under all three
  of `shared`'s indexes and B3 applies to every one (more chances for an
  error than the registered played-left-out arm alone).
- D5. Step 6 cuts the plays in the decoded audio of generated mixes,
  because `mixes` cannot cut a play. Review 1 found that several breaks
  in one rendition move every later play's windows against the 10 s
  grid, so each break gets its own extract: from a multiple of 10 s at
  least 30 s before the play to 30 s after it, beside an intact extract
  of the same span (the play's phase kept). The break lies in the
  longest stretch where that play sounds alone (seed 2253), so the cut
  places are conditional on a solo stretch, and a cue jump in a short
  play is limited to what its stretch holds: both stated with the
  result. The WAVs are 16 kHz mono (the ladder analyses 8 kHz). Plays of
  60-120 s are not generated by either kind of mix (short 20-60 s, long
  120-360 s).
- D6. A 262-track pilot on `stakka-skynet-knowledge` (seen) tested the
  scorer on a whole mix before registration: traced and untraced agree,
  11 occurrences qualify, all inside the files' confident plays.

- D7. Review 1 (Codex `gpt-6.2-sol`, high, 02:45-02:58), all taken:
  B1 compares whole report records (scans with `--positions`, plays,
  shared results with render errors), B2 the scores; the primary groups
  and the null's check use the NAS cluster file the scans score and
  leave out by (the union of three cluster files joined clusters the
  scans keep apart); B3 counts every added occurrence, also of a file
  confident elsewhere in the query, and keeps unattributed occurrences
  apart; the scorer checks that the left-out arm removes every
  referenced cluster and that every planned shared query is searched
  under `everything` and `played left out` (`source left out` exists
  only where another rip is indexed); grouped plays count as known
  plays; step 6 uses one break per extract (D5), every whole number of
  beats that fits, and the shorter side as rendered; the registration
  pins the scripts outside the tree (D8) and says which pilots came
  before it. The pilot at 262 tracks was run again with `--positions`
  and both arms (seen).
- D8. The run scripts and the scoring configuration in
  `/home/razorjack/Projects/opensource/gunfinger/work/s125/`, frozen
  with the registration (SHA-256):

  ```
  3fb0f145b9929ffb026ed155f90b62a27550f4d9cadea722a6c4d24685ac339e  real.sh
  3e59b4ed7f293c72c57c1d68ac62c016b5aeba43ffb71c712741109fc6820ac0  cutsearch.sh
  8fee392627639b2b68be49fa7073c9cfa9f3bfd2857da345295a825abc4483fa  score.sh
  ff2cceaaaa8135405add61eedb435c866a8d3ae1580da04e9d5f539aea9a742e  run.sh
  b19a7c87b9692d3143e7553883f78f070ecc06c1e195085378c30d3ea2831964  real-config.json
  ```

- D9. A deviation from 0670. At about 8 query-index searches a minute
  (load average about 50), the traced and untraced shared runs of both
  panels would have ended near 07:35. At 04:08 I stopped `real.sh`'s
  queue to drop the untraced run of panel 1; stopping its shell closed
  the tmux pane and ended the traced run of panel 1 with it (35 minutes
  lost; its log is kept as `killed-t-shared-material-seed-2026-development.log`).
  `work/s125/real2.sh` started both traced shared runs again at 04:09,
  and the untraced shared runs are dropped. B1 therefore rests on the
  six scans (whole records) and on the construction (D1) for the shared
  panels, and says so; `matched_pooling.py real` takes a shared panel
  without its untraced run and reports it as not compared (commit after
  0670; the numbers review checks it), and `real-config.json` lost the
  shared `untraced` paths. Lesson for the queue scripts: stop a step by
  its own process, never the shell of a tmux pane.
## Running now

- 02:34-02:39: `work/s125/gen.sh` (tmux `s125-gen`): mixes of seeds 2250
  (24 short) and 2251 (6 long) rendered and searched; logs
  `work/s125/logs/gen-*.log`, exit 0.
- 02:50: `work/s125/gen2.sh` in tmux `s125-gen2`: 10 long mixes of seed
  2252 (log `work/s125/logs/gen-long2.log`).
- 02:45-02:57: review 1 (Codex `gpt-6.2-sol`, high) of the uncommitted diff,
  the run scripts and the registration draft.
- 02:58-03:02: fixes; the pilot at 262 tracks again (`work/s125/pilot.sh`,
  tmux `s125-pilot`, seen); `cut_plays.py cut --seed 2253` in tmux
  `s125-cut` (log `work/s125/logs/cut.log`, output `work/s125/cuts/all`).
- 03:03: 0670 committed (`1cd32db`); `work/s125/real.sh` in tmux
  `s125-real` (logs `work/s125/logs/{t,u}-*.log`, queue
  `work/s125/logs/queue.log`), build `s125-a`. Then `cutsearch.sh`
  (tmux `s125-cuts`) once the cut ends, and `score.sh`.
- 03:33: the six scans done (all `exit 0`); 03:47 the cut search done.
  04:09: `work/s125/real2.sh` in tmux `s125-real2` (D9): traced shared
  panels 1 then 2. 0671 and 0672 written from the scans and the cuts.
- 04:11-04:14: `final.sh` (tmux `s125-final`): the regression equal.
  Documents drafted (0674, design note 35, roadmap, queue item 18,
  notes, status) at `9b3fbca`; waiting for `real2.sh` (traced shared
  panel 1, then panel 2); then `matched_pooling.py real` with
  `work/s125/real-config.json`, 0673, the numbers review, WORK-DONE.
- 05:06 and 05:43: the traced shared runs ended (`exit 0`); scored
  (`work/s125/score-real.*`). B3 failed on shared panel 1 (0673); 0674
  and the documents updated. Then the numbers review.
- 05:46-06:05: the numbers review (Codex `gpt-6.2-sol`, high). Taken:
  0671's per-mix rates, "overlap" in place of "inside" (47 of 64 lie
  wholly inside), the null's segments (5, 6 and 4, none pairing);
  0672's index sizes and clipped context, the lengths of every lost play
  (20.6-53.8 s) and what it leaves unmeasured; 0673's corrected runtime,
  the rip of Playground Shades added where its source is left out, and
  B1 reported as incomplete although the scorer prints `holds`; 0674's
  0.8% labelled as an illustration (two breaks per play), the mean wait
  and expected gains, the Poisson assumption, `s` as a share of breaks,
  R as borrowed from 0662, and the protocol's hearing of every
  unresolved addition. The scores replayed exactly.
- 06:08: renders, extracts and index copies deleted; WORK-DONE written.
