# Brief 138: risk curves for both engines, calibrated on development recordings and read on others

The session's file, verbatim, follows. The rules shared by the night's
sessions are in `work/night-2026-12-19/common.md`
(`/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`);
they are not copied here.

---

# Session 138: risk curves for both engines, calibrated on development recordings and read on others

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session.

- NN is 138. Branch `s138-risk-curves`, made from `base-2026-12-19`. Experiments 0800-0809. Design-note section 46. Add your documents to CLAUDE.md's items 16 and 18. No new recordings are drawn and nothing is rendered or searched at NAS scale: saved reports, chains and lines only (`work/s109` to `work/s135`).
- Yours: `scripts/analysis/risk_curves.py` with tests. No change to any crate.
- CPU: 2 threads until 00:15, then 4. Time: start about 22:45; registered by about 00:00; WORK-DONE by about 01:45.

## Why

Session 132 compared the two engines at an equal count of related versions named and the invariant engine's lead on 30 s excerpts went away (0740-0743). A literature review found no earlier comparison of that kind for DJ mixes (`docs/research/2026-12-17-literature-review-notes.md`; in the review the pages on claim 4 and "Calibrate on the errors that matter"). It also says what a publication needs beyond 0741: 0741 matched the engines at one point, derived on 419 queries of 9 families, and read the answers on panels that had been seen. The publishable form is a curve: for each engine the plays found against the rate of wrong names, with the rule chosen on development recordings, frozen, and read on other recordings, and with two kinds of wrong name kept apart (a related version of the played track; an unrelated or unresolved recording).

## Steps

1. **Inventory.** Every NAS-scale arm on disk where both engines searched the same renders with detections saved below their rules: present, relatives (the played recording left out, relatives indexed), absent (the recording and its cluster left out). For each: session, recordings, queries, conditions, lengths, how low the saved detections reach, which systems (ladder, R, P2, second grids). A table, as an experiment file; it is also the publication's description of the material.
2. **Definitions, before any curve is read.** Opportunities and events for: exact recall (group (a), and (b) by ADR 0022, both stated), related-version risk (a wrong name that is a documented relation or shares title or artist by session 135's name rule), unrelated risk (no documented relation and no name link), per opportunity and per hour of query audio. Both the strict reading and the user's reading (a related version named is acceptable, queue item 7) get their own curves. Say what each engine's family of rules is (the ladder: hits in 3 windows; R: both thresholds moved together; second grids where saved).
3. **Split and register.** Assign every recording cluster to development or test by a hash of its identifier, fixed in the registration before any curve is read; a family of related recordings stays on one side. State the budgets (a few ceilings on each risk), the primary comparison (exact recall of R minus the ladder on 30 s present excerpts at the largest budget both can meet, and the same at 60 s) and the readings (which engine leads; no difference within a stated margin; inconclusive). Say plainly that every arm was seen before at the engines' own rules, so this is a retrospective reading; the prospective one waits for new material.
4. **Calibrate and read.** For each budget choose each engine's rule on the development side, freeze it, and report on the test side the achieved risks and recall with intervals from resampling recordings, the calibration repeated inside each resample. Show where a budget cannot be met. Then the curves on the test side for every arm and length, and whether the ranking at the engines' own rules holds at equal risk, by condition.
5. **Strongest wrong names, for the ear.** For each engine the strongest wrong candidate of every opportunity, accepted or not; a sample across bands of strength with known sampling probabilities (about 60 pairs, the same pair once), written as a pack for `gunfinger-eval audition` in the form of `work/listening-2026-12-17b/` (`make_pairs.py`, `make_pack.py`; the pack must not say which engine named the pair). Do not start the listening server and write no verdicts. The 10 pairs of `work/listening-2026-12-17b/` are waiting already; include them once.
6. **For the publication:** the curves as one data file under `docs/experiments/data/`, and in the outcome experiment a paragraph of at most 150 words stating the finding and its limits for an outside reader. Update decisions queue items 19 and 20 only where a number changes.

The reviewer should look for: thresholds chosen on the test side, clusters or families on both sides, opportunities that differ between the engines, detections cut off above a rule being read, an interval over queries instead of recordings, and a claim that the lead "vanishes" where the interval is merely wide.

Your final message: the material, the two risks' definitions, the table at each budget, what happens to the ranking, the pack's path, and what remains retrospective.

---

## State at the start (2026-12-19, 22:45)

- Branch `s138-risk-curves` from `base-2026-12-19` at `ce14e84`
  (master with `s136-product-second-grid` merged in). Clean tree.
- Sessions 137 and 139 run beside this one. This session searches
  nothing, renders nothing and draws no recording: saved reports and
  chains of sessions 109-135 only, read from the main checkout's `work/`.
- CPU: 2 threads until 00:15, then 4 (every Python run under `nice -n 15`,
  BLAS limited to the same count).

## Plan (times indicative)

1. 22:45-23:30 read the rules, 0740-0743, 0770-0773, the review's notes;
   inventory the saved arms (step 1).
2. 23:30-00:15 `risk_curves.py` (inventory, split, score, pack) and its
   tests; the definitions and registration (0800, 0801); the review;
   commit before any curve is read.
3. 00:15-01:00 score (calibration, test-side reading, curves, intervals);
   0802-0803.
4. 01:00-01:30 the listening pack (step 5); 0804; the data file.
5. 01:30-01:45 numbers review, documents, checks, WORK-DONE.

## Decisions

- **D1, material** (step 1, 0800). Every saved NAS-scale arm with both
  engines on identical renders and detections saved below every rule:
  sessions 109, 119, 124, 127, 129 and 135 (22,330 queries, 4,720
  clusters). Pilots, reruns of seen panels and runs of R at another
  quota are left out and named. The second grids (saved on s129 and
  s135 only) are not drawn: the time went to the definitions and the
  intervals, and two materials of five would not give curves comparable
  with the rest.
- **D2, six points on the definitions** (from the orchestrating
  thread at 22:50, after an outside reading of the record,
  `work/advice/astra-2026-12-19.md`), each taken into 0801:
  1. A related-version event is any indexed file of the played
     recording's family that is named (class c, f or d1 by program),
     never only a designated relative; a blend's partner is neutral.
     Per eligible opportunity: queries whose played recording has an
     indexed relative (verdict or measured passage).
  2. Classes kept apart in every table: (a) the exact cluster, (b) the
     same-title credit, (c) the verified relation, the unresolved (f
     measured family, d1 name link, d2 neither). The name rule is a
     heuristic; the bound with the unresolved counted the other way is
     reported for every rule ("verified" related, "unresolved" other).
  3. Families are resampled, never queries; family means and the
     primary with each family left out (test side) and recalibrated with
     each development family that holds an event left out are reported.
     The shared panels' 419 queries (two of nine families holding 199)
     are not used: this session's material is the NAS arms, whose
     families are 4,707 (13 of two clusters).
  4. Tolerances registered (0801): a ranking is claimed only if each
     engine's achieved test-side risk of every constrained kind is at
     most 1.5 times the ceiling and the two engines' risks differ by at
     most 0.5 times the ceiling, separately for related substitutions
     and other false names.
  5. The pack keeps each pair's sampling probability in its sample file;
     the ten pairs of `work/listening-2026-12-17b/` are marked as
     included on purpose, outside the sample, probability 1.
  6. Families touching development material (a corpus recording) are
     named in 0800 with their side: 5 development, 3 test.
- **D3, the unit of risk.** Per hour of query audio, pooled over every
  arm of a side, because lengths differ (30-90 s, brief plays); per
  opportunity beside it. The mix of arms (the relatives arms are
  enriched for relations) sets the related rate's scale; it is the same
  for both engines.
- **D4, budgets** scaled from the published counts of 0742 and 0771 at
  the own rules (seen), not from these curves: related 0.5 / 1 / 2 / 4
  and other false 0.05 / 0.1 / 0.2 / 0.5 per hour.
- **D5, intervals**: 1,000 draws rather than 10,000. Each draw repeats
  the calibration for every budget and reading in plain Python, and
  1,000 draws place 95% percentile ends to about a point.
- **D6, the pack** samples the unresolved classes only: (c) pairs carry a
  verdict already. The pack's questions say nothing of the engine, the
  strength or the sampling, and their order is shuffled (seed 2382).
- **D7, the review's findings (Codex `gpt-6.2-sol`, high), taken before
  the commit.** Queries whose audible partner (blend or brief play) falls
  on the other side are left out of both sides (1,233 of 2,501 partnered
  excerpts; linking partners into families would have made each arm one
  family). Clusters are read from the frozen map by file (two s109
  recordings had older names). The family key is the set's smallest
  cluster, played or not, hashed whole. A brief play's surrounding
  recording is treated as a partner. Eligibility reads the collection's
  indexed files. Every reported ranking passes the tolerances, compared
  at full precision. Budgets compare summed seconds, not rounded hours.
  Query-file pairs count a file once per query. Leave-one-out and empty
  draws are guarded and reported. The pack's questions carry no search
  name or hit count; pairs that `pair` cannot align are recorded.
  Review 2 of these fixes (the same model): the trial reading now keeps
  the snapshot's split; the printed summary shows the gated claim;
  leave-one-out and the conditions run at every budget; the exact-cluster
  share is in every table and curve; unmet draws are counted for a
  budget the full development side cannot meet; Technical Itch - Relic
  (a file of its cluster left indexed on s109's absent arm) is named in
  0800; brief plays keep their expected length, stated in 0801.
- **D8, the numbers review** (review 3, the same model) corrected the
  relatives-arm rates (per query, not per hour), the origin of the
  break conditions (sessions 119 and 124), the condition-level readings
  across budgets (heavy noise at B1-B3), rounding and the pack's
  estimand; no scored number changed.
