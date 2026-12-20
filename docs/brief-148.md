# Session 148 brief: short plays found in one search, by counting windows every 5 s, as an option of `identify`

Written on 2026-12-20 at 02:00, so the plan survives context compaction.
Work unattended and never stop to ask. Where a decision is needed, take
the conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md`.
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`
   (not copied here).
3. This file and `docs/session-148-checklist.md` (progress).
4. ADR 0027, experiments 0790, 0810-0812, 0830-0834, 0850-0852,
   0770-0773 and 0882; `scripts/analysis/window_rules.py`'s header.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 148 (product): short plays found in one search, by counting windows every 5 s, as an option of `identify`

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then ADR 0027 (the second grid of windows, proposed) with its "Cost" and "What is missing", decisions queue item 1, session 137's registration `docs/experiments/0790-window-rules-registration.md` and the header of `scripts/analysis/window_rules.py` (the exact text of the rules), experiments 0810-0812 (where the search time goes), 0830-0834 (the second grid on shared material by offset), 0850-0852 (the same rules on public data), 0770-0773 (the strongest unrelated file on 3,000 absent recordings) and 0882 (one shared passage where the rule of this session names the wrong version at 10 of 20 phases).

- NN is 148. Branch `s148-window-vote`, made from `night-2026-12-19` (it holds sessions 138 to 147's work except 137's results and 144's). Experiments 0900-0909. Add your documents to CLAUDE.md's item 10 as one clause at the end of its list.
- Yours: the confidence rule and what feeds it in `crates/gunfinger-core` and the option in `crates/gunfinger/`, an ADR (proposed, or a section of ADR 0027: decide and say why), tests. **Session 144 works in the same two crates at the same time** (key lock searched only over stretches without a confident match: it changes which rungs are searched where, in `playback.rs`, the orchestration of the searches and `main.rs`'s `--playback`). Keep your change inside the rule that decides "confident" and the data it needs; touch `main.rs` only for your flag. Whichever of you finishes second merges the other's branch before its final checks; the orchestrating thread will say which.
- CPU: 8 threads until the orchestrating thread says more (session 137's panel holds 22 until about 03:30); NAS slots: one, two when free. Time: registered within 90 minutes; WORK-DONE within 4 hours and by 06:30 at the latest.

#### Why

The ladder calls a play confident at 240 hits in 3 windows of 10 s. A play of 15 to 25 s often has the hits and not the windows: 255 of the 264 short plays today's rule missed on session 137's seen panel already hold 240 hits. `identify --shifted-windows` (session 136) answers with a second search whose windows start 5 s later; it finds 776 of 900 such plays instead of 636, and costs 1.8 times the search at the size of the user's collection even after session 139 shared the two grids' first pass, because building each window's lines is 77% of the time there and is done once per grid.

Session 137 replayed other rules on the saved hits of one search. Counting windows every 5 s on that one search's evidence (its "V3": windows of 10 s starting every 5 s, 3 of them counted, 200 distinct hits in them) finds 897 of the 900, at the same number of related versions named on the shared panels as the second grid (108 of 419 queries). On public data (session 141, UnmixDB's open half, thresholds carried over unchanged) it finds 647 of 702 plays against 559 for the second grid and 463 for today's rule. It needs no second search.

Three things are unknown, and they decide whether the product should offer it:

1. **Whether the product can compute it from one search.** 137's replay used saved hits of candidates the search kept (40 hits or more near the fitted alignment). The search itself must have each candidate's hits by time to count other windows; what that costs in time and memory at 40,666 records is not measured.
2. **Unrelated files.** Session 135 found the strongest apparently unrelated file at 216 hits on 3,000 absent recordings, and concluded there is no room for a lower threshold under today's window rule. V3 counts at 200. 137's seen absent arm leaves it a margin of 85 hits, but that arm is 150 recordings. Whether any of 135's strangers passes V3 at 200 is the question that could end this option.
3. **Related versions by placement.** The matching to the second grid is a count over 419 queries. 0882 shows one shared passage where V3 at 200 names the wrong version at 10 of 20 phases and neither today's rule nor the second grid ever does. Session 142 measured the second grid over 10 offsets (179 wrong result-file pairs against 169); the same table for V3 is missing.

#### Steps

1. Read 137's rule text and decide what the product's rule is, exactly: which hits count (the product's lines and chains, the second pass), what "windows" means in the output when windows overlap, how a play's start and end are reported, and how it relates to `--shifted-windows` (exclusive, or one option with two methods; say which and why). State where the product's count can differ from 137's replay and why.
2. Implement it as an option of `identify`, off by default. With it off, the output is byte-identical to the base's on both regressions (`regress ... --strict`); prove it. Add a harness path so the panels below run with exactly the product's rule.
3. **Register**, then measure, in this order (stop and report if the second fails):
   - 0712's 900 short plays and its absent arm with the product's rule, beside 137's replay (897) and the second grid (776). Explain every play on which the product and the replay differ.
   - **The strangers.** From session 135's saved reports, take every query of the 3,000 absent recordings whose strongest unrelated file holds 150 hits or more under either grid (and a random 300 of the rest), search them again with the option, and report the strongest unrelated file under the option's count, as hits and as a margin under 200. Registered bar: no file of group (c), (d1) or (d2) named confidently that today's rule does not name. If one is named, report at which threshold the option would name none, and what that threshold finds on the 900 plays; that pair of numbers is then the result.
   - The shared panels' development halves over the 10 offsets with session 142's `shared --silence-offsets` and `scripts/analysis/shifted_safety.py`: wrong result-file pairs, passages newly wrong, true plays, beside 169 (today's rule) and 179 (the second grid), with 142's bars. The validation halves stay unsearched.
   - The three development scans at NAS scale: confident plays kept, any new confident detection named and explained.
4. **Cost** with the product's command at NAS scale: search time and peak memory against the default and against `--shifted-windows`, alternating, the load stated.
5. Session 137's fresh panel (9,000 queries on 600 new recordings, L+S at 240 against V3 at 200, registered in 0790) ends about 03:35 and its outcome near 04:00 (`work/s137/WORK-DONE`, branch `s137-window-rules`). Read its result when it exists and say whether it agrees with yours; do not wait for it to register.
6. The outcome for the user, in a few lines to decide from: the option that finds short plays is then either the second grid (two searches, measured safe on shared material), the count over windows every 5 s (one search), or neither; what each finds, costs and risks; your recommendation. Update ADR 0027 and decisions queue item 1. Change no default and no threshold of the default rule.

The reviewer should look for: output that differs with the option off, a count that silently differs from the registered rule text, the strangers' test run on a subset chosen after seeing the option's results, bars read more kindly than registered, and a recommendation that rests on the seen panel alone.

Your final message: the rule as built, the byte-identity proof, the four measurements beside today's rule and the second grid, the cost, and the recommendation.

## State at the start (01:35)

- Branch `s148-window-vote` from `night-2026-12-19` at `e64e1ced`
  (sessions 138-147 merged but 137's results and 144's). `git status`
  clean.
- Session 137's fresh panel runs (branch `s137-window-rules`); session
  144 works in `playback.rs`, the search's orchestration and `main.rs`'s
  `--playback`.
- CPU: 8 threads; NAS slots: one, two when free.

## Step 1: the product's rule (decided 01:50)

**The rule.** `identify --overlapping-windows` (off by default). The
search is today's: the first pass, its lines and chains on the first grid
of 10 s windows, the first suppression, the second pass (each candidate's
span analysed again at its chain's fitted speed, every posting list), the
second suppression by the first grid's hits. In the second pass the
candidate's hits within 24 frames of its alignment (the hits today's
count reads) are grouped twice: in the windows of the first grid (from
0 s) and in the windows of the grid half a window later (from 5 s). In
each window the densest run of deviations within 2 frames counts when it
holds 3 hits or more, as today. **Confident: 200 distinct hits or more in
3 counted windows or more of both grids together** (a hit counted once
when the windows of both grids count it): session 137's V3 at its matched
threshold (0790), `confidence::OVERLAPPING_RULE`. Possible: 60 hits of
the first grid, as today. Whenever today's rule passes, this passes: the
first grid's counted windows and hits are among those counted. The count
is taken only at the chain's speed without `speed_per_stretch` (the
default matcher's measurement); the harness refuses the option with any
other measurement.

**What the output says.** A detection's `windows`, `hits`, span, speed
and place in the track stay the first grid's, as today; only its level
can change. Reports add the count beside them (`overlapping: {windows,
hits}` on each segment of `identify`'s JSON, on the harness's detections),
where `windows` counts windows starting every 5 s, which overlap, so it is
not a count of 10 s stretches. The report's `search.confidence` names the
rule, so a report saved with the other setting is searched again.

**Start and end.** As today, the first and last hit of the first grid's
counted runs. Decided because plays, gaps and entries then stay as the
search measured them, and the option changes only levels. Where this
differs from a span over both grids: a play made confident by the count
can report a span shorter than the union of both grids' counted runs, by
at most the part of a shifted window's run outside the first grid's
counted runs (under 10 s at either end); the tests show a brief play's
span unchanged.

**Beside `--shifted-windows`: exclusive** (the two flags conflict).
They answer one question by two methods with different thresholds and
costs; combined they would be a third rule never measured, and two flags
keep the choice and the cost visible to the user. Their code does not
interact. `--under` searches under confident plays with the default rule
(the option changes only the main search's levels); gaps and repeats read
the plays as before.

**Where the product's count can differ from 137's replay** (named before
any run):

1. Detections whose chain's strongest line starts at or before the
   file's first frame (its reported reference time 0 s or less): 137's
   trace clamped their reference time, so the replay has no hits for them
   (`clamped`) and V3 = 0; the product counts them. The
   product can name such a file where the replay does not.
2. The replay rebuilt each alignment from the trace's times in seconds,
   turned back into frames, and recomputed the hits; floating-point
   differences can move a hit across the 24-frame reach, a window edge or
   the 2-frame run (137 checked that every candidate replays to its
   search's hits, windows and span on its own grid; the shifted grid's
   count was never checked against a search, since none counted it).
3. The replay's floor (candidates with 40 hits or more collected) is
   below 200 and cannot change a decision.
4. The candidates are the same: both read the first grid's search after
   the second suppression, which the option does not change (it orders
   and suppresses by the first grid's hits).
5. Builds: 137 searched with `s137-c`; this session's build has session
   139's shared first pass, checked byte-identical (0811).

## Decisions

- D1 (01:50). ADR: a new ADR 0028 (proposed), not a section of ADR
  0027. It changes the confidence rule (ADR 0006, 0013) for the option,
  which `docs/session-rules.md` puts in a new ADR, and the user may adopt
  either answer alone; ADR 0027 gets a short pointer.
- D2 (01:50). The option's name is `--overlapping-windows` (descriptive
  of what is counted); the harness flag has the same name and writes its
  reports under `variant-overlapping-windows`.

- D3 (02:15). Review 1 (Codex `gpt-6.2-sol`, high) of the code: the
  core count matches V3. Taken: the NAS panel's and pieces' reports with
  the option go to `variant-overlapping-windows/` (they overwrote the
  default's); `MixFound` and `seconds::Segment` keep the count (mixes,
  grid, seconds and gaps levelled it by the fitted rule); the panel's
  `rule` string stays the fitted rule's without the option (also under
  `--single-pass`, as before); the harness refuses the option with
  `--ladder-second-grid`, `--ladder-evidence` and with `recall`,
  `sweep`, `calibrate`, `robust`, `baseline`, `regress` (their reports
  keep no count); the clamp boundary in the brief (0 s or less); tests
  of double counting and of the ladder pass; the help text no longer
  states a cost before it is measured. Left: a regression that reports a
  changed detection prints `Found`'s Debug with `overlapping: None`
  (only in a failing regression's diagnostic).

- D4 (03:38). The session was paused by the usage limit from about
  02:05 to 03:30; the registration came at 03:38 instead of 03:05. The
  orchestrating thread gave 10 threads and moved the end to 07:00.
- D5 (03:38). Review 2 (Codex `gpt-6.2-sol`, high) of the registration,
  scorer and run scripts: the selection reproduced exactly. Taken: the
  shared scorer requires every result of 142's report once and an equal
  first grid; the shared runs hard-link 142's renders instead of a
  symlink (a re-render would have written 142's directory); the plays'
  first grid is compared with speeds; the frozen snapshot is enforced by
  every command; the strongest stranger keeps its own detection's
  counts; the pair key of the plays' errors; N2's scope and the smoke
  runs stated in 0900; the run scripts' digests in
  `work/s148/registered.txt`.
- D6 (03:38). Session 137's evidence of session 135's control chunks
  (c1-c6, all 3,000 recordings) is read as a secondary replay of V3 on
  every query (the orchestrating thread's suggestion); the primary is the
  product's own search of the selected 316 queries.

- D7 (03:51). The strangers' bar failed (0903: 7 pairs of groups (d1)
  and (d2) on 6 recordings named by the option and not by today's rule;
  P names none from 242). By the session's file, the measurements of
  step 3 after it stop: the shared panels' run was stopped after its
  first index had started (its partial work directory removed) and
  `devnas.sh` was replaced by a note (its registered digest is in
  `work/s148/registered.txt`). Kept: 0712's plays (part 1, which gives
  the pair's second number), the cost (independent of the threshold)
  and both regressions (the identity proof).
- D8 (03:51). `window_vote.py` gained `devmix` (part 4's comparison,
  used on the 262-track identity runs only) and an optional `--plays`
  for the strangers' score, after the registration; the numbers review
  checks them.

- D9 (04:00-04:50). The orchestrating thread asked (03:58), after
  session 137's outcome, for the option's rule to be selectable among
  three one-search forms (L2r at 240, W2 at 240, V3 at the stranger-safe
  threshold), measured on the shared panels, the plays and the strangers
  from 137's evidence with a product check, the cost of the recommended
  rule, and a recommendation among them, the second grid or none.
  `--overlapping-windows` became `--window-rule` (product: `shifted`,
  `two-windows`, `overlapping` = 242; harness: `shifted-240`,
  `two-windows-240`, `overlapping-200`, `overlapping-242`). Amendment
  0904 was committed (`2d7cd283`) before its runs, with what had already
  been read from saved evidence listed in it. Review 3 (Codex
  `gpt-6.2-sol`, high) found the harness's value names unparsable (clap
  had derived `shifted240`), V3 above 240 able to drop a detection
  today's rule names, and gaps in `product-check`; all taken before the
  commit: V3 at 242 accepts today's rule beside its own count.
- D10 (05:03). `cost.sh` writes `cost-b/` and logs `costb-*`: the old
  queue had already run 0900's part 5 with build s148-a (logs `cost-*`,
  now `work/s148/cost-a/`), which `run.sh` would otherwise have taken as
  done. `devnas-b.sh` runs the recommended rule's development scans at
  NAS scale (Razorjack, Nocny; Stakka from the cost runs).
- D11. The three development scans at NAS scale for the rules not
  recommended were dropped, as the orchestrating thread allowed.
- D12. The final regressions ran after session 144 moved the stray
  `docs/panels/sweep-seed-1441.json` out of the main checkout (it had
  made the 03:51 regression fail on provenance alone).

- D13 (05:25). The numbers review (Codex `gpt-6.2-sol`, high) of
  0901-0909: corrections taken (the product check's pass stated over the
  range its committed scorer compares, 40 hits or more; 0902's agreement
  stated as decisions; timings labelled as including decoding, with the
  decoding-free ratios; totals rather than plays; the related-version
  measure as queries naming one; 299-360 hits; 15 selected and 227 drawn
  control queries; the strongest strangers' margins). For the record of
  0900: the scorer is in `cd4a6e95`; the run scripts are untracked in
  `work/s148/`, their digests in `registered.txt`; the first shared run
  started at 03:50:16 and was stopped at 03:51:20.

## Runs

Logs in `work/s148/logs/`, queue in `queue.log`; done: identity
(`identity-s148-a`, `identity-s148-b`), 0712's plays (s148-a), the
strangers (s148-a; again with s148-b), the shared panels (s148-b), the
cost (s148-a series in `cost-a/`, s148-b in `cost-b/`), the
development scans for `shifted` (`devnas-b/`), both regressions
(s148-b).
