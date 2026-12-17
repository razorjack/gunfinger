# Session 127 brief: does the invariant engine's lead over the ladder survive a play longer than 30 seconds?

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md` (the first part, and
   item 2 of "Invariant sessions in priority order").
3. This file and `docs/session-127-checklist.md` (progress).
4. Experiments 0613, 0614 and 0618 (the lead on 30 s excerpts and on
   fresh mixes).
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 127: does the invariant engine's lead survive a play longer than 30 seconds?

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 127. Branch `s127-longer-plays`. Fresh seeds 2270-2279. Experiments 0690-0699. Design-note section 37. Ledger `exposed-127.json`.
- Yours: the length of an excerpt in `crates/gunfinger-eval/src/nas_panel.rs` and `scripts/analysis/nas_panel.py` (today fixed at 30 s). Session 125 edits `ladder_lines.rs` and `commands.rs`; keep your edits there small.
- Time: start about 02:40; WORK-DONE by about 06:30. This session decides what the rest of the initiative is worth, so its first result matters more than its completeness: report it by a one-page file `work/s127/FIRST-RESULT.md` as soon as it is scored.

## Why

On 30 s excerpts the invariant engine (R) answers more than the ladder under a 2% pitch ride (150 against 48 of 150), clipping (+28 -6), equal-level blends (+22 -11), a -6 dB blend (+18 -6) and noise at 0 dB (+18 -0) (0613, 0618). On 32 fresh generated mixes it finds no play that the ladder misses, and misses five short ones (0614). Plays in mixes last minutes; the ladder gets more windows there, and its chains already follow a ride (ADR 0021). Either the lead is a product of short excerpts, or the mixes do not contain the conditions. One cheap experiment separates the two.

## Steps

1. Let a panel play excerpts of 30, 60 and 90 s of the same recording, the longer ones containing the shorter one's audio where possible, so that the comparison over length is paired. Today's 30 s panels must render and score exactly as before.
2. Define the ride twice, and say which is which: the 30 s panel's ride in the middle of a longer play with steady speed around it, and a ride that continues at the same rate over the whole length (within the ladder's 0.92-1.08). Clipping, noise and blends last the whole length; the partner of a blend must be long enough. Add the high-pass and broadcast, where the ladder leads, and an intact control.
3. Register: about 100 to 150 new present recordings (long enough for 90 s at the speeds used), a smaller absent arm at 90 s (longer plays give strangers more windows too: their errors are part of the question), both engines on identical renders at NAS scale: R, and the ladder's default matcher (`--ladder-index`). The primary question, fixed in advance: at 60 s, on how many of the conditions ride, clipping, equal-level blend and noise does R answer at least 10 points more than the ladder, paired, with an interval over clusters above 0? The lead survives if at least two do. State beforehand what you will conclude for one and for none.
4. Beside it, whole mixes: `mixes --kind rides` exists (every play rides by 1-3% once), and the short scenarios; run both engines on a few fresh seeds at 262 tracks, with and without clipping or noise added to the rendered mix if that is easy, and count plays found by only one engine and the seconds covered.
5. Only if the lead survives at 60 s and it is before about 05:00: the adviser's continuation test for related versions on the same renders (does a named file go on along its line for one full window beyond the 30 s core; the known counterexample is Champa B's Handle Of Reality named while Haunted Spaces rides, 0618), registered separately, on the relatives the draw gives and on seen shared material.
6. The outcome, in plain words: for which plays is the invariant engine worth running beside the ladder, how many such plays per hour a mix would need to have for it to pay, and what that says about continuing. No answer is preferred; the user asked whether this engine has a future.

The reviewer should look for: renders that differ between engines or between lengths by more than length, a longer excerpt's better place in the recording counted as length, the partner's answers counted as the played recording's, and conclusions drawn from excerpts about mixes.

Your final message: the table by condition, length and engine, the primary answer, the mixes, the errors on the absent arm, and the judgment.

## State at the start

- Branch `s127-longer-plays` from master at `e278355` (the listening of
  2026-12-17 answered, its verdict lines proposed and not written).
  Sessions 125, 126 and 128 run beside this one on the same machine;
  every time given is indicative only.
- The research base R: `--invariant-variant query-dense+quota-40
  --invariant-rule a40-or-t3-36`, opt-in (decided 2026-12-17). The
  ladder: the default matcher on the saved NAS index (`--ladder-index`).
- The lead to test (0613, 0618, 30 s excerpts, 150 new recordings): R
  against the ladder on the pitch ride 150 against 48, clipping +28 -6,
  the equal-level blend +22 -11, the blend at -6 dB +18 -6, noise at
  0 dB +18 -0; the ladder ahead on high-pass (+0 -66) and broadcast
  (+4 -40). On 32 fresh mixes R found no play the ladder missed (0614).

## Plan (times indicative)

1. 02:40-03:30 Harness: lengths in `nas_panel.rs`, the two rides, a
   `--lengths` filter; the draw's design `s127` in `nas_panel.py`; the
   scorer `scripts/analysis/longer_plays.py`. Identity: a 30 s panel
   renders byte for byte as before.
2. 03:00-03:40 Pilot on seen recordings (seed 2271): both engines on
   the same renders, for checks and timing; sizes from it.
3. 03:40-04:00 Review (Codex `gpt-6.2-sol`, high), fixes, freeze;
   registration (experiment 0690) committed with the panel's digest.
4. 04:00-05:30 Renders; R and the ladder on the present arm at 30 and
   60 s; score; `work/s127/FIRST-RESULT.md`.
5. 05:30-07:00 R and the ladder at 90 s (present and absent arms);
   beside them, the whole mixes at 262 tracks (step 4).
6. Step 5 only if the lead survives at 60 s and it is before 05:00.
7. Write-up, review of the numbers, WORK-DONE.

## Decisions

- **D1. One panel, every length cut from one render.** Each excerpt and
  condition is rendered once at the longest length (90 s), with the
  condition applied over the whole of it (the noise level, the clipping
  peak, the blend's level, the filters), and the 60 s and 30 s plays are
  the middle 60 s and 30 s of that render. So a longer play holds the
  shorter one's audio sample for sample before encoding (checked on the
  pilot: correlation 0.99 or more between the decoded middle parts), and
  any change over length comes from added audio on both sides, never
  from another place in the recording. The excerpt's `start_seconds` is
  where the 90 s play starts; it is drawn clear of intros and outros as
  before (`start_of` with the longest length). Consequence: this panel's
  30 s plays are not 0613's renders (their levels are set over 90 s), so
  the comparison over length is paired within this panel only.
- **D2. Two rides.** `pitch-ride-2pct` keeps the 30 s panel's ride
  (+2% over 30 s from the panel's speed) on the middle 30 s of the play,
  with the speed held before it and after it (the held ride).
  `pitch-ride-2pct-throughout` rises at the same rate over the whole
  play (at 90 s from -5% to +1% around the panel's -3%), so its middle
  30 s are the same as the held ride's (the same source time and speed;
  the two 30 s renders correlate at 0.9999). The held ride is the
  primary ride: it is the 30 s ride placed in a longer play, and a DJ's
  ride ends; the ride throughout is the secondary.
- **D3. Conditions:** control, both rides, `clipping-12db`,
  `beatmatched-0db` (0613's equal-level blend), `beatmatched--6db`,
  `pink-noise-snr-0db`, `high-pass-1khz` and `broadcast` (where the
  ladder leads), at one speed, -3% (0613's). The pilot (seed 2271, 8
  present and 4 absent seen recordings, 224 queries; R 4:23 and the
  ladder 6:00 wall with 8 jobs, shared machine) ran without the blend at
  -6 dB; its speed left room to add it.
- **D6. Sizes:** 120 present recordings (inside the file's 100 to 150)
  and 60 absent, 3,780 queries per engine (3,240 present, 540 absent).
  From the pilot's times, about 2 h 15 min of NAS-scale search in all.
- **D4. Arms:** the present arm at 30, 60 and 90 s; the absent arm
  (cluster left out whole) at 90 s only; no relatives arm (the session
  file names none, and 0618 already measures both engines there).
- **D5. Run order for an early first result:** R, then the ladder, on
  the present arm at 30 and 60 s (`--lengths 30,60`); score and write
  `work/s127/FIRST-RESULT.md`; then R and the ladder at 90 s, both
  arms. One NAS-scale run of this session at a time.
- **D7. Whole mixes (step 4):** `mixes --kind rides` at seeds 2272 and
  2273 (8 mixes each) and the short scenarios at seed 2274 (32 mixes),
  262 tracks, both engines, R read from the chains of a run under the
  union as in 0614. Clipping or noise over a rendered mix would need new
  harness code (the stereo faults damage one channel only), so it is not
  run.
- **D8. Seeds:** 2270 the scored panel, 2271 the pilot (seen), 2272-2274
  the mixes; 2275-2279 unused.

- **D9. Review 1** (Codex `gpt-6.2-sol`, high, of the harness, the
  scorer and this brief, before the code commit; all eight findings
  taken): the bootstrap is seeded per cell, so that adding the 90 s rows
  cannot move a 60 s interval; `longer_plays.py digests` records every
  render's SHA-256 after the renders and before the first search, and
  the score checks them (the engines read the same files, which are not
  rendered again); on a blend a detection of the partner's cluster or
  its same-title files is `partner` even where a same-title line links
  the two (the score lists such excerpts); a ladder report with extra
  rungs is refused (an invariant run's `--pitch` is not in its report:
  the run scripts set none); the partner of a longer play is cut to the
  play before its level is set, and refused when it ends more than
  0.5 s early; the errors name every recording-file pair and the
  queries behind each direction; D6's count. Each length's render
  computes the 90 s play again (deterministic, same recipe); the
  digests and the pilot's nesting check stand for "rendered once".
  After the fixes, 28 renders of session 119's panel are again byte for
  byte as before. The pilot's blends were rendered before the partner
  fix; the pilot is development only.

- **D10. Step 5 is not run.** The primary answer at 60 s is 1 of 4
  (0691), below the two that the session file sets for the lead to
  survive, so the continuation test has no lead to protect.
- **D11. A scoring bug after the runs:** `composed.mix_label` did not
  accept the rides' render folder (`rides-seed-<seed>`), so the mixes'
  scores stopped with an error; the pattern now accepts a kind before
  `seed-` and keeps it in the key, which `mix_rows` builds from the
  report's `kind` (short mixes unchanged; 0614's seed 2191 scores as
  before). Reviewed in review 2.

- **D12. The orchestrating thread's requests.** At 04:35: drop step 5;
  with the time left, read from saved data (no new registration) how
  many windows each engine needs between 30 and 60 s, and at which
  noise level R's lead begins. The window lines need the ladder searched
  again on the registered 60 s renders with `--ladder-lines` (five
  conditions); the 0 dB panel's plays lie within 0.5 dB of one another,
  so the noise levels need a small descriptive panel
  (`work/s127/panels/s127-noise-levels-seed-2270.json`: the same 120
  present recordings, the registered 60 s plays' source audio, noise at
  +6, +3, 0 and -3 dB; R and the ladder). Both run after the
  registered runs (`work/s127/descriptive.sh`); the levels panel is
  read with `longer_plays.py score` (its SNR is the condition's), the
  registered 0 dB panel's spread with `noise`. At 05:30: keep the
  panel's renders (every length and arm) and the mixes' renders of seeds
  2272-2274 for session 131; the merging session deletes them later.

- **D13. Review 2** (Codex `gpt-6.2-sol`, high, of the numbers of
  0691-0693, FIRST-RESULT, section 37 and the code after `6635e9e`):
  every count agrees; taken: `windows` applies the group (a) or (b)
  rule to each traced file and refuses different renders; `noise` is
  stated for the registered panel only; section 37 no longer claims how
  soon either engine answers from a play's start or the cause; 0691's
  memory in decimal GB (11.1, 5.2); 0692's 3.5% (against R's seconds)
  and "indexed" plays; FIRST-RESULT's 39,928 s; `mix_label` keeps the
  mix's kind. 0694 (the descriptive runs) was written after this
  review and checked against its outputs by the session.

## Running now

- 04:32: the first half is scored (0691, `work/s127/FIRST-RESULT.md`),
  the mixes too (0692). R at 90 s is running, then the ladder at 90 s.
- 02:59: tmux `s127-panel` runs `work/s127/panel.sh` (renders, digests,
  R and the ladder at 30 and 60 s, then at 90 s; logs
  `work/s127/logs/{render,r-30-60,ladder-30-60,r-90,ladder-90}.log`,
  queue `work/s127/logs/queue.log`). tmux `s127-mixes` runs
  `work/s127/mixes.sh` (rides 2272 and 2273, short 2274; logs
  `mixes-*.log`). Both scripts skip a step whose log ends in `exit 0`,
  so either can be started again. After "first half done": score with
  `work/s127/score.sh` and write `work/s127/FIRST-RESULT.md`.
