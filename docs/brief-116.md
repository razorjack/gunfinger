# Session 116 brief: evidence across a break in a play, and the phase of the windows

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here), and the adviser's report
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`
   (its section on session 116 and the last section).
3. This file and `docs/session-116-checklist.md` (progress).
4. Experiments 0307 and 0561; the notes "Session 114".
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 116: evidence across a break in a play, and the phase of the windows

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

- NN is 116. Branch `s116-across-breaks`. Fresh seeds 2160-2169. Experiments 0580-0589. Design-note section 26.
- Yours: the invariant engine's use of `crates/gunfinger-core/src/search/chains.rs` (the ladder's behaviour there must not change), the rule's evaluation in `confidence.rs` for the invariant engine, `scripts/analysis/window_rule.py`. Session 115 owns the event points and `invariant/scale.rs`, 117 `hash.rs` and names in `variant.rs`, 118 a new scan path.
- Time: start about 02:55. WORK-DONE by about 06:30.

## Why

On new recordings at NAS scale the invariant engine answers none of 200 needle-skip queries and the ladder 72 (0561; also 0307). The skip splits one play into two chains of the same file at the same speed with another offset. Each chain touches two 10 s windows and the rule wants three, so evidence that is plainly there is thrown away. The same happens at a cue jump, a loop, a backspin back into the same record and an edit that cuts a section out, which are ordinary events in a DJ's set. In session 109's and 114's rules nothing pools such chains. Brief plays fail for a related reason: the windows have a fixed phase.

## Steps

1. Measure first, on seen data. The saved chain files of sessions 109 and 114 (`--chain-windows`, with `--positions` where used) hold detections only, after chaining has consumed lines, dropped single lines and suppressed overlaps, so they cannot settle the question. Trace every line of the seen needle skips before chaining: how often both true offsets have two lines, how often they share a window, and what each constraint below loses. Do the same for wrong files: the absent arm, other files on present queries, and the three development mixes.
2. Design the pooled decision. The adviser's proposal is a good start: keep the rule unchanged and, for a file that misses it, look before line consumption for two segments of adjacent windows with one jump between them. The second starts in the first one's last window or the next; the gap in the query is at most 5 s; the slopes agree within 0.004; the jump in the reference is bounded; each line and each side holds a minimum of scaled hits; a window that both sides touch counts once, with the larger side's hits. Keep both mappings and never fit a speed through the jump; report the two supported spans apart. For a backwards jump, do not count the same reference anchors twice. The adviser bounds the jump at 0.5 to 4 s: measure what longer cue jumps and loops would add and what they cost in chance pairs before you keep or drop that bound. Derive any constant from step 1's null and say how. If no useful rule separates from the null, stop here and write it up.
3. The phase of the windows, as a separate question with its own switch. Fit a second grid shifted by 5 s from the same fingerprints, and accept a play when either grid passes the complete rule; never add evidence across grids. Give every negative both chances. Measure on seen brief plays of 10 to 30 s what share of the misses this recovers and what it costs in fitting. Earlier two-window rules let strangers through at NAS scale (roadmap, "A minimum span instead of 3 windows"; 0136-0148, 0360-0365, 0480-0484): do not repeat those. If the headroom is small, close the question with the numbers.
4. Build what step 1 supports, opt-in, behind a harness option and reviewed. With it off, reports are byte-identical apart from timings.
5. Register and run once on new recordings at NAS scale: a present arm (needle skips of both signs, with the cut at the middle and away from it, for example at 9, 12, 18 and 21 s of 30, since a gain at the midpoint alone would belong to the recipe; cue jumps forward and back of 8 to 64 beats, a loop of 4 or 8 beats repeated, a control, a blend; 100 clusters or more) and an absent arm (300 clusters or more under the same conditions, since a break is exactly what gives a stranger its second chance). The recipes you lack are yours to add to the panel command, beside `needle-skip-2s`. Bars: a gain on the breaks stated in advance from step 1, no loss on control, no confident group (d) detection on the absent arm that the unpooled rule does not make, related versions within a small stated allowance, and the ladder's answers on the same renders beside. Include relatives of the played recording, and a strong shared passage followed by another track. Test phase and pooling apart before any combination. Also run the three development mixes at NAS scale (seen).
6. Say whether the same pooling would help the ladder, from its own saved detections only; change nothing in the ladder.

The reviewer should look for: a window counted twice, chains pooled that overlap in the query (two copies of the file, or a double), the ladder's chains changed, constants chosen on the registered panel, and the null given less freedom than the true case.

Your final message: the headroom in step 1, the rule as built, each bar and its number, gains and losses by kind of break, the null, the phase question's answer, and your recommendation for session 119.

## The state at the start

- Branch `s116-across-breaks` from master at `afc29e8` (the listening
  of 2026-12-15 merged). Started 02:40 on 2026-12-16 on CPUs 0-11 and
  16-27, beside sessions 115, 117, 118 and 120: every time is
  indicative.
- On new recordings at NAS scale the invariant engine answers none of
  200 needle-skip queries under every rule and the ladder 72 (0561);
  at 262 tracks 0 of 80 against 31 (0307). Each skipped play splits
  into two chains of two windows each.
- The invariant search (`invariant::search_traced`) fits up to three
  lines per asset and window, chains them with the ladder's
  `chains::detections` (consumption, no single-line chains) and keeps
  the strongest detection per moment of each asset
  (`search::traced_detections_of`). The harness levels detections under
  the union "A58 or T3-44" (`confidence::Union`) from each chain's hits
  per window (`chain_windows::record`).

## The plan, with times

- 02:40-03:00 reading; the harness: `--break-lines PATH` (every line of
  each search before chaining) and `--second-grid` (the same
  fingerprints searched on windows moved 5 s earlier, its detections
  written beside); the panel's recipes for breaks, a cut to another
  record and brief plays; design `s116` in `nas_panel.py`.
- 03:00-03:40 the pilot on seen recordings (seed 2169, plain ledger),
  quota 40 and version 1, under the union, with both options.
- 03:00-04:15 `scripts/analysis/breaks.py`: step 1's tracing, the
  pooled rule, the phase decision, the scoring; the review of the
  harness and the script (Codex).
- 04:15-04:45 step 1 and 2 on the pilot (seen); step 3's headroom; the
  rule's constants from the pilot's null; the registration committed.
- 04:45-06:00 the registered panel (seed 2160, `exposed-116.json`):
  quota 40 and version 1, then the ladder on the same renders; the
  three development mixes at NAS scale if a slot is free.
- 06:00-06:45 scoring, experiments, the review of the numbers,
  documents, WORK-DONE.

## Decisions

- D1 (02:50). The pooled decision and the phase decision are applied
  offline by `scripts/analysis/breaks.py` from what the harness writes
  (`--break-lines`, `--second-grid`, `--chain-windows`), not inside the
  core's search: the lines are written before chaining, so the script
  sees every line that the chains see. Session 119 can compose it from
  the same files; moving the rule into the harness is a later step if
  it passes. Reports and detections do not change with either option.
- D2 (02:50). The second grid is searched in the same run as the
  first, from the same fingerprints, so the phase costs one more
  search (its seconds are written per query) and no second analysis.
- D3 (02:55). Recipes added to the panel command beside
  `needle-skip-2s`: `skip<+-n>s-at<t>s` (the needle jumps n seconds of
  output forward or back at t s), `cue<+-n>b-at<t>s` (a jump of n beats
  of 60/174 s), `loop<n>bx<k>-at<t>s` (the n beats before t played k
  times in all), `cut-at<t>s` (the excerpt to t, then the partner from
  its own start, unmatched) and `brief<n>s` (an n-second play placed in
  30 s of silence at an offset under 10 s drawn from the seed). A beat
  is counted at 174 bpm in output time for every record: drum & bass
  tempos lie near it, and the matcher does not depend on the jump
  landing on a beat.
- D4 (02:55). Design `s116`: 14 conditions (control, needle-skip-2s,
  skip+2s-at9s, skip+2s-at21s, skip-2s-at12s, skip-2s-at18s,
  cue+16b-at12s, cue+64b-at15s, cue-32b-at18s, loop8bx2-at15s,
  cut-at15s, beatmatched--6db, brief12s, brief20s) at one speed, -3%,
  to keep the absent arm at 300 clusters within the night; files of
  180 s or more, so that the 64-beat cue jump has its audio.
- D5 (02:56). The pilot: seed 2169, seen clusters only (session 114's
  ledger), 40 present, 80 absent, 10 relatives; 1,820 queries.

- D6 (03:05). The pilot ran on build `s116-a`, the code of `912a13f`
  before the review's fixes, which touch the scan, help text and two
  recipes outside the design; the panel's path is the same. Identity
  (`work/s116/identity/compare.txt`): on session 114's pilot panel (4
  seen recordings, 3 conditions, 24 queries, version 1 under the union),
  build `s116-b` without the options and with `--break-lines
  --second-grid` gives reports and chain lines equal to `s114-final`'s
  (the code of master `afc29e8`) apart from time fields and the work
  directory.
- D7 (03:15). Step 1 on the pilot (seen; experiment 0580): every chance
  pair is stopped by the two-window sides. One-line sides (which would
  answer skips at 9 and 21 s) let chance files through (6 at version 1,
  up to 128 scaled hits; 3 at quota 40, up to 56.5): not taken. A slope
  tolerance of 0.008 adds a few answers and one more null pair: not
  taken. The jump bound: from 4 s to 60 s the chance null is the same at
  version 1 and adds one relative of 37 scaled hits at quota 40, while
  the cue jumps of 16 and 64 beats need more than 4 s: 30 s is taken.
- D8 (03:20; revised 03:36 after the review). The null is scored per
  recording: a group (c) or (d) file the pooled rule or the second grid
  names is "named on its control" when U names the same file on the
  control query of the same excerpt (the recording played alone and
  intact: the shared audio of an unclustered duplicate, an edit or a
  version shows there too), and "new to the recording" otherwise. Every
  strong null pair of the pilot is of the first kind. The bars count the
  second kind, as distinct recording-file pairs; every query-file pair U
  does not make is reported beside, for session 119's stricter count.
  The first version counted a file U named on any query of the excerpt,
  which let a blend's partner material exempt a file (review).
- D9 (03:25). The registered panel plays the 12 conditions of design
  `s116r` (`s116` without the brief plays): step 3 measures brief plays
  on seen recordings, and the pilot has them. Drawn with seed 2160 from
  `exposed-116.json`: 100 present, 300 absent, 23 relatives (the draw
  found no more under its rules), 5,076 queries
  (`work/s116/panels/s116r-panel-seed-2160.json`). The ladder searches
  the present arm only (1,200 queries; a file of the same name holding
  those excerpts, `work/s116/s116r-panel-seed-2160-present.json`), for
  the time.
- D10 (03:30). The registration, before any query of the panel is
  searched.
  - Systems, each run once on the same renders with build `s116-b`:
    the dense query at quota 40 under the union (U), the intended base;
    version 1 (quota 20) under the union beside; both with
    `--chain-windows`, `--break-lines` and `--second-grid`
    (`work/s116/panel.sh`); the ladder's default matcher on the present
    arm. Development mixes at NAS scale (seen) with quota 40.
  - Two variants, judged apart and never combined here: U+pool (U, and
    for a file no confident U detection covers there, the pooled rule of
    `breaks.py`: two segments of two or more linked lines in consecutive
    windows, the second starting in the first's last window or the next,
    after it in query time, a gap of at most 5 s, slopes within 0.004,
    a jump of 0.5 to 30 reference seconds at the gap's middle, each side
    at least 20 scaled hits, each line at least 5 scaled hits (the floor
    of `--break-lines`), 79 scaled hits over at least 3 distinct
    windows with a shared window counted once with the larger hits, the
    second side's hits on reference time the first holds discounted pro
    rata), and U+grid2 (U, or a detection of the grid moved 5 s that
    passes U on its own).
  - The primary comparison: each variant against U at quota 40, paired
    per query, on the present arm. Version 1 is scored by the same bars
    and reported beside; the outcome rests on quota 40.
  - Bars (quota 40), from the pilot (seen; there quota 40 gave 39 of
    40, +51.2, +90.0, +87.5 and +80.0 points): P1a, U+pool right on 60%
    or more of the midpoint needle skips; P1b, 10 points or more above
    the ladder on the same queries; P2, the skips back at 12 and 18 s:
    U+pool 20 points or more over U (paired gains less losses); P3, the
    cue jump of 64 beats forward: 20 points or more; P4, the loop: 20
    points or more; G1, the skips forward at 9 and 21 s: U+grid2 20
    points or more over U. For each variant: no query U answers lost
    (P5, G5), no confident group (d) file new to its recording on any
    arm (P6, G6), at most 2 group (c) files new to their recording (P7,
    G7); the query-file pairs of group (c) or (d) that U does not make
    are reported (P8, G8). The ladder's report must hold every query of
    the present arm once, of its default matcher. The skips forward at 9 and 21 s are reported
    for U+pool without a bar (one side has a single window there, which
    the rule refuses), as are the cue jumps of 16 beats forward and 32
    back, the cut to another record and the blend.
  - The panel's file has SHA-256 `5a122136261684c5d3dbeb70f7424a3acc0d017823a4c370ffb38d00b3a4a2a5`, the ladder's file of
    its present arm `8c43f604e07229d1d99429bec4cd049a8b82105535c28a8f79cf487abc4514b7`.
  - Scoring: `scripts/analysis/breaks.py score` (its `bars`), reviewed
    before its numbers are read; the clusters as on 2026-12-15
    (`docs/pair-verdicts.txt`, `docs/same-titles.txt`,
    `work/reports/library-nas-dnb-peaks/duplicate-clusters.json`). Each
    result says how many distinct recordings it rests on.
  - The phase question (step 3) is closed on the pilot's brief plays
    (seen; experiment 0580): no registered run.

- D11 (03:36). The review of `breaks.py` and D6-D10 (Codex
  `gpt-6.2-sol`, high): the exemption through any query of the excerpt
  (D8 revised), the per-line floor missing from D10 (added), a partial
  ladder report accepted (now refused), P7 and G7 counted query-file
  pairs (now recording-file pairs), and the cut not established as a
  strong shared passage followed by another record: the cut goes to the
  next recording of the arm, which on the relatives arm plays after the
  relative's excerpt without a check that those 15 s are the shared
  passage. That case stays a limit of this session.
- D12 (03:37). Under D8 as revised, the second grid fails G6 on the
  pilot (seen): 3 group (d) files new to their recording at quota 40
  and 2 at version 1, among them detections on intact control plays
  (relatives that the moved grid gives a third window). Pooling holds
  every bar on the pilot. The second grid is not rescued on these data:
  its detections come from the same registered runs at no extra search
  of the first grid, so the registered panel measures its bars once more
  as registered, and the outcome reports the pilot's failure beside.

## Running now

- Done: the pilot, the identity check, the renders and the development
  mixes (`work/s116/dev.sh`, 03:26-03:41).
- 03:50: `tmux` session `s116-panel` (`STAGE=search work/s116/panel.sh`,
  the registered panel): `panel-q40` and `panel-v1` at once under
  `nas-slot.sh`, then `panel-ladder`; logs in `work/s116/logs/`, the
  queue in `work/s116/logs/queue.log`. Then score with
  `breaks.py score` (reports under `work/s116/panel/reports/`).
