# Decisions queue item 1, 2026-10-27 to 2026-12-20

The text of item 1 of `docs/decisions-queue.md` ("The minimum span") as
it stood at commit `bba93940`, before the user's decision of 2026-12-20
on the window rule was carried out (session 156). Moved here verbatim,
its heading one level up; the open part of the item stays in the
queue.

## 1. The minimum span (since 2026-10-27)

- **Question.** Whether 15-20 s plays can be confident wherever the 10 s
  windows fall: B(15) (200 hits over at least 15 s of supported time),
  A(20), or today's 3 windows.
- **Evidence.** Roadmap, "A minimum span instead of 3 windows";
  experiments 0136-0142 and 0146-0148. On session 28's brief plays at
  NAS scale, 15 s plays are confident 504 of 522 times under B(15),
  against 228 today. On the fair shared-material test, B(15) fails F1
  by 6 of 168 wrong answers: three 20 s passages placed exactly on a
  window border, where today's rule cannot be confident but names the
  same wrong files at 8-9 of their other positions. A(20) meets F but
  makes fewer brief plays confident.
- **The open point.** Whether such a wrong answer counts as new. The two
  reviewers differ: one reads it as today's error at one more offset;
  the other warns that dismissing it as "the same wrong file" weakens
  the precision requirement, and asks for errors to be scored both per
  passage and as a probability over placement before a new test.
- **Short chains under library changes (session 81, 0285-0287).** No
  confident answer changed under any perturbation (files added and
  removed, copies, the set-aside cut moved; 262 tracks and NAS scale).
  But a 10-20 s play's true detection moves by 5% or more 6-7 times as
  often as a longer play's, and its speed by up to a rung, which cost
  one 20 s play a third of its hits (0285). Today short plays near the
  rule fail on windows, so hits do not decide them; under B(15) hits
  would. On the grid's 15-20 s plays the movement stays above B(15)'s
  200 hits (the weakest holds 355; a drop of a third would leave about
  237); recall's brief plays, the B(15) evidence above, were not
  perturbed. The bounded fit for short chains only
  removes most of the movement but lifts shared material (0286; not a
  candidate as registered).
- **A second grid of windows (session 129, 0710-0713).** Another
  answer to the same question: search each query a second time with its
  windows moved 5 s, keep the rule, and accept a file when either grid
  is confident. On new recordings at NAS scale (plays of 15-25 s between
  recordings the index leaves out, cut or faded), it adds 141 of 900
  brief plays to the ladder (636 to 777), with no play lost, no
  confident group (d) detection on the absent arm and one unresolved
  pair with measured shared material on seen recordings (0712). B(15),
  read from the same detections as 240 hits over a 15 s query span
  (`grid`'s span rule; the variant above was 200 hits over supported
  time), accepts 599: the same plays at 25 s and on 20 s cuts, 7 fewer
  faded 20 s plays (142 against 149), and 7 of 300 at 15 s against the
  second grid's 178. Its cost is a second search, about double the search time; the
  product would need the second search, the union of both grids'
  detections and, for mixes, plays merged across grids (0713). With
  hard cuts the grid's phase alone costs the ladder 46 of 480 queries
  at 20 s and nothing at the tested 30 and 40 s (0703). Not yet
  measured: the fair shared-material test (F of 0146-0148), where
  B(15) failed on passages placed on a window border; a moved grid
  probably gives those passages the same third window (an inference).
- **The grid's cost and a lower threshold (session 134, 0760-0763).**
  On the shared panels' development halves the ladder's second grid
  names a related version on 109 of 419 queries against 105 (all
  versions within the played recording's family; no unrelated file).
  Matched under that cost the ladder without a grid is 187 hits in 3
  windows (107 related versions); on
  0712's 900 brief plays it finds 637, the grid 777 (+15.6 points
  [+13.3, +17.8], registered: favours the grid). A lower threshold
  buys 1 of these plays (636-637 from 60 to 280 hits): 263 of the 264
  it misses lack a third window, not hits. The grid keeps the stranger margin on the absent
  arm (126 hits over the strongest unresolved detection, against 73 at
  187, on 0712's absent arm); 240 or B(15) adds 53 plays (20 and 25 s
  only, 38% of the grid's gain) with one search.
  The placement-aware F test of 0146-0148 is still not run on the grid;
  0763 proposes it on the shared panels' validation halves as part of
  the last registered step.
- **Strangers under the second grid (session 135, 0770-0773).** On
  3,000 new recordings left out of the index (one intact 30 s excerpt
  each), the second grid lifts one recording into the ladder's levels
  at 100, 120, 131 and 240 hits (none at 155 or 200) for files that
  share no artist or title with the query: 2 such recordings at 240 instead of 1 (both, read by name,
  plausibly the same material), and the strongest apparently unrelated
  file from 216 to 230 hits. For the invariant engine it adds none at
  its rule. The cost in strangers is small, but 240 then stands only
  1.04 times above that file.
- *Recommendations before 2026-12-17, kept as history:* decide between
  B(15) and A(20), then register the placement-aware scoring and 0285's
  perturbation panel, confirm once on the shared panels' validation
  halves and write the ADR. Session 129 added the second grid as a third
  answer and asked for the fair shared-material test on it first.
- **Recommendation (2026-12-17, from sessions 129 and 134).** The second
  grid, rather than B(15), A(20) or a lower threshold: it keeps the
  rule's 240 hits in 3 windows and finds 141 more of 900 brief plays at a
  cost of 4 related queries of 419 and no stranger on 0712's absent arm,
  where a lower threshold matched under that cost finds 1 and 240 or
  B(15) finds 53 (0712, 0761-0763). Nothing changes before 0763's
  registered step: the rule frozen in product code, opt-in; the
  placement-aware F test on the shared panels' validation halves; a
  fresh NAS panel of brief plays; 0285's perturbation panel; both
  regressions with the option on and off; an ADR; then the user's
  decision.
- **The option in the product's code (session 136, on the unmerged
  branch `s136-product-second-grid`, head `d92f864`).** `identify
  --shifted-windows`, off by default: the windows shifted by 5 s over
  the same peaks, merged with the first search's plays without adding
  hits (ADR 0027 there, proposed). Its experiments 0780-0783 are on
  that branch: off, every output is byte-identical; on 0712's panel it
  finds 776 of 900 brief plays (the harness's grid 777, the ladder 636);
  on the three development mixes it changes no entry. Since session 139
  the two grids share the first pass, with every report checked unchanged:
  the search takes 1.11 times as long with 262 tracks and 1.80 times at
  NAS scale (2.0 before; 0812, one mix at 4 jobs, indicative; a series
  under heavier load did not resolve the NAS-scale change). To decide:
  whether the option is merged, still off by default. The registered
  panel before a default could change is drafted there (0783).
- **Wrong versions at every grid offset, and stability (session 142,
  0830-0834, registered in 0831; seen material at 262 tracks).** Session
  29's shared-passage test rebuilt (today's rule: 169 wrong answers of
  1,120 results, 0148 had 168). With the option: 179 result-file pairs
  (results with a wrong file 149 to 159), all 10 added are
  related versions in passages today's rule already gets wrong at other
  offsets, mostly where a 20 s passage starts on a window border; no new
  passage, file or recording pair, nothing unrelated; the second panel
  stays at 0; on the same queries the played recording is found in 47
  more results, none lost. On
  0285's grid, adding 399 unrelated records and removing 100 flips no
  confident answer with or without the option (0 of 640 short-play
  queries each); the plays it adds hold 357 hits or more, so the test
  says nothing about plays decided near 240.
  **Recommendation (session 142, by the rule fixed in 0831): merge
  opt-in**, off by default, optionally with a line in the help text
  that it names a related version at a few more starting positions of
  a shared passage. Missing before a default could change: ADR 0027's
  list (validation halves, 0783's NAS panel, real mixes, NAS-scale
  repeats, both regressions with the option on).
- **Public data (session 141, 0850-0854, registered in 0850).** On 702
  plays of 15-25 s generated from UnmixDB's open half (117 public
  recordings; anyone can regenerate them bit for bit), the second grid
  finds 559 against today's rule's 463 (+13.7 points [+11.1, +16.2]),
  69% of today's misses pass at another start of the grid when their
  saved hits are replayed, and nothing
  is named when the played recording is absent. V3 at 200 (windows
  every 5 s on one search, 0790's alternative) finds 647, 12.5 points
  more than the second grid, almost all at 15 s; its threshold was
  matched on the private collection, and UnmixDB cannot measure
  related versions, so this is a reading at transferred thresholds.
  Nothing to decide from it alone; it bears on 0790's registered
  reading.
- **Rules replayed on fixed evidence (session 137, 0790-0795, branch
  `s137-window-rules`).** Each query's aligned hits of both grids were
  saved and every rule replayed on them (0 of 27,560 saved candidates
  differ from their search). Short plays are lost to window placement:
  of the plays today's rule misses on the fresh panel, 1,225 of 1,582
  hold 240 hits in fewer than 3 windows, and 469 of the second grid's
  476 rescues come from its second decision on the first search's
  evidence (0.985 [0.974, 0.996]). L2r, that decision alone on one
  search, finds nearly what the second grid finds (2,897 against 2,894
  of 4,000 fresh plays of 11.0-25 s at 240; 106 related versions
  against 108; stranger margins +43 and +20 against +43 and +12). Registered: at 108 related versions, V3 at 200 (both grids'
  windows pooled on one search) finds 3,772 against the second grid's
  2,894 (-21.95 points [-22.68, -21.18], favours the alternative,
  mostly 11 and 15 s plays), but on absent recordings it names an
  file sharing no artist or title with the query that the second grid
  does not (margins -4 on 200 fresh and
  -41 on session 135's 3,000 recordings, against +43 and +12). Beside,
  not registered: W2 at 240 (2 windows) names 106 related versions,
  finds 3,643 and keeps the second grid's margins (+43, +24); on
  session 147's one shared passage it never named the other file
  (0882), but the placement-aware test has not been run on it.
- **Recommendation (2026-12-20, from session 137).** For the product's
  form of the second grid, L2r at 240 instead of the second search: nearly
  the same recall from one search (the second search's own evidence adds
  7 plays in 5,600).
  W2 at 240 as the next candidate, registered on the placement-aware
  shared-passage test (0146-0148's F, where B(15) failed on window
  borders) and on a larger absent panel with the evidence saved. Not
  V3 or W2 at their matched thresholds: the cost in related versions
  misses the unrelated files they name.
- **One search instead of two (session 148, 0900-0909, branch
  `s148-window-vote`; ADR 0028 there, proposed).** `identify
  --window-rule shifted|two-windows|overlapping`, off by default and
  byte-identical when off (0901), counts each candidate's hits on the
  grid 5 s later in the same search's second pass. `shifted` is the
  second grid's decision without its second search (240 hits in 3
  windows of either grid). Measured: on the shared panels at every
  offset `shifted` passes 0831's bars (175 wrong pairs; today 169, the
  second grid 179; true plays 414 against 415), on 3,000 absent
  recordings it names nothing beyond today's rule, on the seen plays it
  finds 778 against 776 and on 137's fresh plays 2,897 against 2,894,
  and its count adds no measurable search time where the second search
  takes 1.66-1.76 times as long (0907). `two-windows` (240 hits in 2 windows)
  and `overlapping` (242 distinct hits in 3 windows every 5 s) find
  891 of the seen plays and 3,642-3,643 of the fresh ones but name related versions on 10 s
  shared passages (204 wrong pairs, N1 and N3 fail); V3 at 200, 137's
  matched rule, names files beyond today's rule on 6 of 3,000 absent
  recordings (0903). **Recommendation (session 148, by the rule fixed in
  0904): `--window-rule shifted` in place of `--shifted-windows`**,
  opt-in, off by default; the other two values are not offered. To
  decide: whether ADR 0028's `shifted` replaces ADR 0027's second
  search, and whether the other two values stay in the code.
- **New absent recordings, registered (session 151, 0920-0923).** On
  3,000 recordings no session had searched, left out of the index,
  `shifted` names a file of another recording beyond today's rule on 0
  (95% bound 0.10% of recordings), the second search on 2 (a remaster
  and an edit of the played tracks, by name); the product's count
  equals the replay on 217 queries. Overlapping windows at 200 name 3
  (one with no shared artist or title, 9 hits over), at 242 one. This
  is the first registered leg for `shifted` on new material; its
  shared-passage leg is still the development halves (0905), and no
  new shared-passage panel was run (brief 151, D1). The recommendation
  above does not change.
- **Plays of new recordings with a relative, registered (session 153,
  0940-0942).** On 1,400 recordings no session had played, each with a
  related version in the index by name, random 10-20 s passages at a
  continuous phase: `shifted` finds 2,623 of 4,200 plays, the second
  search 2,624, two windows 3,918, today's rule 1,927. No rule makes a
  play newly wrong with the recording indexed; with it left out
  `shifted` and two windows add one play naming a VIP over today's rule,
  overlapping windows at 200 three, the second search none. A relative
  is named on only 6 recordings and the readings' additions fall below
  their floor, so the registered shared-passage readings were not tested: 0905 is
  neither repeated nor refuted. The product's count equals the replay on
  600 plays. The recommendation does not change; the shared-passage leg
  still needs passages known to be shared.
- **Two windows at a higher threshold, exploratory (session 155,
  0960-0962).** Replayed from the night's saved evidence, no search:
  "`shifted`, or H first-grid hits in 2 windows" meets 0831's bars on
  the shared panels' development halves from H = 380 (175 wrong pairs,
  as `shifted`), and there finds 3,004 of session 153's 4,200 plays
  against `shifted`'s 2,623 (252 of the 1,400 plays of 10 s against 0)
  and 3,124 of session 137's 4,000 against 2,897, with nothing named
  beyond today's rule on sessions 137's and 151's absent recordings
  (on 153's absent arm, the one VIP play `shifted` already names). But 380 is fitted: it is
  the first step of the grid above the strongest wrong version on the
  seen 10 s passages (360 hits, one cut of one family in two indexes;
  the bars hold from 361), and the hits of those
  wrong versions (299-360) lie inside the hits of true 10 s plays
  (median 306 on 153's panel), so the clause keeps only about a fifth
  of the 10 s plays that two windows at 240 found. The fresh panels are
  spent for this H; only the validation halves (or a new panel of
  measured shared passages) could test it. A registered test of its own
  is not worth that material; if the user releases the validation
  halves for `shifted`, "`shifted` or 380" can be registered beside it
  as a secondary rule at no extra search. The recommendation does not
  change.
