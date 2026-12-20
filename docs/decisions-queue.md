# Decisions waiting for the user

Open decisions that block or shape the next sessions, with the evidence
and a recommendation. Sessions add a row when they leave a decision for
us. When the user decides, a session records the decision here (moved to
"Decided"), in `docs/status.md`, and in an ADR where one is needed.
Several decisions can then be adopted together in one session with one
protocol rerun, as session 57 did. Started on 2026-11-05 from the
external review (`docs/research/2026-11-05-external-review.md`).

## Open

### 1. The minimum span (since 2026-10-27)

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

### 2. `identify --under` on by default (ADR 0025, Proposed)

- **Evidence.** Experiments 0272-0275 and 0281-0282. On the three
  development mixes no entry is gained or lost. On generated double
  drops (32 mixes) the option gains 39 right entries with 0 wrong (one
  repeats a track printed nearby through another upload), and on two
  fresh seeds (32 mixes) 45, also with 0 wrong. Session 79 fixed the
  fourth drop rule, which had dropped two right partners whose lines
  happened to put their files' starts near another track's (0274,
  0282), and put each entry's mask on its own worker: at NAS scale the
  option now takes 1.85-2.01 times the default's time (about 16-19 s
  more per hour of mix; before 2.85-2.94 times, 35-39 s), with 2.0-2.8
  GiB more peak memory than the default (up to one mask of about 0.2
  GiB per worker). The registered bar of twice holds on two development
  mixes and fails on Nocny by 0.3 s (0281). The registration asked for
  the step's remaining time by phase; no phase timings were taken.
- **Session 80 (0283-0284).** On generated mixes made harder by
  construction (broadcast processing, key lock under and over, a ride
  of the louder record, three records at once, long mixes with no
  partner), 86 gained entries are all right and 145 confident finds
  under others none wrong. With the louder record's files out of the
  library (a mistaken foreground), the registered bar failed through 2
  entries, in the pair drops of two mixes whose two records share
  material (The Nine and China Cup), both out of the library: each
  prints a related version (a VIP) of the partner that plays, the kind
  accepted on 2026-10-31. With a quiet partner's files out, no related
  version was printed.
- **Still unmeasured.** Real annotated double drops. The precision
  evidence rests on generated mixes drawn from the 262-track corpus and
  a few shared-material families.
- **Recommendation.** Decide the acceptable added seconds per hour of
  mix (now about 17) and peak memory (about 2.4 GiB more). Keep the
  option off until at least one real double drop with a known tracklist
  has been checked; a cap on masks in flight would bound the memory if
  that matters.

### 3. The inverted-channel repair (since 2026-10-31)

- **Evidence.** Experiments 0248, 0262 and 0263: the polarity check
  flags an estimated 0.08% of the NAS store (5 of 6,766 files sampled,
  about 31 records); replacing the flagged records recovers the four plainly
  inverted recordings (0 of 48 to 48 of 48 excerpts) with no new wrong
  answer, but loses all 48 queries of the as-ripped audio. That
  registered bar failed through the set-aside cut's moves, not a wrong
  answer.
- **The user's idea (2026-10-31), piloted in session 82 (0288, 0289).**
  Two records per flagged file, the record as ripped and the repaired
  one, each its own asset, merged at the file only by keeping the
  stronger play. Both kinds of query find the four plainly inverted
  recordings in full, and no file is named that today's index does not
  name (the plan's queries, both scales' sweeps, both shared panels'
  development halves). Every NAS-scale move is the set-aside cut's; at
  262 tracks all but 2 sub-threshold candidates of a second record, and
  on the panels by inference. The second records add 0.011% of the NAS
  index's postings. The registered bar holds (brief 82). We -
  Polynesian Inventor, heard inverted in part and not flagged, stays
  unrecovered: the check misses partial inversions.
- **What an ADR would decide** (the stereo-power note, "Session 82"): the
  check at indexing (one pass of about an hour over the NAS store, then
  one two-channel decode per new file) and how the store remembers it;
  a second record kind that the saved index's provenance tells apart;
  one entry per file in the output, the stronger record's play (today's
  `merge_same_audio` would print both records); the cut's moves counted
  as for a prune.
- **Recommendation.** Adopt the two-record route by an ADR if the user
  wants faults in the rips recovered at about 31 records' cost; it keeps
  the queries that replacing the record loses (a mix made digitally from
  the inverted file). A check per window for partial inversions would be
  a separate registration.

### 4. A command that lists the tracks using a break (since 2026-11-02)

- **Evidence.** Experiments 0276-0277 and
  `docs/research/2026-11-02-break-search.md`: 59 of 64 expected holders
  found, 51 in the first five, but only 25 first, because a famous break
  lines up with 120-403 files.
- **Session 86 (0295, 0296).** With every file of the NAS index
  clustered in a scratch file (4,880 clusters, all 811 joins of
  the clusters in use kept), the null holds: random passages' strongest
  holder outside their own cluster is 46 hits at the 95th percentile
  (729 with the clusters in use), below the expected holders' median
  72. With the key-locked rungs as well, 63 of 66 expected holders are
  found (both Watermelon directions now) at a median 17.6 thread
  seconds per query. Precision over judged holders is 1.0 by
  construction (no holder is judged unrelated), and 57% of the first 10
  holders are unjudged, so the registered precision bar is undecided.
  Three of the four registered conditions hold.
- **Open.** Whether the command is wanted at all. The next step needs
  the ear: the pack `work/s86/pack/07-breaks-s86.json` (32 questions:
  holders at the top, middle and bottom of Special Branch's, License's
  and Raid's lists, and the null's five strongest finds); its answers
  decide the precision bar.
- **A second decision.** Whether the library-wide clusters (0295)
  should replace the clusters in use; that is a rebuild of the NAS
  clusters file, which needs the user's approval by name.

### 5. The bar of zero wrong answers and the seven Cool Rock detections

- **Observed.** `AGENTS.md` requires the sweep to clear zero wrong
  answers before any set is scanned. At NAS scale `calibrate` reports 7
  false detections accepted, all of the Cool Rock Stuff pair that the
  user judged on 2026-10-30 to carry different titles (0239, 0278). The
  calibration register's rule says to keep the confident threshold
  about twice the strongest false candidate; that candidate is 282 hits
  and the threshold is 240. At 262 tracks the bar holds (0 accepted).
- *2026-12-17 (session 132, 0742):* on 8,540
  absent queries at NAS scale (sessions 109, 119, 124 and 127) the
  ladder at 240 names 3 unresolved recording-file pairs, none of them an
  unrelated recording by a post hoc reading of file names; the strongest
  unrelated one by that reading holds 155 hits, below 240. A second level below 240
  is item 20.
- **Recommendation.** Keep the threshold: raising it to about 564 would
  cost brief plays and still not separate long passages that are truly
  shared. Record that the zero-wrong bar is met at 262 tracks and that
  the 7 NAS detections are a known failure kept visible in every
  baseline, and change the register's "If it moves" text to say so.

### 6. Real mixes for development and a new held-out set

- **Observed.** The three development mixes score 11/11, 12/12 and 17/17
  at both scales with 0 wrong, so they no longer show failures. The
  held-out test set has one evaluation left and has been heard and
  corrected since evaluation 1 (ADR 0006 says evaluation 2 was not
  blind). 136 real sets on the NAS and the user's own mixes have been
  listed as candidates since session 9 and have no role.
- **Recommendation.** The user gives roles to a batch of real mixes
  before anything searches them (ADR 0004): 4-6 new development mixes
  with tracklists written by ear (the user's own mixes first), and 3-4
  as a new held-out set whose tracklists are committed before any
  search. An ADR amending ADR 0004 records the new set. Evaluation 5 is
  spent only on a frozen bundle of adopted changes, with the new set.

### 7. Presentation of related versions instead of a statistic

- **Observed.** The roadmap calls shared material "the main open
  accuracy question" at NAS scale, while on 2026-10-31 the user said a
  related version named for the track playing is acceptable, because the
  listener learns the title and can find the right version by ear.
- **Session 85 (0294).** The last statistic in the active queue, hits
  weighted by their hashes' rarity (`1 / ln(e + list length)`), fails
  its registration at NAS scale: at equal hits it separates played from
  related detections on panel 1 (AUC 0.697; not with the second form,
  nor at 262 tracks + 109 files, 0.455) and not on panel 2 (0.453),
  adds +0.002 and -0.001 to the overall AUC of raw hits, and ranks
  damaged true plays of `recall` below shared material (0.395); its
  recount matched the second pass within 5% for 85% of played
  detections (validity line 90%). No candidate statistic is left in the
  queue.
- *2026-12-17 (sessions 125, 131 and 132):*
  tonight's errors on shared material were related versions: the
  ladder's pooling named other remixes of one record (0673), and the
  invariant engine names a related version on 181 of 419 shared queries
  against the ladder's 105 (0641, 0542). With the ladder lowered to that
  engine's count, the engine's 30 s lead on session 127's panel becomes
  inconclusive (-2.2 points [-5.8, +1.5]); with the engine raised to the
  ladder's count it shrinks to +5.1 (0741). The price of a related
  version named therefore decides comparisons between engines and any
  second level for the ladder (item 20).
- **Recommendation** (unchanged on 2026-12-17). If the user confirms this view, the roadmap's "A
  confidence statistic for shared material" becomes "presentation of
  shared passages" (for example marking a confident play whose file
  shares its passage with another library file), and the statistic work
  stops.

### 8. Diagnostic code kept after a negative result

- **Observed.** `docs/brief.md` and `AGENTS.md` say that an experiment
  that loses is deleted from the tree. The harness and the core keep
  several opt-ins and subcommands whose experiments concluded "not
  adopted" (for example the second-pass fits of 0251-0253, the power-sum
  front end of 0245-0250, `harmonic` of 0259-0261, `drop_fullest`,
  `trim_ends`, `overlap_by_chains`; since session 85 `--rarity`, 0294,
  kept against `AGENTS.md`'s rule as it stands, pending this decision).
  The harness has about 44,000 lines against the core's 14,000, and
  `scripts/analysis/` holds 112 scripts.
- **Recommendation.** Amend the rule: a kept diagnostic names its next
  use and the condition for deleting it, in the experiment or the
  roadmap item; everything else is deleted in one cleanup session with
  `regress` identical.

### 9. Smaller ones

- **Worker count on Linux.** At 16 workers, NAS-scale scans took about
  30% less time than with the default 32 on the Linux machine (0158).
  Should the default count cores rather than hardware threads? (Session
  76: since the two `take_part` changes of 0167, in master since 0169,
  32 workers are faster than 16, 37.9 s against 45.3 s for the Stakka
  scan's search, and the roadmap's text concluded that the default need
  not change.)
- **Key-locked ladder by default.** `--playback both` costs 1.57 times
  the CPU of the turntable ladder alone (1.78-1.80 times on the
  development scans at NAS scale in session 84), and no development play
  uses key lock. The user chose both on 2026-10-06. One option is to
  keep it and search key lock only over stretches with no confident
  match (roadmap queue, item 8); that needs no reversal. Session 84
  measured that option in the harness (`--ladder turntable
  --gap-key-lock`, experiment 0293): it costs 0.56-0.58 times both
  ladders' CPU on the development scans at NAS scale, keeps their
  confident plays, adds no wrong confident answer, and recovers 97 and
  94 of 109 key-locked plays in generated mixes (262 tracks, NAS scale)
  against 99 for both ladders over the whole mix (the turntable ladder
  alone 25). Adopting it would change `identify`'s search and needs an
  ADR.
  *In the product (session 144, ADR 0029 proposed, experiments
  0860-0864).* `identify --playback gaps`, off by default: the turntable
  ladder over the whole mix, key lock over its stretches without a
  confident play, joined with confident detections first (session 84's
  join by hits once lost a play this way). Off, `identify`'s outputs on
  the development mixes are byte-identical and both regressions equal
  their baselines apart from timing (0861). With the product's command on the development
  mixes at NAS scale: every confident play of both kept, the gaps
  unchanged, 0.57-0.59 times both's CPU and 0.60-0.63 times its wall
  time on a shared machine (0864). Robust and the protocol: both's
  confident answers query for query, no wrong confident answer added
  (0863).
  Generated key-locked mixes: 110 and 109 of 117 key-locked plays on a
  fresh seed (both 113), 98 and 95 of 109 on 0293's (both 99), every
  turntable play kept, no wrong confident answer new (0862); every bar of 0293
  holds on both seeds and scales. What it misses: a key-locked play
  under a confident play's time (a returning play joined to its own
  earlier play, or one cut to 2 windows where its stretch meets a
  neighbour). **To decide:** whether `gaps` becomes the default; the
  user's choice of `both` (2026-10-06) stands until then.
  **Recommendation (session 144):** keep `both` as the default and
  offer `gaps` as an option for collections where the cost matters
  (the README can point to it); before a default, search a real
  CDJ set with master tempo and register a covered time that does not
  hide returning plays (ADR 0029, "What would have to hold").
  **Decided 2026-12-20:** `gaps` is accepted as an option; the default
  stays `both` ("Decided").
- **Public datasets.** UnmixDB is downloaded (session 90) and its open
  half measured (session 97, 0400-0403: no confident wrong entry; the
  ladder finds 66% of whole plays, the invariant engine 78%). Its kept
  half (sets 123, 230 and 275: 1,248 mixes, 161 excerpts) stays
  unextracted for one registered confirmation; whether and when to use
  it, and with which systems frozen, is the user's decision. Mixotic
  still needs a download by browser (`docs/references.md`, "Datasets").
- **The Planet Dust (DC Breaks Remix) cut** stays "unsure" from the
  2026-10-30 listening.
- **`AGENTS.md`'s development sets** (session 76). "Evaluation rules"
  names `stakka-skynet-knowledge` and `razorjack-2003-03-29` as the
  development sets; `nocny-trans-vertical-2002-08-23` has been the third
  since session 18 (experiment 0100; `CLAUDE.md`, the roadmap's "More
  development mixes"). Should the rule name all three?
- **What `AGENTS.md` says `docs/status.md` holds** (session 76). "Before
  changing a decision" describes it as "current state, exact commands
  and numbers"; since 2026-11-05 `docs/session-rules.md` keeps measured
  results in the experiment files and one short entry per session in
  the status file, and since session 76 its older entries are in
  `docs/history/`. Should the reading order point at the experiments,
  the roadmap's item lines and the newest handoff instead?

### 10. The band profile after its retest (since 2026-11-08)

- **Evidence.** Experiments 0290 and 0291 (session 83, 262 tracks, the
  default matcher, registration in `docs/brief-83.md`). Both of 0034's
  variants keep every answer of the protocol, `recall`, `grid` and
  `robust` with no wrong confident answer, and raise the development
  mixes' true hits by 16-32% (a) and 24-39% (b). Neither passes: the
  registered gain under damage (+2 points on recall's damaged sets) is
  +0.38 points for a and +1.21 for b; a loses `robust`'s equal-level
  blends (31 → 23 and 28 → 21 confident; 1,932 confident overall
  against 1,938); b strengthens shared material on the second panel
  (flagged queries 8 → 16 with everything indexed; Phantom 2018, a
  remake of the played track, confident with role other in 10 more
  results than T's 5). B4's "unrelated" is not shown for either: two
  tracks of Aphrodite's APH33 EP, never heard, reach 83 hits. Variant a moves
  related detections from confident to possible on both panels.
- **The choice.** Close the item (today's profile stays; the roadmap
  demotes it), or register a revised test with data the first run did
  not use (for example variant b at NAS scale, in a scratch store, with
  a precision bar on the shared panels), at the cost of extracting
  variant records of every NAS file.
- **Recommendation.** Close it. The gain is in evidence the confident
  answers already have; under combined damage, where recall is lost
  (0207), neither variant reaches the bar (that they do not restore the
  missing peaks is an inference from 0207; no peak count ran), and the
  variant that comes closest strengthens shared material.

### 11. A set-aside threshold by posting count (since 2026-11-08)

- **Evidence.** Experiment 0298 (brief 88, registered in `df1ce0e`). A
  fixed threshold, derived once (T = 9,932 postings from today's whole
  NAS index, 10,865 of 1,086,456 lists), replaces the fullest 1% of each
  index searched. Replaying the prunes of sessions 64 and 75 in memory,
  sweep queries with detections changed (other than the pruned files'):
  13 of 1,440 with T against 32 with today's rule, 13 and 0 per prune
  against 7 and 25; no confident file changes under either. The scans'
  confident fits moved more under T (15 detections against 8, by up to
  3.5e-5 and 6.5e-6 points). At 5% growth T keeps 1.082% of the lists
  (bar 1.5%); at 20% the rule re-derives T (11,904). Against each
  rule's own ungrown arm, today's rule moves 323 (5%) and 412 (20%) of
  720 sweep queries; T kept moves 648 (5%) and 684 (20%), T re-derived
  at 20% 399; no confident file changes in any comparison (a confident
  detection's hits moved by up to 36% at T kept, a low-hit one). At 262 tracks a fixed T did no better
  than today's rule after a 12-file prune (sweep queries identical: 229
  under today's rule, 191 with T, of 720; a prune of 4.5% of the library
  moves most fits either way).
- **What it does not do.** A list holding a pruned file's postings
  shortens and can cross T (3 such lists per prune in the whole index,
  and T was derived after both prunes, so the second tests a threshold
  chosen after it). T removes only the moves caused by the cut itself
  moving. So a prune does not move nothing: the first of the two moved
  more sweep queries under T than under today's rule (13 against 7), the
  scans' confident fits moved more (15 detections against 8), and at 5%
  growth a kept T moves about twice as many queries as today's rule.
  Exact copies add postings, no hashes; real growth is not shown.
- **What an ADR would decide.** A posting-count cut in the saved
  index's header (format 2 of ADR 0011), with a growth rule (10% here);
  how a leave-out run uses it; and whether a one-time difference from
  today's rule (186 of 720 sweep queries, no confident file) is
  acceptable.
- **Recommendation.** The registered conditions hold (the tracing
  for the sweep was run, for the scans it is an inference), so the ADR
  may be written, but the case for it is modest: under today's rule a prune
  moved no confident answer in any of these runs, and `docs/session-rules.md`
  already has a one-step check that attributes the moves. Keep ADR
  0014's rule unless prunes or their checks become a routine cost.

### 12. The invariant engine's reference quota (since 2026-12-06)

- **Question.** Whether quota 40 (`--invariant-variant
  query-dense+quota-40`: version 1 with 40 reference triplets per second
  of anchor time instead of 20) becomes the invariant engine's next
  version and default. The ladder and the product are not affected.
- **Evidence.** Experiments 0410-0413 (session 98). At NAS scale the
  weakest right answer over the strongest detection with no known
  relation rises from 1.00-1.68 to 2.10-4.43 on five seen seeds, and to
  3.25-3.34 on two fresh ones under a NAS rule of 128 hits, with no
  confident detection without a known relation and no right answer of
  version 1 lost. At 262 tracks, under its own rule (100 hits): 5,018
  right, 0 wrong, 87 of 419 related versions named (version 1: 5,000; 0;
  147). Cost: twice the index (39.24 postings per second; about 4.8 GB
  at NAS scale against 2.42 GB) and twice the postings a query reads;
  search about twice as slow on a shared machine. A common statement
  of the rule for both quotas in scaled hits, "A58 or T3-44", met a
  registration on fresh seeds at both sizes (0485-0487); it is a
  candidate in `docs/calibration.md`, not a constant in the code.
- **What adoption would need.** A new constant pair for the profile
  (`Design::VERSION_2` or a changed `VERSION_1`, a decision in itself:
  version 1's results stay reproducible by name), its 262-track rule
  (100, 95) as the default rule and a choice of which rule applies at NAS
  scale (128 met one registration on two fresh seeds); `docs/calibration.md`,
  the design note and the reports' directories. The stores do not
  change: the index is built from the same event points.
- *Recommendation of 2026-12-06 (replaced below, 2026-12-17):* adopt quota 40 as the invariant engine's next
  version, under its 262-track rule, with the NAS-scale rule kept as a
  measured, opt-in value until a second registration on fresh seeds
  confirms it. Quota 60 adds little over 40 for 24% more postings and
  exceeds the registered cost cap.
- **Refined event points on quota 40 are not a candidate** (sessions
  104 and 106, 0470-0473 and 0490-0493). `refined+query-dense+quota-40`
  held every bar at 262 tracks and N2-N3 at NAS scale, but failed N1:
  on the seen seeds its smallest NAS margin over detections with no
  known relation is 1.68, below quota 40's 2.10. It left the tree; the
  recommendation above is unchanged. Its stores stay on disk until the
  user decides: `work/invariant/peaks-nas-refined/` (3.8 GB) and
  `work/invariant/peaks-262-refined/` (27 MB), with
  `work/s101/invariant-other-refined/` (11 MB); deleting the three
  directories frees the space and affects nothing in the tree.
  *2026-12-15:* keep them for now. The pair that decided N1 shares audio
  by ear, and with it counted as related the same reports give 3.16
  against quota 40's 2.50 (0493, added note). Whether to register the
  refined points again on new recordings is the user's decision.
  *2026-12-16 (session 115, 0570-0574):* registered again on 500 new
  recordings under the union at quota 40, with the user's approval, it
  failed one bar of five: 8 confident unresolved query-file pairs the
  base does not make (bar 0), all on relations the base also reports
  (the base makes 10 the candidate does not). It gained 97 damaged
  answers net (84 clusters up, 14 down), +91 of them at the half-bin speed, lost
  no clean answer and named no more related versions; at quota 20 it
  gained 83 (0573). The code left the tree again (`fae87cb`). The bar
  was one-sided (it counts the pairs added, not the 10 dropped; 8
  against 10 distinct unresolved file pairs), a defect of the
  registration (0574). Keep the stores for now: session 121's pooled-3
  (0631-0633) corrects another error of the same front end, and the
  two together are worth one new registration with a two-sided A1.
  Nothing in the tree reads them; `3c66ca3` restores the code that
  wrote them. To delete them later: `rm -r` the three directories
  above.
- *2026-12-16 (session 119, 0610-0616):* quota 40 under A40 or T3-36
  with pooling (C) was registered on 485 new recordings at NAS scale
  and answered 1,580 of 2,100 present-arm queries against 1,097 for
  quota 40 under the union, 1,126 for version 1 and 1,394 for the
  ladder (the three midpoint breaks give +215 of that lead; without
  them C trails the ladder by 29). It gained 483 answers, lost none,
  and added no wrong entry on fresh or development mixes. It failed K4
  as registered on one new pooled detection of a pair with no record
  of shared audio, which the base names on another condition (0613).
  The rule alone added 69 damaged answers and no such pair. **Since
  then:** quota 40 under A40 or T3-36 without pooling is the next
  research base, opt-in; no default changes until the user decides
  this item (0616). Pooling is item 16.
  *2026-12-17, decided in part:* see "Decided", the invariant engine's
  research base. Whether quota 40 becomes the engine's default stays open.
  *2026-12-17 (session 126, 0680-0683):* refined places on pooled-3
  (the pair, item 17) met every registered bar against the research
  base at the collection's size under R's own rule, which names no more
  related versions on the seen shared panels (175 of 419 against 181):
  +150 of 2,200 present answers on 200 new recordings (+75 under the
  high-pass, +74 under other damage, +1 under key lock, clean level; 30 s
  excerpts), no new recording-file pair on the absent arm, one
  unresolved relative pair added and one dropped, wall time and memory
  similar on a shared machine, an analysis about three times version
  0's in a synthetic probe. Session 126 recommended making the pair's points the
  research base's (R on `peaks-nas-pooled-3-refined`, opt-in, no default
  changes); the refined stores of item 12's earlier note may then be
  kept as the pair's twins or deleted (below, item 17).
  *2026-12-17 (session 131, 0730-0735):* the pair, frozen, on the
  night's other tests: at 60 s it leads the ladder under heavy noise
  only, as R does; it meets the criterion for closing R's high-pass deficit (118 against the
  ladder's 120, R 101), not broadcast's; it is level with R on real
  pieces and whole mixes and adds 40 plays on UnmixDB, naming one unresolved VIP pair (as R) and documented
  relatives. It improves R where R is useful (short damaged audio) and
  used about twice R's CPU in the generated-mix and UnmixDB runs.
  Session 131 found that session 126's recommendation held for
  research and that nothing that night argued for a default or a
  product use.
- **Recommendation (2026-12-17, session 133; design note 43).** Decide
  item 19 first, since a default version matters only if the engine
  stays a product candidate. For research, make the pair's points the
  research base's (R on `peaks-nas-pooled-3-refined`, opt-in). Adopt
  quota 40, with the pair's points, as the engine's next default version
  only if item 19 keeps the engine as a candidate beside the ladder.
  Tonight it added plays of a minute to the ladder's only under heavy
  noise (0691, 0721, 0731); it found more of UnmixDB's short plays
  inside generated mixes at the engines' own rules (0705), not measured
  at an equal cost.

### 13. The invariant engine's search past 8% of speed (since 2026-12-06)

- **Question.** Whether the invariant engine's search fits lines over
  0.80-1.30 by default (`--invariant-speeds 0.80..1.30`, opt-in since
  session 100) instead of the ladder's 0.92-1.08. The ladder and the
  product are not affected.
- **Evidence.** Experiments 0430-0435 (session 100). The hashes keep 0.18 or more of their native hits over 0.80-1.30 (0430). For version
  1, every registered bar held: no confident answer lost or added inside the old range at 262 tracks and NAS scale, the strongest detection without a known relation unchanged at NAS scale,
  past 8% on a fresh seed 450 and 414 of 480 queries (turntable, key
  lock) at 262 tracks and 455 and 417 at NAS scale with no confident
  detection without a known relation, 1.21 times the search time at 262 tracks and 1.44 at NAS scale
  (decoding and analysis, most of a query's time, do not depend on the option); on
  UnmixDB's open half (seen) 57 of the 208 plays past 8% instead of 14,
  none lost within 8%, no wrong entry. For quota 40 two registered bars failed at NAS scale: its search took
  1.90 times as long, and a related recording (The Nine's Evol Intent VIP,
  verdict `different`) became confident on one query whose alignment
  lies just past the ladder's end. The ladder over the same range would
  try three times its rungs. Session 103 (0460-0462) read the hash's
  band field across its edges to reach further (0.75-1.35: 234 of 240
  fresh turntable queries against 152); it lost answers the range
  alone keeps and failed its registration, so it does not change this
  item.
- **What adoption would need.** `SpeedRange::Wider` as the default of
  the invariant profile (a new version, or a changed version 1, which
  keeps the ladder's range reproducible by name); the design text and
  report directories follow. Related recordings whose speed differs
  from the played one's by a few tenths of a percent would then be
  named at the range's ends as they are inside it.
- **Recommendation.** Adopt for version 1, the profile it was
  registered and met on. For quota 40, decide item 12 first; the
  failure is a known related pair at the old range's edge, not a
  detection without a known relation.

### 14. The union "A58 or T3-44" as the invariant engine's rule (since 2026-12-15)

- **Question.** Whether the union becomes the invariant engine's default
  rule for version 1 (and for quota 40 if item 12 is adopted), in place
  of the profiles' own rules in hits (50; 100 at 262 tracks and 128 at
  NAS scale). The ladder and the product are not affected.
- **Evidence.** It is in the harness, opt-in, as `--invariant-rule
  a58-or-t3-44` (session 112, 0540): the replay of session 108's fresh
  runs gives the same detections and session 108's totals exactly. On
  fresh sweeps, `robust` and mixes it made no detection of no known
  relation confident, lost none of A58's answers and gained 83 and 112
  damaged `robust` answers over A58 (0486); against the own rules 39 and
  42 gained, 1 and 5 lost. The sweeps and the mixes gain nothing, and
  no brief play on fresh mixes. On UnmixDB's open half (seen) 2,828 and
  2,694 whole plays against A58's 2,734 and 2,567, no wrong entry
  (0487). On a NAS-scale panel of 540 recordings never used as queries
  (session 109, 0511-0514) it gained 30 damaged answers over A58 for
  version 1 and 70 for quota 40, none lost; with the recording's cluster
  left out it made confident exactly A58's detections of other files for
  version 1 and 3 more for quota 40, on two pairs already named, and
  that panel's null failed for every invariant rule through same-titled
  files without a verdict. Its cost on related versions (0542, seen): on the shared
  development panels with the played file left out it names a related
  version on 159 and 124 of 419 queries, against 147 and 87 under the
  own rules and 120 and 65 under A58 (the ladder: 105); all of the
  increase over A58 comes from T3-44. Its setting rests on one observed
  jump (38 / 33), and the fresh sweeps' strongest detection of no known
  relation (27) did not test it hard. After the listening of 2026-12-15
  (session 122, 0640-0644) that 38 was Bullet Time on The Nine, now
  `different`: version 1's strangers with no record of shared audio
  reach 41-42 against T3-44 (pairs whose titles name no relation),
  while quota 40's reach 28 scaled hits (56 hits), so quota 40 is fairly served by A40 or T3-36 (80 hits in 3
  windows, or 3 windows of 10 hits summing to 72), which met its
  registration on 777 recordings (772 never queried before): +61 damaged answers over the
  union, none lost, 10 more queries naming a relative, all recorded
  relatives on the relatives arm; on session 105's shared panels it
  names a related version on 181 of 419 queries.
- **What adoption would need.** The union as `INVARIANT_RULE` (or a
  profile's own rule) in `confidence.rs`, a new version of the profile
  or a changed version 1 so that earlier results stay reproducible by
  name, the reports' directories, `docs/calibration.md`, and an ADR if
  the product ever used this engine.
- **Recommendation.** Keep it opt-in. Its gains are damaged and blended
  queries; its cost is more related versions named, which matters for
  a tracklist and which no bar so far limits. Before a default, a
  registration that bounds related versions named on panels not yet
  seen, and a stronger test of the margin than 27 against 44. Since
  session 122: the rule should be stated per quota, A40 or T3-36 for
  quota 40 if item 12 is adopted; version 1's T3-44 lies at its
  strangers, and D4's setting for it (A54 alone) would cost 4.7% of
  its present answers on the seen panels.
  *2026-12-16 (session 119, 0613, 0616):* on 485 new recordings
  A40 or T3-36 on quota 40 again added only answers (69 damaged ones,
  none lost) and made no confident pair without a record of shared
  audio, which supports stating the rule per quota as above.

### 15. The invariant engine as the ladder's first pass (sketch, since 2026-12-16)

- **The question.** Should `identify` run the invariant engine first
  and search the ladder, window by window, only on the rungs near its
  confident answers, every rung elsewhere? The ladder's rule would still
  decide every answer, so no title would rest on the invariant engine.
- **The evidence** (session 118, 0600-0605). The ladder kept every
  confident play on 806 plays (the development mixes at NAS scale and at
  262 tracks, 64 new generated mixes), at least 99.77% of the confident
  seconds, and added nothing. By the registered charge (the invariant analysis at 8 times its wall
  time) the cascade's search cost 75.8% of the ladder's at NAS scale
  with quota 40 and 61% with version 1, against a registered 75% and a
  budget of half; at 262 tracks the process CPU differed little. The schedule left the tree (`bb5ae19`).
- **An ADR sketch, if the cost ever passed.** Context: by a linear model the
  ladder's search is 99.7% per rung at NAS scale. Decision: a second store of
  event points (about 0.9 MB per hour of audio) and a saved invariant
  index beside the ladder's, both loaded by `identify`; the invariant
  pass under its union rule names rungs (nearest rung and 3 either
  side, both ladders, a spread of 3 windows, edges on every rung) and
  files; the ladder searches those rungs and, where a named file is
  not confirmed, its windows again on every rung. Consequences: two
  indexes in memory (separate processes peaked at 5.1-5.2 GB for the
  ladder and 5.7-5.9 or 10.5-10.9 GB for the invariant pass by quota;
  one process holding both was not measured), a saved
  invariant index to build and check against the files (none exists;
  building one takes about 850 CPU s), about 1.2-1.3 times today's search
  on a mix neither engine knows (a projection, not a bound), and the union
  rule in the product's code, used only to choose rungs.
- **Recommendation.** Do not adopt. The saving (a quarter of the
  ladder's search with quota 40, two fifths with version 1) does not
  pay for a second store, a second index and its memory. A proposed criterion for reopening:
  a first pass that costs well under a fifth of the ladder's search,
  registered on data these runs did not use.
- *2026-12-16 (session 119, 0615):* another order, estimated from
  saved reports: the composed candidate's confident answers accepted
  first and the ladder searching only what they leave. On the panel's
  present arm it would answer 1,813 of 2,100 queries against the
  ladder's 1,394, losing 6. It would lose 5 short plays of fresh mixes
  and keep every development line. The estimated charge is 31.5-38.7%
  of the ladder on the development mixes and 53-56% on harder material.
  The first pass alone costs 31%, so the criterion above is not met.

### 16. Pooling across a break beside quota 40's rule (since 2026-12-16)

- **Question.** Should the next research base be quota 40 under A40 or
  T3-36 alone (R), or R with pooling across one break
  (`--pool-breaks`, opt-in in the harness since session 119)? Both
  stay opt-in either way; the ladder and the product are not affected.
- **Evidence** (session 119, 0613, 0616; the same 485 new recordings).
  Over quota 40 under the union, R gains 69 damaged answers, pooling
  alone 414 break answers (146, 140 and 128 of 150 midpoint skips, cue
  jumps and loops), both 483; none loses an answer. New relatives'
  query-file pairs over the union: R 15, pooling alone 30, both 45;
  queries of the relatives arm naming a (c) or (d) file: union 77, R
  87, pooling alone 98, both 108. Pooling makes one detection with no
  record of shared audio (Concord Dawn - Morning Light named as its
  ChaseR Bootleg, on the loop), which failed K4 as registered; the
  union names the same pair on that recording's blend at -6 dB. The
  ladder on the same arms names a group (d) file on 9 absent and 69 relatives queries (C 6 and 102), with no pair lacking a record (0618).
  Added 2026-12-16 after session 124: with the same pooling for both
  engines and cuts placed at random, the ladder leads (364 of 400
  breaks against 245; 0662-0663); pooling for the ladder is item 18.
- **What adoption would need.** For R: version 2 of the profile (item
  12) with A40 or T3-36 as its rule (item 14). For pooling as well: the
  Morning Light pair heard, and a registration of pooling on new
  recordings with K4 stated as a comparison of recording-file pairs or
  of query-file detections, chosen beforehand.
- *Recommendation of 2026-12-16, decided in part on 2026-12-17 (R
  without pooling is the base; see "Decided"):* R as the base, as the adviser proposes; pooling
  kept opt-in until the pair is heard and it is registered again. Its
  gain is large but limited to breaks, which this panel weights
  heavily.
- **Recommendation (2026-12-17, session 133).** Register pooling for the
  invariant engine no further: the gain across breaks is the pooling's,
  and the ladder takes it as well (0663); its product question is item
  18. Pooling stays opt-in in the harness.

### 17. What the next NAS store of the invariant engine holds (since 2026-12-16)

- **Question.** Which event points the next store of the NAS collection
  holds: pooled-3's (session 121, being built as
  `work/invariant/peaks-nas-pooled3`), or the same front end with
  refined places, which serves both pooled-3 and the pair (session 123).
- **Evidence.** A store of refined places carries the whole store in
  it: a profile with whole places reads it with
  `--invariant-refined-records` and makes the same postings and
  fingerprints (0650, by construction and a core test; 0653 on the
  262-track library). The two stores are the same size (27 MB at 262
  tracks under all four front ends; 3.8 GB at the collection's size for
  version 0's and refined points) and cost the same to build (the
  refinement adds two parabolas per point; 5.9 CPU seconds per file for
  the pair, 0654). The pair's true hits compose almost multiplicatively
  with pooled-3's (0651: +43.6% at the half-bin speeds, +59.5% under the
  high-pass against the base), though one registered bar failed (the 2
  kHz low-pass, pooled-3's own loss). Answers at 262 tracks: 0652.
- *Recommendation of 2026-12-16, carried out:* build the next NAS store with refined places on
  pooled-3 (`--invariant-variant refined+query-dense+quota-40
  --invariant-front-end pooled-3 invariant-store --sources-from
  "$HOME/.local/share/gunfinger/nas-dnb-peaks"`, into
  `work/invariant/peaks-nas-pooled-3-refined`). A pooled-3 store
  without offsets cannot be extended to the pair later; every record
  written to it so far would have to be written again. The NAS-scale
  registration a later session needs is in 0655. A shorter frame for the
  upper octaves (0654) would change the points, so it too would need a
  store of its own and a screening first.
- **State (08:35).** The night's orchestrating thread started this
  store with build `work/bin/s123-b` (`work/night-2026-12-16/nas-store-pair.sh`,
  log `work/night-2026-12-16/logs/nas-store-pair.log`). Whether it
  replaces `peaks-nas-pooled3` for good, and the NAS-scale panel, stay
  for the user.
- *2026-12-16, 13:34:* the store is complete: 40,666 records, none
  failed, 63,030,626 event points, 3.7 GB
  (`work/night-2026-12-16/logs/nas-store-pair.log`).
- *2026-12-17 (session 126):* the store checked (ten records extracted
  again, byte-identical) and searched: the pair met every bar of 0681
  against R at the collection's size, pooled-3 alone too with half the
  gain (0682, 0683); session 131 searched it again on the night's
  other tests (0730-0735).
- **Recommendation (2026-12-17).** Keep
  `work/invariant/peaks-nas-pooled-3-refined` and
  `peaks-262-pooled-3-refined` (with
  `work/s126/invariant-other-pooled-3-refined`, 10.5 MB) as the pair's
  stores. Can be deleted, which the orchestrating thread or the user
  does: `work/invariant/peaks-nas-pooled3` (partial, 792 MiB; nothing reads
  it now), `work/invariant/peaks-262-pooled-3` and
  `work/s121/invariant-other-pooled-3` (pooled-3 without offsets; the
  refined twins serve pooled-3 through `--invariant-refined-records`).
  `peaks-nas-refined` and its 262-track twin (refined places on version
  0's points, item 12) are no longer a candidate of their own; delete
  them unless the user wants refinement alone kept as a reference.

### 18. Pooling across one break in the ladder (since 2026-12-16)

- **Question.** Whether the product engine should accept a play split by
  one break (a needle skip, a cue jump, a loop) when its lines on both
  sides are strong but neither side alone fills three windows.
- **Evidence.** Experiments 0660-0663 (session 124). Over the ladder's
  first-pass lines, session 116's constraints with the ladder's amounts
  (lines of 20 hits, sides of 80, 240 over at least 3 windows, gap 5 s,
  slopes 0.004, jump 0.5-30 s): on 224 new recordings with cuts placed
  at random it answered 57 more of 400 breaks (307 to 364) in 36
  clusters, lost nothing and named no new file on any arm; on seen
  midpoint skips 145 of 150 against 55. No stranger came near the
  total on 485 seen recordings, so its margin is unmeasured. Not tested
  on real mixes.
- **What adoption needs.** The first pass's lines kept beside the chains
  in `search` (today only `trace_with`, which `explain` uses, keeps
  them); the pooled play as a third way to be confident, reported with
  both mappings; tracklists and confident seconds that take a play of
  two mappings; an ADR; both regressions; a registered test on real
  mixes with breaks and on the shared panels.
- *Recommendation of 2026-12-16, acted on (session 125):* keep it opt-in in the harness for now; worth a
  registered test on real mixes as the next step, since the gain is the
  pooling's and the ladder takes it as well as the invariant engine.
- *2026-12-17, decided in part:* the registered test on real mixes is
  approved (see "Decided"). Adoption stays open until its result.
  Which mixes it may search depends on item 6: the three development
  mixes are seen, and 0065's candidate mixes have no role yet.
  *Later that day:* the user agrees in principle to releasing some of
  the NAS's live sets for it, at a later time.
- *Session 125 (0670-0674), on seen material only:* on the three
  development mixes at NAS scale every qualifying pair overlaps a
  play the ladder already names, so pooling adds nothing, and it names
  no file of another recording there, intact or with every played
  recording left out. On the shared panels' development halves it
  failed its error bar: 13 occurrences of other remixes of one record
  (Fire), 242-272 hits against a total of 240, each a file the ladder
  alone names on another query of the same scenario (0673). On generated mixes one break never cost the ladder a play of
  2 minutes or more (0 of 386 breaks); it costs plays of 20-45 s often.
  The expected gain is the unknown rate of breaks inside plays times at
  most 0.8% per break in mixes of long plays.
- **Recommendation (2026-12-17).** Do not write the product code now.
  When the user releases live sets for development, register 0674's
  protocol, with the total derived again above 0673's related pairs:
  the traced ladder on each set, every pair outside a known
  play heard blind, at least 3 verified new plays in 3 sets before
  adoption is considered. Until then pooling stays opt-in in the
  harness.

### 19. The invariant engine's future after longer plays (since 2026-12-17)

- **Question.** Whether the invariant engine stays a candidate to run
  beside the ladder in the product, or is kept as a research record
  (ADR 0026) with no further development.
- **Evidence.** Experiments 0690-0694 (session 127). On 120 new
  recordings played 30, 60 and 90 s (every play cut from one render),
  R's lead over the ladder survives at 60 s on noise at 0 dB alone
  (44 against 9 of 120; at 90 s 75 against 27). At a minute the ladder
  answers every ride (120 of 120) and is level under clipping and the
  blend at -6 dB and ahead under the equal-level blend, high-pass and
  broadcast. On generated mixes whose every play rides, both engines
  find all 190 indexed plays; on short plays the ladder finds 13 that R misses
  and R 1 (0692, as 0614). R's search took about half the ladder's time
  on the same queries and twice its memory (indicative).
- **The night's other evidence** (sessions 128-132; design note 43
  reads it whole). On one-track pieces of 30 s cut from the three seen
  development mixes R answers 185 of 196 and the ladder 163; at 60 s
  the two differ by one piece and at 90 s they tie, and neither answers
  the tested pieces of 10-20 s (0721). At an equal count of related versions named, with the ladder
  at 131 hits, that lead becomes -1.5 points [-6.0, +2.5], and on
  session 127's panel at 30 s -2.2 [-5.8, +1.5]; only the ride and
  heavy noise survive both matched points (0741). Given the same second
  grid, the ladder finds 63 brief plays R misses and R 2 (0712). The
  pair's front end (item 12) leaves the 60 s picture as it is: noise
  alone, the high-pass closed to 118 against 120, broadcast behind
  (0731). On UnmixDB's plays of about 25 s R finds 2,795 of 3,542 and
  the ladder 2,368, not measured at an equal cost (0705, 0743). On the
  pieces R's search costs a third of the ladder's per hour of audio,
  at about twice the memory (0723; indicative).
- **What it would pay for.** Plays under noise within about 3 dB of the
  music's level (R's lead begins between +6 and +3 dB of signal over
  noise, 0694): R adds about 29% of such plays at 60 s (35 of 120 net,
  the 0 dB panel; 0694's descriptive levels give +32.5 points at +3 dB
  and +5.0 at +6 dB), so, if real plays behaved like these synthetic
  excerpts, a mix would need about three such plays an hour for R to add
  one play an hour. In the measured mixes (the three development mixes
  and 80 fresh generated mixes, 0614, 0692) R found one play the ladder
  missed, a short one without noise; how often real mixes hold such
  noise is not measured.
- **Recommendation** (session 127's, confirmed by the night's other
  evidence, session 133). Keep the engine in the tree as ADR 0026's research
  record and stop developing it as a product engine, unless the user
  has mixes with plays under heavy noise (crowd recordings, worn
  tapes) that the ladder misses; those would be the test to run. Its
  lower search cost on the pieces is no case by itself: on the
  development mixes and the 262-track generated mixes the ladder answers
  as often or more, with its saved index and calibration (0724, 0735);
  UnmixDB's short plays, where R finds more at its own rule (0705), are
  the exception not yet measured at an equal cost.

- *2026-12-19 (session 138, 0800-0805):* with rules chosen on
  development recordings for budgets of wrong names per hour and read
  on others (19,406 NAS-scale queries of six panels; retrospective),
  R leads at no registered budget at 30 or 60 s: at the most lenient
  one the ladder leads at 30 s (-9.5 points [-12.7, -5.8], mostly from
  six break conditions of sessions 119 and 124) and the engines tie at
  60 s (-0.2 [-2.8, +4.7]). By condition R keeps a lead under rides
  (+35 to +39 at 30 s at that budget) and, at the strict budgets,
  under heavy noise.

### 20. A second, lower confidence level for the ladder (since 2026-12-17)

- **Question.** Whether the product engine should name a track at a
  second level below its confident 240 hits in 3 windows, for example
  for plays of about 30 s, given that a related version named for the
  track playing is acceptable to the user (item 7).
- **Evidence.** Experiments 0740-0743 (session 132, saved reports). At
  131 hits in 3 windows the ladder names a related version on 181 of the
  419 shared queries, as the invariant engine's research base does, and
  on the tested 30 s excerpts answers as many as that engine, not the
  same ones (session 127's panel 763 against 739; real-mix pieces of
  30 s 188 against 185; at 240: 621 and 163). The cost on the NAS-scale
  arms: on 8,540 absent queries it names 6 unresolved group (d)
  recording-file pairs against 3 at 240, one of them, read post hoc by
  file names, an unrelated recording (Genotype - Code Reds named as
  Just Jungle - Bassline, 138 and 155 hits); on the 1,114 relatives
  queries 94 such pairs against 67; on real-mix pieces (24.8 h summed
  over overlapping pieces of 2.82 h of mixes) 11 piece-file pairs of
  documented relatives against none. Twice that one 155-hit candidate,
  about 310 (the register's factor of two), is a candidate point for a
  stranger-safe level, not an established one.
- **Session 135 (0770-0773).** On 3,000 new recordings left out of
  the index (intact 30 s excerpts), files sharing no artist or title
  with the query reach the ladder's 131 hits on 5 recordings (6 with the
  second grid) and 155 on 5; read by name (an agent's reading), 1 of
  them looks unrelated (2 with the second grid), at 216-230 and 131 hits (Undercover Business
  - Opera named as Cyba Space - I Bless The Day (Ray Keith Remix); MLO -
  New Generation as Universal Traveller - Midnite). The registered
  criterion for testing a second level at 131, 155 or 200 fails. The
  strongest apparently unrelated file is now about 230 hits, so the
  register's factor of two would put a stranger-safe level near 460, not
  310.
- **What a proposed test needs.** A frozen level H and its label (for example
  "probably" beside "possible"), derived on seen data from the
  strongest unrelated recording at NAS scale with a margin; fresh
  absent and relatives arms drawn by the ledger (at least 300 removed
  recordings), present arms at 30 s under the panel's conditions, and
  real-mix pieces; bars: no unrelated recording at the level on the
  fresh absent arm, documented relatives at most as many as the
  invariant engine's at its rule, and a gain on present 30 s queries
  with an interval over clusters above zero. Only then an ADR, the
  output format, and both regressions.
- **Short plays (session 134, 0761-0763).** A lower level does not
  serve plays of 15-25 s: lowered to 187 hits (the cost of the second
  grid, item 1) the ladder finds 1 more of 900 brief plays, and none
  more at any level down to 60 hits, while it names more unresolved
  relatives and cuts the stranger margin on 0712's absent arm from 126
  to 73 hits. Its gain
  stays on 30 s excerpts (seen real-mix pieces of 30 s: 183 of 196 at
  187 against 163 at 240).
- *2026-12-19 (session 138, 0802-0803):* on the test half of six
  NAS-scale panels the ladder's other false names (no verified or
  measured relation and no name link) stay at 0.01-0.04 per hour of query audio from 240 down to 100
  hits and rise to 0.59 at 60; related versions named rise from 1.18 per
  hour at 240 to 2.37 at 130 and 2.90 at 100, while 30 s excerpts found
  rise from 72.1% to 78.8% and 81.2%. A level near 100-130 would trade
  one to two more related versions per hour for 7-9 points at 30 s on
  these recipes; the unrelated tail of 0771 is not reduced by this.
- **Recommendation.** No change now. The level at R's cost is not safe
  on strangers on the evidence on disk (session 135 confirms it on 3,000
  new recordings); the gain seen is on 30 s
  excerpts only, and short plays are served by item 1's second grid,
  not by a lower level. Run the registered test only if answers for
  plays of about 30 s become a goal.

### 21. Releasing the evidence bundle (since 2026-12-20)

- **State on 2026-12-20.** The public part is released ("Decided"), with
  one question open on its licence; the private timed hits still wait
  for a decision.

- **Question.** Whether to release the evidence bundle of session 143
  (`work/release/2026-12-20/`, 56.1 MB, schema `gunfinger-evidence/1`,
  `docs/publication/`) with the website or a paper, and in which form.
  From it, `evidence_bundle.py check` regenerates every published value
  of 0712, 0742, 0760-0762 and 0802-0803 that it covers (0841); no audio,
  peak, hash, title or path is in it.
- **What it discloses** (0843). That files are versions of one track
  (clusters, families, the classes), by design; a lower bound on the
  collection (33,922 distinct candidate files of the NAS panels) and the
  share of duplicates among the files observed; nothing that names a recording without the key.
  **But** the committed experiment files name recordings beside their
  exact hit counts (for example 0742's Technical Itch - Relic at 639
  hits); a reader holding both can label those identifiers and follow
  them through every other query of the bundle.
- **Options.** (a) Release the bundle only with a public text that names
  no private recording with a strength (the website's pages, not the
  repository's history). (b) Release beside the repository and accept
  the disclosure for the named recordings, which the texts already
  disclose as being in the collection. (c) Drop the named recordings'
  queries and candidates, which breaks the counts that include them.
  Separately: release every candidate of the NAS runs (569,643) or only those at
  or above the floors the published curves need.
- **Conditions in any case.** The key in `work/s143/bundle-key.txt` stays
  private (a leaked key lets anyone test identifiers against guessed
  paths). A later bundle whose queries are public audio searched against
  the private collection carries timed hits only for public candidates.
- **Recommendation.** Option (a) for the website; decide (b) or (c)
  before a paper's supplementary material.
- **Session 152 (0930-0934).** The bundle to decide on is now
  `work/release/2026-12-20-b/` (237.2 MB): session 143's content plus
  session 137's fresh panel (9,000 queries), its search of session 135's
  3,000 absent controls, and session 141's 702 public plays; its check
  recomputes 0794, 0793's column, 0906 and 0851. Its public part
  (`2026-12-20-b-public`, 9.7 MB, UnmixDB only) discloses nothing
  private and could be released on its own. **A new disclosure** (0933):
  the timed hits of private queries are a recording-specific pattern
  (per-length medians: 98-99% of hit times repeat within 16 ms between
  two renders of one passage, against 36-40% for another recording), so a reader holding a
  recording and the open-source engine could probably test whether it is
  in the collection (an inference; no such test was run). This applies
  to session 143's 6,650 timed candidates too. Further options: (d)
  release private timed hits only after rounding their times (the
  replayed rules would then no longer be checkable exactly), or (e)
  release timed hits only for public material, and the private searches'
  candidates without them (0794's replayed rules, 0906 and the D4 split
  then cannot be recomputed).

### 22. Publishing the figure data and an audio excerpt (since 2026-12-20)

- **Decided 2026-12-20:** both may be published with the website
  ("Decided").

- **What.** Session 147 exported the data of three website figures
  (`docs/publication/figures/`, 0880-0883) and a 20 s Opus excerpt of
  "World of Fantasy (Beat Doctor remix)" by Psychadelik Pedestrian
  (CC BY 4.0; attribution in `audio/ATTRIBUTION.txt`).
- **Decision for the user.** Whether the website publishes the excerpt
  (the licence allows it with attribution) and the figure data. Figure 2
  holds data derived from tracks under non-commercial licences (no
  audio of them); figure 3 holds rates on the private collection and no
  file names.
- **Recommendation.** Publish both with the attribution, once the rights
  questions of 0821 that bear on the release are answered.

## Decided

- **2026-12-20: `identify --playback gaps` is an option (item 9, ADR
  0029, accepted).** The turntable ladder over the whole mix and the
  key-locked rungs only where it finds nothing confident, off by
  default. The default stays `both`, the user's choice of 2026-10-06;
  what a default would need is in the ADR.
- **2026-12-20: the shared panels' validation halves wait.** They stay
  unsearched until the rule to test is final: after session 156, and
  after the user decides whether a two-window clause is worth pursuing
  (0960-0962). They are then spent on one registered test.
- **2026-12-20: the paper is published on the project's website only.**
  No conference or journal submission is planned, so no anonymity rule
  or page limit binds the text or the site. The tool has done what the
  user needed it for; the remaining aims are to share the findings made
  along the way for researchers who can use them, and to show the work
  as product engineering and as development directed through agents,
  research record included.
- **2026-12-20: a website.** Session 158 builds it for
  `gunfinger.razorjack.net` (GitHub Pages, Astro as in the user's other
  project): an interactive explanation of the algorithm as its main
  content, the paper's draft marked as a draft, the findings, the public
  material, and a personal account of why the tool exists. Whether and
  when it is published is not decided; nothing is pushed or deployed
  before the user says so. The site may demonstrate the tool on the
  Stakka & Skynet Knowledge Magazine mix, as the README does (the
  tracklist, the output and numbers computed from it; the orchestrating
  thread reads this as not covering the mix's audio).
- **2026-12-20: where the bundle's public part goes, and a question on
  its licence (item 21).** The user gave the go to publish it and left
  the place to the website's session. The user also holds that evidence
  computed from UnmixDB counts as a derivative work. UnmixDB is listed
  as CC BY-NC-ND, and a no-derivatives licence does not allow sharing a
  derivative, so the two do not fit together as they stand. Until the
  user settles it, the site carries the recipe that regenerates the
  files from UnmixDB (0854), the manifest and the table digests, and the
  three data files stay out of the built site.
- **2026-12-20: the figure data and the audio excerpt may be published
  (item 22)** with the website, the excerpt with its attribution.
- **2026-12-20: the verdict lines of the listening of 2026-12-17 are
  approved.** The 13 verdict lines and 7 same-title lines proposed in
  `work/listening-2026-12-17/` (`proposed-pair-verdicts.txt`,
  `proposed-same-titles.txt`): Raiden - Pinball and its 2024 remaster
  are the same recording; twelve pairs are different recordings, seven
  of them with a same-title line (Terminal 2, Archive, Energy, Rising
  and Rise, Kloakin Devices, Made In Two Minutes, The Lycan) and five
  without (Morning Light and its bootleg, The Heather, Funktion, Dead
  Limit, Mind Control). The user decided that Morning Light and its
  bootleg get no same-title line. The lines go into
  `docs/pair-verdicts.txt` and `docs/same-titles.txt` in one step with
  the answers of the listening of 2026-12-20 (packs 13 and 14), because
  a change of either file needs the clusters run again and new
  regression baselines; until then scoring uses the frozen files.

- **2026-12-20: the night branch is merged.** `night-2026-12-19`
  (sessions 137-155, with session 136's code under them) is in master
  since `ccc0eff1`: every option it adds is off by default, and both
  strict regressions gave every report equal to its baseline
  (`docs/status.md`, "the night's state").
- **2026-12-20: the window rule in the product (item 1, ADR 0028).**
  `identify --window-rule shifted` (240 hits in 3 windows of the first
  grid or of the grid 5 s later, on one search's hits) is the product's
  option for short plays, off by default. It takes the place of
  `--shifted-windows` (the second search, ADR 0027), which leaves the
  product. The value `overlapping` is removed. `two-windows` is not
  offered: a two-window clause comes back only after a registered test
  of a threshold above 240 (0960-0962 suggest 380, fitted on seen
  passages). Session 156 carries this out.
- **2026-12-20: the evidence bundle's public part is released; the
  private timed hits wait (item 21).** The part built from UnmixDB's
  open half alone (`work/release/2026-12-20-b-public/`, 9.4 MB: the 702
  generated plays of 0851 in both arms, with their candidates and timed
  hits; no audio, no fingerprint, nothing from the private collection)
  may be published with the website. Whether the private queries' timed
  hits are released, coarsened or withheld (0933) is decided later, and
  until then nothing of the private part is published. Where and when
  the public part is put online is a separate step the user takes or
  asks for.
- **2026-12-20: the roles of five public mixes.** Of the mixes found by
  the review of 2026-12-19
  (`docs/research/2026-12-19-public-mixes-review-notes.md`): "Break the
  Mixter" volume 1 (electro breaks) and "Toucan Music presents 2010" are
  development material. "Break the Mixter" volumes 2 and 3 (drum and
  bass) and "Toucan Music presents 2017" are kept for the one final
  test with everything frozen; no session decodes, fingerprints,
  indexes or searches them or their source tracks before that test is
  registered. Session 140 downloads all five with a manifest.
- **2026-12-19: the work turns to publication.** The product does what
  it was made for. From now on about two thirds of the sessions' effort
  goes to what can be published (the harness, benchmarks, data,
  experiments and their record, for the website and possibly a paper)
  and about one third to the product. The literature review of
  2026-12-17 and its notes are the starting point
  (`docs/research/2026-12-17-literature-review-notes.md`).
- **2026-12-19: the split of the JKU Mixotic set.** Mixes 044, 222 and
  281 are development material. Mixes 123, 230, 275, 278, 282, 285 and
  286 are kept for one final test with everything frozen, together with
  UnmixDB's kept half; no session decodes, fingerprints or searches
  them, or reference tracks played only in them, before that test is
  registered. The set is not downloaded yet: the user cannot fetch it
  at present.
- **2026-12-19: the two-window control is run** (the notes above, "A
  control we have not run"): the second grid against a rule of fewer
  windows and against pooled 5 s steps at an equal cost, with the hits
  fixed and the grid's start moved.
- **2026-12-17: the invariant engine's research base** (items 12, 14 and
  16). Further invariant work starts from quota 40 under A40 or T3-36
  (`--invariant-variant query-dense+quota-40 --invariant-rule
  a40-or-t3-36`), without pooling. It stays opt-in: no default, profile
  version or product behaviour changes. The user accepted its two known
  costs: twice version 1's index, and more related versions named.
- **2026-12-17: pooling across one break in the ladder is tested on real
  mixes next** (item 18), as a registered test. Adoption in the product
  is decided after its result.
- **2026-12-17: another listening session.** Thirteen pairs left open by
  sessions 115-122 (`work/listening-2026-12-17/`), Concord Dawn -
  Morning Light and its ChaseR Bootleg first. Agents write no verdict
  before the user approves the lines.
