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

## Running now

- 02:57: `tmux` session `s116-pilot`, `work/s116/pilot.sh`: renders,
  then `pilot-q40` and `pilot-v1` under `nas-slot.sh`; logs in
  `work/s116/logs/`, the queue in `work/s116/logs/queue.log`.
