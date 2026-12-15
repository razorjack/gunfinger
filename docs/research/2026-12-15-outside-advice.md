# Outside advice on the invariant engine (2026-12-15)

On 2026-12-15 an outside adviser (another model, working read-only and
launching no agents) read the record at `f1c6c8d`: the documents, the
code, the published papers and the saved reports of the development
sets and UnmixDB's open half. The orchestrating thread asked for the
report on the user's instruction. It is copied below unchanged in
substance. Two edits were made: the link to the report's own file on
the local machine was replaced by "Full report below", and nothing else
needed removing (it names no private path, and it has no em dashes).
The punctuation is the adviser's.

Its counts marked "replay" are exploratory: the adviser computed them
from saved reports with its own scripts, and none was registered
before it was counted. Its claims about the code are a reading. Each is
to be reproduced or checked before anything rests on it.

Four sessions acted on it on the same night, each in its own worktree:

- session 109 on "Ranked sessions" item 3 (what a new seed misses: a
  NAS-scale panel of recordings new to rule development);
- session 110 on item 1 and the first point of the executive summary
  (the two engines' agreement on file and timing);
- session 111 on item 4 (search time with identical output);
- session 112 on item 2 and "Reproducibility fixes before another
  confirmation" (the union "A58 or T3-44" as `--invariant-rule
  a58-or-t3-44`, what reports record of their configuration, the
  scoring scripts moved into `scripts/analysis/`, the decoy's near
  count) and on the related-version cost in "The union trades
  specificity for recovery", which it reproduced from saved chains
  (`docs/brief-112.md`, experiments 0540-0542).

---

# Where the invariant engine earns its cost

Research advice, 15 December 2026 · Repository at `f1c6c8d`

## Executive summary

Keep the ladder as the product engine. Continue `invariant` as a research engine for finding candidates under damage, overlap and wider speed changes. The strongest product case would be extra correct plays in ordinary mixes at the ladder’s precision and an affordable cost. The evidence so far falls short.

1. Test agreement on file and timing before tuning another pair threshold. In an exploratory replay of UnmixDB’s open half, 485 of the 528 plays wide v1 found and the joint rule missed were already possible on the ladder. Requiring agreement for 10 seconds within 100 ms at both ends recovered 459. A sparse-pair rule recovered 95. Neither result establishes safety against related recordings.
2. Build A58 or T3-44 as an opt-in evaluation rule with an exact replay test. On the shared development panels with the played file absent, the union named a related version on 159 of 419 queries for v1 and 124 for quota 40, up from 120 and 65 under A58. Keep v1 at quota 20 as the main comparison.
3. Put the next NAS budget into absent recordings, damaged queries and relatives. Of 131 recording clusters in the last two fresh sweeps, 125 had already appeared in rule development. New seeds mainly test different excerpts of familiar recordings.
4. Compare the hybrid with a ladder covering the same speeds and time the full run. Of its 256 extra answers on fresh damaged queries, 237 came from speeds outside the default ladder. Optimize the line fit without changing detections before paying for another store.
5. Keep UnmixDB’s reserved half sealed. Rehearse a fixed comparison with missing references on the open half, then seek the user’s decision on a single confirmation.

Full report below · I used project documents, code, published papers and saved development and open reports. I ran no audio experiments and changed no tracked files.

## What changes the decision

I would keep two questions separate. Can a single sparse reference index locate a play through large changes of speed or sound? Yes, often. Should that location authorize a title in an unattended tracklist? The hardest counterexample is a *real match to shared audio*. Two accurate estimators can agree on the wrong version. That limits the value of more hits, including exact pairs.

I use `NNNN:lines` for `docs/experiments/NNNN-*.md`, `C/` for `crates/gunfinger-core/src/`, `E/` for `crates/gunfinger-eval/src/` and `S/` for `scripts/analysis/`. Numbers marked **replay** are my exploratory counts on existing reports. Everything in those comparisons is now seen. Forecasts and proposed bars below are judgments, not measurements.

### The two engines already agree on many missed plays

For the open half, let A be the ladder’s confident plays, I be wide v1 at 50 hits in three windows and J be 0502’s A or B. B starts at ten invariant hits and requires at least 576 exact ladder pairs and three windows with at least 20 each. The published counts are 2,368, 2,832 and 2,379 of 3,573 respectively (0503:3–16, 0504:4–18).

**Replay.** B alone found 1,220, of which 1,209 were already in A. Of these 1,220, 1,219 were in I, which reconciles 0504:16. I gained 528 over J and lost 75. A system that runs only invariant retrieval followed by B would give up much of the ladder’s recall. Even a perfect verifier restricted to the saved candidates of ten or more hits could reach at most 3,261 plays here, before testing timing or false alarms.

Of those 528, 485 had a possible ladder match. I tested one additional clause without using truth to choose the candidate. Require a v1 detection with at least 50 hits and three windows and a ladder detection with at least 60 hits on the same file. Intersect their spans. Require at least 10 s in common and at most 0.100 s disagreement in file position at **both** ends, using `track_start_seconds + speed × (t - start_seconds)` for each. This checks drift as well as position. Take J or that clause.

- It adds **459 plays from 77 excerpts**, for 2,838 in total. Added plays by effect were 260 distortion, 135 bass, 45 untreated and 19 compressor. By set they were 235, 10 and 214 in 044, 222 and 281. No added detection missed every labelled play of its file. The agreement clause on its own found 2,718. The six-play net advantage over I is small.
- Of the 485 possible matches, 483 share at least 10 s and 459 also pass the position test. That test costs 24 plays, with no demonstrated precision gain here. Accepting A or I outright would find 2,907. Use that as a recall ceiling for a combination of existing confident answers and measure how many extra wrong titles each restriction prevents. The earlier v0 result, 493 ladder possibles among 510 v0-only plays, points in the same direction (0402:26).
- The obvious failure test is already known. Nine class (ii) detections on NAS sweep 2031 pass the invariant threshold and have a possible ladder witness. The sweep summaries omit positions (`E/sweep.rs:145–172`), so I could not test the timing condition there. The shared passage may align perfectly. Do that test first. Never promote a ladder `possible` by itself. Agreement would be a new joint decision requiring separate evidence and authorization.
- As a scheduling diagnostic, mark the ladder’s possible spans before running the second search. Compare the fraction of gains reachable there with the fraction reachable in uncovered gaps. Include padding for edge windows, measure audio seconds actually searched after merging intervals, and score what is lost under an already confident play. The 459 figure uses full searches and gives no cost saving by itself.

### What normalizing the pair count can and cannot buy

**Replay.** Let E be a detection’s exact pairs, Q its query pairs, and K the number of its windows with at least 20 exact pairs. For each of the 528 plays, take the overlapping detection of its file with largest E for the medians. Compute the median of individual shares. The last column allows *any* matching candidate with ten hits.

| Effect | Missed by J | Median E | Median Q | Median E/Q | Any K ≥ 3 |
|---|---:|---:|---:|---:|---:|
| Distortion | 288 | 129 | 2,398.5 | 5.4% | 160 |
| Bass | 154 | 169 | 551 | 27.1% | 106 |
| Untreated | 58 | 197 | 393 | 40.3% | 47 |
| Compressor | 28 | 189.5 | 1,119.5 | 17.1% | 26 |
| All | 528 | 149 | 1,515 | 9.9% | 339 |

The distorted queries have plenty of pairs. Few survive exactly. The bass and untreated groups look much better suited to normalization. Q can include an overlapping record, and a short matching fragment can inflate the share. Keep an absolute floor. With K unchanged, 189 misses are unreachable by any change to the total alone.

As a screen, add to J a detection satisfying I, K ≥ 3, E ≥ 100, Q positive and E/Q ≥ 0.25, all on the same detection. This adds **95** plays from only **19** excerpts, 80 in 044 and 15 in 281. Of those, 49 are bass, 31 untreated, eight compressor and seven distortion. No unmatched open detection passed. This is a post hoc example, not a calibrated threshold.

There is a useful conditional bound. In five NAS dumps below, 34 class (ii) or (iii) rows have K ≥ 3, all (ii). The same VIP row on 2090 maximizes both E and E/Q at 361 and 361/1,652. Any rule increasing in these two variables alone, requiring K ≥ 3 and rejecting that row, must exceed at least one of its coordinates. Only **109 of 528** plays have even one such candidate, including nine distorted ones. This bound applies to the pair branch under that rejection requirement. J2 permits the ladder’s existing VIP error, and other features can change the bound. The overlap in shares was already visible in 0501:17–20 and the earlier point verifier failed similarly in 0383:8–17.

**Replay inputs and joins.** I used `work/s97/truth/truth.json`, `work/s97/runs/ladder/reports/external-mixes-truth.json` and `work/s107/unmix/v1-count/reports/engine-invariant/speeds-0.80-1.30/ladder-count/external-mixes-truth.json`. I matched mix names, checked play positions and assets, counted whole plays when labelled end minus end was at most 0.5 s, and required strict positive overlap with the same asset. I paired detections with their counts in order, checking equal lengths. For A and I I used reported play levels. For the NAS bound I used `work/s107/sep-{nas-2031,nas-2037w,nas-scans,fnas-2090,fnas-2091w}.jsonl`, fields `cls`, `E`, `Ew`, `qpairs`. See `E/mixes.rs:517–555,604–649,708–710` and `work/s107/scripts/unmix_joint.py:15–64`.

### The union trades specificity for recovery

**Replay.** Using only the shared development scenarios with the played file left out, I counted each query once if any detection marked `related` passed. The two panels contain 250 and 169 scenarios over just nine families (0481:4,12–19).

| Rule | v1 panel 1 + 2 | Quota 40 panel 1 + 2 |
|---|---:|---:|
| Own 262 rule, 50 or 100 | 104 + 43 = 147 | 77 + 10 = 87 |
| A58 | 91 + 29 = 120 | 62 + 3 = 65 |
| A58 or T3-44 | **108 + 51 = 159** | **95 + 29 = 124** |
| T3-38 alone | 112 + 58 = 170 | 114 + 53 = 167 |

The three previously measured rows reproduce 0481. The ladder had 105 (0343:18). These are challenges designed to contain shared audio, not an estimate of wrong entries per mix. They reveal a cost that U4 on two sweeps could hardly measure. Quota 40 gives up much of its advantage here. Its two new VIP detections on 2074 have ladder witnesses of 170 and 156 hits, both below fitted confidence (0486:20).

The gain is real on the sampled damage. Relative to A58 it reaches 31 of 39 scoring clusters for v1 and 35 for quota 40, at most seven extra answers per cluster. Relative to the profiles’ own rules the net gains are **38 and 37**, with one and five losses. Fresh clean sweeps, mixes and brief plays gain nothing (0486:8–21). On open UnmixDB the union gains 39 and 50 over own rules, at the **narrow** range (0487:8–24). Do not add these to the wide search’s gains without running the combination.

I would drop a generic two-window relaxation. W2 admitted 12 and three class (iii) detections on the seen NAS sweeps (0481:18–19). T3-38 alone lost plays and met its counterexample exactly at 38 (0482:18). For short plays measure the maximum attainable recovery under three windows by shifting the query grid in a diagnostic, with the same shift opportunities for negatives. Do not mix this question with Q normalization.

I joined `work/s105/p-{v1,q40}/chains/shared-material{,-2}-seed-2026-development.jsonl` to the corresponding `reports/engine-invariant/` development reports under `library-other/`, including `variant-query-dense+quota-40/` for q40. I used `content_line`, `by_key`, `det_of` and the A58 and T3 predicates in `S/window_rule.py:66–110,500–525`. For `work/s108/fresh/chains/{v1,q40}-robust-seed-2076.jsonl` and matching reports I grouped indexed right answers from `robust_queries` by `work/reports/duplicate-clusters.json` (`S/window_rule.py:422–470`, `S/rule_candidates.py:101–118`).


## Ranked sessions

Each is sized for one 3–8 hour session. These are suggested registrations for the next comparisons. Fix the panel lists, one primary configuration, failure conditions and scoring program before looking. Count gains and losses separately. Keep product defaults and the strict ladder regressions unchanged. An observed new unsupported confident answer or an additional known-different title on the negative controls blocks a product recommendation even if a diagnostic succeeds.

### 1. Try to disprove cross-engine agreement, 3–5 hours

**Hypothesis.** Two searches can recover damaged plays cheaply once both reports exist, but will agree on shared passages. Start with the nine 2031 cases, both shared development panels and the open-half replay above. Export both time mappings for the same query, file and occurrence. Compare J, J plus agreement, and J plus the same two hit conditions without timing. Include the played recording both present and absent. Keep the 10 s and 100 ms settings fixed. Score every accepted file, not just the first right one.

**Forecast and bar.** I expect at least one VIP to pass and stop the simple rule. A single added known-different or unresolved wrong title over J on those controls ends it. If it survives, require at least 1 percentage point extra indexed recall over J on a new in-range damage panel, gains on at least five families and no new wrong detections. If timing never rejects a control that simple co-occurrence admits, give timing no credit. Even failure measures whether cross-engine agreement supplies independent information (0383:13, 0501:19).

### 2. Make the union reproducible end to end, 4–7 hours

**Hypothesis.** A named opt-in harness setting can reproduce 0486 exactly and eliminate ambiguity about which rule scored a report. Implement it for v1 and q40, recording the raw total, window count, number of qualifying windows and their hit sum. For quota q a window qualifies when `4h ≥ q`. Compare each scaled sum by integer cross multiplication. The “floor” wording in 0487:26 matters if other quotas are admitted. Define the possible tier explicitly, retain the configured own threshold for nonconfident cases, and never let it override a confident result.

**Forecast and bar.** Zero change in retrieved candidates. Require identical default output apart from known volatile fields and exact per-detection agreement with the Python predicate, including 43/44, 57/58, two qualifying windows, gaps, nonconsecutive windows and q40. Require saved-report rescoring and seconds to agree with live scoring. Fail clearly on missing evidence. The risk is a correct search and a silently different rescore. This is an engineering check on seen data. Spend no fresh seeds on it.

### 3. Measure what a new seed currently misses, 5–8 hours

**Hypothesis.** The union’s in-range gain survives NAS distractors under damage, but related recordings dominate its incremental errors (0486:9–21 and the shared replay). Add a bounded NAS evaluation of preselected rendered excerpts using the existing padding and exclusion rules. The NAS command currently has no `robust` or `mixes` arm (`E/commands/invariant_scale.rs:59–96`). Start with v1 only. Use existing eligible sources and stores. Draw by recording family from outside prior query panels where available. Do not equate NAS distractors with NAS queries.

Aim for 60 indexed families × four prespecified in-range conditions (clipping, high-pass, blend and clean), plus at least 100 other family draws with the entire recording cluster removed, and a separate, deliberately enriched set retaining relatives. Rotate omissions in batches. Include sparse starts and ends. Audit that the true rips were removed and all intended distractors loaded. If family novelty is insufficient, report the actual overlap and call it a repeated-material stress test.

**Forecast and bar.** Expect low single-digit percentage points over A58 and little over 50. Require ≥2 points over A58 on damage, nonnegative net over 50, gains across ≥5 families, no clean losses relative to A58, no confident unresolved errors and no incremental known-different errors over 50. Report partner, title credit, duplicate and related outcomes separately. Do not pool the enriched sample into a population rate. Failure still gives the missing negative panel.

### 4. Reduce search time without changing a line, 4–7 hours

**Hypothesis.** A large part of NAS time is spent sorting inadmissible hits and scoring tiny offset clusters (0392:15–25). Instrument first. Then test the exact span table and early exits below, one at a time. Use the same binary settings, fixed jobs, identical renders, warm and cold phases separately, at least two isolated A B B A blocks of narrow and wide v1. Measure CPU, elapsed median and p95, peak resident memory and live bytes per posting.

**Forecast and bar.** My estimate is 20–50% less search time if fit dominates. Require ≥20% median improvement on the primary wide run, ≤5% regression in narrow p95 and peak memory, and identical ordered lines, chains and detections on tie fixtures and seen panels. Keep the original raw census definitions. A different floating boundary, tie order or second line is failure. If allocation barely matters, retain the profile and stop there.

### 5. Price the extra speed range fairly, 4–7 hours

**Hypothesis.** Extra ladder rungs can match the hybrid on turntable sweeps. The invariant engine’s advantage may be in key lock, damage or cost. Compare ordinary ladder, expanded ladder, gap-only expansion, wide v1, B alone and J. Use 2037 as a rehearsal, then fixed new draws with both playbacks, off-grid speeds and generated overlaps. Report in-range and out-of-range separately. Match 0.80–1.30 where practical, otherwise label the symmetric 0.70–1.30 ladder and its extra cost. Include analysis, both searches, loading and verification, with candidate counts and time per hour of mix.

**Forecast and bar.** Of 256 extra answers in 0503:26, 237 were at ±10–16%. On 2037 the expanded ladder already got 480/480 turntable and 386 key-locked against wide v1’s 450 and 414 and B’s 475 and 29 (0432:4–21, 0501:8–9). Expect ≤5 turntable plays of difference per 480. Advance the more expensive design only for ≥2 points on in-range damaged or overlapping plays at no extra wrong titles, or equal recall within one point per playback with ≥25% less end-to-end CPU. Gaps alone miss covered edges (0292:30–40). Do not average that loss away.

### 6. Verify locally where speed moves, 4–6 hours

**Hypothesis.** The check through chain endpoints loses support when a record changes speed. Compare the current count, local offsets at the same analysis speed, then local offsets and per-line analysis speeds. Derive locations from invariant lines alone. Keep B’s 576 and 3 × 20 fixed. Test the 2% pitch ride first, then constant speed, key lock, transitions, related negatives and time-shifted controls. Count the same query anchors once across window boundaries.

**Forecast and bar.** J answered 43/80 pitch rides against I’s 80 (0503:26). I would expect 10–25 back, little on constant key lock. Require ≥10 extra per 80, no lost constant-speed answers or new unsupported confirmations, and verification ≤25% of NAS search time. Stop if residual offsets were already inside tolerance and local reanalysis does not help. Choosing whichever local fit maximizes the pair count would bias the check.

### 7. Measure the loss from line selection before changing the front end, 3–6 hours

**Hypothesis.** A few high-hit two-window misses result from a discarded three-window path. Trace the lost cases in 0461:23 and 0491:18 and a fixed sample of ordinary misses. Replay all admissible pitch bands and retain a diagnostic alternative per window count capped at three through chaining and suppression. Keep the search’s normal path intact. Compare true-location hits, viable lines, reachable chains, reported chains and accepted chains.

**Forecast and bar.** Likely a handful of clean queries, potentially more brief plays. Pursue an algorithm change only if a valid suppressed path explains ≥10% of sampled two-window misses across ≥5 families and the alternative adds no confident negative controls. The diagnostic may expose many more accidental paths. An oracle that knows the right location measures headroom only.

### 8. Rehearse a public confirmation, 4–7 hours

**Hypothesis.** Wide v1’s open recall gain persists without distortion and the apparent perfect specificity weakens with realistic absences. Rotate disjoint groups of references out of the **open** index, including complete three-track absences. Actually remove them before search. Retain the original fully indexed run. Report correct and wrong entries, absent hours, seconds, effect, position and family-weighted differences. Include the frozen sparse clause as a secondary diagnostic only if affordable.

**Forecast and bar.** Expect 5–8 points of macro recall gain without distortion, with uneven sets. Require exact reproduction of published baseline totals, no unexplained exclusions, ≥3 points over the ladder without distortion and zero extra unsupported entries in omission runs before proposing a confirmation. This is a rehearsal on seen material. Keep the reserved half closed pending the user’s decision (`docs/decisions-queue.md:237–245`).

**For the immediate work window**, start 1, 2 and the measurement part of 4 independently. Give one session exclusive timing slots. Split ownership of position export and rule serialization before changing shared report types. Use the remaining time on 3’s source manifest and scorer if a full run cannot finish before review. No autonomous session should consume the reserved data to meet a deadline.


## Algorithm review

**Where the work happens.** The ladder stores native reference peaks and indexes their pairs. The 41 speeds change the *query* analysis, including STFT window and hop on turntable rungs and hop alone under key lock. Fitted confirmation has 240 hits in three windows. The older 200 is a different pass (`C/speed.rs:78–186`, `C/search.rs:98–135`, `C/confidence.rs:62–85,128–139`). A fair comparison charges each engine for the stages it actually runs.

**Time and frequency resolution.** The 8 kHz, 72 bins/octave, Q 51.4, 8 ms step design is a defensible compromise (`C/invariant/profile.rs:41–69`, `transform.rs:74–106,120–166`). The wider kernels in frequency helped at fractional bins. The Q comparison also changed the tile, so avoid attributing the full 36.41% to 43.29% difference to Q alone. The highest octave recovers only 73.4% of points and 23.2% of hashes (0299:24–39). Cheapest test after session 7 would be a second query phase 4 ms later on a small half-bin and damaged panel, scored separately and as unique reference anchors recovered. Hold tile duration and tolerances fixed in physical units. Count extra false matches and compute. A global 4 ms grid would also require revisiting step and span widths.

**Maxima and compression.** The strict ±11 step, ±12 bin test uses raw energy. The 3 × 3 sum may move the point one cell, then the code stores the moved cell’s raw level in dB with a floor (`C/invariant/events.rs:110–125,133–193`). A strictly monotone transform with a corresponding floor preserves the maximum and rank before rounding. Compression can matter inside the sum, in quantization ties and in the quota. First record how often moving the point changes level order or hits the floor. Try the sum of square roots of energies for the quota using stored levels. Only then try changing the smoothing or storing the smoothed level on excerpts. A new NAS front end is premature.

**Geometry and bits.** Each anchor selects two loudest partners within 128 steps and 63 bins. Span is at least 16. The two absolute interval classes, anchor band, time order bit, magnitude and frequency orders and ratio occupy 25 bits (`C/invariant/hash.rs:20–49,192–206,262–295,388–449`). The time bit `later_gap_longer` is exactly `ratio ≤ 31`. The earlier fraction r is below ½ exactly when half-up rounding of 63r yields at most 31. This bit adds no information to an exact key. It *does* split near lookups at 31/32. If removed from storage, clip the ±2 range to the same half to preserve behavior. Exhaustively test all integer spans and middle times. Crossing that boundary would be a separate experiment with little headroom (0299:29–36).

**Quota and lookup.** Keep dense queries. They remove a selection mismatch when one-second boundaries move. Their unused energy calculations (`hash.rs:363–369,389–399`) are worth skipping only if measured. Quota 40 roughly doubles storage, improves clean hits by 80% but 0 dB blends by only 42%, and improves the 262 protocol by 18 of about 5,000 while reducing related answers under its own rule. Quota 60 exceeded the cost cap (0411:9–24). The median q40/v1 hit ratio on jointly detected plays was 1.52 on UnmixDB against 1.74 on fresh sweeps (0452:12–16). A cap is a poor proxy for actual density. Measure reference candidates, kept anchors and hits per second over **truth-defined** spans, including zeros, before testing any bounded density correction. On negatives use fixed-length spans around candidate locations. Conditioning on successful three-window detections hides losses.

Do not repeat positional partner variants (0441:18–21), removing magnitude order (0343:18–26), or unconditional band expansion (0461:19–27). Narrowing the ratio from ±2 to ±1 costs about 2.6 points of field survival (0299:36). Band expansion genuinely recovered extreme speeds, but doubled work and changed winning lines. A selected second pass confined to strong extreme-speed candidates would have to preserve the original path and count the additional false opportunities. It cannot retrieve candidates absent from the first pass.

**Line fit and chains.** The slope grid is robust to gross outliers. The pitch mode is less robust. Consider four span-compatible hits at offsets 0, 1, 2, 3 steps, with shifts 0, 9, 10, 11 bins respectively. All fit the four-step interval. The mode ties, 0 wins, and only one hit remains. The nested suffix is skipped because it ends at the same place. Centering at 10 would give a legal three-hit band (`C/invariant/lines.rs:27–42,247–341`). This is a counterexample to maximizing support, not a measured frequency or a violation of the specified mode heuristic. Test fixed-slope fixtures and count changed lines before expanding the search. Forcing pitch to follow tempo removed many incidental hits but barely changed the strongest related one (0332:21).

Chaining maximizes hits per endpoint, consumes lines greedily, then suppresses overlapping detections. The acceptance statistic needs windows as well as hits. The link test uses predicted time and optional speed proximity, without preserving the full history of pitch shifts (`C/search/chains.rs:55–137,182–234`, `C/search.rs:560–603`). Trace offset, residual, shift, playback, support span, unique anchors and runner-up path through each rejection. Report occupied time as well as touched windows. A short play straddling a boundary and a continuous 30 s match can both touch three windows. Existing survival counts look near the true anchor and omit shifted-out points from part of the denominator. They do not require the line’s span agreement (`E/invariant/survival.rs:743–790`). Connect these counts to actual lines before choosing another hash.

**Verification.** The ladder count uses the chain’s fitted speed and majority playback for extraction, a separate endpoint slope for placement, then local offset selection within ±12 frames. It includes every window touched, even gaps (`E/invariant/ladder_count.rs:199–270,287–378,390–445`). Log the disagreement between those two slopes. Check edge validity before using decoys. The aggregate decoy `exact` filters invalid windows, while `near` is copied from the full count (lines 257–270). Test a partially out-of-file decoy. This does not affect J. Four decoys estimate local coincidence poorly for repeated breaks and do not simulate selection of the best match in a collection.

For a new verifier I would first ask whether the audio contains any distinguishing evidence. On development pairs with documented shared intervals, use the known mapping to compare short flanks outside the common passage. With speed compensated, correlate time differences of locally centered log band energies, separately in each usable flank. Fit on one group of frames, score on another, and compare with time-shifted controls and alternate versions. Count unavailable flanks and lost true plays under overlap. Do this as an oracle diagnostic before designing an automatic way to find the flanks. Spectral agreement *inside* identical audio cannot select a version. The earlier point-share, harmonic and rarity work is reason to stop unless flanks separate pairs under damage (0383:8–17, `docs/roadmap.md:554–599`). No filename, title or prior listening label belongs in retrieval.

**Search cost.** At NAS scale 25 bits deliver 15.9 effective lookup bits, 247,500 postings per query-second and about 61 raw hits per asset-window. Of groups with hits, 99.6% already reach three (0392:9–25). The engine materializes seven 32-bit fields per hit, sorts everything, copies each group and repeatedly scans and allocates per slope and offset cluster (`C/invariant.rs:321–335,353–375`, `C/invariant/lines.rs:82–133,160–218,255–341`). At 28 bytes per hit that is about 69 MB of hit payload per active 10 s window before spare capacity. Measure actual layout, allocations and time by stage.

- Precompute the first and last admitted slope for each pair of integer spans 16 through 128 with the actual floating predicate. The absolute residual is convex in slope. Empty intervals contribute to no line, so discard those postings before materializing hits. Preserve the raw lookup counters. Use the same table for both ranges.
- Reuse per-worker scratch buffers. Iterate active hit indices per slope in original order if rescanning dominates. Skip offset clusters shorter than three or strictly shorter than the best valid support. Preserve `last_end`, all ties, spread, line removal and ordering. Never discard equal-size candidates. Compare against exhaustive slopes. Skipping entire popular buckets already lost answers (0333:8–18).
- Separate the raw census from timed search, index build from steady state and per-query elapsed time from throughput (`E/invariant.rs:590–611,739–799,1280–1334`). The loaded 7.48–7.90 seconds in 0503:14–27 are not an isolated latency baseline. In 0433:16–22 the one-thread narrow/wide measurements were 2.06/2.97 s for v1 and 4.19/7.97 s for q40. The runs do not establish a slowdown across sessions.

**Index layout.** The current 8-byte posting stores ratio 6, asset 16, step 17, bin 9 and span 8 bits, leaving eight spare. A 19-bit directory adds about 2.1 MB (`C/invariant/index.rs:38–60,148–184,247–302`). If memory still matters after reducing temporary hits, try a 6-byte representation on paper first. A full-key directory supplies the ratio and the anchor’s band. Keep asset and step unchanged, use six bits for the bin within the 45-bin band and seven for span minus 16. That is 46 bits. A 32-bit offset table for 2²⁵ + 1 entries costs 134.2 MB, giving about 6.44 bytes/posting at 302.6 million and 6.22 at 597 million, excluding assets and build scratch (0392:10, 0492:10). Near lookup takes two offsets per contiguous range. Reconstruct the bin from the actual posting band on neighbor lookups. Test small-index overhead, unaligned decoding, peak build memory, byte-for-byte result equality and cache cost. Keep the current layout unless the measured saving survives all of those. Distinguish the fullest 1% of all slots, occupied buckets and complete hash values (`E/invariant.rs:414–451`, 0333:3, 0392:12).


## Registration, statistical power and audit findings

**Freshness.** I deduplicated the v1 NAS sweeps listed under `configurations.v1-nas.calibration.sweeps` in `work/s108/m.json` and `evaluation.sweeps` in `work/s108/fresh.json`. I used the first report of each triple, removed repeated speeds and rows by file and `start_seconds`, then joined the same duplicate clusters as above. The earlier 720 draws cover 252 files and 234 clusters. The new 160 draws cover 140 files and 131 clusters. Every file/start combination is new, but 133 files and 125 clusters recur. Of 40 left-out draws, **38 of 39 clusters** recur. On the very same file, 78 of 160 starts are less than 30 s from a previous start and 51 less than 15 s away. These are nominal distances, not measurements of audible overlap. Sweep selection favors interior excerpts (`E/sweep.rs:53–56,563–585`). Similarly, 159 of 189 fresh clusters in 0492:4 were already represented.

Track exposure to family, file, source interval, partner, transform recipe, index role, variant, date first seen and which decision used it. Keep a single ledger across worktrees. A new render tests transformation robustness. A new recording tests transfer. A new library tests distractor distributions. Report these as separate claims. Assign connected recording and known relation families to folds before drawing, keeping duplicate rips together. Never promote a previously inspected family to unseen status. Existing development mixes are useful regression tests but nearly saturated (0343:15, 0501:11–15). New independent real mixes with independently established tracklists would change the product case most. Keep user-only judgments and the existing held-out material outside autonomous work.

Zero errors in 39 independent identical-risk family trials would still permit a one-sided 95% upper risk of `1 - 0.05^(1/39)` or **7.4%**. With 131 it is 2.26%. Those are illustrative, since sampling, correlation and observed reuse violate the idealization. A zero-event bound below 1% takes 299 such independent trials, below 0.1% takes 2,995. Nine speeds are not nine independent families. See [Hanley & Lippman-Hand, 1983](https://jamanetwork.com/journals/jama/article-abstract/385438). Report denominators for absent families, affected mixes, wrong titles and wrong seconds per mix-hour. A bootstrap of zero observed events gives no useful upper bound. For paired recall show discordant counts, family-weighted differences and intervals resampling complete families or original mixes. Also report the result with each dominant family removed. No statistical rule makes a known confident wrong answer acceptable.

**Freeze the meaning of an error.** Session 96’s classes answer a diagnostic question. A ladder witness of 60 can move an invariant detection from (iii) to (ii) on one speed and back on the next (0391:3,15–19). That creates a circular comparison for any rule that itself requires ladder evidence. In particular every new agreement case with a suitable witness could escape the class (iii) count by construction. A verdict of `different` also supplies a relation record. Nine raw wrong answers on NAS 2090 coexist with J1 passing (0503:19–22).

Freeze a symmetric, engine-independent table before testing. Count exact recording credits, extra same-title credits per ADR 0022, documented different versions, other known relations and unresolved detections. Preserve the official panel-specific scores beside this audit. Give raw unsupported counts for **all** systems before splitting by relation. Treat an unresolved result as unresolved, retain it in a conservative error total, and show ladder evidence in a separate column. Report gains and losses of individual files as well as titles, including a wrong file beside a correct one. Never infer identity from a filename or write verdicts automatically.

**Margins.** Keep prior failures as recorded. Change the next primary statistic. The ratio of the weakest right query to the strongest other detection mixes two order statistics, often from different recordings and sometimes from detections ineligible under the rule. It changes with the number of draws. In 0453:15 the maximum was 77 in two windows, against 41 in three or more. Use the actual fixed decision per query, the strongest *eligible* other, distances to each clause, worst families, lower quantiles of correct support and paired losses. Keep the extreme case as a named stress test. Distinguish an observed error that blocks use from an uncertain estimate of average improvement. An OR cannot lose a detection under its first clause on unchanged candidates. U2 is a useful implementation assertion. The factor 38/33 used to set 44 rests on one jump and a fresh maximum of 27 barely stresses it (0485:8–24, 0486:21).

Separate a transform ablation at a common fixed rule from end-to-end recalibration. Refinement at its newly derived 85 named 141 relatives, while the same detections at 100 named 92 (0443:23–25, 0472:16–19). Measure both effects, and name one primary. Do not declare a rule portable because all fresh cases fall outside the region where decisions differ (0451:19–22). Before freezing, estimate how many discordant families the proposed panel can resolve using prior panels. Predeclare a small number of primary contrasts and a stop date. Log every attempted setting. Repeatedly promoting the best seen variant to another overlapping seed makes the final apparent success rate optimistic.

Refinement is the best example. The comparison was **Bullet Time (Maldini VIP) [CUT] against The Nine**, two titles by the same artists. Whether they share material remains open. The Nine (Evol Intent VIP) is a separate, documented case (0391:15–17, 0482:18, 0490:11–22). Refined q40 raised the former from 105 in two windows to **125 in three**. That is three below 128 but **already passes A58 at 116**. The fresh-only A58 table (0492:4–9) cannot clear this seen case. I would not waive N1. I would also not conclude that sub-bin estimation failed as a measurement technique. It improved half-bin survival by 28.4%, gained 43 damaged answers at 262, and reduced NAS reads by 11–16% (0442:17, 0471:18–22, 0492:12–23). Five of six fresh gains came from one recording (0491:18). Revisit the archived variant only with a materially different verifier. Similarly, q40 wide’s extra VIP at the speed boundary is consistent with the search doing its job. Its 1.90× cost remains a separate failure (0433:16–22).

### Reproducibility fixes before another confirmation

- `E/invariant/variant.rs:151–172,185–223` defaults a non-v1 design such as q40 to the v0 rule of 40 unless explicitly overridden. `Made` records a profile and rule, omitting the range included in `design_label`. `E/mixes/external.rs:40–47` has no corresponding structured configuration. Persist effective profile, range, playback, quota, rule and panel identity with every result. Check old-report behavior in `C/confidence.rs:116–174`, `E/mixes.rs:517–555`, `E/seconds.rs:47–73` and `E/commands/saved_reports.rs:543–570`. Reject incompatible span overrides until defined.
- `S/window_rule.py:192–209,305–327,352–366` treats sweep title credits as right but joins mix truth by cluster alone. Rust accepts title credits for mixes (`E/mixes.rs:604–641`). `work/s107/scripts/joint.py:38–85,106–155` also handles held-out title credits, mix B matches and `robust` same-title roles differently across branches. Eight China Cup cases illustrate the reporting ambiguity (0491:17, 0492:21). A scan replay retaining only the strongest credited detection and listed false candidates cannot generally certify arbitrary window rules (`S/window_rule.py:492–499`). Test a lower-total passing chain beside a higher failing one. These are potential discrepancies, not evidence that a specific headline total is wrong.
- Move the scoring logic needed for reproduction out of unversioned `work/` scripts. `S/rule_candidates.py:133–140` depends on `work/s96/classes.py`. The latter uses local paths and the witness convention (lines 11–46,113–142). `work/s107/scripts/joint.py:43–48` can silently turn a missing join into no ladder evidence. `unmix_joint.py:23–33,42–59` zips rows and uses absolute distance from 1. Check unique composite keys, equal lengths, matching truth and completeness. Count 0.80–1.30 directly. The symmetric 8–20% and 20–30% groups total 102, of which 16 lie below 0.80, leaving 86 (0434:10–17, 0504:10). Also reconcile “bass cut” in 0434:17 with +6 dB below 100 Hz in 0400:17 before interpreting direction.
- `scripts/invariant-protocol.sh:65–79,119–129` uses a build path and a final log line to resume. Hash the binary, scorer, panel, render recipe, inputs and effective options. Require the complete expected row set and atomically finalized reports. A run was once scored mid-write (0311:17–18). Fail a comparison with an unexpected missing NAS record (`E/invariant/scale.rs:151–218`). The reviewer should independently reproduce a handful of joins and boundary decisions before results, then audit denominators after the freeze. Keep the existing precommit review and two regressions (`docs/session-rules.md:136–153`). Use saved detections for most screening and reserve full reruns for a changed retrieval stage or locked confirmation.

## What I would publish and what would change my mind

The credible paper is about **which evidence survives changes in speed and sound, and when shared recordings defeat verification**. ADR 0026:5–32 gives a sound rationale. Describe a clean-room interpretation and list the choices the papers leave open, including event density, partner selection, lookup neighborhood, grid fit and decision rule. Six & Leman (2014, §§2.1–2.6) supply the invariants. Six (2021, §2 and §3, figures 1–2) evaluates short-query retrieval. Its top result on a short excerpt and every accepted file in a long mix answer different questions.

**Replay.** Giving each of the 117 played open excerpts equal weight, wide v1 minus ladder averages **+11.81 percentage points**, with 76 wins, 13 losses and 28 ties. Without distortion the mean is **+6.77 points**, with 41 wins, six losses and 70 ties, so the median difference is zero. Compute each file’s fraction of whole plays found under each system, difference them, then average. Raw gains by set are 216/1,557, 11/139 and 237/1,877. The overall advantage is broader than distortion alone, but it does not describe every recording.

The open data have 101 overlapping three-excerpt playlists with 12 variants each, 24 indexed excerpts never played, 63 clipped plays and 31 silent whole-play spans by the existing diagnostic (0400:17–28, 0402:28). Freeze the labelled primary denominator and an audibility sensitivity analysis. Show leave-one-set-out estimates and preserve dependence among repeated playlists and adjacent excerpts. Three sets cannot establish generalization across genres. With only 43 empty seconds in 126,354, zero wrong entries barely tests unknown audio. There were already mislabelled seconds (0401:25). Include second-level known and absent scores following [Sonnleitner et al. 2016, §5](https://www.cp.jku.at/research/papers/Sonnleitner_etal_ISMIR_2016.pdf#page=4), plus timing error, unique false titles, affected mixes and candidate recall before verification.

Freeze a small primary comparison of default ladder and wide v1 under one explicit rule. Include matched-range ladder, v0, narrow v1, q40, A58 versus the union and A/B/J as **open-set ablations**. Show fixed thresholds and operating curves on development data, with identical query sets, ranges and credit policy. Include the existing unmodified Panako D and T′ benchmark at 13 with its different window semantics, repeat variation and store coverage (0420:13–20, 0421:23–28). Avoid inferring algorithmic superiority from those settings. Keep any external benchmark work separate from implementation. Supply public-data recipes, hashes, versioned scoring, table reconstruction, small synthetic fixtures, hardware and timing protocol, and aggregate private-panel statistics. Preserve failed registrations and commit identifiers. Private audio and private location details stay outside the package.

I would support an opt-in product proposal only after independent, naturally mixed in-range material shows useful additional plays or coverage, no extra unsupported titles against the ladder on absent and related challenges, and acceptable end-to-end cost. A replacement must also preserve the ladder’s unique successes, matching-file coverage and unattended behavior. If agreement fails on shared audio, local verification does not recover pitch changes and the expanded ladder matches wide retrieval at comparable cost, finish the research record and stop product integration work. The measurements would still explain why a compact invariant index recovers distorted audio yet leaves the hardest identity questions unresolved.

