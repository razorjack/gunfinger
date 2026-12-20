# Brief 144: key lock searched only where the turntable ladder finds nothing confident, as an option of `identify`

Started 2026-12-20 at 01:37 on the Linux machine, on branch
`s144-gap-key-lock` from `night-2026-12-19` (`e64e1ce`). The rules of
the night are in `work/night-2026-12-19/common.md` (main checkout, not
copied here); they bind this session beside `docs/session-rules.md`.

## The session file, verbatim

> # Session 144 (product): key lock searched only where the turntable ladder finds nothing confident, as an option of `identify`
>
> Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then the decisions queue's item 9 ("Key-locked ladder by default"), experiments 0292 and 0293, the roadmap's queue item on key lock over the gaps, and session 113's notes on stretches (`--stretches`).
>
> - NN is 144. Branch `s144-gap-key-lock`, made from `night-2026-12-19`, which holds session 139's branch (139 changed the core's search to share the two grids' first pass; build on its code, do not undo it). Experiments 0860-0869. Add your documents to CLAUDE.md's item 10.
> - Yours: `crates/gunfinger/` and what `crates/gunfinger-core` needs, one ADR (proposed), tests. **Session 148 works in the same two crates at the same time** (a rule that counts windows every 5 s on one search's hits: it changes what decides "confident" and the data that rule needs, and adds one flag in `main.rs`). Keep your change to which rungs are searched where, the stretches and the join of the two searches' detections; touch the confidence rule only by calling it. Whichever of you finishes second merges the other's branch before its final checks; the orchestrating thread will say which.
> - CPU: 8 threads until the orchestrating thread says more (session 137's panel holds 22 until about 03:30); NAS slots: one at a time, two for the timing series if they are free. Time: registered within 90 minutes; WORK-DONE within 4 hours and by 06:30 at the latest.
>
> ## Why
>
> `identify` searches 82 speed settings: 41 turntable rungs and the same 41 with key lock (CDJ master tempo). The user chose both on 2026-10-06 because a key-locked play is otherwise missed. The key-locked half costs 1.57 to 1.80 times the turntable ladder's CPU, and in the three development mixes no play uses it. Session 84 measured in the harness (`--ladder turntable --gap-key-lock`, 0293) that searching the key-locked rungs only over the stretches where the turntable ladder found nothing confident costs 0.56 to 0.58 times both ladders' CPU, keeps their confident plays on the protocol and the robust panel, adds no wrong confident answer, and finds 97 and 94 of 109 key-locked plays in generated mixes against 99. It misses key-locked plays whose time a confident play of the turntable ladder covers. The product has no such option: a user with a large collection pays for the full second ladder on every mix.
>
> This session puts the option into the product, off by default, and measures it with the product's own command.
>
> ## Steps
>
> 1. Read how the harness does it (the stretch computation, the margins around confident plays, the join of the two searches' detections, 0293's note that the join's suppression orders by hits alone and once dropped a confident detection for a stronger possible one). Decide what the product's version does at that join and say why; if you fix the ordering, measure the fix apart from the option.
> 2. Implement `identify --playback gaps` (or the name that fits the existing `--playback turntable|key-lock|both` best; state the choice in the ADR): turntable ladder over the whole mix, key-locked rungs over the stretches without a confident play, one merged output. With the option off, output is byte-identical to the base's on the regressions (`regress ... --strict`, both); prove it. It must compose with `--shifted-windows` (define which windows decide "confident" for the stretches: either grid's confident plays, as the option's output has them) and with `--under`.
> 3. Register, then measure on: both regressions; the three development scans at NAS scale (confident plays kept, detections changed below the confident tier counted); 0293's generated key-locked mixes (K1, the same seed, so the product's option can be read against the harness's 97 and 94 of 109) and a second seed, since 0293 says its margin rests on one seed; the robust panel's key-lock conditions. Bars as 0293 registered them (at most 5 points below both ladders on key-locked plays, every turntable play kept, no new wrong confident answer, at most 0.8 times the CPU).
> 4. Cost with the product's command: wall time and CPU of `identify` on the three development mixes at NAS scale, alternating both / gaps / both / gaps, the page cache warm, the load on the machine stated (other sessions run tonight: take the series when you hold the slot and say what else ran).
> 5. ADR (proposed): what the option does, what it measured, what it misses (key-locked plays under a confident play's time, 0293), and what would have to hold for it to become the default (the user's decision of 2026-10-06 stands until then). Add a paragraph to the decisions queue's item 9 for the user to decide from. Change no default.
>
> The reviewer should look for: output that differs with the option off, stretches computed before the first search's detections are final, the two options composed in an order that changes what "confident" means without the ADR saying so, a timing taken once under an unknown load, and bars read more kindly than 0293 registered them.
>
> Your final message: what the option is called and does, the byte-identity proof, the table against both ladders (key-locked plays, turntable plays, wrong answers, CPU and wall time), the second seed, and your recommendation for item 9.

## State at the start

- `identify --playback turntable|key-lock|both` (default `both`, the
  user's choice of 2026-10-06) searches 41 or 82 rungs over the whole
  recording. `--shifted-windows` (ADR 0027, proposed; one first pass for
  both grids since session 139) and `--under` (ADR 0025) are opt-in.
- The harness has `--ladder turntable --gap-key-lock`
  (`crates/gunfinger-eval/src/gap_search.rs`, session 84): stretches of
  at least 10 s that no segment of a confident play covers
  (`plays::group`, then `gaps::uncovered`), padded by 10 s and merged,
  searched on the 41 key-locked rungs; both searches' detections joined
  by `search::joined` (sorted by hits, then the second suppression,
  ADR 0021). 0293 passed its registration with it.
- Session 148 works in the same crates at the same time (the
  confidence rule's windows); this session touches the rule only by
  calling `Evidence::is_confident`.
- CPU: 8 threads. Load average about 23 at 01:39 (other sessions).

## Plan (times are targets)

1. 01:40-02:00 read (done) and design (below).
2. 02:00-02:50 code: core function, product option, harness flag that
   runs the product's join, tests; build; review (Codex
   `gpt-6.2-sol`, high); commit.
3. by 03:05 registration committed (`docs/experiments/0860-...`), with
   the scoring scripts.
4. 03:05-04:30 runs: identity with the option off (both regressions
   under the lock, `identify` outputs of the base build and this one),
   K1 seed 2026 and a fresh seed at 262 tracks and NAS scale, robust,
   the harness regressions with the option, the development scans at
   NAS scale with the product, the timing series.
5. 04:30-05:30 experiments 0861-0865, ADR, decisions queue item 9,
   roadmap, notes, status, numbers review, checks, WORK-DONE.

## Decisions

- **D1 (01:45) The name: `--playback gaps`.** The existing values name
  which playbacks are assumed; `gaps` is short, reads as "key lock over
  the gaps" beside `both`, and "gaps" already means time without a
  confident match in the product (ADR 0023, 0024). The help text says
  what it searches and what it misses. `explain` searches both ladders
  for it (`PlaybackChoice::rungs`), since it lists every candidate.
- **D2 (01:45) The stretches are 0293's, unchanged.** Covered time is the
  segments of confident plays as `plays::group` makes them (possible
  segments of a confident play included), stretches of at least 10 s,
  padded by 10 s, merged. The roadmap's revised covered time (confident
  segments only) would change a registered and passed design; it stays
  a next step. The function moved from the harness to the core
  (`gunfinger_core::gap_search::stretches`) unchanged, with its tests,
  so that harness and product run one implementation.
- **D3 (01:45) The join orders confident detections first.** 0293 lost a
  key-locked play because the join sorted by hits and the second
  suppression dropped the first search's confident detection (317 hits,
  3 windows) for a stronger possible one of the same file (426 hits, 2
  windows, cut short by its stretch). Only detections of one file at
  overlapping times can drop each other (with the default matcher only
  at speeds within 0.6%; the single-pass matcher at any speed), so the
  ordering decides which of the same file's detections survives and
  never adds a file. Confident-first keeps a confident detection over
  any detection that is not; among confident ones, and among the rest,
  hits decide as before; the kept detections are returned by hits, ties
  in the order the detections came in (as `joined` keeps them).
  Within one search's detections, which already passed the suppression,
  no pair conflicts, so the order changes nothing there. Measured apart
  from the option: the harness gets `--gap-join hits|confident-first`
  (default `hits`, so its reports and 0293 reproduce), and arm Gh runs
  beside G in every harness condition.
- **D4 (01:45, revised 02:10 after the review) With
  `--shifted-windows`:** the turntable search runs on both grids; the
  stretches come from the two grids merged by `merged_grids` (ADR 0027),
  so a play that either grid makes confident covers its time. The
  key-locked search over each stretch also runs on both grids; each
  grid's key-locked detections are joined with the same grid's
  turntable detections, and the two joined grids are merged by
  `merged_grids`, so that no play holds hits of both grids (ADR 0027's
  rule; the first version merged each search's grids first and joined
  afterwards, which could put a second-grid turntable detection and a
  first-grid key-locked one in one play). "Confident" for the stretches
  is the turntable search's output's confidence, as the session file
  proposes; the ADR says so.
- **D5 (01:45, revised 02:10) With `--under`:** the residual under each
  confident entry is searched by the same rule (turntable over it, key
  lock over its stretches without a confident turntable play, one grid,
  as `--under` always searches one grid). Turntable detections that
  `--under` drops anyway (the taken-out file's remains, a file named
  nearby) are left out before the stretches are taken, so they cover no
  time. Shared material with the file taken out is judged on both
  ladders, as with `both`, so that a file held back under `both` is held
  back under `gaps`.
- **D6 (01:45) Reports** record the option as `query.playback = "gaps"`
  and `search.key_lock_over_gaps` (a design string, versioned); both are
  absent or unchanged for the other playbacks, so reports with the
  option off are byte-identical. `--verbose` prints the stretches'
  count and seconds.
- **D7 (01:48) K1's fresh seed is 1441**; seed 2026 is 0293's (seen).
- **D8 (02:10) Review of the code and the registration draft** (Codex
  `gpt-6.2-sol`, high, read-only): nine findings, all taken before the
  code commit. Code: the grids joined apart under `--shifted-windows`
  (D4), ties of hits in input order (D3), dropped residual detections
  covering no time (D5). Scoring: K1 paired by mix and play ordinal with
  seed and planned plays checked; `identify` plays matched one to one,
  with segments and copies compared below the confident tier and the
  query's source and excerpt checked; robust paired query by query, with
  `--verify --only` for queries wrong under both arms; the timing parser
  requires one block and the exit line per run and two runs per arm.
  Registration: `key-lock` added to I2, C3's comparisons named, saved
  report reuse tested (unit test). D3's wording qualified. No fallback
  model was needed.
- **D9 (03:31) A pause.** The session stopped between 02:03 and 03:30
  (no tool ran; by inference the account's usage limit). The registered
  runs started at 03:30 in tmux session `s144-queue`
  (`work/s144/all.sh`: `queue.sh`, then `queue2.sh`; log
  `work/s144/logs/queue.log`, one log per run in `work/s144/logs/`), at
  8 jobs read from `work/s144/jobs` before each run. The orchestrating
  thread was asked for 16 threads; without an answer the lowest-priority
  condition (D with `--shifted-windows` at NAS scale) is dropped if the
  queue would end after about 05:45.
- **D10 (03:35) 14 threads.** The orchestrating thread confirmed the
  usage limit and gave 14 threads from the next run (sessions 146 and
  148 get 10 each and start NAS-scale runs within the hour). Every
  registered condition is kept if the queue ends by about 06:00; D with
  shifted windows at NAS scale is the one dropped otherwise. The NAS
  timing series runs alternating, with the load written down per run.
- **D11 (04:17) The rest of the queue reordered.** Load average rose to
  160-190 at 04:12 (other sessions' NAS-scale runs), so the remaining
  runs would end after 06:00. Once `c5-robust-G` ends, `swap.sh` stops
  `queue2.sh` (tmux `s144-queue`) and starts `queue3.sh` (tmux
  `s144-queue3`): I1 at NAS scale, C3 at both scales, C5's B and Gh,
  then D with shifted windows, which is dropped if it would end after
  about 06:00. Nothing registered changes; only the order.
- **D12 (04:45) A panel file written by K1, moved.** `mixes --seed 1441`
  drew its held-out panel and wrote it to the main checkout as
  `docs/panels/sweep-seed-1441.json` (untracked, 03:36). It changed the
  harness's panels digest, so the NAS-scale regression (04:25-04:36)
  reported every report unchanged but failed `--strict` on provenance
  alone (`work/s144/logs/failed/i1-regress-nas.log`). The file is moved
  to `work/s144/panels/` (it holds K1's seed-1441 held-out draw), and
  `queue4.sh` runs the NAS regression again once C5 ends, before D with
  shifted windows. The 262-track regression ran at 03:33, before the
  file existed. Other sessions' `--strict` regressions that read the
  main checkout between 03:36 and 04:45, against a baseline without the
  file, would have failed the same way.
- **D13 (05:16) A cosmetic fix after the scored runs.** `--verbose`
  printed "-0.0 s" for a mix without stretches (Rust sums an empty
  iterator of floats to -0.0). Fixed in `e765aa9` (a fold from 0.0),
  build `s144-b`; it changes a diagnostic line only, so no scored run
  is repeated. `s144-b`'s `gunfinger-eval` is byte-identical to
  `s144-a`'s (`5b883356...`), which passed both regressions; the
  262-track regression ran again with it before WORK-DONE and gave
  every report equal to its baseline's apart from timing.
- **D14 (05:20) The numbers review** of 0861-0864, the ADR and the
  documents: Codex `gpt-6.2-sol` (high), read-only. It reproduced the
  K1, C3, C5 and D scores and found no bar read more kindly than
  registered. Its corrections, all taken: the jobs actually used and K
  run at 262 tracks only (deviations from 0860, stated in 0861 and
  0862), figures given per scale, the causes of 0862's losses marked as
  inferred, robust's 3,250 queries, no claim about how much of an
  excerpt G searched, the confident detections whose evidence changed
  in C3, 0864's row named decoding and search, the load and memory
  figures, identity scoped (byte-identical outputs, regressions equal
  apart from timing), "wrong confident answer" throughout, and 0018 as
  the source of 1.57.
- **D15 (05:45) Merge of `night-2026-12-19` (`4803a49`, with session
  148).** Session 148 finished first and took ADR 0028, so this ADR is
  0029 (renumbered in every document of this session, the registration
  0860's cross-reference included). Conflicts: `Matching` (both
  sessions' fields and enums kept), the harness's gap search tests
  (this session's: moved to the core), `identify.rs` (148's
  `Options { window_rule, .. }` passed to `--playback gaps` too, so the
  window rule decides "confident" for the stretches; ADR 0029 says so),
  CLAUDE.md item 10, notes and status (both kept). The test helpers
  gained 148's `Evidence::overlapping` and `Request::window_rule`.
  Checks on the merged build `s144-c`: identity against a build of
  `4803a49` (`s144-night`), both regressions `--strict`. Result
  (0861): 18 of 18 `identify` files byte-identical with the option off
  (three mixes; `both`, `turntable`, `key-lock`, `both
  --shifted-windows`, `both --window-rule shifted` at 262 tracks and
  `both` at NAS scale); the 262-track regression equal to its
  baseline apart from timing; the NAS-scale regression equal too.
