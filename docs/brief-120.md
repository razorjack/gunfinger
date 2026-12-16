# Brief 120: the second record under a blend

Session 120 runs on the night of 2026-12-16, unattended, on branch
`s120-second-record` from master at `afc29e8`. The rules shared by that
night's sessions are in `work/night-2026-12-16/common.md` (untracked, in
the main checkout); they bind this session with `docs/session-rules.md`.
The session's file follows verbatim, then the state at the start, the
plan and the decisions.

## The session's file

### Session 120: the second record under a blend

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

- NN is 120. Branch `s120-second-record`. Fresh seeds 2200-2209. Experiments 0620-0629. Design-note section 30. (Session 119 is the last of tonight and takes section 29; it waits for you.)
- Yours: a new module of the invariant engine for the second pass and its harness option. Session 115 owns event points, 116 chains and the rule, 117 triplet selection in `hash.rs` (read its partner function, do not change its behaviour), 118 a new scan path.
- Time: start about 02:55. WORK-DONE by about 06:30.

#### Why

In a mix two records sound together for minutes, and the quieter one is where both engines miss most. A blend leaves the invariant engine about a sixth of its true hits (0340, 0411, 0441), and on new recordings it answers 90 of 200 equal-level beatmatched blends where the ladder answers 65 (0561). A triplet needs three event points of one record, but each anchor takes the two loudest points of its box, and under a blend these are often the other record's. Once the first record is named with its place and speed, the reference holds its event points: they can be mapped into the query and taken out, and the triplets formed again from what remains. No new store and no new audio analysis is needed. The ladder has an option of the same spirit (`--second-records`, experiments 0288-0289, whose cost and errors are worth reading; also 0284): say how this differs.

#### Steps

1. Bound the gain before building a search. On the seen blends of the screening (0340, 0441; equal level and -6 dB, beatmatched and not), at the known alignments: how many of the quieter record's event points survive as maxima, how many of its true triplets are formed today, and how many would form if the louder record's points were excluded from the choice of partners, or removed altogether? Also count the cost: the quieter record's own points removed because the two coincide. If an ideal removal gives under about 20% more true hits for the quieter record, stop and write it up.
2. Build the second pass, opt-in: for a confident detection, map its stored event points into query time and bin through the line of each window (not one line through the chain), mark the query points that coincide within the engine's tolerances, form the affected triplets again without them, search only the windows concerned, and score the second pass by itself under the unchanged rule. Never add its hits to the first pass's. Decide and record what happens to the first record's own other uploads, which will be found again. With the option off, reports are byte-identical apart from timings.
3. Develop on seen data at 262 tracks and NAS scale, then register once on new recordings at NAS scale: blends at 0, -6 and, as a harder case, -10 dB, beatmatched and plain, with both records indexed; each alone left out; and both left out (about 100 pairs present and 300 clusters absent). Score both records of a blend as right answers for this session, each with its group; the harness counts the partner apart, so state the scoring. Bars: more second records found by a margin justified from step 1, no first-pass answer changed, no new confident group (d) detection, and related versions within a small stated allowance. A first record named wrongly, or through a relative, is the dangerous case: give it its own negative arm.
4. Generated mixes (fresh seed) and the three development mixes at NAS scale (seen): do plays start earlier and end later, are seconds of two records gained, and what wrong entries appear? Report the cost in postings read and seconds.

The reviewer should look for: the truth used anywhere in the second pass, hits of the two passes added, points mapped with the wrong line or speed under key lock, the partner credited in one arm and not in another, and relatives of the first record passing as a second record.

Your final message: the bound from step 1, the design as built, each bar and its number, gains by level and kind of blend, wrong and related detections by name, the cost, and your recommendation for session 119.

## The state at the start

- Master at `afc29e8`: the listening of 2026-12-15 is in the verdicts,
  same titles and clusters; the regression baselines are
  `listening-2026-12-15-linux` and `listening-2026-12-15-linux-nas`.
- The invariant engine's base for tonight is version 1's dense query at
  quota 40 under the union "A58 or T3-44" (`query-dense+quota-40`,
  `--invariant-rule a58-or-t3-44`); version 1 (quota 20) under the
  union stays beside it.
- The screening's blend (0340, 0441) is an equal-level blend of two
  excerpts at one turntable speed, not beatmatched; on it the base
  finds 3.36 true hits per second against 15.57-19.60 on clean audio.
  On new recordings at NAS scale the union answers 90 of 200
  equal-level beatmatched blends, the ladder 65 (0561).
- The ladder's `--second-records` (0288, 0289) indexes a second record
  of a file (a repaired rip) beside its first: a change of the index.
  `identify --under` (ADR 0025, 0283, 0284) takes the first record's
  audio out of the query (a masked residual) and searches again; its
  mistaken-foreground arm printed related versions of the partner.
  This session changes neither the index nor the audio: it takes the
  first record's event points out of the query's event points and
  forms the triplets again.

## The plan (times are targets)

- 02:55-03:45 Step 1: the bound, an opt-in measurement in
  `event-survival` (seen recordings of the screening, seed 2026): the
  quieter record's points found, its true hits today, and with the
  louder record's points left out of the partners or removed; the cost
  in its own points. Stop if an ideal removal gives under about 20%
  more true hits.
- 03:45-04:45 Step 2: the second pass in the core, opt-in, its harness
  option, tests, review, commit; development on seen data.
- 04:45-05:45 Step 3: registration, then the NAS-scale panel of new
  recordings, scored.
- 05:45-06:30 Step 4 as far as time allows, the write-up, WORK-DONE.

## Decisions

- D1 (step 1's measurement). The bound is an opt-in mode of
  `event-survival` (`--second-record`, module
  `invariant/blend_bound.rs`) on the screening's 24 seen recordings
  (seed 2026), version 1 and the base side by side. Each excerpt is the
  louder record, the next one drawn the quieter, mixed at 0, -6 and
  -10 dB; plain (both at the louder record's turntable speed, as
  `robust`'s `blend`) and beatmatched (`robust`'s recipe, which now
  also returns the partner's place: `placed_partner`), at `robust`'s
  two speeds. The louder record's points are mapped by its true place
  (the render's offset found as `survival` finds it); a query point
  within 2 steps and 1 bin of one is marked, the tolerance within which
  `survival` counts a point found again. "Excluded from partners" keeps
  marked points as anchors; "removed" takes them out altogether. Under
  the dense query (no query quota) the two differ only by the marked
  points that are the quieter record's own.
- D2 (step 1's outcome, experiment 0620). Pooled over kinds and speeds,
  the base's true hits for the quieter record rise by about 18% at
  0 dB, 35% at -6 dB and 51% at -10 dB with the louder record's points
  removed; 2-8% of the quieter record's found points are taken with
  them. Over all conditions the gain is above the stop line of about
  20%, so the session continues; at 0 dB it is just under it. Counted
  against a threshold of A58's scaled hits over the excerpt's interior
  (a rough proxy for the rule, not the rule), the gain moves about 13
  of 96 quieter records over it at 0 dB, 1 at -6 dB and none at -10 dB:
  the margin of step 3 is set from that.
- D3 (the second pass, as built). `invariant::second`: for each
  confident detection (under the rule in force), its record's stored
  event points are mapped into the query window by window through that
  window's own line of the chain (a window of the chain's span without
  a line takes the nearest window's line, the earlier of two); a
  turntable line shifts the bins by its speed's shift, a key-locked
  line leaves them. Query points within the tolerance of D1 are
  removed altogether, the triplets formed again, and only the windows
  where a removed point lay in an anchor's box are searched. The pass's
  detections are levelled by themselves under the same rule; no hit of
  the first pass is added. The chain's lines now carry their speed,
  offset and playback (`ChainWindow`), which `--chain-windows` does not
  write, so its files do not change.
- D4 (the first record's own other uploads). The first record's own
  file is left out of its second pass's detections. Its other uploads
  (same cluster) are kept and scored apart as "the first record again",
  neither a second record found nor an error; a second pass is run for
  every confident detection, so a query whose first pass names two
  uploads of one record runs two passes.
- D5 (harness). `invariant-nas panel --second-record` (invariant engine
  only) lists each query's second passes apart (`second_passes`, with
  their share of the search time); without the option the report has
  no new field. A panel's partner may carry its own arm and cluster
  (`Partner::arm`), so that a blend can have one record left out; the
  panel check verifies such a partner's cluster as it does an
  excerpt's.
- D6 (scope: what is not done). Step 3's panel runs at NAS scale only:
  the panel command has no 262-track form, and the pilot on seen
  recordings stands for the development at 262 tracks. Step 4 is done
  only if time allows after step 3 (decided at 03:05; it needs the
  second pass in `mixes` and `invariant-nas scan`, which are not wired).
- D7 (the reviews). The code was reviewed twice before this commit
  (Codex `gpt-6.2-sol`, high). The first review led to: marking each
  window's query points only against the points mapped through that
  window's line (a point at a window's edge was masked by the
  neighbouring line); searching only the windows whose triplets
  changed (a window with an unchanged triplet set could lend the second
  pass evidence of the first); refusing designs with a query quota in
  the bound; explicit arms and clusters for every partner in the draw,
  which also refuses a blend of two related recordings; a report name
  of its own with the option. The second review led to the scoring
  rules of 0621: a second record counts only from a pass whose first
  record is one of the two played; a pass's detection of its first
  record's cluster is the first record again; the scorer checks the
  registered panel's digest, each report's system and one second pass
  per confident detection; version 1 also runs without the option. It
  also corrected 0620's pooled figure and units. One finding was not
  taken: the bound's beatmatched partner seeks by timestamps, which a
  change would also alter in `robust` and the panels; 0620 states it
  as a limit, with the evidence that its points are found as often as
  the plain blends'.
- D8 (the panel). Seed 2200 drew 27 clusters for the relatives arm, not
  40: the arm is kept at 27. One speed (-5%, the first of session 114's
  two) keeps the panel at 2,562 queries per run, so that four runs fit
  the night.
- D9 (running, 03:26). `work/s120/panel.sh` in tmux session
  `s120-panel` on build `s120-c` (`0f3ac76`): queue 1 the base then
  version 1 with the option, queue 2 the same without it; logs in
  `work/s120/logs/` (`queue.log`, `panel-*.log`). Of the 427 blends'
  partners, 117 could not be beatmatched within 10% and play plain in
  the beatmatched conditions (the render log's 351 lines over three
  levels). With the option off, a report of session 114's pilot (16
  queries) equals build `s114-final`'s apart from timings and the
  render paths' work directory (`work/s120/identity/`).
- D10 (step 4). Not done: the second pass is wired into the panel only,
  and wiring it into `mixes` and `invariant-nas scan`, with a review
  before the runs, does not fit after the panel's runs (about 04:45).
  Session 119 or a later session can take it if the panel's bars pass.
- D11 (step 4, revised at 03:45: there is time). The second pass is
  wired into `invariant-nas scan --second-record`
  (`invariant/second_record.rs`): the scan's search, then a second pass
  per confident detection; the union of answers is scored with the
  scan's own scoring beside the first pass alone, with each referenced
  track's credited extent and seconds, the seconds in which two
  referenced tracks are credited at once, the wrong entries and the
  cost. It runs on the three development mixes at NAS scale (seen
  data, the base under the union) after the panel's runs, together
  with the plain scan, whose detections the first pass must equal.
  Step 4 has no bars in the session's file; it is reported as
  measured. Generated mixes are not run (`mixes` is not wired).
- D12 (step 4's review, Codex `gpt-6.2-sol`, high). Taken: the scan
  form refuses `--ladder-count`, `--stretches` and `--search-work`
  (it searches the whole recording as the plain scan does without
  them); its first pass is labelled for `--chain-windows` as the plain
  scan's; the postings read by each search's lookups are counted
  (`second::postings_read`; the panel's report, made by build `s120-c`
  before this, gives fingerprints only); each pass counts its
  detections of the first record's own cluster apart (`again`), which
  stay in the union's score; the seconds of two records at once count
  credited detections of two distinct clusters, so one detection
  credited to two slots does not count; the corpus records are
  released early when the option is off.
- D13 (the outcome, 04:05). The registered primary failed B1 and B2
  (0622); version 1, the secondary, passed all five bars. By the
  registration and the night's rules the variant leaves the tree: the
  core's `invariant::second`, the bound's measurement, the panel's and
  the scan's options and `ChainWindow`'s line fields are removed; the
  commit that holds them all is `3cb5bbe`. What stays: the panel's
  partner of its own arm (a harness option a later session can use for
  blends with one record left out) and `second_record_panel.py`, which
  scores the saved reports. Version 1's pass is recorded as a lead for
  a new registration on fresh recordings; it is not rescued on this
  panel.
- D14 (the Two Faced entry, 05:15, at the master thread's request).
  Before the entry in razorjack's mix was written up as wrong, its line
  was placed in the file (`--positions` rerun of the scan with
  `s120-d`, `work/s120/positions.sh`) and compared with the first
  pass's play of the same upload and session 110's ladder scan. It
  continues the play's second line to within 0.001 s, so 0623 records
  it as aligned with the known play of the outgoing record, unresolved
  by ear, with the slot as the scorer's limit; no verdict written.
- D15 (the numbers check, Codex `gpt-6.2-sol`, high). Eight findings,
  all taken (session notes, "Session 120").
