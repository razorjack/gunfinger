# Session 132 brief: the two engines compared at an equal cost in related versions named

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md`.
3. This file and `docs/session-132-checklist.md` (progress).
4. Experiments 0542, 0641, 0656, 0680 (branch `s126-refined-pooled-nas`),
   0720-0724, and `docs/calibration.md`'s line on the fitted rule.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 132: both engines at an equal cost in related versions

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 132. Branch `s132-equal-cost`, made from `s130-seconds-of-real-mix` at its head (session 130 is finished; 0720-0724). Experiments 0740-0749. Design-note section 42. No new recordings, no renders, no search expected: saved reports and chains hold what you need. If a saved report lacks the ladder's weaker detections, say which and leave it out, or rerun it only if it takes under 20 minutes.
- Yours: one new scorer, `scripts/analysis/equal_cost.py`, with tests.
- Time: start about 06:25, a short session; registered by about 07:00, WORK-DONE by about 08:30.

#### Why

The two engines have been compared at their own confident rules all along: the ladder at 240 hits in 3 windows, R at A40 or T3-36. Those rules do not cost the same. On the shared panels' development halves, with the played file left out, R names a related version on 181 of 419 queries and the ladder on 105 (0542, 0641). Session 130 found that on all 25 real-mix pieces of 30 s which only R answers, the ladder had the right file in 3 windows with 91 to 239 hits (0722), and that at 15 and 20 s the ladder ranks the right file first more often than R. Inside the invariant engine we already insist on comparing at an equal count of related versions named (0656, 0680); between the engines nobody has. R's lead on 30 s excerpts may be a lower threshold.

#### Steps

1. The cost curve of each engine on the same queries: related versions named (shared panels' development halves, played file left out, 419 queries, 9 families) as its rule is lowered or raised. For the ladder: hits in 3 windows from 60 to 400, and the same with a per-window floor if its saved detections allow a fair twin of R's two-clause rule. For R, and for P2 (refined places on pooled-3, session 126, branch `s126-refined-pooled-nas`, rules in `work/s126/`): both thresholds moved together. A second cost beside it: confident strangers and unresolved files on the absent arms and the strongest stranger, since the ladder's 240 was set for a margin (`docs/calibration.md`, ADR list, decisions queue items 5 and 7; read them: the register's reasons for 240 belong in your record).
2. Register before reading any answer count at the new rules: the two matched points, (i) the ladder lowered to R's 181, (ii) R and P2 raised to the ladder's 105; each with the spread when one of the nine families is left out; the material; the primary reading: present answers on session 126's panel if the ladder was searched there (it probably was not), otherwise session 127's panel at 30 s and 60 s and session 119's panel (14 conditions); then session 130's 196 one-track pieces of 30 s. Paired, intervals over clusters or tracks.
3. Score: at equal cost, by condition and length, who answers more; what remains of R's lead and of the ladder's; the curves (answers against related versions named) for each material, so that nobody has to trust one point.
4. Strangers: at the lowered rule, how many confident strangers does the ladder make on every absent arm on disk (sessions 109, 114, 119, 124, 126 to 129), and how far is its strongest one from the rule? A lower rule that is fair on relatives can still be unsafe on strangers; say which engine has the better separation there.
5. The outcome in two parts. For the invariant engine: how much of its advantage anywhere survives an equal cost, and what that does to the claims in the design note, 0613, 0618, 0682, 0705 and 0721 (add dated notes there, do not rewrite them). For the product: does the ladder have room for a second, lower level of confidence, for example for plays of 30 s, given that the user has said a related version named is acceptable (queue item 7)? That is a decision for the user: write the evidence, the cost and a protocol for a registered test into the decisions queue, recommend plainly, change nothing.

The reviewer should look for: a matched point chosen after seeing answers, the ladder's saved detections cut off above the rule being tested, different query sets behind the two curves, families counted as independent queries, and the strangers' side left out.

Your final message: the matched rules, the table at equal cost, the strangers, and what changes in the record.

## State at the start (06:16)

- Branch `s132-equal-cost` at `135a856` (session 130's WORK-DONE). Load
  about 25 on 32 threads (other sessions' runs). No search is planned.
- The register's reasons for 240 (`docs/calibration.md`, the fitted
  rule's line; `confidence.rs`, `FITTED_RULE`): about twice the
  strongest false candidate measured at 262 tracks (the passage the
  Stakka remix of Clockwork shares with the original: 99 hits in the
  protocol, 119 over a candidate's whole span in every posting list)
  and 2.2 times below the weakest identifying detection over four sweep
  draws (658-675); margin 6.65 times. At NAS scale the strongest false
  candidate is 282 hits (Cool Rock Stuff against the Mobb Deep / Urban
  Takover upload), judged by ear on 2026-10-30 a different title, so a
  confirmed different version; the decisions queue (item 5) keeps 240
  and records the 7 NAS detections of that pair as a known failure.
  Queue item 7: the user said on 2026-10-31 that a related version named
  for the track playing is acceptable, since the listener learns the
  title and finds the version by ear. The possible level of the ladder
  is 60 hits in any number of windows (`MIN_POSSIBLE_HITS`).

## Saved data found (06:20-06:35)

- **Cost.** The ladder on the shared panels at 262 tracks: session 91's
  `work/s91/w/reports/library-other/` (its 105 is 0343's). Its
  detections run down to 6 hits at the weak level (no cut above 60), but
  carry hits and windows only: **no per-window floor can be applied to
  the ladder** (no saved chain lines of it on these panels), so the
  ladder's twin of R's two-clause rule is left out (D2). R: session
  105's `work/s105/p-q40` reports and chains; P2: session 126's
  `work/s126/p262-P2`.
- **Answers.** Session 126's panel has no ladder search (R, P2, P3
  only). Session 127's panel (`work/s127/panel/reports/`): both engines
  at 30 and 60 s (2,160 queries: 120 present clusters, 9 conditions)
  and at 90 s (1,080 present, 540 absent). Session 119's panel: the
  ladder on every arm (`work/s119/panel-arms/`, 2,100 present, 4,200
  absent, 490 relatives), R from its quota-40 run, whose report holds
  each detection's counted windows (run under A58 or T3-44; rescored).
  Session 130's pieces: both engines, every detection with its hits,
  windows and, for R, counted windows. `robust` seed 2026 at 262
  tracks: the ladder (session 91), R (session 105), P2 (session 126),
  the only material holding P2 and the ladder.
- **Strangers.** Absent and relatives arms searched by the ladder on
  disk: session 109 (3,200 absent, 480 relatives; R from its chains),
  119 (above), 124 (600 absent, 144 relatives), 127 (540 absent at
  90 s). Session 114's panel has a present arm only; sessions 126 and
  128 have no ladder search of an absent arm; session 129's panel has no
  ladder report (its pilot is seen data drawn for the pilot).

## Decisions

- **D1 (the matched point).** The point is the rule derived on all nine
  families: for (i) the smallest H whose ladder names no more related
  versions than R's own rule, for (ii) the smallest k raising both of
  R's (or P2's) thresholds by k hits that names no more than the ladder
  at 240. 0680 took the strictest rule over the families left out; here
  that would favour whichever engine is held fixed, so the strictest and
  the most lenient rules with one family left out are read beside the
  point as its spread, at every material. Fixed before any answer count
  at a new rule was read.
- **D2 (no per-window floor for the ladder).** Its saved detections on
  the shared panels hold no hits per window; a rerun with the ladder's
  lines would cover the shared panels but not the answer materials
  (session 127's ladder lines exist at 60 s only), so the twin could
  not be scored anywhere. Left out, as the session's file allows.
- **D3 (primary).** One primary comparison: matched point (i), the
  ladder lowered to R's cost, against R at its own rule, on session
  127's present queries at 30 s, R - L in points with a 95% interval
  over clusters. Everything else in the registration is reported with
  the same reading table, without a bar.
- **D4 (the ladder's `robust` rows).** The ladder's `robust` report
  keeps only the best detection of the played cluster (its hits and
  windows) and its confident flag. A query confident at 240 is right at
  every lower H; otherwise the best detection alone decides, which can
  miss a weaker detection in 3 windows when the best has fewer, so the
  ladder's lowered count there is a lower bound (the queries where it
  can matter are counted). One query (needle skip 22) is confident
  through a detection other than the best. R's and P2's rows come from
  their chains; session 105's `robust` report of R records no rule and
  reproduces quota 40's own rule of that time, 100 hits in 3 windows
  (0542), so its flags are checked against that rule.
- **D5 (dated notes on unmerged branches).** 0682 (branch
  `s126-refined-pooled-nas`) and 0705 (branch `s128-first-loss`) are
  not on this branch; adding either file here would make an add/add
  conflict at the merge. Their dated notes are written in 0743 and in
  the design note's section 42, for the merging session to append.
- **D6 (review 1, Codex `gpt-6.2-sol`, high; every finding taken).**
  The absent arms hold 8,540 queries, not 4,940 (corrected); the seen
  pilots of sessions 127 and 129 are read as a labelled reading apart
  (session 109's has no quota-40 search); `robust` is read at every
  point, spread end and curve rule, with the ladder's lower bounds
  labelled; pieces at every length, 10 s included, and their curves at
  every length; named strangers keep their query and cluster, the count
  without a measured passage uses the same recording-file key, and the
  strongest detections carry their signed distance from each rule; the
  pairing checks include the source asset and the render's name (panels),
  the samples' digest (pieces) and the asset (`robust`); `score` refuses
  any cost file but the registered one (SHA-256 pinned) and `--check`
  returns after reading and checking the inputs, before any count. The
  reviewer reproduced `cost.json` byte for byte and ran the tests; it
  found no sign that answers shaped the matched points.

## Plan (times indicative)

- 06:35-06:55 scorer `cost` and `score` (with `--check`, which reads and
  checks every input and prints no count), tests; registration 0740.
- 06:55-07:15 review (Codex `gpt-6.2-sol`, high), fixes, commit.
- 07:15-07:35 score; 0741 (equal cost), 0742 (strangers), 0743
  (outcome).
- 07:35-08:15 documents, dated notes, decisions queue, numbers review.
- 08:15-08:30 checks, WORK-DONE.

## Running now

- Nothing. `--check` passes on every input after review 1's fixes.

## Log

- 06:39 scored once (both readings; `work/s132/score*.{json,txt}`).
- 06:40 post hoc, descriptive and labelled so in 0742: the strongest
  unrelated recordings on the four registered absent arms read by file
  names (`panel_rows` and `r_reach` in a one-off script, not the
  scorer).
- Review 2 (Codex `gpt-6.2-sol`, high) of the numbers: every count
  reproduced; corrections taken in 0741-0743, the dated notes, design
  note 42, queue item 20, roadmap, notes and status (R's strongest
  unrelated file is governed by T3: 1.07 and 1.39 times; the name
  reading labelled post hoc; group (d) named; the trial reading in full;
  Rampage has a measured passage; Halogenix 135-182 hits; the pieces'
  hours are summed over overlapping pieces; curves at common sampled
  costs; point (ii) against the ladder at 220; condition claims scoped
  to each point; `robust` at 262 tracks; P2 at 102 related versions).
