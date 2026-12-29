# Roadmap

Start with the [working state](status.md#working-state). For a named
assignment find its item below. **D** numbers refer to the
[user's decisions](decisions-queue.md), independent of the queue order.
For the evidence and caveats search the same bold name in the
[record through session 161](history/roadmap-161.md) and the
[earlier record](roadmap-history.md). Numbers like 0279 identify
[experiments](experiments/).

## libgunfinger

Research publication still takes about two thirds of our time. For
the product, the first priority is an embeddable Rust matcher
([decision 24](decisions-queue.md#24-embedding-gunfinger)).

The CLI now uses the [core operation](../crates/gunfinger-core/src/identify.rs)
through grouped plays under [ADR 0031](adr/0031-embedding-gunfinger.md).
The [direct checks](experiments/1424-shared-cli.md) and
[development comparison](experiments/1425-shared-regression.md) found
no changed answer. The internal interface assumes a raw index for the
current profile and canonical samples. Keep the public API open.

1. **ID watcher studied on synthetic inputs.** [1431](experiments/1431-watcher-results.md)
   lost 12 of 26 correct additions on saved gaps, even with padding.
   The [whole-mix control](research/2026-12-27-id-watcher.md)
   recovered exact new-file detections using the rebuilt skip list.
   Keeping old detections split six copy groups. Rerun on the full
   library for parity. Accuracy on music remains open.
2. **Index updates tested on synthetic inputs.** The [scan exchange](research/2026-12-27-old-evidence.md)
   reproduced all 30 changes to old detections. The [packed update](research/2026-12-28-index-updates.md)
   matched clean searches on all 15 edits. It retained pairs but still
   moved most postings. Rerun the whole query and regroup.
3. **Prepared searches can stop.** The [internal operation](research/2026-12-29-prepared-cancellation.md)
   joins workers before returning cancellation or a start error.
   [Direct checks](experiments/1554-prepared-parity.md) and [both scales](experiments/1555-prepared-regression.md)
   matched the parent. The [separate resource study](research/2026-12-29-library-resources.md)
   limited reservations only. The [dense study](research/2026-12-29-dense-memory.md)
   exceeded 16 MiB in discovery and fitting. A caller can now
   [limit five buffers](research/2026-12-29-search-buffer-budget.md)
   across workers and recovery. [Refusal](experiments/1583-buffer-refusal.md)
   leaves the index reusable. The CLI remains unlimited. Before offering
   a whole-operation limit, account for uncapped allocations and results.
4. Return evidence for copies and shared passages separately from
   confident identifications. Evaluate retrieval (0295–0296) before
   considering two-way time maps for recordings with drift or skips.

## The active queue (2026-11-05)

For other work keep the order from the
[review](research/2026-11-05-external-review.md).
Skip finished and blocked steps.
A next step grants no data access. For publication see **Public DJ-mix
datasets and per-second scoring** and **Before publishing** below.

1. **The harness measures what it says.** Done (0279–0280). Reuse of
   identical render recipes across work directories is optional.
2. **`--under` before its default.** Fixes measured. Wait for a real
   annotated double drop and D2 on time, memory and errors (0281–0284).
3. **The user's decisions** can be implemented together once approved,
   with one full protocol run.
4. **Real mixes with roles.** D6 first, then independent truth and a
   field trial outside both roles with about 20 entries a week by ear.
5. **The minimum span** has an opt-in answer (ADR 0028). D1 blocks a
   single frozen confirmation scored by passage and placement.
6. **Two records for a flagged inverted file** passed the separate-record
   pilot (0288–0289). Wait for D3 then an ADR.
7. **The band profile of 0034** failed at small scale. D10 before any
   new registration or extraction.
8. **A second-chance search over the gaps** needs a revised definition
   of covered time for returning plays on new mixes (0292, 0862).
   D9 covers the playback default.
9. **Hash-rarity weighting** closed (0294). See D8 for diagnostic code.
10. **Break search, measured as retrieval** needs listening and rescoring
    with `break_answers.py` and `--judgments` (D4, 0295–0296).
11. **Process.** A variants runner could share renders and one index for
    a baseline table. Diagnostic cleanup waits for D8. Recording the
    FFmpeg version and choosing a resampler need a profile change and
    ADR. The posting-count cut waits for D11.
12. **The invariant engine** runs separately under
    [ADR 0026's rules](session-rules.md#the-invariant-engine). D19 first.

Demoted pending new evidence are general harmonic and band-dynamics
verification, global stereo power, wider fan-out and a large Panako run.
Reopen speed work only if the masking default needs it. Shared-material
statistics wait for D7.

## Library and storage

- **Session disk space.** [Checks and retirement](session-storage.md) implemented in session 181.

- **Search memory at scale.** Outside the queue. Try sorting lines without
  the half-size copy while keeping detections identical (0029, 0063, 0086).
- **On-disk index.** Built (ADRs 0011, 0014). Compression past 4.29 GB needs
  64-bit byte offsets (0087).
- **More than 65,536 assets.** Wait for growth. Measure memory and genre
  boundaries before sharding by asset range. Keep one rule and choose the
  fullest 1% globally (ADRs 0007, 0010).
- **Library identity and relocation.** ADR 0012 covers relocation. Check
  throughput, reconnects, filename normalisation and timestamp precision
  against session 32 before reindexing (ADR 0020).
- **Files that vanish while the library is listed.** ADR 0015 still allows a
  partial listing after reconnection. Compare root devices when a mount point
  can remain empty.
- **A share that hangs.** ADR 0018 covers the child processes. Listing,
  metadata and open calls can still block. Stopping after repeated stalls
  needs a decision.
- **Library ignore file.** DJ sets are excluded, uploads cut from sets
  retained. Preserve literal user patterns (ADR 0009). Check the unresolved
  mixed-CD note against session 10 before any authorised change (0065, 0278).

## Reports and command line

- **Time without a confident match.** Gap reporting is built (ADRs
  0023–0024). For recurring passages measure whole mixes and archive cost
  (0267–0268). Consider novelty segmentation only if counting fails.
- **Possible plays inside a confident play of another recording.** ADR 0019
  still applies. Whether to print a marked play needs an ADR (0215–0218). For
  masking see D2 and the related-version failures in 0255–0258 and 0284.

## Matching

- **A minimum span instead of 3 windows.** Keep the hit threshold fixed when
  isolating placement. No early span variant passed both tests (0136–0142,
  0146–0148). See D1, ADRs 0027–0028, 0905, 0921, 0941 and 0960–0971. Seek
  independent shared passages and real missed short plays.
  [1091](experiments/1091-threshold-stability-results.md) found borderline
  changes through first-pass filtering on generated public plays.
  Stability at collection scale remains open. The paired
  replay in [1011](experiments/1011-public-rescue-results.md) uses
  previously scored generated plays. On those plays the in-label recount
  covers 94 of 96 rescues, strict regrouping 48
  ([1031](experiments/1031-fixed-hit-results.md)).
  Under varied conditions on the same targets, the full recount in
  [1081](experiments/1081-mixing-results.md) retained 631 of 691
  rescues, the in-label recount 622 and strict regrouping 366.
  The 90% test for the full recount is unresolved.
  On the 916 short heavy misses, [1111](experiments/1111-blend-results.md)
  found that removing the ramps in isolation gained 346 plays and
  removing overlapping music gained 224. On new offsets in the same
  recordings [1141](experiments/1141-refinement-results.md) gained
  ten of 936 mixed plays at +6 dB in refinement.
  In [1181](experiments/1181-gain-passage-results.md) gain recovered
  no partial cues. The shifted rule and the two-search comparator
  each added an indistinguishable copy. Stop this replacement.
  On the private panel the recount recovered 469 of 476 second-search
  rescues under either credit rule. The matched thresholds increased
  wrong file counts on shared passages ([1042](experiments/1042-scoring-results.md)).
  [1052](experiments/1052-passage-inventory-results.md) leaves ten
  detector-selected families with no independent verification. Keep
  validation for D1 and seek a separate catalogue screen for a version study.
  [1151](experiments/1151-shared-signal-results.md) provides a synthetic
  check for unplayed files. Moving the same 24 s cues reversed the
  12 s asymmetry in [1201](experiments/1201-shared-length-results.md).
  The nominal copy interval missed nine shifted errors per arm
  ([1212](experiments/1212-cue-placement-results.md)). In each,
  four hits from one frame crossing the splice supplied the extra
  window ([1221](experiments/1221-boundary-results.md)).
  Even a full-period delay changed source hits through the refinement
  frame origin ([1251](experiments/1251-period-results.md)).
  On 15 s cues [1261](experiments/1261-short-results.md) found changes
  in confident names. Most source changes lacked a chain at one end
  ([1262](experiments/1262-short-fits.md)). Separate aligned and offset
  starts ([1263](experiments/1263-short-phase.md)). In all 67 one-sided
  shifted source changes, distinct selection removed every usable link
  ([1271](experiments/1271-chain-results.md)). Exchanging four rungs
  reversed chain presence on 61 ([1273](experiments/1273-chain-exchange.md)).
  Restoring one compatible pair [recovered clean answers](experiments/1281-compatible-results.md)
  but [added wrong files](experiments/1282-compatible-errors.md) under both
  rules even on omission. Stop that candidate.
  All seven new shifted errors at phase zero needed one crossing frame
  ([1291](experiments/1291-splice-results.md)). Excluding those anchors
  also [lost correct calls](experiments/1294-splice-source.md).
  Requiring two anchor frames in each counted window [lost seven
  shifted music calls](experiments/1303-frame-music.md). With compatible
  pairs it [left three new synthetic errors](experiments/1307-frame-errors.md).
  Stop both variants. The [v2 support audit](research/2026-12-27-window-diversity.md)
  found no comparable first windows at equal hit counts. Three of
  660 extra music credits depended on one frame. The [note](publication/paper/shared-passages.md)
  distinguishes lost windows, failed grids and missing files.
  The first pass [misassigned pairs](experiments/1311-anchor-order.md)
  when peaks in one frame straddled a boundary. Direct assignment changed
  [music intervals](experiments/1316-anchor-intervals.md) but no confident
  names and [restored no missing chain](experiments/1312-anchor-cues.md)
  from 1271. The [bounded correction](experiments/1321-anchor-correction.md)
  preserved confident files and credits on [small](experiments/1332-development-small.md)
  and [NAS](experiments/1334-development-scans.md) but changed evidence
  at both scales. Both strict comparisons failed at each scale.
  [Decision 5](decisions-queue.md#decided) allowed only the checked
  development comparison. All [seven NAS errors](experiments/1333-development-nas.md)
  remain. [Adopted the correction](experiments/1340-window-adoption.md)
  with 240 hits in at least three windows.
  Keep the second seed range for a separately registered comparison
  of a frozen candidate.
- **Speed that wanders within a play.** ADR 0021 covers pitch rides. Test
  per-stretch speed only for a real marginal play. Short rides depend on the
  window rule (0180). Fitted alternatives failed (0251–0253, 0286).
- **The edge of the ladder.** Targeted rungs lost returning plays or added a
  bootleg (0292). Register coverage by confident segment or alignment on
  fresh generated mixes before deciding (0226–0230).
- **Peaks across frequency bands.** Wait for D10. Neither variant recovered
  enough damaged queries and one strengthened shared material (0207,
  0290–0291).
- **Detection boundaries.** Outside the queue. Measure aligned ends per
  second, including crossfades and pitch ramps (0020, 0031, 0139, 0175).
- **Where search time goes.** Demoted at 24 s per hour of mix at NAS scale.
  If masking cost requires work, check grouping results first (0171–0173,
  0200, 0202, 0214, 0243–0244). FFT lengths change peaks and need the second
  retrieval study (0109, 0119). For workers see D9.
- **Behaviour at scale.** At each larger size recalibrate, repeat the
  related-recordings census and check collisions across distinct recordings,
  genres and remixes (0015, 0023, 0239, D5).
- **The filter and famous breaks.** Count short fits that hinge on one hit
  and test real duplicates beyond padding (0222–0225, 0242, 0285–0287). For
  missing candidates try ranking by distinct files. See D4 and D11.
- **A confidence statistic for shared material.** Wait for D7. See the
  [limits of passage order](research/2026-12-21-version-evidence.md) (0990).
  [Waveform agreement](research/2026-12-21-real-versions.md) failed both
  retention limits on development music (1001). Any evidence
  change requires the shared development halves. Containment, session 21's
  frozen exploratory rule and another verifier need independent real mixes
  with checked versions (0091, 0116, 0133–0135, 0294).
- **Evidence beyond exact pair hashes.** Fixed-map contrast added no
  clean plays in 240 at zero additional errors against synthetic copies
  ([1173](experiments/1173-spectral-results.md)). Stop this verifier.
  Include related-version controls in any separate proposal for
  testing denser query peaks (0054–0059, 0149, 0206–0208).
- **Longer hashes.** Defer ladder triplets until profiling shows lookups
  dominate. A companion selector needs grouping to dominate (0014, matching
  proposals).
- **Evidence summed across a play.** Defer until reviewed misses contain
  compatible segments above 200 together. Chance and loops can accumulate
  (0011, 0055).
- **The invariant engine.** Harness only. See D12–17 and D19, the
  [design](research/2026-12-05-invariant-engine-design.md) §§43–46 and
  [research routes](reading.md#invariant-engine). Product use of joint counts
  or a limited second stage remains open (0505, 0555). Before retests check
  the December listening updates against 0493, 0513, 0561 and 0613.
  Outstanding proposals include an independent union margin test, a fresh
  absent panel and a version 1 retest of 0622. For ladder pooling see D18.

## Evaluation

- **The verdicts by ear on borderline pairs.** [1162](experiments/1162-listening-results.md)
  found indexed copies on omission trials. Implement
  [decision 23](decisions-queue.md#23-chance-matches-in-listening-decisions)
  before applying new judgements. Chance must block a duplicate join
  without creating a relationship for evaluation.
  Wait for more judged pairs before testing the 10 s drift variant
  (0187, 0220–0221). Keep D5 errors visible.
- **Clustering precision.** Inspect sparse joins and mixed-CD chains, sample
  by ear and resolve five joins and six cuts from 0295. A new join rule needs
  an ADR (0186–0187, D4).
- **The possible tier at NAS scale.** Keep 60. At each new size count weak
  true plays lost and possible plays per hour at higher thresholds (0092,
  0094, 0102).
- **Recall beyond the corpus recordings.** Measure brief, damaged and
  other-rip queries together (0143–0145, 0238). Check session 33's panel
  paths for Linux. Reserve validation for a frozen rule.
- **Stereo faults before the downmix.** Wait for D3. A window check for
  partial inversion needs a separate registration. Per-bin mid or side power
  remains unmeasured (0194–0198, 0263, 0288–0289).
- **More development mixes.** D6 blocks new searches. Each genre needs its
  own development and held-out roles, independent tracklists and a
  speed-range check. For containment include versions sharing long passages
  (0065, 0100). The [stereo pilot](../evaluation/stereo/README.md)
  starts with a private sound check before any ordinary take. It has
  no development or held-out role.
- **Automated counterexample search.** Compare a variant on the same seed.
  Extend damage, blends, fades and fault placement while keeping real
  positive controls (0264–0266).
- **Public DJ-mix datasets and per-second scoring.** Use the [public
  routes](reading.md#public-material-and-website) and D9. The user can check
  the proposed times and two misses by ear (0871–0874). Before final tests
  resolve missing files, independent annotation, roles and registration
  (0820–0822). For ablation test block 3 and a large absent arm. The
  set-aside and masking need separate material (0893). The [seventh draft](publication/paper/draft.md)
  and [methods](publication/paper/methods.md) include the
  [paired audit](research/2026-12-26-window-statistics.md) and
  [blend diagnosis](research/2026-12-26-blend-diagnosis.md).
  The [shared-passage note](publication/paper/shared-passages.md)
  distinguishes source credit from clean answers (1151, 1181) and shows
  how cue placement changes extra names (1201, 1212, 1221).
  [The version article](publication/paper/which-record-played.md) separates
  matching a passage from identifying a recording (1510–16, 1520–25).
  [Search timing](publication/paper/search-timing.md) shows why even a
  full-window delay can prevent a match before refinement (1262, 1271–73). The
  [engine comparison](publication/paper/engines.md) keeps the original
  curves pending complete candidate and partner evidence (1162).
  At fixed primary settings the [30 s ranking](research/2026-12-27-engine-weights.md)
  changes at 3.65% interruptions with the observed mix inside each
  group (1381). Removing one speed-change condition eliminates the reversal.
  The [engine check](publication/paper/check.md#17-checking-the-engine-comparison)
  recovers the joint rates and recall gaps. The first two tables
  support arithmetic checks only. The [reader](publication/unmixdb-window-test.md#run-without-git)
  reproduces both weighting CSVs with a separate local aggregate.
  Keep that input out of the packages.
  The [offline recipe](publication/unmixdb-window-test.md) covers the
  original and extended repeats (1062, sessions 186–187) and the
  [corrected matcher](research/2026-12-27-window-repeat.md).
  Keep both references. On [2,808 paired blends](research/2026-12-27-placement-stability.md)
  the answer changed on 690 blends under Default, 71 under Search
  and 128 under Recount. [Table 3](publication/paper/draft.md#what-if-the-dj-starts-the-same-blend-five-seconds-later)
  gives both successes and double misses. The [paired-start checker](publication/unmixdb-window-test.md#check-paired-starts-from-one-run)
  reproduced the table [from each version separately](experiments/1441-paired-results.md).
  The [local packages](publication/unmixdb-window-test.md#run-from-a-local-source-package)
  reproduced the [corrected](experiments/1451-package-current.md)
  and [historical](experiments/1452-package-history.md) results.
  The [paper check](publication/unmixdb-window-test.md#check-the-paper-against-the-results)
  now runs outside Git with the reader and local results. The
  [extension test](experiments/1463-article-results.md) remains unresolved.
  [Local commits and package digests](experiments/1502-package-map.md)
  identify the two matchers and their sources. Public references remain
  unassigned. Map them after any history changes and verify the actual
  distribution, including both studies and [fixtures](evaluation.md#a-first-check).
  Seek independent shared passages, real short plays timed by ear and
  prospective comparisons (D1, D6, 0941,
  [questions](publication/paper/open-questions.md), [internal follow-ups](brief-160.md)).
- **The printed tracklist.** [ADR 0030](adr/0030-tracklist-names.md)
  covers names within entries. Check independent examples before extending
  comparison to plus signs or glyph variants. Retaining marked plays or
  tightening merges across titles needs an ADR. Check equal-rank and real
  double drops first (0182–0185, 0217).

## Engineering

- **Before publishing.** Follow the [audit](publication/audit-179.md).
  The author rewrites the personal page. Prepare the 702 results with
  exact timings and review the [reduced tables](publication/study-tables.md)
  under [D21](decisions-queue.md#publication). Check what can be
  reconstructed from detailed hits. Keep original filename lists out.
  Keep the [repository](publication/audit-180.md) private. Preserve the
  original history. Verify existing access,
  agree on redactions and check the proposed history and distribution
  before release. The credited PCM margins are approved (D22). Check the
  [source terms](publication/sources-183.md) before sharing guide
  measurements, research tables or adding tips. For the
  evidence bundle add 0741's tables, 0794's continuous grid start and 0802's
  intervals (0932–0933). Respect D21–22, 0821 and [site
  restrictions](website.md#rules-the-site-keeps).
- **GitHub Actions.** The [manual CLI builds](cli-archives.md) await a
  first authorised test on the four runners. Running `scripts/check.sh`
  on push with FFmpeg for codecs remains separate and open.

## Done and closed

- **Shifted confidence.** [`explain`](cli.md#explaining-a-short-play) shows both placements on one fit (session 189).
- **Home page.** [Session 166](history/session-notes-162-199.md#session-166) leads with the Rust CLI and the full example.
- **Results by family and the split audit.** Done (0297). Further families
  require judged pairs or new mixes.
- **Hash-rarity weighting.** Closed (0294). Register file-relative weighting
  before cleanup or remove the diagnostic (D8).
- **Database.** Revisit only if detections need storage.
- **The Track/AudioAsset model.** Outside product scope (ADR 0017).
- **Report edits.** Outside product scope (ADR 0017). Listening is for
  evaluation.
- **No record inside the track length range.** Done in session 10.
- **Titles of mislabelled files.** Report disagreement and never choose a
  title (ADR 0017).
- **A full-screen TUI.** Replaced with questions and listening (ADR 0016).
- **Panako as an outside benchmark.** Measured (0130–0131, 0150, 0310–0313,
  0420–0422). A larger run stays demoted.
