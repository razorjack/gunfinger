# Session 126 brief: refined pooled event points against the research base at the NAS collection's size

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md` (the first part and
   "Invariant sessions in priority order", item 1).
3. This file and `docs/session-126-checklist.md` (progress).
4. Experiments 0641, 0650-0656 (0655's draft registration, corrected
   after 0656), 0631-0636 (pooled-3), 0570-0574 (refined places).
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 126: refined pooled event points against the research base at the NAS collection's size

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 126. Branch `s126-refined-pooled-nas`. Fresh seeds 2260-2269. Experiments 0680-0689. Design-note section 36. Ledger `exposed-126.json` (half of the free recordings are yours).
- Yours: `scripts/analysis/upper_panel.py` and any new scorer. The engine needs no change: `--invariant-front-end pooled-3`, `refined` and `--invariant-refined-records` are in the tree.
- Time: start about 02:40, the longest run of the night; you have priority on the machine. Registered by about 04:30, searches ended by about 08:00, WORK-DONE by about 09:00. If a run cannot end by 08:30, cut the panel before it starts, never afterwards; a run still going at 09:00 is left pending without reading its scores, with the exact commands in the handoff.

#### Why

Pooled-3 steadies the upper octaves (0631-0636) and refined places remove half-bin losses (0570-0574); in true hits they compose almost multiplicatively (0651). But pooled-3 raises relatives' hits as well: at an equal count of related versions named, its overall gain disappears and only the high-pass gain stays (0656). Whether the pair earns anything at the collection's size under a rule of its own is open. The store both need was completed yesterday (`work/invariant/peaks-nas-pooled-3-refined`) and has not been searched. 0655 holds a draft registration; the base has changed since: it is now R.

#### Steps

1. Check the store (record count, profile, a few files extracted again and compared). Then the rules, on seen data: run the pair and pooled-3 (read from the refined records) on the shared panels' development halves with `--chain-windows`, played file left out. R names a related version on 181 of 419 (0641): reproduce it. Raise both of R's thresholds together, in whole hits, for each candidate separately until it names no more than R. The window floor stays. Show how each rule moves when one of the nine families is left out, and take the stricter reading when one family alone sets it. If a candidate's derived rule leaves it no gain over R on the seen `robust` runs and on session 121's panel (renders in `work/s121/panel/nas-panel/`, seen now; searched at full size it is also your pilot for time and memory), say so and continue to the registration only for what is left, the high-pass included.
2. Amend 0655 in an experiment of your own, committed before the panel is drawn: comparator R on `peaks-nas`, the pair as the primary candidate, pooled-3 as a diagnostic (drop it first if time is short), each with its frozen rule. About 200 present and 300 absent recordings never used and as many relatives as the draw gives (the last draws gave 20-35: state the shortfall, and call the relatives' reading inconclusive if it is under 30). Conditions and speeds: those that decide the bars (half-bin and whole-bin clean plays, high-pass, bass kill, broadcast, clipping, an equal-level or -6 dB blend, noise, key lock), about 6,000 queries per system in all; the absent arm can carry fewer conditions than the present one.
3. Bars, all against R on the same renders, with paired intervals over clusters (2,000 draws): B1 other damage, the interval's lower end not below 0; B2 high-pass, net at least 5 points of its queries with the lower end above 0; B3 clean and key lock at least -2; B4 unresolved recording-file pairs in the absent and relatives arms, added at most those dropped; B5 documented relatives at most R's + 2; B6 no confident stranger (no record of shared audio, no common title or artist) added on the absent arm. Word them so that a one-sided count cannot fail a better system (0574's defect), B6 excepted: R makes none there.
4. Run once, score once. Report gains and losses by condition and speed, the pair against pooled-3, and what the pair costs (analysis per query and per file, index, memory).
5. The outcome: is the pair the next research front end, a front end for filtered material only, or finished? Update decisions queue items 12 and 17, and say which stores can be deleted (`peaks-nas-pooled3` is partial and probably can, once your runs no longer need it; deleting is for the orchestrating thread).

The reviewer should look for: a rule derived on anything but seen data, the two stores or the corpus's stores mixed up, an index that does not hold the same files for both systems, bars read per query where they say per pair, and a gain that is a lower threshold.

Your final message: the derived rules and what set them, each bar, the table by condition, the errors by arm in both directions, the cost and the recommendation.

## The state at the start (02:27)

- Branch `s126-refined-pooled-nas` from master at `e278355`. The crates
  equal `eb831a8`'s (session 124's merged state, full checks passed);
  build `work/bin/s126-a` (`e278355`, SHA-256 `f2ae2a36...`).
- The research base R (decided 2026-12-17): quota 40 under A40 or T3-36
  without pooling (`--invariant-variant query-dense+quota-40
  --invariant-rule a40-or-t3-36`), on version 0's points
  (`work/invariant/peaks-nas`, `peaks-262`). The pair (P2): refined
  places on pooled-3 (`refined+query-dense+quota-40
  --invariant-front-end pooled-3`), store
  `work/invariant/peaks-nas-pooled-3-refined` (complete 2026-12-16
  13:34, not yet searched). Pooled-3 alone (P3): the same store read
  with `--invariant-refined-records` and `query-dense+quota-40
  --invariant-front-end pooled-3`.
- Frozen snapshot for scoring: `docs/pair-verdicts.txt` `100bc83d...`,
  `docs/same-titles.txt` `b5e49fe1...`, the NAS clusters `4c2c8d4f...`
  (checked in the main checkout and this worktree). The 13 proposed
  lines of the listening of 2026-12-17 give a secondary reading only.

## The plan (indicative times; the machine is shared)

1. 02:30-03:00: store check; build; start the pilot (session 121's
   panel, seed 2216, at full size) for R and P2 in two NAS slots, and the
   seen 262-track runs (`robust` seed 2026, both shared development
   halves, `--chain-windows`) of R, P2 and P3.
2. 03:00-04:00: the step-1 scorer (the rule derivation with families
   left out) and the panel scorer (B1-B6, cluster bootstrap), the
   draw's design, one review.
3. 04:00-04:30: derive the rules; experiment 0680 (store and rules) and
   0681 (the registration, amending 0655), committed before the draw.
4. 04:30-08:00: draw (seed 2260), render, then R and P2 in two slots,
   then P3; P3 is cut first if time is short.
5. 08:00-09:00: score once, experiments 0682-0684, documents, numbers
   review, WORK-DONE.

## Decisions

- **D1 (the store).** `peaks-nas-pooled-3-refined` holds 40,666
  `.peaks` records (as `peaks-nas`), each with its `.tags`, and the
  profile `events-v0 ... q=brown/36 upper=pooled-3 tile=11x12 floor=-60
  blur=3x3 refine=parabola` (its build log). Extracted again with build
  `s126-a` into a scratch store: the store's queue order with
  `--order-seed 2260` (the `--first` list named paths below another
  root and matched none, so the seeded order chose the files); the first
  10 records written, `.peaks` and `.tags`, are byte-identical to the
  store's. The scratch store was deleted. The seed only ordered a queue;
  it exposes no recording.
- **D2 (one rule for every run).** Every run of this session measures
  under `--invariant-rule a40-or-t3-36` with `--chain-windows`; each
  system's own rule is replayed on the chain lines, which hold every
  detection whatever the run's rule (0656 replayed rules from 85 hits
  on runs at 128). Checked below on R's seen `robust`, against session
  105's run at 100,95.
- **D3 (the pilot).** Session 121's panel (seed 2216, seen: 150 present,
  300 absent, 20 relatives, 11 conditions at -3.31%, 5,170 queries) at
  the collection's full size, renders hard-linked from
  `work/s121/panel/nas-panel/`, R and P2 first. P3's seen check on it
  uses session 121's pooled-3 run at 7,688 files (`work/s121/panel`,
  the same points by 0650 and 0653) unless a slot is free for a full
  run before the registration.
- **D4 (conditions per arm).** The harness gives every arm of a panel
  the same conditions (`nas_panel.rs`, `Panel::conditions`); giving the
  absent arm fewer would change the harness for one saving, so every arm
  carries all of them and the panel's size is set by the count of
  conditions.
- **D2, checked (02:55).** R's `robust` seed 2026 under
  `a40-or-t3-36` with build `s126-a`: all 3,250 chain lines (detections
  and hits per window) equal session 105's run under 100,95
  (`work/s105/p-q40`), labels aside.
- **D5 (R's shared halves; jobs).** The shared runs take about 30 min
  each at 4 jobs under this load, one after another. R's are therefore
  session 105's (`work/s105/p-q40`, the same profile, chains identical on
  `robust` by D2; they reproduce 0641's 181 of 419 and `robust` 1,900 in
  `pooled_refined.py rules`), and this session's own R shared runs were
  stopped (logs `p262-R-shared-1-stopped.log`). The pair's two halves
  and pooled-3's second half run beside the other steps
  (`work/s126/shared1.sh`, 3 jobs each), and P3's pilot was stopped to
  make room (`pilot-P3-stopped.log`); for some minutes this session
  holds about 17 jobs, over the 14 of the common rules, while the
  pilot's two runs have ended.
- **D6 (the pilot's cost).** Session 121's panel at full size, 5,170
  queries, 7 jobs each, both at once on a machine at load 25-38: R 28:28
  wall, 10,204 s user, 10.96 GB peak; the pair 29:34, 10,778 s user,
  10.82 GB; index builds 144 s and 140 s. A panel of about 5,800 queries
  should take about 35 min per system, so R, P2 and P3 all fit.
- **D7 (the scorer).** A new scorer, `scripts/analysis/pooled_refined.py`
  (`rules`, `draw`, `score`) with tests `test_pooled_refined.py`;
  `upper_panel.py` is not changed. Group (d) holds session 86's measured
  relatives (only `different` verdicts are group (c)), as in sessions
  109-121.
- **D8 (review 1, Codex `gpt-6.2-sol`, high; all taken).** (1) The
  audit counted files: `score` now also requires equal record-name sets
  in each system's two stores (`STORES`), which with the same ladder
  store, panel and complete audits gives the same indexed files. (2) The
  interval's lower point was one rank high: now the 50th and 1,950th of
  2,000 sums. (3) The primary reading now requires the frozen verdict
  and same-title files and the cluster files by digest; other files need
  `--secondary` and are labelled. (4) Scene-style names
  (`a2-ed_rush-dozer`) now give an artist for B6. (5) Per-cluster nets
  and the query-file pairs added and dropped are kept by name. (6) 0681
  no longer claims that a uniform rise of hits passes B4-B6. (7) Wording.
  Found afterwards and fixed before any number was used: the shared
  panels' chain lines are joined by the query's own render first (two
  renders can hold the same detections with other windows).
- **D9 (the rules, 03:50; 0680).** P2 keeps R's rule (k = 0: 175
  related against 181); P3 takes k = 1 (A 81, T3 73 hits), set by
  leaving out Phantom Force or Star Trails. Session 121's panel predicts
  that P2 fails B4 on +2 unresolved pairs at k = 0; the procedure of the
  session's file stands and the rule is not moved on that reading.

- **D10 (04:15).** The renders took 17:34 (10 jobs). The registered R
  search started at 04:01 and P2 at 04:08, when a slot freed, while P3's
  seen pilot still ran until 04:13: for five minutes three NAS-scale runs
  of this session ran at once, one over the two the common rules allow.
  P3's pilot (seen) scored at the frozen rules: P2 +110 present (B1-B3,
  B5, B6 hold; B4 +2 -0), P3 +49 (B1's interval [-2, 24], B4 +3 -0, and
  B6 one stranger: Asend - Intelone against Funki Porcini - King
  Ashabanapal (Dillinja RMX)); `work/s126/pilot/score/frozen-rules.txt`.
  Nothing in the registration changes on it.

- **D11 (review 2, Codex `gpt-6.2-sol`, high; all taken).** The numbers
  review reproduced the registered score byte for byte and every bar;
  its corrections were to the reporting: query-file changes on the
  absent arm stated, the RBDB pair named by the played file, B6's base of
  300 absent clusters, 52 blend queries rendered without a beat match,
  P2's lead over P3 not attributed to refinement alone, the related
  counts given per threshold, binary units for memory and disk, timing
  called similar on a shared machine, the probe called synthetic, 30 s
  excerpts named as such, and the scorer's run-rule check described as
  it is.

## Running now (06:00)

- Nothing runs. Scored once at 05:18 (`work/s126/score/registered.txt`):
  every bar holds for P2 and P3; the secondary reading is identical.
  Both reviews taken; `work/s126/WORK-DONE` written at the final commit.
