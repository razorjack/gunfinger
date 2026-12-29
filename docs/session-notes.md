# Session notes

## Index

Use the assignment's number and branch. For older handoffs search
`^## Session N$` in the matching file. Early headings also use “summary”
and “findings”. For a date or subject search the [dated logs](status.md#index)
or the [historical index](history/session-notes-70-161.md#index).
Numbers can be missing and merges can arrive out of order.

- [Sessions 2–39 and early notes](history/session-notes-01-39.md)
- [Sessions 40–69](history/session-notes-40-69.md)
- [Sessions 70–161](history/session-notes-70-161.md), including
  [the December 19 batch](history/session-notes-70-161.md#the-night-of-2026-12-19).
  For 157 see [the decisions after that batch](history/status-2026-11-02-to-12-20.md#2026-12-20-the-users-decisions-after-the-night).
- <a name="session-162"></a>
  <a name="session-163"></a>
  <a name="session-164"></a>
  <a name="session-165"></a>
  <a name="session-166"></a>
  <a name="session-167"></a>
  <a name="session-168"></a>
  <a name="session-169"></a>
  <a name="session-170"></a>
  <a name="session-171"></a>
  <a name="session-172"></a>
  <a name="session-173"></a>
  <a name="session-174"></a>
  <a name="session-175"></a>
  <a name="session-176"></a>
  <a name="session-177"></a>
  <a name="session-178"></a>
  <a name="session-179"></a>
  <a name="session-180"></a>
  <a name="session-181"></a>
  <a name="session-182"></a>
  <a name="session-183"></a>
  <a name="session-184"></a>
  <a name="session-185"></a>
  <a name="session-186"></a>
  <a name="session-187"></a>
  <a name="session-188"></a>
  <a name="session-189"></a>
  <a name="session-190"></a>
  <a name="session-191"></a>
  <a name="session-192"></a>
  <a name="session-193"></a>
  <a name="session-194"></a>
  <a name="session-195"></a>
  <a name="session-196"></a>
  <a name="session-197"></a>
  <a name="session-198"></a>
  <a name="session-199"></a>
  [Sessions 162–199, December 20–26](history/session-notes-162-199.md#index)
- [200](#session-200), 2026-12-26, shared-passage figure, `s200-shared-passage-figure`.
- [201](#session-201), 2026-12-26, session archives, `s201-session-archives`
- [202](#session-202), 2026-12-26, full-period translation, `s202-period-translation`.
- [203](#session-203), 2026-12-26, short-play timing, `s203-short-play-timing`.
- [204](#session-204), 2026-12-26, short-play discovery, `s204-chain-discovery`.
- [205](#session-205), 2026-12-26, search timing on the website, `s205-search-timing-note`.
- [206](#session-206), 2026-12-26, compatible speeds on short cues, `s206-compatible-speeds`.
- [207](#session-207), 2026-12-26, crossing frames on short cues, `s207-splice-evidence`.
- [208](#session-208), 2026-12-26, two anchor frames per window, `s208-frame-support`.
- [209](#session-209), 2026-12-26, first-pass anchor assignment, `s209-anchor-windows`.
- [210](#session-210), 2026-12-26, bounded first-pass correction, `s210-window-fix`.
- [211](#session-211), 2026-12-26, known errors in development regression, `s211-regression`.
- [212](#session-212), 2026-12-26, first-pass window correction, `master`.
- [213](#session-213), 2026-12-27, corrected window studies, `s213-window-reproduction`.
- [214](#session-214), 2026-12-27, paired blend starts, `s214-placement-stability`.
- [215](#session-215), 2026-12-27, decisive windows, `s215-evidence-diversity`.
- [216](#session-216), 2026-12-27, engine rankings by condition, `s216-engine-weighting`.
- [217](#session-217), 2026-12-27, window studies and interactive comparisons, `s217-article-revision`.
- [218](#session-218), 2026-12-27, embedding the matcher, `s218-library-design`.
- [222](#session-222), 2026-12-27, checking paired starts from one run, `s222-paired-reproduction`.
- [219](#session-219), 2026-12-27, direct CLI comparisons, `s219-cli-parity`.
- [220](#session-220), 2026-12-27, shared identification, `s220-shared-identification`.
- [223](#session-223), 2026-12-27, local research packages, `s223-paper-distribution`.
- [221](#session-221), 2026-12-27, checking old mixes after additions, `s221-id-watcher`.
- [224](#session-224), 2026-12-27, checking the window paper, `s224-article-evidence`.
- [227](#session-227), 2026-12-27, checking the engine comparison, `s227-engine-claims`.
- [225](#session-225), 2026-12-27, old evidence after additions, `s225-old-evidence`.
- [229](#session-229), 2026-12-28, differences inside a shared passage, `s229-version-layers`.
- [226](#session-226), 2026-12-28, updating an index, `s226-index-updates`.
- [228](#session-228), 2026-12-28, local release rehearsal, `s228-release-rehearsal`.
- [232](#session-232), 2026-12-29, shared library resources, `s232-library-resources`.
- [230](#session-230), 2026-12-29, opportunities to compare versions, `s230-version-opportunities`.
- [234](#session-234), 2026-12-29, identifying a version, `s234-version-article`.
- [233](#session-233), 2026-12-29, stopping prepared identification, `s233-core-cancellation`.
- [235](#session-235), 2026-12-29, temporary search memory, `s235-dense-memory`.
- [236](#session-236), 2026-12-29, temporary search buffer budget, `s236-search-buffer-budget`.

## Session 161

[Documentation, website copy and the integrated recipe check](history/session-notes-70-161.md#session-161)
at the base of this change.

## Session 200

2026-12-26, `s200-shared-passage-figure` from local master `2bd7d8ae`.
[Brief](brief-200.md), [checks and replay](session-200-checklist.md)
and [audit](publication/paper/check.md#11-session-200-moving-silence-before-a-cue).

- At `e9038a72` the [draft](publication/paper/shared-passages.md)
  shows the measured 2 and 4 s starts in 1212. With the copy last,
  moving the cue later cleared 47 of 72 queries. With the copy first,
  it added a relative on 53 of 72. All source credits held. The net
  increase of six affected queries hides 100 changes. Keep the 93 of
  288 in the length study separate.
- The first independent Sol high review prompted visible wording
  for the windows touched by the copy and a clearer account of 1221.
  The replay explains why the third window counted on those fits.
  Frame timing cannot establish which samples produced the peaks.
  The final independent Sol high review found no further issues.
- The locked offline build passed 1,288 number checks, eight Python
  tests, five site unit tests and 25 browser checks. See the checklist
  for the startup filtering issue and the interrupted run and repeats.
  Primary work/s200 holds dist, dist.sha256, screens-final, scripts
  and logs. Run S/verify final after checkout cleanup. Leave ACTIVE
  for the integrator.
- No new searches or changes to detection, stores, scores, decisions
  or release. The reused synthetic families give no field rate or
  minimum copy length. Independent real passages remain open.
  Verify the proposed distribution separately before release.
- Integrated `11e2f1e4` on `2bd7d8ae`. Verified both reviews, repeated
  the number checks and eight Python tests and checked the retained
  build and 527 local links and resources. Inspected both settings at
  320, 390 and 1280 px and both fallbacks. See S/master-audit.log.

## Session 201

2026-12-26, `s201-session-archives`, from `16f81b3c`.
[Brief](brief-201.md) and [verification](session-201-checklist.md).

The [index](history/session-notes-162-199.md#index) and
[log](history/status-162-199.md) follow integration order. Search by
number or date. Both live indexes retain the old fragment names beside
the range links. Session 200 remains live.

Only documentation changed. No builds, data runs, decisions or changes
to pending work. Integrated `9c6a815d` on `16f81b3c` after verifying both reviews.
Repeated both archive checks, including the 397 moved links, all 78
rendered targets and 19 negative tests. See `work/s201/master-audit.log`.

## Session 202

2026-12-26, `s202-period-translation` from local master `1e5019fb`.
[Brief](brief-202.md) and [checks and commands](session-202-checklist.md).

- Before [1250](experiments/1250-period-translation.md) at `664afb30`,
  independent read-only Sol high review caught the shadowed report
  comparison and required checking phase separately from totals.
  Public fixtures and all 46 targeted tests passed.
- One instrumented release run on groups 4 and 5. All reports
  and historical comparisons matched. [1251](experiments/1251-period-results.md)
  found that restoring refinement frame phase restored A's lost
  hits on every affected pair. [1252](experiments/1252-period-copies.md)
  distinguishes missing chains and changed fits on B and C.
  No confident file changed. See [1253](experiments/1253-period-timing.md)
  for a separate first-pass window assignment check to pursue.
- Keep primary work/s202/ACTIVE through integration, REGISTERED,
  run with reports and cli.log traces, src and probe.diff, result.json,
  pinned, results.sha256, checks and logs. No changes to the product,
  shared stores, baselines, earlier results, D1, D7 or the reserve.
- A fresh read-only Sol high review prompted the before and after
  winner counts on different alignments and a check of agreement
  within each translated window. See S/windows.log. The registered
  scorer compares winner identities across each grid as a whole.
- After cleanup the 46 tests, scorer replay, independent recount
  and margin checks passed. Retain the 949 MiB audit directory.
- Integrated `5c9cb5e3` on `1e5019fb` after both reviews. Checked the
  registered probe, 46 targeted tests, 660 summary cells, 936 independent
  comparisons and the frame margins. The scorer reproduced the saved
  result byte for byte. Test whether shorter plays change confidence
  and separate the effect of alignment with the reference frames.

## Session 203

2026-12-26, `s203-short-play-timing` from local master `18e6dd16`.
[Brief](brief-203.md) and [checks and commands](session-203-checklist.md).

- Before [1260](experiments/1260-short-timing.md) at `1eb8d44f`, the
  independent read-only Sol high review prompted separate stage and
  shortfall counts, compatible controls and independent regeneration
  of placement digests. Public fixtures and 66 targeted tests passed.
- One instrumented release run with the 1250 probe. All historical
  reports and controls passed. [1261](experiments/1261-short-results.md)
  found 44 changed answers in the original shifted comparison with A.
  [1262](experiments/1262-short-fits.md) rejected majority recovery.
  [1263](experiments/1263-short-phase.md) explains the favourable starts.
  See [paired counts](research/2026-12-26-short-timing.md) for joins,
  blanks, extra copies, omission and controls. These are calibration
  observations in the same 24 families.
- Retain primary work/s203/ACTIVE through integration, REGISTERED,
  run with numbered reports and cli.log traces, src and probe.diff,
  result.json, pinned, results.sha256, checks and logs. No changes to
  the product, shared stores, baselines, earlier studies, D1, D7 or
  the reserve. Keep the 1253 window assignment question separate.
- The second independent read-only Sol high review confirmed the
  findings. We clarified repeat paths, byte comparison and cue timing.
  The scorer replay matched byte for byte. Keep the 2.7 GiB audit
  directory. For a separate study of missing chains, compare discovery
  before refinement on both phases.
- Integrated `8d66f5d4` on `18e6dd16` after both reviews. Rechecked
  the probe, 66 tests and 5,760 historical replays. The score and
  research tables matched byte for byte. Verified 13,302 play counts
  and both shifted source comparisons from the retained reports and
  traces. Keep the 28 missing chains separate from the 12 paired fits.

## Session 204

2026-12-26, `s204-chain-discovery` from local master `21946fba`.
[Brief](brief-204.md) and [checks and commands](session-204-checklist.md).

- Before [1270](experiments/1270-chain-discovery.md) at `fde78293`,
  independent read-only Sol high review prompted full graph checks,
  fit and direction checks, verified exit and digest, and a distinction
  between missing raw lines and missing posting support. Passed all
  77 targeted tests.
- Reproduced 1260 byte for byte. One release replay of 1,152 partial
  queries with A. All existing reports and trace events matched after
  checking paths and revisions. [1271](experiments/1271-chain-results.md)
  locates the missing links before chaining. [1272](experiments/1272-chain-winners.md)
  identifies the speed disagreement. [1273](experiments/1273-chain-exchange.md)
  shows the effect of exchanging just four rungs. See [1274](experiments/1274-chain-controls.md)
  for controls. The 24 synthetic families are reused. No altered
  evidence entered a report.
- Retain primary work/s204/ACTIVE through integration, REGISTERED,
  src and probe.diff, pins, numbered reports, cli.log traces, manifests,
  prior.json, result.json, results.sha256, checks and logs. No changes
  to detection, product, shared stores, baselines, earlier studies,
  D1, D7 or the reserve. Keep the 1253 assignment question separate.
- A fresh independent read-only Sol high review verified all 67
  absences and both exchange counts. Clarified the distinction
  between reaching refinement and earning confidence. A temporary
  decoder initially failed to launch. The exact test in isolation
  and the full unchanged public suite passed. No skips.
- After cleanup the scorer matched byte for byte, and both follow-up
  checks repeated. Retain the 635 MiB audit directory. Check window
  assignment separately before attributing any losses to it.
- Integrated `589277c4` on `21946fba` after both reviews. Rechecked
  the probe, 77 tests, 28 independent counts, the strongest lines and
  the two-window illustration. The scorer matched byte for byte.
  The exchange reversed chain presence in both directions for 25 of
  28 primary pairs and 36 of 39 controls. See work/s204/master.log.
  This tests discovery before refinement.

## Session 205

2026-12-26, `s205-search-timing-note` from local master `33d2aafe`.
[Brief](brief-205.md) and [checks](session-205-checklist.md).

- `b06a4fb1` adds [Why ten seconds of silence can change a tracklist](publication/paper/search-timing.md)
  to the research index, shared-passage note and methods. Table 1
  illustrates 1272. The [audit](publication/paper/check.md#12-session-205-search-timing)
  checks the paired counts, the unsuccessful prediction about refinement
  and the difference between window winners and the exchange of four sets of lines.
  The exchange stops before refinement. No field estimates or change
  to the sixth draft, detector, defaults, stores, scores or release plans.
- Two sequential read-only Sol high reviews. Before the content commit
  we clarified the tail control, selection order and first-pass frame
  alignment. The fresh review of that commit and its build found no
  further issues. Some local source excerpts during work and review
  included identifying text despite the filtering requirement. No private
  inputs or individual evidence used. No new identifiers in the draft.
- Against written aggregates, 1,337 number references and seven tests
  passed. Offline check and build, five site unit tests and all 26 site
  checks passed. Inspected both themes, 320 px and script-free output.
  The retained build passed verification again after cleanup.
- Primary `work/s205` (S) retains dist, screens-final, scripts and logs.
  From the branch root set M, D and S as in the checklist, then run
  `"$D/run-serial" "$S/recheck" audit`. Keep ACTIVE until integration.
  Check the actual distribution separately before release. The public
  recipe excludes these synthetic timing tests.
- Integrated `e2f07d3c` on `33d2aafe` after both reviews. Rechecked
  the paired counts, illustration, local links, 1,337 numerical
  references, seven tests and retained inventory. See S/recheck-audit.log
  and S/verify-audit.log. The source checks use written results.

## Session 206

2026-12-26, `s206-compatible-speeds` from local master `802f5cf3`.
[Brief](brief-206.md) and [checks and commands](session-206-checklist.md).

- Before [1280](experiments/1280-compatible-speeds.md) at `094273e6`,
  independent read-only Sol high review prompted checks of each lost
  link, first-grid measurements before suppression and compatible swaps.
  Six release fixtures and 88 targeted tests passed.
- Reproduced 1260 byte for byte and verified 11,520 unchanged reports
  and traces before the alternative. On the 24 reused synthetic families
  [1281](experiments/1281-compatible-results.md) found more clean answers.
  [1282](experiments/1282-compatible-errors.md) rejects the rule for
  added wrong files even on omission. See [the missing members](experiments/1283-compatible-chains.md),
  [timing](experiments/1284-compatible-timing.md), [controls](experiments/1285-compatible-controls.md)
  and [work](experiments/1286-compatible-work.md). Stop the candidate.
- Retain primary work/s206/ACTIVE through integration, REGISTERED,
  src and probe.diff, pinned, run-base and run-pair manifests, reports,
  cli.log traces, prior.json, result.json, results.sha256, checks and
  logs. No product, shared store, baseline, decision or reserve change.
  Keep the 1253 assignment question separate.
- A fresh independent read-only Sol high review checked all 23,040
  reports and the 67 recovered fits. We clarified fit counts and timing
  overhead. Some historical references survived output filtering in
  method and startup readings, including in review. No restricted
  inputs were opened.
- One public lock fixture failed, passed in isolation and passed in
  the full unchanged public suite. No skips. Post-cleanup scorer replay
  matched byte for byte. Retain the 3.8 GiB audit directory. If studying
  the new wrong files separately, check the third window's winning hits
  against splice positions on both grids (1286).
- Integrated `9f6523b5` on `802f5cf3` after both reviews. Rechecked
  registration, pins, 88 tests and the byte-identical score. The
  independent recount matched 1,808 counts across 23,040 reports.
  The trace check confirmed the same wrong additions with and without
  the source in each comparison. See work/s206/master-replay.log,
  master-recount.log and master-diagnose.log. Research only.

## Session 207

2026-12-26, `s207-splice-evidence` from local master `5281e780`.
[Brief](brief-207.md) and [checks and commands](session-207-checklist.md).

- Before [1290](experiments/1290-splice-evidence.md) at `e8b9d118`,
  independent read-only Sol high review prompted a three-window
  requirement in the motif table, paired support checks and renewed
  digest verification. All 32 fabricated tests passed.
- Replayed the archived 1280 score byte for byte. On 24 reused
  synthetic families [1291](experiments/1291-splice-results.md) found
  that all seven new shifted errors at zero needed one crossing frame.
  None reproduced 1221 exactly. The same calls failed on omission.
  See [comparisons](experiments/1292-splice-comparisons.md),
  [older errors](experiments/1293-splice-survivors.md) and
  [source losses](experiments/1294-splice-source.md). Across the
  59 gains one clean recovery fell below 240. One prior A did too.
- Stop 1280. No new searches, detection, baseline, decision or reserve
  changes. Keep the 1253 assignment question separate.
- Keep primary work/s207/ACTIVE through integration. Retain REGISTERED,
  replay.py, tests, timed, result.json, detail.py, check.py, pairs.py,
  logs and resource files. The audit needs the retained 1280 evidence
  in work/s206 and its 1260 and 1150 provenance. No builds or stores.
- Fresh independent read-only Sol high review confirmed all 1,872
  passing segment observations and suggested the phase overlap in
  1293. All 32 fixtures passed again. Replayed the recount byte for
  byte and repeated the aggregate checks. Retain phase.py, records.py
  and results.sha256 with the evidence. Both reviews finished.
- Integrated `f328fc4b` on `5281e780` after both reviews. Repeated
  32 fixtures, the byte-identical score and the independent trace
  check under the 12-core limit. See S/master-replay.log and
  S/master-frames.log for the score and 1,872 passing segments.
- Descriptive integration check after scoring. On shifted with A,
  count files with a qualifying window whose winning anchors all
  came from one frame on the passing grid, before exclusion.
  This held for seven of seven new errors at zero and six of nine
  at +64, and for none of the 511 and 518 confident A calls.
  See S/master-summary.py on S/result.json. The two phases reuse
  the same cues. This comparison tests no new decision rule.

## Session 208

[Brief](brief-208.md), [checks and commands](session-208-checklist.md).

- Before [1300](experiments/1300-frame-support.md) at `c151d25d`,
  independent read-only Sol high review prompted separate passing
  grid and file checks, event retention and bounded trace writes.
  Public fixtures, six release tests and 79 targeted Python tests
  passed. Two optional checks of earlier probes skipped.
- The 1080 result matched byte for byte and the 1290 summary agreed.
  [1301](experiments/1301-frame-input.md) at `768020c0` allowed the
  three pinned archive links, with one more test. The search froze
  96 traces. [1302](experiments/1302-frame-command.md) at `3a18f3d7`
  fixed the module invocation. Both stops are retained.
- [1303](experiments/1303-frame-music.md) and [1304](experiments/1304-frame-windows.md)
  reject both variants on reused music. Requiring two anchor frames
  lost seven shifted and ten default calls despite enough hits.
  [1305](experiments/1305-frame-copies.md) found no change on controlled
  alternatives. [1306](experiments/1306-frame-synthetic.md) and
  [1307](experiments/1307-frame-errors.md) show that the combination
  still named new unplayed copies at +64. Stop. No release, product,
  shared store, baseline or decision changes. Keep the separate first
  pass assignment question open.
- In primary work/s208 retain ACTIVE through integration, REGISTERED,
  inputs.json, pinned, src/probe.diff, release probe, job and stage logs
  with timings, run, result.json, results.sha256 and verification scripts.
  Use search2.log for the manifest digest. Score2 and replay matched
  byte for byte. The independent file audit passed all 1,440 checks.
- Final independent read-only Sol high review verified all 296 score
  rows and four decisions. The synthetic veto counts files only.
  Retested, removed temporary reference copies and build intermediates
  and replayed the score byte for byte. S occupies 573 MiB. Check the
  [preparation notes](session-208-checklist.md#preparation) on nested
  fixture workers. Some historical examples survived local filtering
  during method reading. No restricted inputs were opened.
- Integrated `0e6a6b3a` after both reviews. Verified the pinned inputs
  to scoring and reproduced all 296 rows and four decisions. The
  separate loss check matched for both commands, including the three
  surviving new errors on omission. Rechecked 30 table rows, links
  and 13 frame tests. See work/s208/master-replay.log and
  work/s208/master-losses.log. Released ACTIVE after the audit.

## Session 209

[Brief](brief-209.md) and [checks and commands](session-209-checklist.md).

- Registration [1310](experiments/1310-anchor-windows.md) at `00b68c1d`
  followed independent Sol high review, public checks and release
  fixtures. Checked the original proposal cohort, both suppressions,
  pre-hash membership and registration of the build. The same peak
  stream supplied the running and direct window assignments.
- [1311](experiments/1311-anchor-order.md) confirms the reversal
  through peak extraction and checks the six historical flags.
  [1312](experiments/1312-anchor-cues.md) and [1313](experiments/1313-anchor-answers.md)
  found no recovery of the missing source chains or change in names.
  [1314](experiments/1314-anchor-controls.md) checks the controls.
- [1315](experiments/1315-anchor-music.md) found changed selected
  chains on 207/5,616 blends. [1316](experiments/1316-anchor-intervals.md)
  traces event changes up to 1.86 s despite unchanged credit. No
  selected chain changed on the [challenge](experiments/1317-anchor-copies.md).
  Reused controlled inputs only. A separate bounded correction and
  regression study is warranted. No change to product, decisions,
  shared stores, baselines, D1 or D7.
- Retain primary work/s209 with ACTIVE through integration, REGISTERED,
  registered-probe, registered-src, build.json, pinned, probe, src,
  previous.json, short.json, period.json, run, result.json, results.sha256,
  checks, audit scripts and logs. Verify both checksum lists. Use
  search.log for the frozen manifest pin. The scoring replay needs
  no build, extraction, search or audio read. It checks the registered
  scripts, historical metadata and original traces. Use this checkout
  before integration. No earlier experimental music arm was read.
- The independent final Sol high review verified all 384 traces.
  Added target counts in 1315 and specified what the delay comparison
  measured in 1316. Six release tests and 80 targeted Python tests
  passed again. Two optional older probes skipped. The post-cleanup
  replay matched byte for byte. S/records.py checks the 34 table rows.
- Integrated `7ea784d4` after both reviews. Replayed all 236 score
  rows and checked the 34 table rows, new links and ten local Python
  tests. Verified the confident files independently on all 384 traces.
  The first check assumed a unique line per speed in one window.
  Comparing the strongest line per speed confirmed all three default
  endpoint moves over 100 ms. See work/s209/master-replay.log and
  work/s209/master-check2.log. Released ACTIVE after the audit.

## Session 210

[Brief](brief-210.md) and [checks and commands](session-210-checklist.md).

- [1320](experiments/1320-anchor-start.md) reproduced the frozen
  Linux small reports apart from timing and the exact NAS sweep.
  Small store 265 at `526a3b978eb3e411`, NAS 40,666 at
  `0bd3f0c23fabc698`. Both NAS sweeps failed. Neither ran scans.
- [1321](experiments/1321-anchor-correction.md) at `ca9ee931` pins
  the correction and tests. The extra traversal state is scalar.
  Keep all original targets and change the matching version for
  saved reports. No posting or index change. Independent Sol high
  method review prompted a test separating the two minima and a
  clarification of strict comparison. All 63 release search tests
  and the full suite passed with five optional Python skips.
- [1322](experiments/1322-anchor-small.md) accounts for five changed
  small reports. Strict exit 1, same confident files and calibration
  margin. [1323](experiments/1323-anchor-nas.md) found the same seven
  NAS errors, one with changed speed. [1324](experiments/1324-anchor-speeds.md)
  gives speed errors and indicative resources. No adoption, threshold,
  verdict or baseline change. Resolve decision 5 before a separately
  authorised two-scale repeat. The NAS comparison is incomplete.
- Keep primary work/s210 (S) and ACTIVE through integration. Retain
  S/REGISTERED, registered.sha, candidate.patch, bin, base.sha,
  candidate.sha, scripts, logs, receipts, reports and differences
  under base and candidate by scale. Use S/apply-check on the assigned
  base and the checklist for the audit. The patch is outside Git.
- Independent final Sol high review checked the patch and aggregates.
  Clarified the final audit exits. Recounted all sweep detections,
  rechecked the 63 release tests and verified the retained reports
  and derived field changes after replay. S/log/apply-reviewed and
  the clean checkout both passed the patch application check.
  See the checklist for the local output filtering lapse.
- Integrated the records from `158c93bf` after both reviews. Checked
  patch and binary digests, replayed the sweep recount and checked
  the saved report differences. Applied the patch to an archive of
  the parent in scratch. All 63 release search tests passed again
  (work/s210/master-tests.log). Released ACTIVE after audit. Keep
  work/s210/candidate.patch for the pending comparison.

## Session 211

[Brief](brief-211.md), [commands and checks](session-211-checklist.md).

- [1330](experiments/1330-development-regression.md) at `5c17798c`
  registers the repeat of 1321. [Decision 5](decisions-queue.md#decided)
  applies only to [frozen development regression](evaluation.md#check-the-frozen-development-sweep).
  The checker runs or audits a fixed sweep. It cannot start a scan.
  The independent Sol high method review prompted explicit failure
  handling, seals on the fresh reports and retained-error deltas.
- [1331](experiments/1331-development-parent.md) reproduced the
  December 15 Linux baselines apart from wall time. Small store 265
  at `526a3b978eb3e411`, NAS 40,666 at `0bd3f0c23fabc698`. Both
  candidate strict comparisons per scale exited 1. Five reports
  changed on [small](experiments/1332-development-small.md) and
  six on [NAS](experiments/1334-development-scans.md). Both NAS
  sweeps failed with [the same seven errors](experiments/1333-development-nas.md).
  No confident file or credit changed. Keep 240 hits in at least
  three windows. The user decides on the correction.
- Keep primary work/s211 (S) with ACTIVE through integration,
  REGISTERED, candidate.patch, bin, method.sha, registered.sha,
  base.sha, candidate.sha, evidence.sha, scripts, logs, receipts,
  input copies, reports and differences by build and scale. The
  patch matches primary work/s210 and was removed from the checkout.
  One decision heading exposed a private title in local tool output.
  The evidence uses aggregates. No publication or shared data change.
- All 63 search and 11 regression release tests passed. The full
  suite passed with five optional Python skips. S/replay verified
  all 200 JSON checksums after reversing the correction.
- The independent Sol high final review prompted a positive playback
  ratio check and verification of the full Rust tally. The final
  checker passed 12 targeted fixtures and reproduced all four audit
  outputs. Keep S/registered-tool for the original replay and use
  S/post-review from the checkout for the final checker.
- Integrated `2f46199b` after both reviews. Verified the registration,
  patch, binaries, all 200 JSON checksums and strict comparison exits.
  All 12 checker tests passed again. The four audits matched the
  registered replay. S/master-scans.py checked the ten scan pairs
  against frozen reports and confirmed that only speed changed in
  19 of 207 confident detections. See S/log/master-scans and
  S/log/master-{base,candidate}-{small,nas}. Released ACTIVE.

## Session 212

[Brief](brief-212.md), [checks](session-212-checklist.md) and
[adoption](experiments/1340-window-adoption.md) on local master.

- The author approved the first-pass fix. Applied the exact Rust
  patch tested in sessions 210 and 211. Old saved reports remain
  readable. Their matching settings differ on the next search.
  No peak or posting changes. Keep 240 hits in at least three windows.
- Replayed both stages from 211. Store revisions remain
  `526a3b978eb3e411` (265) and `0bd3f0c23fabc698` (40,666).
  Keep work/s211 for the original builds, receipts and detailed
  comparison. Rebuilt Linux executables in work/bin/s212 have
  digests in work/s212/release.sha. The new evaluator reproduced the
  strict verdicts on the saved results. No new audio measurements.
- The [checker](evaluation.md#check-the-frozen-development-sweep)
  accepts the two corrected sweep digests as parent outputs. It
  still checks against the frozen December 15 inputs and errors.
  When changing detection, account for the differences from those
  reports and also compare with a fresh parent in scratch. The
  seven known errors still fail the NAS sweep.

## Session 213

[Scope](brief-213.md), [checklist](session-213-checklist.md) and
[results](research/2026-12-27-window-repeat.md).

- Registered [1350](experiments/1350-window-repeat.md) at `506145c5`.
  The first independent Sol high review prompted separate diagnostic
  checks, both standalone recounts, credit validation and explicit
  handling of ambiguous fits. The original expectations failed at
  paired margins, then strict retention in the diagnostic copy.
- At `35ba5311` the [recipe](publication/unmixdb-window-test.md)
  checks references by matcher version. The corrected control recount
  found 562 instead of 563. The 5,616 extension totals and individual
  L, L+S and L2r credits held. Strict retention moved to 49/96 and
  365/691. No other names or confident omissions. No product,
  decision, paper, baseline or publication change.
- Primary work/s213 (S) holds REGISTERED, S/final.log (EXIT=0),
  S/verification.log, test and resource logs and S/export. Keep
  ACTIVE through integration. Keep the following files local for 214.
- S/pairs/pairs.jsonl SHA-256
  `ff0937164c00511cdb1650fbfc85c4e00563b396cb88bfa77d8a14e8c0492f41`.
  Each of 12,636 rows has study, arm, design (the generated play,
  including name, target, fold, surroundings, phase, length, join and
  extension speed and slot), grid (first and second comparison) and
  before and after (rule to file to merged spans under events, both
  credits on present, witness counters by score on rescues).
  Join by study, design.name and arm. Use the paired phase values
  within extension target, length, slot and join. Empty witness
  means no rescue. Unavailable fits count as failures.
- S/pairs/summary.json SHA-256
  `303ed9a9dcc6b6224054cd621780bc872ded097a4abf4edf3a96e9f07c6cf4e9`.
  S/retained.sha256 SHA-256
  `135395667a900914f44ca5e8cacea471fc8e2beada89aeb3f9617a4956b1a9d5`.
  S/before and S/out/final hold both designs and scored evidence.
  Control uses control/Q and control/R. Each study/0 through study/2
  has plays.json and R. Under R each arm has reports and evidence.jsonl
  keyed by label. Use first and second vectors only within their own
  fit. No discarded lines, renders or additional music required.
- The final independent Sol high review prompted input order checks
  and clarification of standalone aggregate versus digest checks.
  All 96 targeted tests passed. Reversed and repeated inputs failed.
  The replay after cleanup matched byte for byte.
- Export S and run S/replay for the retained comparison. Use this evidence to
  check stability separately. Keep the 1101 record with the original
  matcher and check any proposed distribution independently.
- Integrated `2a3ae2d3` on December 27. Verified all 174 retained
  hashes, replayed both paired outputs and reran the 96 tests.
  A separate check of 12,636 rows confirmed both overlap scores,
  omissions and strict counts. Session 214 can compare the two starts
  without a new search. The distribution still needs its own checks.

## Session 214

[Scope](brief-214.md), [checklist and commands](session-214-checklist.md),
[analysis](research/2026-12-27-placement-stability.md) and
[figure counts](research/2026-12-27-placement-stability.csv).

- Registered [1360](experiments/1360-placement-stability.md) at
  `94c3c3a9` after independent Sol high review, public checks and
  108 targeted tests. Added exact exchange as a second reference,
  required archive verification and paired both interval endpoints.
- [1361](experiments/1361-placement-results.md) covers 2,808 pairs
  of starts on 117 reused targets and 24 contexts. All principal
  decisions agree individually between corrected and historical
  matchers. Default, Search and Recount found 856, 1,511 and 1,467
  blends twice. They found 1,546, 1,582 and 1,595 at least once.
  No wrong or omitted names. Search found 44 more twice than Recount.
  The latter's 13 more at least once can disappear on removing
  12 targets. Keep the 1080 result unresolved.
- Primary work/s214 holds REGISTERED, logs, verification scripts,
  v2.json, v3.json and both CSVs. Keep these and the original 213
  evidence for 217. No changes to detection, stores, baselines,
  decisions, articles or site. No new searches or audio inputs.
- For the draft, explain the mechanism and uncertainty with the counts.
  The half-period shift exchanges nominal opportunities. Search
  and Recount still disagree with exact exchange. This analysis
  cannot establish robustness to other delays or safety on new music.
- The final independent Sol high review clarified the 15 s denominator.
  All 108 tests, independent counts and direct replays passed. The
  [final checks](session-214-checklist.md#final-review-and-retention)
  give the repeat instructions. Keep ACTIVE for integration.
- Integrated `c90c25df` on December 27 after both reviews. Checked
  174 hashes and reran the 108 targeted tests. Both versions reproduced
  their JSON and CSV byte for byte. Regrouping by actual surrounding
  passage and source confirmed all transitions on 2,808 pairs. Keep
  the five-second scope and both-miss counts in the article.

## Session 215

[Scope](brief-215.md), [checks and replay](session-215-checklist.md),
[technical note](research/2026-12-27-window-diversity.md) and
[figure counts](research/2026-12-27-window-diversity.csv).

- [1370](experiments/1370-window-diversity.md) at `cbe66b74` after
  independent Sol high review. The [output repair](experiments/1371-diversity-count.md)
  at `e5d7f424` preserves comparison counts. All scores and the CSV
  reproduced. The public suite, six release tests and 107 targeted
  tests passed. No change to detection, stores, articles or decisions.
- [1372](experiments/1372-diversity-errors.md) checks 24 synthetic
  families. The three surviving additions at +64 came from one family.
  Two crossing hits plus one earlier hit met the two-frame minimum.
  Correct first windows had at least 17 hits versus 3–4 on errors.
  No matched estimate of added discrimination.
- [1373](experiments/1373-diversity-music.md) checks 117 music targets.
  Of 611 completed pairs two completions used one frame. Of 49 first
  credits one did. Two blends lost both starts and three lost their
  only credit. No distinguishable wrong music files. Keep 1080
  unresolved. The v2 and v3 names and credits agree on the extension.
  The support counts apply to v2 alone.
- The second independent Sol high review prompted [1374](experiments/1374-diversity-verification.md)
  at `46c61d41`. All 46 generated files matched. All 109 targeted tests
  passed. Use the [first-window CSV](research/2026-12-27-first-windows.csv)
  for the unique-first comparison. The broader CSV covers both sides.
- For 217 retain S/REGISTERED, REPAIRED, REVIEWED, synthetic/calls.json,
  captures, score, fixed, reviewed/first.csv, scripts and logs under primary
  work/s215. S/fixed/result.json contains the grouped comparisons,
  deletion ranges, ties and frequency counts. S/fixed/music.json
  holds the per-call support for the paired audit. The figure table
  is aggregate only. Preserve the earlier pinned evidence and ACTIVE
  through integration.
- Integrated `c2ed30bd` on December 27. Verified the retained hashes,
  reproduced all four outputs and reran 26 diversity tests. A separate
  count confirmed the frame losses across 6,421 synthetic and 5,475
  music assertions. The reviewers initially printed assignment details
  before filtering them. Neither opened the study inputs. See S/audit.log.
  The registration fixes the initial checklist text. The completed
  items appear below it. The scorer requires an active scratch directory.
  Use the retained aggregate tables for 217.

## Session 216

[Scope](brief-216.md), [checks and replay](session-216-checklist.md),
[study and figure specification](research/2026-12-27-engine-weights.md),
[counts](research/2026-12-27-engine-counts.csv) and
[scenarios](research/2026-12-27-engine-weights.csv).

- After independent Sol high method review, [1380](experiments/1380-engine-weights.md)
  at `53ddca05` fixed the analysis and tests. The public suite passed
  with canonical scratch paths after one copied-store fixture failed
  with a parent component. All 13 invented tests passed.
- [1381](experiments/1381-engine-results.md) reproduces the article's
  post hoc reversal at B4 joint. Triplet minus pair is −9.5 points
  overall but +1.7 without interruptions. The tie at 3.65% assumes
  the observed recipe proportions within groups. Excluding the
  138-query speed change too removes the reversal.
- For 217 use the original risk qualifications. The usual tie is
  4.15%, B3 joint 13.57% and B4 other has none. B1 and B3 other
  failed the original tolerances. No reweighted intervals or risks,
  current engine comparison or live-set frequency estimate.
- Primary `work/s216` retains REGISTERED, study, arithmetic checks,
  replay scripts and logs. No new searches or changes to stores,
  labels, rules, defaults, articles, website or decisions.
- The second independent Sol high review requested a portable family
  coverage check. It now verifies the conservative +1.39 point bound
  after dropping one target family outside interruptions. All 14 tests
  and the post-cleanup replay passed. Both CSVs matched byte for byte.
- Integrated `90eb8052` locally after rerunning the 14 tests and the
  independent audit. Both tables matched byte for byte. For the article
  show which conditions stay in each group when moving the slider.

## Session 217

[Scope](brief-217.md), [checklist](session-217-checklist.md),
[claims](publication/paper/claims.md) and [arithmetic](publication/paper/check.md#13-session-217-two-comparisons).

- The [seventh draft](publication/paper/draft.md) keeps the original
  endpoint, explains the v3 recount loss and pairs extension starts.
  Agreement includes many double misses. Retention remains unresolved.
- The [timing example](publication/paper/search-timing.md) restores
  a link. The actual variant added clean answers and new wrong files.
  The [frame audit](publication/paper/shared-passages.md) has no equal-hit
  first-window controls. Correct music calls also needed sparse windows.
- The [engine figure](publication/paper/engines.md) reweights 0803.
  With the 138-query speed change removed there is no reversal.
  The original calibration, labels and uncertainty still apply only
  to the original comparisons.
- No new searches, product changes or release. Check both versions
  against any proposed source distribution. The original kit stays
  withheld. See publication decisions 21–22. Decision 24 and the
  priority of libgunfinger stand.
- Primary `work/s217` retains S/job and S/site, logs, the local draft
  build and figure screenshots. Use the checklist for replay. No new
  registration, scored outputs or changes to the baselines.
- Both independent reviews are complete. The research listing now
  specifies fixed historical thresholds. Reweighting recall does not
  repeat the original risk checks.
- Integrated `7c435d9a` locally. Repeated the written-source checks
  and eight checker tests. Verified the retained build and 42 captures
  against the inventory and inspected both figures at phone widths.
  The source checks do not rerun the studies.

## Session 218

[Brief](brief-218.md) and [checks](session-218-checklist.md).
From `8f188aa0`, [proposed ADR 0031](adr/0031-embedding-gunfinger.md)
recommends sharing identification through grouped plays in the core.
The [design](research/2026-12-27-libgunfinger.md) traces the CLI
and shows the separate steps needed for an app.

[1400](experiments/1400-library-client.md) registered at `0a3ed749`.
The [standalone package](research/libgunfinger-probe/README.md)
matched the CLI on [ten generated pairs](experiments/1401-library-results.md)
and a repeat. These inputs cannot distinguish the gap search from
turntable alone. Register distinguishing fixtures and require direct
CLI parity alongside full regression before adopting an extraction.
No production, store format, decision, threshold or baseline changes.

Primary `work/s218/` holds `REGISTERED`, review notes, commands,
resource logs and `first/` and `repeat/` with rows and CLI JSON.
Use the recipe's check command on each. Keep `ACTIVE` through audit.
No collection access, detection experiment or public release.
Review the ADR before implementing. Test the watcher shortcuts
before choosing how an app would retain indexes.

Integrated `3f9f6cbf` locally. Replayed both comparisons, checked the
single-pass difference independently and repeated the three probe tests.
For replay after retirement, the checker requires scratch outside its
source tree. With S set to the absolute primary scratch directory,
extract `git archive 0a3ed749 docs/research/libgunfinger-probe` into
a fresh directory under `$S/tmp`. Use that copy of `compare.py` with
`PROBE_SCRATCH="$S"` and `check "$S/first"`, then `check "$S/repeat"`.
Both passed from the archived scripts.

## Session 222

[Scope](brief-222.md), [checklist and replay](session-222-checklist.md)
and [reader recipe](publication/unmixdb-window-test.md#check-paired-starts-from-one-run).

- From `c767f6f8`, registered [1440](experiments/1440-paired-check.md)
  at `e3778f15`. The method review separated retained byte checks
  from reader verification. Argument errors now omit user input.
- [1441](experiments/1441-paired-results.md) verifies all 48 transition
  cells within each run. Both wrong matcher selections failed. The
  checker uses saved per-query evidence and current sources. It does
  not need the paired archive. Equal rows alone cannot establish
  agreement by query between versions. Keep 1360 for that comparison.
- Primary `work/s222` holds the replay scripts, logs and markers.
  Recreate one input copy at a time from the 213 inventory. No
  recordings, builds, searches, changed scoring or release. Check
  the site and proposed distribution before publication.
- The final review prompted a regression test for errors in deeply
  nested JSON. All 66 focused tests, eight paper tests, number and
  link checks passed. S/replay final reproduced the two independent
  checks. The final inventory matched all 174 hashes.
- Integrated `60325f1a` locally. Both isolated replays, the two
  rejection checks, 66 focused tests, eight paper tests, 1,506 source
  references and 44 added links passed again. See the audit logs in S.

## Session 219

[Brief](brief-219.md) and [checks](session-219-checklist.md).
From `c767f6f8` on `s219-cli-parity`, [1410](experiments/1410-cli-parity.md)
registered at `8d7c2571`. On the unchanged release CLI all 19 pairs
[passed twice](experiments/1411-cli-results.md). Neither turntable
alone nor unrestricted key lock can pass the two gap controls.
No product, probe, threshold, baseline, data or decision change.

Primary `work/s219` holds markers, resource logs, the parent and
fixture executables, `audit.py`, and `first/evidence.json` and
`repeat/evidence.json`. Set `S` to that absolute directory and run
the [recipe's check](research/cli-parity/README.md) on each from
the repository root. The audit needs both binaries and captures.
Keep `ACTIVE` through integration.

For session 220, pin the current parent and compare its release CLI
with the candidate on the same fixtures. Keep the 1400 client intact.
Compare a separate client of the new operation with the explicit
calls, including effective settings, progress, all grouped fields
and exact searched intervals. Inject the 1410 conflicting detections
at the join and assert stable order before grouping. The CLI only
reports totals and time-ordered plays. Follow the [staged procedure](evaluation.md#before-changing-detection)
with separate authorization before any edits that could change
detection. No adoption on unexplained differences.

Both independent reviews are complete. The final checker restricts
timing exclusions and requires the complete inventory. Verify
`SHA256SUMS` from primary scratch. From the repository root,
`S="$S" python3 -EsB "$S/audit.py"` repeats the independent checks
and three rejection cases without regenerating the signals.

Integrated `845e9be8` locally. Rechecked the digests, 13 checker tests,
both captures and all three rejections. Neither comparison used a
candidate build. Keep the two-scale regression and candidate checks
in the next session.

## Session 220

[Brief](brief-220.md), [checks](session-220-checklist.md) and
[registration](experiments/1420-shared-identification.md) at `5a61b7ff`.
Base `a1cb0b60`. Under [ADR 0031](adr/0031-embedding-gunfinger.md)
the CLI prepares an index with its method after raw cache handling.
The [core](../crates/gunfinger-core/src/identify.rs) searches canonical
samples and returns grouped plays, copies, settings and gap ranges.
Tags, offsets, saved reports, masking and gap estimates stay in the CLI.
Keep this internal. Study the watcher before deciding how an app
should retain indexes or control resources.

Both [parent runs](experiments/1421-parent-cli.md) and the [direct
comparison](experiments/1424-shared-cli.md) passed 19 CLI pairs.
All 17 separate Rust cases matched. One supplementary damaged-input
diagnostic differed in its FFmpeg address. Retained files confirmed
equal saved reports. Full suite passed with five optional Python skips.

Both [sweeps](experiments/1422-parent-sweeps.md) and [parent comparisons](experiments/1423-parent-scans.md)
preceded production edits. Stores held 265 at `526a3b978eb3e411`
and 40,666 at `0bd3f0c23fabc698`. Both NAS sweeps failed on the
same seven errors. Both [candidate comparisons](experiments/1425-shared-regression.md)
matched the parent strictly. Against December 15 both builds still
differ on five small and six NAS reports. Keep that frozen reference.

Primary work/s220 (S) holds REGISTERED, candidate.patch, bin, client-bin,
scripts, hashes, captures, reports, receipts and S/log. Keep ACTIVE
through integration. Under the session runner from this checkout use
`bash "$S/job" audit220 bash "$S/replay"` with a fresh log name.
It verifies the tested patch against the registration, all 96 evidence
hashes, the three CLI captures, supplementary reports, sweep audits,
strict verdicts, calibration and snapshot contents. Keep the staged
inputs and original store locations for that check. No active jobs.

Both independent reviews and the post-cleanup replay passed. Terminal
progress bytes agreed. The clear and elapsed search time now include
grouping. The pending implementation sentence in ADR 0031 predates
these results. Use 1424 and 1425 for the checks. The public contract
and resource limits remain undecided.
A local inspection of the regression source printed development
identifiers. The evidence in Git uses aggregates only.

Integrated `c1bd29e7` locally on December 27. The staged Rust diff
matched the tested patch byte for byte. The independent replay in
`S/log/audit220` passed, including the four sweep audits and the
expected failures against December 15. Use a new log name for any
further replay. The CLI and the independent Rust client exercise
the new operation directly. The harness tests the underlying searches.
Next test the ID watcher before settling index lifetime and reuse.

## Session 223

[Brief](brief-223.md), [checklist](session-223-checklist.md) and
[local package instructions](publication/unmixdb-window-test.md#run-from-a-local-source-package).
From `4306e1ad`, registered [1450](experiments/1450-window-packages.md)
at `ff014873` after independent Sol high review.

- The [tool](../scripts/analysis/window_package.py) exports 232 source
  files for each historical revision and 239 for current. Keep the
  pinned source manifest and the disposable fixture HEAD separate.
  All three runners failed to identify a revision without Git.
  The paired checker also passed without Git.
- [1451](experiments/1451-package-current.md) and
  [1452](experiments/1452-package-history.md) repeat current and v2
  end to end. Historical v3 is a locked build and statistics replay.
  Current and v2 each verified the control, extension and sufficiency.
  The current checker passed on all four runs and rejected the other
  matcher each time. This adds no unseen recordings.
- Primary work/s223 holds the packages, scripts, logs, source and
  result digests, non-audio evidence and local draft build. Keep
  ACTIVE for integration. See the [audit](publication/paper/check.md#15-session-223-local-research-packages).
  The public fixture suite passed. No full private suite or detector
  change. No new data, baseline, product or decision changes.
- A public mapping, rights and privacy checks, review of source literals,
  dependencies, embedded resources and the eventual distribution remain
  open. No macOS run, download mode, transfer, kit or publication.
  Keep the original kit withheld. The author decides when to release.
- The independent Sol high final review prompted rejection of hard
  links in Git metadata and explicit offline component instructions.
  Both negative tests caught the omissions before repair. All 11
  package tests, nine paper tests, five site tests and 613 local links
  passed. See [retention](session-223-checklist.md#final-review-and-retention)
  for the post-cleanup check and replay without the archives.

Integrated `b7ceef1c` on December 27. The independent replay in
`work/s223/audit-repeat.log` verified all three source manifests and
fixture commits, 103 retained files per fresh run, both paired tables
and the two expected rejections. All 613 local links and 20 package
and paper tests passed. Use a fresh suffix for another replay.
The 1,506 source checks locate numbers in cited text. Check the
central claims separately against the results.

## Session 221

[Scope](brief-221.md), [checklist](session-221-checklist.md),
[study](research/2026-12-27-id-watcher.md), branch `s221-id-watcher`
from `712259a9`. [1430](experiments/1430-id-watcher.md) at
`e107582b` registered the matrix after an independent method review.
Only newly generated noise in memory. No product, workspace, user
state, baseline, confidence or decision changes.

[1431](experiments/1431-watcher-results.md) found 26 of 30 planted
additions on whole mixes and 14 on saved gaps with either index
and either padding. Eight wrong names on six mixes were shared
passages in unplayed versions. The whole-query control reproduced
the added files exactly using the full skip list. Reusing old
detections split six copy groups. Check incremental index updates
against a clean rebuild next, including every old file.

Keep primary `work/s221/ACTIVE` through integration. The logs, marker,
JSON lines and scores live there. From the checkout under the runner
set S to that directory, P to `docs/research/id-watcher` and use
`python3 -B "$P/verify.py" "$S/capture.jsonl" > "$S/audit.json"`
with a fresh output name. Compare to `$S/score.json` with `cmp`.
Run `python3 -B "$S/recount.py"` for the separate group and ID
check. See the [recipe](research/id-watcher/README.md) to regenerate.
An ADR inspection printed historical examples before filtering.
The first review saw historical references in filtered startup
copies. The registered inputs and committed results use no such data.

Both independent reviews finished. The second reviewer saw historical
references in a local source excerpt. The final review prompted
per-update tabulation and separate old and added completeness counts.
We did not isolate the effect of skipping on old files. All 19 fixture
tests passed. The [repeat](experiments/1432-watcher-index.md) and
post-cleanup replay matched. Use
`python3 -B "$P/tables.py" "$S/score.json" "$S/capture.jsonl"`
to reproduce `$S/final-tables`. No open jobs.

Integrated `7cc735c4` on December 27. The master replay reproduced
the registered score and both families' tables byte for byte.
The independent recount verified the 40 new-file detections and
30 changed old-file checks. All five deliberate errors were rejected.
Use a fresh output name in place of the retained `S/audit.json`.
Before reusing old results, isolate what changes their evidence
and test the effect on exact copies. Accuracy on music remains open.

## Session 224

[Brief](brief-224.md), [checklist and replay](session-224-checklist.md),
[reader instructions](publication/unmixdb-window-test.md#check-the-paper-against-the-results)
and [claim checks](publication/paper/check.md#16-session-224-from-plays-to-claims).
From `492a58ea`, registered [1460](experiments/1460-article-check.md)
at `ed9998d7` after independent method review.

- Use a full checkout with the paper checker alongside any of the
  pinned packages. The packages and scoring code remain unchanged.
  Check v2 for Tables 1–2 and S1–S2, each version for its own figures
  and both together for changes to individual credits and fits.
  Keep the separate Table 3 check.
- [1461](experiments/1461-interval-format.md) and
  [1462](experiments/1462-missing-bands.md) record two checker
  failures, isolated reproductions and repairs. No change to endpoints.
- Primary `work/s224` holds the logs, scripts and draft build. Keep
  the two non-audio runs in 223 for integration and leave ACTIVE in
  place. No new searches, calibration, product changes or decisions.
  The user decides whether and when to publish. Verify the proposed
  distribution and its source mapping separately.
- [1463](experiments/1463-article-results.md) reproduced the tables
  and the control loss. All three principal extension credit lists
  agreed by query. Both retention intervals still cross 90%.
- Both independent reviews are complete. The final replay checked
  the revised captions and separated permitted losses from observed
  losses. All 22 paper, 93 analysis and five site tests passed.
  The source check located 1,509 references. See the checklist for
  the retained build and inventory. No browser or bundle check.

Integrated `f6bc0735` on December 27. The master replay checked v2
and v3 separately and together. Both swapped matcher options failed
before counts. Both paired-start tables matched. The comparison found
one lost control Recount credit and unchanged principal credits on all
5,616 extension plays. The retention test remains unresolved.
All 22 paper and 93 analysis tests passed again, as did the source,
rendered page and Markdown checks. See `work/s224/audit-run1.log`
and the `audit1` logs. Use a new suffix on replay. Keep the two 223
runs and the 224 inventory. No new search or release.

## Session 227

[Brief](brief-227.md), [checklist and commands](session-227-checklist.md),
[registration](experiments/1480-engine-check.md) and
[results](experiments/1482-engine-results.md). Branch `s227-engine-claims`
from `c7afa13e`. Sol 6.2 high reviewed the method before `0f272989`.
The [first comparison](experiments/1481-engine-curves.md) failed on a
difference in the available columns. The repeat passed.

The [article](publication/paper/engines.md) separates historical
settings, target-present recall and rates over all queries. The
[reader route](publication/paper/check.md#17-checking-the-engine-comparison)
checks the arithmetic in Tables 1 and 2, the joint comparisons from
0803, the other-only failures and the fixed-rule crossing in Figure 1.
The sampled curves leave gaps. No bootstrap replay, judgement check,
private data run or new evidence on current accuracy.

The two engine CSVs reproduced exactly. The Python suites, source
checks, offline draft build and static audit passed. Retain the logs,
commands, resource records and CSVs in primary `work/s227`. Leave
ACTIVE for integration. Recheck the proposed distribution and source
mapping before release. Product, baselines and decisions unchanged.

The independent final review (Sol 6.2 high) prompted three more prose
controls. All 32 mutations were rejected. The offline site checks
and post-cleanup Python repeat passed. See the [retention record](session-227-checklist.md#final-review-and-retention).

Integrated `ee886193` on local master after repeating all 44 Python
tests and the article and source checks (`work/s227/mastercheck.log`).
The regenerated CSVs in `work/s227/master-audit` match both tracked
tables. Counting the 30 s outcomes separately by interruption status
confirmed the tie at 67/1835 with fixed thresholds and proportions
within groups. The historical draws and labels remain unverified.

## Session 225

[Scope](brief-225.md), [checks](session-225-checklist.md) and
[study](research/2026-12-27-old-evidence.md). Branch
`s225-old-evidence` from `c7afa13e`. Independent method review
before [1470](experiments/1470-old-evidence.md) at `6587821a`.
The [221 replay](experiments/1471-watcher-replay.md) reproduced
both digests from source. Only generated noise and constructed
records. No product, workspace, threshold or decision changes.

[1472](experiments/1472-scan-exchange.md) recovered every old
result in both directions. Recomputing both sides restored all
copy groups. Every old key was marked in the historical matrix.
[1473](experiments/1473-retaining-evidence.md) retained one positive
and one absence under a single-list change and verified weaker
results separately. Check additions, replacements and removals
against the full rebuild next.

Keep primary `work/s225/ACTIVE` through integration. Retain the
registration, commands, logs, digest lists, `base.jsonl`, `base.json`,
`run.jsonl`, `score.json`, `recount` and `figures` there. Follow the
[recipe](research/old-evidence/README.md) with fresh output names
to replay. The first reviewer reported a historical comment in
a source excerpt. Restrict excerpts to the relevant code.

Both independent reviews finished. The second reviewer reported
adjacent test code and numeric fixtures in two excerpts. The new
[exit check](experiments/1474-replay-acceptance.md) rejected a
changed weak row despite identical groups. All 34 scoped tests
passed. Broader suites were outside the assignment. The registered
scorer remains unchanged. See [final checks](session-225-checklist.md#final-review).
The post-cleanup replay matched byte for byte. No jobs remain.

Integrated `f0913839` locally on December 28 after session 227.
The replay, Python tests and independent copy count passed
(`work/s225/audit.log`, `audit-python.log` and `audit-groups.log`).
The raw results agreed with both directions of the exchange.
Reusing old evidence split all six pairs containing an old file.
Keep the clean rebuild as the reference. No new baseline.

## Session 229

2026-12-28, `s229-version-layers`, base `ab21f06d`. [Brief](brief-229.md),
[checks and replay](session-229-checklist.md) and
[study](research/2026-12-28-version-layers.md).

[1510](experiments/1510-version-layers.md) registered the post hoc
comparison at `6639a775` after independent method review. Used the
corrected NAS sweep from session 220 and only the linked pair.
[1511](experiments/1511-version-trace.md) separates the seven saved
errors from the single-record traces. All seven traces cleared 240
hits in three windows. Only the traces supply spans. [1512](experiments/1512-version-differences.md) finds small
selective differences inside the passage, changing direction in
the last third. [1513](experiments/1513-version-controls.md) limits
attribution. [1514](experiments/1514-version-context.md) finds
larger differences outside all seven queries. No change to detection,
scoring, listening, D5, D7 or the sweep failure.

Primary work/s229 retains scripts, logs, digests and private evidence.
Temporary audio and the copied peak record were removed. Keep ACTIVE
for the integration audit. The study gives two listening ranges.
An independent test would need separately authorised families with
controlled additions, mastering differences and masking.

Both independent reviews are complete. [1515](experiments/1515-version-seconds.md)
clarifies agreement within each second. [1516](experiments/1516-version-projection.md)
corrects a failure path unused by the seven queries. At `c80f5003`
the eight release tests passed. After a link checker repair the final
replay reproduced the original measurements byte for byte. Use the
[replay command](session-229-checklist.md#replay) with the same access.

Integrated `5669806a` on local master. Rechecked the retained digests,
the original and final measurements, formatting, Clippy and eight
offline release tests. The independent count in primary
`work/s229/master-count.py` confirmed the ratios, the reversal and
the later block. It uses saved measurements, without reading audio.

The 0% fit also suggests a reason to check search coverage before
interpreting the two speeds without errors. Projecting 1.044659 to
+5% and +8% gives about +9.69% and +12.82% relative to the candidate,
beyond the ordinary ladder's +8% end. This is an extrapolation.
The study did not trace those two queries. Neither outcome establishes
that the matcher distinguished the versions.

## Session 226

[Scope](brief-226.md), [checks](session-226-checklist.md) and
[study](research/2026-12-28-index-updates.md). Branch
`s226-index-updates` from `ab21f06d`. Registered at `bb18b6c8`,
results at `9c5efca8`. The client edits a packed index in a disposable
copy of the pinned core. No production, workspace, profile, format,
decision, baseline or store changed. Only generated inputs.

All 15 edits matched fresh whole-query builds
([1491](experiments/1491-index-parity.md)). The client retained
695,592 postings but still wrote survivors over a million times
([1492](experiments/1492-index-work.md)). Earlier detections differed
in 23 of 171 retained file checks. Keep searching and grouping again.
Test cancellation, progress and memory and worker limits next.

Use S for primary `work/s226`. The [registered commands](session-226-checklist.md#registered-comparison)
retain timed logs, source inventories, altered and original captures
and SHA-256 files. From the checkout, `$S/accept repeat 6` rechecks
the saved repeat against the first run, both earlier Python oracles,
the source audit and two independent counts. Use the
[recipe](research/index-updates/README.md#replay) in fresh scratch
to rebuild. Keep the primary ACTIVE marker for integration.

Both independent reviews are complete. [1493](experiments/1493-index-replay.md)
pins the Python controls and reproduces the per-field count. All
47 scoped checks and the post-cleanup replay passed. For the final
capture use `$S/accept final 7` and the [digest checks](session-226-checklist.md#final-review-and-replay).
No jobs or builds remain. The only expected comparison failures are
the two altered captures. Both failed at the weak detection.

Integrated `20113347` locally after session 229. Rechecked the source
inventory, retained captures, both scores and the weak endpoint fault.
All 37 Python tests passed on the pinned sources. The release log
records ten passing Rust tests. Run `python3 -B "$S/master-count.py" "$S/final.out"`
for the independent posting, lookup and stale detection counts.
No change to the matcher or regression baselines.

## Session 228

[Brief](brief-228.md), [checks](session-228-checklist.md) and
[recipe](publication/unmixdb-window-test.md#run-without-git).
Branch `s228-release-rehearsal` from `ab21f06d`. The first Sol high
review preceded [1500](experiments/1500-research-packages.md) at
`9e4dd936`. Keep that registration and the [reader repair](experiments/1501-reader-sources.md)
at `078a7a3e` separate. [1502](experiments/1502-package-map.md)
maps the original v2, historical v3 and current sources to the local
manifests. Public revisions remain unassigned.

- The [v2 run](experiments/1503-original-package.md) and the
  [current repeat](experiments/1505-corrected-package.md) after an
  [interruption](experiments/1504-interrupted-control.md) passed.
  The historical v3 release build and statistics replay passed.
  The reader checks the papers without Git. The window checks need
  locally generated evidence. The engine check needs a separate
  pinned aggregate. Both weighting CSVs matched. No new retrieval
  for the engine paper, labels, product changes or baseline changes.
- Primary `work/s228` holds the isolated exports, scripts, checksums,
  retained outputs, logs and draft build. No browser, network or old
  study evidence.
- Before release map the public revisions and recheck the actual
  distribution. Check rights, credits, dependencies, source literals
  and what detailed evidence could reveal. Keep the original kit,
  recordings, renders and detailed records out of these packages.
  The author decides when to publish.
- The independent final Sol high review found no issues. The
  [post-cleanup replay](session-228-checklist.md#final-review)
  matched the single and paired outputs and the negative controls.
  Keep S/REGISTERED, S/READER and S/WORK-DONE with the evidence.
- Integrated `f454313e` locally. The integration replay and independent
  aggregate count passed. Keep the interrupted control separate.
  The registered extension test remains unresolved.

## Session 232

[Scope](brief-232.md), [checks](session-232-checklist.md) and
[study](research/2026-12-29-library-resources.md). Branch
`s232-library-resources` from local `85d468e4`. Registered at
`e443860d`, results at `e53a6a26`, final review fixes at `fad25f49`.
The [standalone client](research/library-resources/README.md)
uses disposable pinned sources. No change to shipping code, data,
stores, defaults, decisions or baselines.

[1541](experiments/1541-resource-parity.md) matched the clean core
at one and three workers for eight dependent generated states. The
weak clock fault failed comparison as required. [1542](experiments/1542-resource-drain.md)
checked 18 interruptions and two queries sharing a pool with one
edit. Publication returns a private snapshot. Admission limits
reservations. Temporary capacities and cancellation times are samples.

Two independent read-only reviews covered method and implementation
before registration, then the results. [1543](experiments/1543-resource-lifetime.md)
covers the final three races and the revised checks. Keep registration,
binaries, digests and evidence under primary `work/s232`. See the
[final review](session-232-checklist.md#final-review) for replay.

Keep the interface open. Start a separately authorized internal
worker change with the staged two-scale comparison and direct CLI
checks. Retain the checked sweep restrictions and all failures.

Integrated `050a3c65` locally. The integration replay in
`work/s232/final/audit` matched all four captures. The independent
recount and the weak endpoint fault check passed. No baseline changed.

## Session 230

**Do not proceed to 231.** [Brief](brief-230.md),
[checklist](session-230-checklist.md) and
[study](research/2026-12-29-version-opportunities.md).
Local branch `s230-version-opportunities` from `85d468e4`.
[1520](experiments/1520-version-opportunities.md) registered both
questions at `6fc0bb17` after the first independent review.

[1521](experiments/1521-transfer-capacity.md), `577e9403`, reproduced
the pinned inventory. Of ten connected leads only three have linked
files that might supply a transfer. None has verified independence
or blinded timing. The 12 and 24 family panels remain unfilled, as
do their six and twelve transfer quotas. We cannot evaluate the
four-family joint requirement. The supply outside this frame is unknown.

[1522](experiments/1522-nomination-replay.md) through
[1524](experiments/1524-omissions-and-blends.md), `14c2ecb2`, cover
462 development searches. The 384 repeated searches reproduce the
earlier confident file multiplicities. On the 18 ordered version
comparisons, nine supplied the same alternate on both plays when
only the pair remained from its family. With all 32 files, eight were
confident on both plays. All eight chose the intended alternate on
the false side and only two on the true side. On six, another file
won on hits at the same run length. Count availability on both plays
before investigating any discrepancy. These cues cannot qualify as an
independent sample.

The final independent review prompted the [sample correction](experiments/1525-sample-intercept.md)
and direct displacement counts at `ed6a74a3`. Both release clients and
17 scoped tests passed. No changes to the product, stores, baselines
or decisions. All seven NAS errors remain. Keep validation closed.

The [repeat](experiments/1525-sample-intercept.md) changed no crop.
S/first holds the registered capture and S/corrected the verified repeat.
Use the [final procedure](session-230-checklist.md#final-review) with a
fresh suffix to replay without the removed audio. Retain both receipts. No next search or enrollment.

Integrated `d6d217f2` locally. The replay in `work/s230/integration.log`
passed. Session 231 stops under [1520](experiments/1520-version-opportunities.md).
Reconsider only with independently cleared material, transfer provenance
and blinded timing. The exposed cues cannot fill the missing places.

## Session 234

2026-12-29, `s234-version-article` from `e042c5c6`.
[Brief](brief-234.md), [checks](session-234-checklist.md) and
[registration](experiments/1560-version-article.md) at `ca6f9438`.
The [draft](publication/paper/which-record-played.md) at `339854d2`
shows how two playback histories can yield identical samples. It
distinguishes aligned audio from identification and compares the
availability of both files on both plays. See 1510–16 and 1520–25.
All seven wrong answers stand. No detector, scoring, tracklist,
baseline, data access or publication changes.

The method review requested both playback counts and the family
denominator, controls and explicit static checks. The final review
found no issues. [1561](experiments/1561-version-article-checks.md)
records the repeat. Twenty scoped Python tests passed and the check
rejected all 79 mutations. Five site unit tests and 13 static checks
passed. The pre-existing recipe assertion now requires the section
linked from the paper. Draft marks and metadata, local targets,
anchors, table contents and row headers passed in the rendered pages.

Use the [replay commands](session-234-checklist.md#replay) and
`work/s234/dist7` in the primary checkout. Keep the local session
private. Before release check mobile layout, both themes and keyboard
operation in a browser under a separate assignment. The author still
decides publication. Keep the evidence withheld.

Integrated `74ce735d` locally. Run 8 reproduced the retained build
byte for byte and rejected all 79 altered claims. The 13 static checks
passed. Browser checks remain open.

## Session 233

[Brief](brief-233.md), [checks](session-233-checklist.md) and
[registration](experiments/1550-prepared-cancellation.md) at `7d97fc3f`.
Branch `s233-core-cancellation` from `e042c5c6`. The [prepared
operation](research/2026-12-29-prepared-cancellation.md) accepts
a one-way stop request. Both entry points now return a result so
a failed worker start reaches the CLI before report construction.
Discovery, fitted measurement and silent recovery share one control.
Join before returning. A recorded start failure wins over a racing
stop. The last check after grouping decides success. Retry with
a new flag and the same index.

The [parent capture](experiments/1551-parent-client.md) and
[both parent comparisons](experiments/1552-parent-comparison.md)
preceded production edits. Stores held 265 at `526a3b978eb3e411`
and 40,666 at `0bd3f0c23fabc698`. Both [candidate comparisons](experiments/1555-prepared-regression.md)
matched the fresh parent strictly. Keep the December 15 references.
Both builds differ on five small and six NAS reports. The seven known
NAS errors still fail accuracy. No threshold, design or scoring change.

[Shutdown tests](experiments/1553-prepared-stop.md), all 19 [CLI
pairs](experiments/1554-prepared-parity.md) and 17 Rust cases on each
entry point passed. The full suite passed with five optional skips.
Two independent Sol high reviews covered the method before registration
and the tested diff and results before commit. The extra low-level
fallback control passed on the same worker source.

Keep primary work/s233 (S), ACTIVE through integration, REGISTERED,
WORK-DONE, candidate.patch, bin, scripts, hashes, captures, reports,
receipts and logs. See the [replay](session-233-checklist.md#final-review).
Cancellation remains cooperative. No file interruption, hard resource
limit or public interface promise. Next check temporary capacity on
dense generated inputs before considering a memory guarantee.

Integrated `9f697cd5` locally. The integration replay in S/log/audit233
verified 167 evidence hashes, three client runs, the worker fallback,
all four sweep audits and both sets of strict comparisons. The merged
crates match the tested patch. Use the original revisions for historical
clients that expect an infallible return from `identify`.

## Session 235

[Brief](brief-235.md), [checks](session-235-checklist.md) and
[registration](experiments/1570-dense-memory.md) at `e977cdcd`.
Branch `s235-dense-memory` from `c535665f`. The [standalone study](research/dense-memory/README.md)
uses generated noise and constructed postings only. All changes to
the core are in disposable copies. No workspace, policy, scoring,
detection, baseline, stored data or API changes.

[All twelve captures](experiments/1571-dense-parity.md) agreed on the
ordered answers and progress. One dense miss held over 33 million
bytes in the five window vectors. One successful search needed 24 MiB
for a single fitted hit vector. See [measurements](experiments/1572-dense-capacity.md)
and [what is missing](research/2026-12-29-dense-memory.md).
The [prototype](experiments/1573-growth-refusal.md) caps reservations
for five families across one request. A refusal or cancellation
returned no answer and retry matched the clean pin.

Keep primary work/s235 (S) and ACTIVE until integration. See the
[replay](session-235-checklist.md#replay) for digests, logs, receipts,
binaries and fresh runs. Seek fresh approval before any production
work. Require staged regression at both scales and direct prepared
and CLI checks. No process memory guarantee.

Results at `f2c3197a`. Two independent read-only reviews covered the
method before registration and the implementation and evidence before
sign-off. The [final checks](session-235-checklist.md#final-review)
distinguish the two builds from the three modes and confirm that skew
exceeded the estimate in discovery as well as fitting.

Integrated `65809328` locally. S/audit235.log verifies both captures
and their controls. S/audit-retry.log records a fresh three-worker
budget run. At the 1 MiB limit, reservations peaked at 1,021,952 bytes
while the sampled request reached 1,251,507 bytes. Both retries matched
the clean capture. The production core remains unchanged.

## Session 236

[Brief](brief-236.md), [checks](session-236-checklist.md) and
[registration](experiments/1580-search-buffer-budget.md) at `c248008d`.
Branch `s236-search-buffer-budget` from `f10c4831`.

The [internal operation](research/2026-12-29-search-buffer-budget.md)
accepts a per-call byte allowance shared across workers, fitting and
gap recovery. It limits reservations for five vector families.
Refusal stops the search and returns an error after joining workers.
Start errors and cancellation retain precedence. The two existing calls
and CLI remain unlimited. No process memory guarantee. Worker schedules
can change whether a limit suffices.

[Parent controls](experiments/1581-budget-parent.md),
[refusal and retry](experiments/1583-buffer-refusal.md) and
[direct comparisons](experiments/1584-buffer-parity.md) passed.
The release clients exercised the enabled allowance. The ordinary
development regression uses unlimited searches. At 265 files
(`526a3b978eb3e411`) and 40,666 (`0bd3f0c23fabc698`) all twelve
[reports after review](experiments/1586-cluster-stop.md) matched the
[verified parent](experiments/1582-budget-regression-base.md) except
scan wall time. Both December 15 comparisons still fail on five small
and six NAS reports per build. All three NAS sweeps failed with the same
seven errors. No baseline changes.

Two independent Sol high reviews covered the method and final changes.
The full suite passed with five optional Python skips. Keep primary
work/s236 (S), including ACTIVE through audit, REGISTERED, WORK-DONE,
candidate.patch, bin, scripts, checksums, receipts, reports and logs.
See the [retained checks](session-236-checklist.md#retained-checks) before integration.
The public interface remains open. Study allocations outside these
five families before promising a whole-operation memory limit.

Integrated `830ae77a` locally. S/log/clients236 records the integration
replay. The generated clients, six refusals and retries, all 187 evidence
hashes, four sweep audits and strict comparisons reproduced. The merged
core matches the revised patch in [1586](experiments/1586-cluster-stop.md).
