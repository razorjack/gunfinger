# Session 123 brief: pooled steps and refined places together, before another store is built

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `AGENTS.md`, `docs/session-rules.md` ("The invariant engine"), and the
   rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here; it binds this session).
2. This file and `docs/session-123-checklist.md`.
3. Experiments 0632 and 0633 (session 121, pooled-3), 0572 and 0574
   (session 115, refined; on branch `s115-refined-new-recordings`), 0641
   and 0644 (session 122, A40 or T3-36; branch `s122-rule-after-listening`);
   the adviser's last section in
   `/home/razorjack/Projects/opensource/gunfinger/work/advice/astra-2026-12-16.md`
   (it has no section on this session).
4. "Running now" at the end of this file.

## The session's file (verbatim)

    # Session 123: pooled steps and refined places together, before another store is built

    Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.

    - NN is 123. Branch `s123-pooled-and-refined`, made from `s121-upper-octaves` at `16346b4`. Fresh seeds 2230-2239. Experiments 0650-0659. Design-note section 33. No NAS-scale run and no panel of new NAS recordings: this session decides what the next store should hold.
    - Session 121 still works on its own branch (the 262-track protocol and a NAS store of pooled-3). Do not touch its branch, stores or tmux sessions. Session 119 composes and measures the candidate of tonight; its scored runs come first on the machine: at most 8 jobs for you, `nice -n 19`.
    - Time: start about 06:00 on 2026-12-16; WORK-DONE by about 08:45.

    ## Why

    Two changes of the front end gave large gains tonight. Session 121 (0631-0633): most tile maxima of the top octave are near-ties that the phase of the 8 ms grid reorders; taking the largest of three analyses per step (`pooled-3`) gives 49% more true hits under a 1 kHz high-pass and 12 to 14% more on clean audio. Session 115 (0572, branch `s115-refined-new-recordings`; code in `3c66ca3`): event points refined below a bin and a step gave 97 more damaged answers of 3,600 on new recordings, nearly all at half-bin speeds; it failed one bar, which counted the unresolved pairs it added and not those it dropped. They act on different errors, so they may add up, or the second may be worth little once the first is there. A store of the NAS collection takes hours, so the answer should come before the next one is built.

    ## Steps

    1. Bring the refinement (`3c66ca3`) onto your branch beside pooled-3. Say how a place is refined when a step's energy is the largest of three analyses 21 samples apart (the parabola in time needs thought: which of the three won is itself a finer time than the step; test the plain parabola on pooled values against using the winner's offset, if that is cheap). The store's identifier must name both. Settle the format question: can one store with refined places serve a profile that uses whole steps and bins, with results identical to a store without them? If so, the next NAS store can serve both and the choice need not be made in advance; show it on the 262-track library.
    2. Screen with `event-survival --before-quota` at quota 40 on the 24 screening recordings and the 24 confirmation recordings of 0633: base, refined, pooled-3, both. Conditions as in 0632, the half-bin speeds above all. Register first what counts as adding up (for example, the pair gives at least 80% of the product of the two single gains at the half-bin speeds and under the high-pass, and loses nothing beyond 2% elsewhere against the better single).
    3. The 262-track protocol for the pair, at quota 40, scored from its chains under the union and under A40 or T3-36 (session 122, branch `s122-rule-after-listening`, 0641-0644), beside the base, refined and pooled-3 on the same seeds (take saved runs where the build's behaviour is the same and say which). Count the queries naming a related version, and unresolved pairs in both directions: added and dropped, as distinct file pairs. Look at what the strangers reach with the stronger front end: 0641's procedure may give another setting; report it, derive nothing on registered data.
    4. The analysis' cost: pooled-3 takes about 2.5 times the base's. Measure the pair's, and try to cut it with identical output (only the bins from 880 Hz need three analyses; shorter transforms serve those bins). Timed runs are indicative on this machine.
    5. Recommend what the next NAS store should hold, its size and how long its build would take from session 121's measured rate (`work/s121/NAS-STORE-ETA`), and write the registration a later session needs for its NAS-scale panel, with two-sided error bars.

    The reviewer should look for: refined offsets taken from another analysis than the stored level, a tolerance looser for one arm, a whole-step reading of a refined store that differs anywhere, and gains multiplied that share the same recordings' noise.

    Your final message: whether the two add up, by condition; the protocol's counts and errors in both directions; the store format's answer; the cost; and the recommendation for the next store.

## The state at the start

- Branch `s123-pooled-and-refined` from `s121-upper-octaves` at
  `16346b4`; started 05:59. Session 121 runs its 262-track protocol
  (tmux `s121-q262`, seeds 2212-2215, base and pooled-3 under the union
  and rule 100,95, without `--chain-windows`), its shared panels and a
  NAS store of pooled-3 (`work/invariant/peaks-nas-pooled3`). Session
  119's scored runs come first: this session uses at most 8 jobs at
  `nice -n 19`.
- Stores read here, never written: `work/invariant/peaks-262` (version
  0's points), `peaks-262-refined` (session 104), `peaks-262-pooled-3`
  (session 121). New: `work/invariant/peaks-262-pooled-3-refined`.
- The orchestrating thread asked at 06:09 that nothing under `/mnt/atlas`
  be read before 07:00; this session reads nothing there at all.

## The plan (times are targets)

1. 06:00-06:45 step 1: the refinement on this branch, the time
   question, the format flag and its tests; the pair's 262-track store
   (6 jobs, from 06:14). Brief and registration.
2. 06:45-07:00 review (Codex), fixes, commit with the registration.
3. 07:00-07:40 step 2's screening on both sets of 24 recordings (one
   run each, the four profiles on the same renders).
4. 07:00-08:00 step 3: the four arms of the protocol with
   `--chain-windows` on seeds 2212-2215, and the format's identity runs;
   step 4's timings (`event-density`, 12 files).
5. 08:00-08:45 scoring, experiments 0650-0655, design note section 33,
   roadmap, notes, status, numbers review, WORK-DONE.

## Decisions

- D1 (what comes over from session 115). `git cherry-pick -n 3c66ca3`
  brings `Refinement` (`profile.rs`), the parabola below the grid
  (`events.rs`), the refined hash fields (`hash.rs`), the index's
  refinement check (`index.rs`, `invariant.rs`) and the harness's
  `refined` name with `variant::profile_of`. Left out, because session
  115's branch keeps them in its net change and session 119 merges that
  branch: the NAS panel's `broadcast` (`nas_panel.rs`) and
  `refined_panel.py` with its tests. The one conflict, `profile.rs`, keeps
  both new values (`upper` after the Q, `refinement` after the floor)
  and both tests. `Upper::LongerAtoms` stays: session 121 removes it on
  its own branch, and removing it here too would only add a conflict.
- D2 (the refined place under pooled steps). The refinement reads the
  same values the picker does: the 3 x 3 sums of the pooled energies, so
  the level, the 3 x 3 move and both parabolas come from one array and
  the offsets never from another analysis than the stored level. The
  winner's offset (which of the three analyses gave the maximum) was not
  coded: a probe (`work/s123/probe/time-probe.txt`, its diff beside it;
  synthetic Hann bursts at 20 sub-step places and five bins, not
  committed) places a burst's time by the plain parabola on pooled values
  within 0.013, 0.014 and 0.014 step RMS for bursts of 300, 60 and 30 ms (corrected by the numbers review)
  (single analyses: 0.013, 0.014, 0.021), while the winner's offset alone
  is quantised to a third of a step (RMS about 0.096 step). The pair's
  identifier is `... q=brown/36 upper=pooled-3 ... refine=parabola`.
- D3 (the format). A refined point is version 0's point (same tile
  maximum, same 3 x 3 move, same level, same order by whole place) with
  its step and bin moved by at most 31/64, and the engine reads every
  stored place as its rounded step and bin (`hash::EventPoint::from`);
  only a refined profile's hash reads the offsets. So a profile with
  whole places makes the same postings and fingerprints from either
  store; what kept it from reading one is the records' identifier. New,
  opt-in: `--invariant-refined-records` reads the chosen whole profile's
  records from its refined twin's (`front_end::records_id`; the three
  read sites in `invariant.rs`, `in_place.rs` and `scale.rs`; writing
  still uses the profile's own identifier, and `invariant-store`
  refuses the flag). Tested in core
  (`a_profile_with_whole_places_hashes_its_refined_twins_points_as_its_own`,
  Alike and pooled-3) and shown on the 262 library by identity runs (step
  3).
- D4 (the protocol's seeds and saved runs). The protocol runs on session
  121's seeds 2212-2215, with its panels and ladder witness sweeps copied
  into `work/s123/` (read only at source). Session 121's own runs lack
  `--chain-windows`, and T3-36 needs each window's hits, so all four arms
  are run again here with chains under the union (A40 or T3-36 is
  replayed from the chains); session 121's union runs of base and
  pooled-3 are then the check that this build behaves as `s121-c` does
  (detections compared). This session's fresh seeds are not needed for
  the protocol; seed 2230 is kept for any development run.

- D5 (the first review: Codex `gpt-6.2-sol`, high, on the uncommitted
  tree and `additivity.py`; seven findings, all taken). `invariant-nas`
  now takes `--invariant-front-end` (with `--invariant-rule` where it
  levels detections; `levels_invariant_detections` is the old test
  moved out of `choose_invariant_variant`), so that a pooled store of the
  collection, refined or not, can be read; a refined profile with a tile
  under +-3 steps is refused (`front_end::check`) instead of panicking in
  `FrontEnd::new`; the scorer pools postings per second as total postings
  over total reference seconds (AU4), compares the product's gain with
  5% after an epsilon, survives a bootstrap without a stable product,
  and checks each report's seed (2026, 2210); `cargo fmt`; and clippy's
  semicolon in `lost_points.rs` (the same one-character change session
  121 has uncommitted). The reviewer found the pooled level, the 3 x 3
  move and both parabolas reading one array, and the survival's
  tolerances the same for every arm. The pair's 262-track store had been
  built (06:14-06:18, build `s123-a`) before the review; none of the
  fixes touches how event points are made, so it is kept.

## The registration (written before any scored run)

Primary comparison: does the pair (`refined+query-dense+quota-40` with
front end `pooled-3`) add up, against refined and pooled-3 alone, each
against the base `query-dense+quota-40`.

Screening (step 2). Build of the reviewed, committed code. One
`event-survival --before-quota --lost-points` run per set, the four
profiles on the same renders: set S, `--seed 2026 --files 24` (0632's 24
recordings); set C, `--seed 2210 --files 24 --avoid` session 121's
screening report (0633's 24). Scoring `work/s123/additivity.py`
(copied to `docs/experiments/data/0651-additivity.py`). Ratios r of true
hits per second against the base (pooled hits over both sets, 48
recordings; same renders, so the ratio of hits): r_R (refined), r_P
(pooled-3), r_RP (the pair). The share of a multiplicative gain is
s = (r_RP - 1) / (r_R r_P - 1).

- AU1: half-bin speeds, s >= 0.80.
- AU2: high-pass 1 kHz, s >= 0.80.
- AU3: every other group (whole-bin, key lock, bass kill, broadcast,
  blend 0 dB, bass boost, clipping, low-pass 2 kHz),
  r_RP >= 0.98 max(r_R, r_P). In AU1 and AU2, where r_R r_P - 1 < 0.05,
  AU3's form is used instead (s is unstable there).
- AU4: postings per second of reference (whole-bin) within 5% of the
  base's.
- The two add up when AU1-AU4 hold. Reported beside, not as bars: each
  set alone; a joint bootstrap over recordings (2,000 resamples, within
  each set, every ratio recomputed on the same draw, so the product's
  shared noise is in the interval) of s and of q = r_RP / max(r_R, r_P)
  at the half-bin speeds and the high-pass; W, "the second change is
  worth adding", when q's 2.5% quantile exceeds 1 at the half-bin speeds.

Protocol at 262 tracks (step 3). Build as above; seeds 2212 and 2213
(sweep and half-bin speeds), `robust --seed 2214`, `mixes --seed 2215
--count 16`, every arm with `--chain-windows` under the union
(`--invariant-rule a58-or-t3-44`); A40 or T3-36 (0642's definition)
replayed from the chains. Arms: base (`peaks-262`), refined
(`peaks-262-refined`), pooled-3 (`peaks-262-pooled-3`), pair
(`peaks-262-pooled-3-refined`). Session 96's classes with the ladder's
sweeps 2212-2213 as witness; same titles count as right. The bars,
pair against pooled-3, under the union (primary) and again under A40 or
T3-36:

- Q1: sweeps at the half-bin speeds (2212 and 2213 pooled), confidently
  right: pair >= pooled-3 + 1 (refined's gain is at those speeds).
- Q2: sweeps at the sweep speeds, `robust`, and mixes (plays): pair >=
  pooled-3 - 2 in each.
- Q3: confident wrong 0 and class (iii) 0 in every pair run.
- Q4: distinct confident group (d) file pairs the pair makes and
  pooled-3 does not, at most those pooled-3 makes and the pair does not
  (both directions counted and named).
- The format (D3), shown on the same seeds: pooled-3 read from the
  pair's store with `--invariant-refined-records` gives detections
  identical to pooled-3 from its own store (sweep 2212 both speed sets,
  `robust` 2214, mixes 2215), and the base read from `peaks-262-refined`
  identical to the base (sweep 2212, `robust` 2214). Identical means
  every detection's file, hits, windows, speed and confidence.

Strangers (reported only): with each arm's chains, the strongest
detection of an unrelated file (class (iii) or group (d)) by A (3
windows, scaled) and by T3, as in 0641; nothing is derived from it.

- D6 (the protocol's queue under load, 06:41). Session 119's runs keep
  the machine's load near 80, and this session's runs at `nice -n 19`
  slowed to about 10 minutes for the base's `robust`. The queue is
  reordered at a step boundary (`work/s123/q262b.sh`, swapped in by
  `swap.sh` after the base's `robust`): pooled-3 and the pair before
  refined, and the identity runs (D3) trimmed to pooled-3 read from the
  pair's store on sweep 2212 at both speed sets and mixes 2215, the base
  read from the refined store on sweep 2212, then pooled-3's `robust`
  from the pair's store last. No arm, seed, rule or bar changes; the
  registration's identity list is cut to what the time allows, and the
  record says which ran.
- D7 (the scorer of the protocol, `work/s123/score262.py`). Written
  before any of its numbers were read; reviewed (review 2) before they
  are used. While its joins were tested on the base's four sweeps (06:33;
  the union's replay equals the harness's levels on every query), the
  base turned out to answer every indexed query of the four sweeps (540,
  360, 540, 360). Q1 asks the pair for one more half-bin answer than
  pooled-3; if pooled-3 also answers all 720 half-bin queries, Q1 cannot
  be met by any arm. Q1 stays as registered and is reported as failed for
  want of room if so; the screening (step 2) carries the half-bin
  question.

- D8 (review 2: Codex `gpt-6.2-sol`, high, of `score262.py`, before any
  of its numbers were used; six findings, all taken). The identity check
  compares whole reports (timing fields and the panel's file name left
  out; the panel's digest compared) and, between this session's runs,
  the chain files line by line, since `robust` reports keep no
  detections; the sweep join checks each detection's counted windows
  against its chain; the `robust` join refuses a chain line of another
  seed or a second line for one query and reproduces the harness's wrong
  counts; Q3 is read strictly, every confident detection of another file
  than the played one's cluster or title in a pair run counting as a
  confident wrong answer, the sweeps' class (ii) included; in `robust` a
  same-title credit is counted apart, as the harness does (ADR 0022), and
  a relation recorded for the blend's partner makes a detection group
  (c); a mix's detection matching no play is paired with the mix; Q4
  names the added and dropped pairs; the strangers are group (d) only (in
  sweeps class (iii)), as 0641 excludes recorded relations; Q2's sweep
  category pools seeds 2212 and 2213 at the sweep speeds, as Q1 pools the
  half-bin speeds, with each seed printed beside it. The reviewer found
  the rules' arithmetic exact and the same for every arm, and noted the
  base-from-refined `robust` identity run dropped by D6, which is
  reported as not run.

- D9 (a third queue, 06:50). The base's `robust` took over 17 minutes
  under the load, so the refined arm and the identity runs move to
  `work/s123/q262c.sh` (tmux `s123-q262c`), which starts when the
  screening ends and takes its 4 jobs; `q262b.sh` keeps the base,
  pooled-3 and the pair. Still at most 8 jobs in all.

- D10 (the protocol cut to the time, 06:54). Under the load a `robust`
  run of 3,250 searches advanced at about 60 searches a minute, so the
  base's `robust` (stopped at 06:54 after 1,460, not used) would have
  needed about an hour, and pooled-3's and the pair's longer. The
  primary comparison is the pair against pooled-3, so two queues of 4
  jobs run `robust` first: `work/s123/qB.sh` (pooled-3's `robust`, its
  sweeps and mixes, then refined's sweeps and mixes and the base's
  mixes) and `qC.sh` (after the screening: the pair's `robust`, sweeps
  and mixes, then the identity runs on sweep 2212 and mixes 2215).
  Refined's and the base's `robust` are not run here; under the union the
  base's comes from session 121's run if it finishes and this build's
  sweeps match session 121's (D4); under A40 or T3-36 there is none. No
  bar changes; what was not run is reported as not run.

- D11 (the pair's `robust` first, 06:56). Set C of the screening
  advanced at about 2.5 recordings in 10 minutes, so `qC.sh` would have
  started the pair's `robust` near 07:45. Pooled-3's `robust` (stopped
  after 182 searches) gives way to the pair's in `work/s123/qD.sh`
  (then the sweeps and mixes of the pair, pooled-3 and refined, and the
  base's mixes); `qC.sh` keeps the identity runs after the screening and
  then pooled-3's `robust` if time remains. Under the union pooled-3's and
  the base's `robust` are read from session 121's runs where this
  session's is missing (`score262.py`, `robust_of_121`; the harness's
  levels, wrong detections counted but not listed); under A40 or T3-36
  Q2's `robust` part is then not assessable. Changes to the scorer since
  review 2: these missing-run paths only.

- D12 (07:17). The pair's `robust` slowed to about 45 searches a minute.
  `qC.sh` now runs, after the screening: pooled-3 read from the pair's
  store on sweep 2212 and mixes 2215 (identity), pooled-3's four sweeps,
  the base read from the refined store on sweep 2212, pooled-3 from the
  pair's store on sweep 2212 at the half-bin speeds, and pooled-3's mixes
  only after the pair's (they render into one directory). `stopD.sh`
  stops `qD.sh` at the end of the pair's mixes, so that the two queues
  never run one step. Refined's 262-track arm and the base's mixes are
  then not run: refined at 262 tracks rests on the screening and on
  sessions 104 and 115 (0470-0474, 0572).

- D13 (07:44). A sweep with pooled analysis took 6-8 minutes under the
  load, so the four sweeps of each arm would have ended near 08:30. The
  pair and pooled-3 run seed 2212 at both speed sets and mixes 2215
  (`qD2.sh`, `qC2.sh`, swapped in at step boundaries by `swap2.sh`);
  seed 2213 is not run unless time remains, and Q1 and Q2 are counted on
  the sweeps both arms ran, as the scorer prints. The identity runs:
  pooled-3 from the pair's store on sweep 2212 and mixes 2215, the base
  from the refined store on sweep 2212.

- D14 (07:53). This build's base sweeps 2212 and 2213 (both speed sets)
  are identical to session 121's union runs (whole reports, timing left
  out), so the two builds behave alike (D4). Under the union pooled-3's
  sweeps, `robust` and mixes, and the base's `robust` and mixes, are
  therefore read from session 121's reports wherever this session's are
  missing (`score262.py`: `sweep_of_121`, `robust_of_121`,
  `mixes_of_121`; the harness's levels; sweeps' other detections classed
  as this session's are). This session's own pooled-3 runs, with chains,
  add A40 or T3-36 where they exist and a second identity check.

- D15 (09:35). The orchestrating thread's last step: merge session
  121's final commits (`8022243`, `e550aa4`) keeping `crates/` as it is,
  since the NAS store of refined places on pooled-3 needs that code; and
  experiment 0656 from saved data (pooled-3's gain at an equal count of
  related versions named), with 0655's registration corrected after it.

## Running now (08:25)

Nothing. The last two queues (`s123-qD2`: the pair's sweep 2213;
`s123-qC2`: this build's pooled-3 sweep 2212) were stopped unfinished at
08:20 and are not used (`work/s123/logs/queue.log`). Scores:
`docs/experiments/data/0652-score262.txt`; the screening:
`docs/experiments/data/0651-additivity.md`. Probes (not committed):
`work/s123/probe/time-probe.*` (D2) and `cost-probe.*` (step 4).
