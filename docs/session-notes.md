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
- [162](#session-162), 2026-12-20, startup and recovery, `s162-session-context`.
- [163](#session-163), 2026-12-21, Knowledge Magazine credits, `master`.
- [167](#session-167), 2026-12-21, version evidence, `s167-version-evidence`.
- [165](#session-165), 2026-12-21, installation and the first tracklist, `s165-first-run`.
- [168](#session-168), 2026-12-21, versions on development music, `s168-real-versions`.
- [164](#session-164), 2026-12-21, names within entries, `s164-tracklist-names`.
- [166](#session-166), 2026-12-21, home page, `s166-homepage`.
- [169](#session-169), 2026-12-21, public rescues, `s169-public-rescues`.
- [170](#session-170), 2026-12-21, public reproduction, `s170-public-reproduction`.
- [171](#session-171), 2026-12-21, fixed-hit replay, `s171-fixed-hit-replay`.
- [172](#session-172), 2026-12-21, private scoring audit, `s172-scoring-audit`.
- [173](#session-173), 2026-12-21, fourth website draft and window counts, `s173-paper-and-explanation`.
- [175](#session-175), 2026-12-21, stereo annotation, `s175-ddj-annotation`.
- [174](#session-174), 2026-12-21, shared-passage inventory, `s174-shared-passage-feasibility`.
- [176](#session-176), 2026-12-21, public window command, `s176-public-paper-reproduction`.
- [177](#session-177), 2026-12-22, previously counted entries and pooling, `s177-hit-sufficiency`.
- [178](#session-178), 2026-12-22, fifth website draft and engine article, `s178-fifth-draft`.
- [179](#session-179), 2026-12-24, publication audit, `s179-publication-audit`.
- [181](#session-181), 2026-12-24, session disk space, `master`.
- [180](#session-180), 2026-12-24, repository privacy and history, `s180-repository-audit`.
- [183](#session-183), 2026-12-25, source terms and guide credits, `s183-source-credits`.
- [182](#session-182), 2026-12-25, study tables, `s182-study-tables`.
- [185](#session-185), 2026-12-25, stability near 240, `s185-threshold-stability`.
- [186](#session-186), 2026-12-25, testing with public inputs, `s186-public-tests`.
- [184](#session-184), 2026-12-25, longer blends, `s184-mixing-conditions`.
- [189](#session-189), 2026-12-26, explaining shifted confidence, `s189-explain-shifted`.
- [188](#session-188), 2026-12-26, short blended plays, `s188-blend-diagnosis`.
- [187](#session-187), 2026-12-26, two window studies, `s187-window-statistics`.
- [192](#session-192), 2026-12-26, synthetic shared passages, `s192-shared-fixtures`.
- [190](#session-190), 2026-12-26, sixth website draft, `s190-sixth-draft`.
- [191](#session-191), 2026-12-26, gain in refinement, `s191-refinement-gain`.
- [193](#session-193), 2026-12-26, listening and historical scores, `s193-listening-audit`.
- [194](#session-194), 2026-12-26, spectral verification, `s194-spectral-verification`.
- [195](#session-195), 2026-12-26, refinement gain on shared passages, `s195-gain-shared-passages`.
- [196](#session-196), 2026-12-26, tracklist errors in the research drafts, `s196-research-revision`.
- [197](#session-197), 2026-12-26, shared length on fixed cues, `s197-shared-length`.
- [198](#session-198), 2026-12-26, silence before a cue, `s198-cue-placement`.
- [199](#session-199), 2026-12-26, hits at the copied edge, `s199-boundary-hits`.
- [200](#session-200), 2026-12-26, shared-passage figure, `s200-shared-passage-figure`.

## Session 161

[Documentation, website copy and the integrated recipe check](history/session-notes-70-161.md#session-161)
at the base of this change.

## Session 162

2026-12-20, `s162-session-context` from local master `ecbd78dd`.
See [brief](brief-162.md), [checklist](session-162-checklist.md)
and [measurements](context-162.md).

- The [working state](status.md#working-state) and the assignment now
  determine what to read after AGENTS.md and the brief. The newest
  experiment and full short status remain mandatory after compaction.
  [Integration](integration.md) covers branch recovery and archiving.
- Compared all four archives with the base after undoing the link
  prefix. All 90 handoffs, 97 dated entries, 22 decision numbers,
  19 settled entries, 12 queue positions and 42 roadmap names survive.
  Session 157 had only a mention in the dated log.
- The [counter](history/context-162.py) measures required text, including
  a fixed brief and checklist allowance on resume. The research route
  still reads the original proposals and four sessions.
- One read-only review found three issues. The measurements now
  include both readings of the old site instructions and count the
  archived evidence for decisions 2 and 5 on the matching route.
  Decision 22 points back to the outstanding licence question for
  figure 2. Rechecked the routes, archive contents, links and scope.
- Common startup fell from 28,650 to 7,088 words. Routine site and
  CLI reading fell by 71–75% across starts and resumes. The matching
  plan still requires over 44,000 words including research history.
- Checks and scratch in `work/s162/` in the main checkout. No research,
  build, website or data changes. Store and baseline details come from
  tracked records. No release or change to outstanding decisions.
- Local master advanced to `deb004b6`. The integration audit compared
  the four archives with `ecbd78dd` and reproduced all eight counts
  from the committed counter. The crates, scripts and toolchain inputs
  match the passing checks at `530d4e25`. No new run was needed.

## Session 163

2026-12-21, local master from `39068f30`. See [brief](brief-163.md)
and [checklist](session-163-checklist.md).

- The user chose separate copies for the example. The 18 files behind
  the eleven entries include 17 MP3s and one Opus file. Eleven copies
  needed new artist or title tags. The other seven were already correct.
  No original, store, baseline, listening record or manifest changed.
- Scratch under `work/s163/` includes the copies, the per-track sources
  in `credits.json`, the tagging script and `verify.py`. The latter
  compares audio packets, unrelated tags and hashes of the originals.
  It runs `gunfinger show` on a copy of the saved 158 report with the
  updated tags. The original report reproduces the previous output.
  Only the artist and title fields in Figure 4 changed in the trace.
  The possible remix retains its original tags. No new search.
- `compare.py` reproduces the distinction between grouping and printing
  with scratch reports. Case already folds. Separators can cause an
  alternate name even on a single entry. A change to grouping would
  also affect shared material and masking (ADRs 0017, 0019, 0025).
  The product rules are unchanged. See `homepage-audit.md` in scratch.
- In `website/`, `npm run check`, `npm run build` and `npm run test`
  passed. The browser check compares all eleven timeline credits with
  the CLI text and checks that the remix remains separate. No release.

## Session 167

[Brief](brief-167.md), [checks](session-167-checklist.md),
[0990](experiments/0990-version-order.md) and
[research note](research/2026-12-21-version-evidence.md).
Base 5f3a5b48. Separate reviewers checked the method before
registration at 2de241de and the results after scoring. Clarified the fixture
criterion before scoring and corrected the absent count in the short
record after review. Four unit checks passed. Independent enumeration
of all token combinations against reference substrings agreed on all
12 rows. Main work/s167 holds affinity, REGISTERED, run.log (exit 0)
and WORK-DONE. No builds, jobs, store or baseline changes.
Only 0981's development export and symbolic fixtures.

Merged locally at `ac76bfb4`. All 503 analysis tests passed. The
integration audit checked the twelve rows against the log and the
window counts against 0981. The Rust and listening tests passed at
`530d4e25` and their inputs are unchanged. Stop the method. Wait for
D7 on presentation.

## Session 165

2026-12-21, `s165-first-run` from local master `5f3a5b48`.
See [brief](brief-165.md), [checklist and commands](session-165-checklist.md)
and [archive checks and limits](cli-archives.md).

- The two shell exports in the old instructions expired together.
  A new shell could miss the CLI or try a fresh store. Install from
  the checkout with Cargo and set both paths once in TOML. Searches
  then need only the mix path. Reports are optional.
- `doctor` shows the config path it looked for and the absolute store.
  `index` now suggests its positional argument. The empty-index error
  names the selected store and quotes both paths using the same helper
  as `listen`. No change to matching, default paths, fallback, library
  ownership, the example, shared stores, baselines or evaluation.
- The manual Actions workflow tests four native builds. Only an explicit
  draft request on the default branch can reach a write job. It requires
  a matching tag on that commit. No push trigger or publication.
- Main checkout scratch `work/s165/` has the logs and fixture scripts.
  Only Linux x86-64 ran locally. Apple Silicon had cross-target Clippy.
  Test the runners and actual minimum systems after approval. Revisit
  yanked dependencies, licensing, signing and publication separately.
- One read-only review found that recovery advice could lose a store
  argument, a custom configuration or track limits. The advice includes
  the store and reminds users to keep overrides. The review also noted
  the gap between checking a tag and creating a draft. The workflow
  checks the commit immediately before creation and records its SHA in
  the draft. Protect the tag against changes and deletion beforehand.
  Compare the tag with the build SHA again before any publication.

Integrated `7ca82fbf` with local master at `af826ebb`. The combined
checks passed (1,123 Rust, 14 Node and 503 Python tests). In a clean
home, a fresh shell in another directory found the generated track
with 429 hits using the extracted Linux x86-64 binary. Reindexing
extracted no files. See `work/s165/master-check.log` and
`work/s165/master-walk.log`. Workflow lint, five packaging tests
and eight simulated draft cases passed. No hosted run or release.

## Session 168

2026-12-21, s168-real-versions at af826ebb. [Brief](brief-168.md),
[checks](session-168-checklist.md), [registration](experiments/1000-version-waveform.md)
at 95461614, [results](experiments/1001-version-results.md),
[methods and tables](research/2026-12-21-real-versions.md).

- Reused both shared development plans only. The 265 and 40,666 record
  stores match status. The merged clusters digest starts 4c2c8d4f,
  the map b556ddb3. Eligibility checks used exact development roles,
  source headers, cluster membership and frozen labels. One plan copy
  outside its source cluster and six identical decoded streams stayed
  out. No new listening or changes to shared data, labels or baselines.
- Release s156-b (7f69ed23), checksums verified. Only figure commands
  differ in the crates. The default ladder searched scratch indexes.
  No product changes, validation, set scans or regression runs. D5
  still stops scans. Restricted access rules out scripts/check.sh
  because harness tests embed other panels.
- Main work/s168 contains affinity, REGISTERED, pilot.log, main.log,
  the anonymous membership lists and reports, calibration.json and
  both aggregate files. The searches took about 16 s and 267 s
  including renders and scoring on a shared machine, both exit 0.
  audit.log checks every result and independent.log checks exclusions
  and totals. broad.log and mapped.log give the descriptive checks
  after scoring. dual.log isolates the paired version controls. Removed
  scratch audio and builds after checking. See the checklist for preparation.
- Separate read-only Sol reviews before registration and before results.
  The first reviewer reported running some read-only output filters
  outside the wrapper. Parent computation paused during both reviews.
  Main commands used run168 168, affinity 0–9, eight search workers
  at most. No shared index writes or NAS-scale search.
- Stop this rule. The loss of correct names fails both limits. D7
  remains the user's choice on presenting shared passages. No rule
  change or additional validation recommended.

Integrated `083bf3a1` with local master at `801ea735`. The analysis
code matches the registration. The integration check used saved index
membership and search results to recount 30 pilot and 354 reporting
searches without rerunning the audio. It reproduced the cutoff, both
retention failures and the counts for dual play. See
`work/s168/master-recount.log`. Eight Python tests, two Rust tests
and Rust formatting passed on the combined tree.

## Session 164

2026-12-21, `s164-tracklist-names` from local master `b2620271`.
See [brief](brief-164.md), [replay commands](session-164-checklist.md)
and [ADR 0030](adr/0030-tracklist-names.md).

- Only the default tracklist compares the saved fields within each
  visible entry. A copy uses its play’s evidence. Direct comparisons
  require aligned, overlapping confident segments. Plus and glyph changes
  stay separate. No grouping, containment, masking, search, store,
  scoring, website or export changes. D7 remains open.
- In the supplied revision 1 examples, 301 of 310 pairs share a visible
  entry. The rest are seven separate and two omitted. The 301 have
  271 alternate names at base, 266 after field comparison and 235
  after the paired grammar. Of the 39 removed, eight differ in layout
  or canonical spelling, seven in joins, twelve in explicit guests and
  twelve in version notation. GF144, GF243 and GF273 regain a name.
- Warnings on those pairs went from 125 to 154 to 135. The 14 removed
  since base cover two spelling differences, seven guest moves or
  spellings and five version spellings. The 24 added include the three
  collisions. All 108 ambiguous keeps remain distinct where visible.
  Five plus and five glyph examples intentionally keep both observations,
  adding six warnings relative to the proposal. These are authored
  expectations with assumed audio. No independent accuracy estimate.
- Replayed both Knowledge Magazine reports offline. The curated eleven
  lines match the README exactly. The original shows the repeated artist
  inside the Side Effects title and labels the second Dominion credit.
  No name removed or warning changed on either. Both omit the possible
  Clockwork remix. All entry numbers and times match, as do the bytes of
  JSON, CSV, CUE, table and timeline across both reports and 310 cases.
- Private inputs, logs and outputs stay in the main checkout’s
  `work/s164`. No shared artifacts changed. Before widening comparison,
  check independent examples, particularly short names, ambiguous
  artist joins and remixer punctuation. CUE retains only one name.
- Read-only review found four gaps. The overlapping confident segments
  now have to agree on the file origin even when earlier possible
  segments align. A number alone cannot confirm a remixer, a soft
  hyphen prints as an escape and whitespace-only tags count as absent.
  All four regression tests passed along with the other 14 focused tests.
- Implementation `b55902bf` passed `scripts/check.sh` after the fixes,
  including cross-target Clippy, 1,141 Rust tests, 14 listening page
  tests and 511 Python tests. No skips. The final replay reproduced
  the counts above.

Integrated `31965bd2` locally. In the original report the only visible
Side Effects credit already included the artist in its title. The
integration fix prints that complete title once. Where two names
compete, GF144 and GF243 still show the field boundaries. All 310
case outputs match the reviewed branch. The only change from the
original pre-session tracklist is the label for the second Dominion
credit. The curated tracklist still matches the README. The other
five formats match the pre-session bytes in every replay.
The final integration run passed cross-target Clippy, 1,142 Rust
tests, 14 listening page tests and 511 Python tests without skips.

## Session 166

2026-12-21, `s166-homepage` from local master `34d54416`.
See [brief](brief-166.md) and [checklist](session-166-checklist.md).

- The home page opens with the Rust CLI and links to the Cargo instructions,
  the interactive guide and GitHub. Wide screens put the mix details beside
  the terminal. On phones the notes about copies follow the tracklist.
  The overlap at 31:03 leads into the timeline. The page ends with listening
  from a saved report. The article list remains on the research page.
- The example still uses Figure 4 with session 163’s credits and the
  shared timeline. No change to other pages, the CLI, data, publication
  settings or deployment. D21–22 still apply.
- One read-only review found that narrow phones split short artist credits.
  Restored a shorter indent there and removed balanced wrapping. Clarified
  that 31:03 marks the first match and that the credits come from the tags
  on the example copies.
- In the main checkout see `work/s166/before/` and `work/s166/final/`.
  The first screen includes the command at 320 × 640. At 1280 × 900
  it includes all eleven entries in both themes. Browser checks use
  Chromium viewports. No physical phone, other browser or Rust run.
- Node 24.18.0 passed the site checks, both unit tests, the ten-page build
  and all 15 browser checks, including the new first-screen check.
  `npm ci` reported five moderate vulnerabilities. Dependencies unchanged.

Integrated `2546d226` on local master. On screens up to 380 px wide,
the home page labels every other ten-minute grid line so the first two
times stay apart. Added a browser check for spacing. The site checks,
ten-page build and all 15 Chromium checks passed on the integrated tree.
Final screenshots are in `work/s166/integrated/`.

## Session 169

2026-12-21, `s169-public-rescues` from `f2cc8d38`.
[Brief](brief-169.md), [checklist and commands](session-169-checklist.md),
[analysis](research/2026-12-21-public-rescues.md).

- [1010](experiments/1010-public-rescues.md), `633818e8`, froze the
  analysis after independent Sol high review. Added a direct 5 s
  check, evidence diagnostics, two tests and the recipe-relative command.
  All 32 synthetic Python tests passed. No builds, scans or Rust suite.
- [1011](experiments/1011-public-rescue-results.md) finds 94 of 96
  second-search rescues on fixed evidence. The two misses and six
  extra plays involve six recordings. The original scorer and an
  independent reconstruction agree. No held-out names.
- A fresh Sol high review reproduced the recording counts, Wilson
  interval and bootstrap boundary from aggregates. Clarified in 1011
  that 0851(c) restricts hits to the label and varies grid start.
- Main checkout `work/s169/` holds REGISTERED, input hashes,
  rescues.json, the two audit programs, aggregate logs and WORK-DONE.
  Only the authorised public outputs of 0850 in `work/s141/` were
  read. No changes to data, stores, publication or product.
- Integrated `ea731a43` on local master after verifying the registration,
  both reviews and the input hashes. All 32 tests passed again.
  The repeated analysis and separate reconstruction matched the original
  outputs byte for byte, including all 702 classifications and both
  interval limits. See `work/s169/master-{tests,replay,audit}.log`.
  [Session 170](#session-170) confirmed the counts on fresh outputs.
  This is a retrospective measurement. D1 still needs independent
  evidence and D21 still governs release.

## Session 170

2026-12-21, `s170-public-reproduction` from `f2cc8d38`.
[Brief](brief-170.md), [checklist](session-170-checklist.md),
[registration](experiments/1020-public-reproduction.md) at `0d218936`,
[result](experiments/1021-public-reproduction-result.md) and
[audit](research/2026-12-21-public-reproduction.md).

- All three direct Zenodo downloads matched. A clean release build and
  six isolated searches reproduced the public numbers. Only generated
  queries, no threshold transfer. No scoring or detector change.
- The [recipe](publication/unmixdb-window-test.md) points to the
  [kit](publication/README.md#the-public-half-as-a-kit) after scoring.
  Copy the checker separately from the bundle. All 40 comparisons passed
  from the checkout, in isolation and from the rendered command.
- Main checkout `work/s170/results/` holds Q, R, score.json and B.
  Keep this worktree’s `work/window-test/` for the original paths.
  See `work/s170/logs/` for times and checks, including all 40 lines.
  Keep derived material and the disposable key local.
- 11 window and 42 bundle tests passed on synthetic inputs. The two
  material pages passed a targeted Astro build and Chromium checks with
  fixtures. Full Rust and site suites read excluded inputs. No deployment.
- Independent Sol high review confirmed the results. Corrected the
  interval descriptions and reran the page checks.
- Integrated `30c8a6f7` locally. The [material page](../website/src/pages/material/index.astro)
  records the repeat on the same archives and directs readers to step 4
  for standalone verification. Checked both pages at 320, 390, 768 and
  1280 px in the isolated build. D21 and D22 unchanged.
- Rechecked all 40 comparisons and ran 1010 on the new Q and R.
  The aggregate output matches 1011 byte for byte. The independent
  reconstruction agrees on every play. All six evidence files differ
  only in row order. See `work/s170/master/` for the checks.

## Session 171

2026-12-21, `s171-fixed-hit-replay` from `37da261c`.
[Brief](brief-171.md), [checklist and commands](session-171-checklist.md),
[analysis and wording](research/2026-12-21-fixed-hit-replay.md).

- [1030](experiments/1030-fixed-hit-replay.md) at `1cd2acac` froze
  the code after independent Sol high review. Added checks against
  first-grid report spans and merged recount credit, rounding tests
  and a private trace command. All 45 synthetic tests passed.
- [1031](experiments/1031-fixed-hit-results.md) reproduced 1011 on
  1021's outputs. The fixed shift passes on in-label hits for 94 of
  96 rescues. Strict regrouping gives 48. A majority for the latter
  remains unresolved. Four early successes use out-of-label windows.
- A fresh Sol high review checked the aggregates, intervals, omission
  ranges and early cases and repeated the 45 tests. Clarified the
  rounding comparison and the scope of the merged event check.
- Main checkout `work/s171/` holds REGISTERED, input hashes, test and
  replay logs, aggregate.json, the private early trace, verification
  and explanatory checks. No change to registered code or scoring.
  Do not release evidence or infer audibility. No searches, builds,
  full suite, product or paper edits.
- Next, distinguish fixed raw hits from counted IDs in any later
  revision. Real short plays and the default question remain open.
- Integrated `cb21dd0e` locally. Input hashes matched and all 45
  targeted tests passed again. The replay reproduced both the aggregate
  and the private trace byte for byte. The independent recount confirmed
  that all 46 cases losing entries still met the numerical thresholds.
  See `work/s171/master/`. No change to baselines or release decisions.

## Session 172

2026-12-21, `s172-scoring-audit` from `37da261c`.
[Brief](brief-172.md), [checklist and commands](session-172-checklist.md),
[registration](experiments/1040-scoring-registration.md) at `f113c21e`,
[amendment](experiments/1041-scoring-replay.md) at `c1b166c0`,
[results](experiments/1042-scoring-results.md) and
[claim and revision map](research/2026-12-21-scoring-audit.md).

- Saved development evidence only. Exact cluster credit gives the same
  rescue intersection and primary comparison. The first shared panel
  gives 258 wrong result-file pairs for V200 and 281 for W187. The
  0832 second-search file sets remain outside this audit.
- The initial run stopped on two unresolved N2 checks. Development
  directions prove membership in the same family. All 17 checks passed
  after that amendment. Play and error counts, intervals and private
  distributions were unchanged.
- Main checkout `work/s172/` holds both runs, SHA markers and the private
  comparison. Keep the histograms and detailed records local. No changes
  to scoring defaults, labels, panels, product or publication.
- Independent Sol high reviews covered the method before registration
  and the final aggregates and amendment. Clarified the scope of the
  file comparisons and named the thresholds in the proposed wording.
  All 43 targeted synthetic tests passed. The full suite selects
  excluded data.
- Next, use the suggested wording for the paper. Keep D1, D21–22 and
  validation restrictions. These results cannot decide behaviour on new
  families or real short plays.
- Integrated `bab9195e` locally after checking all 24 input hashes.
  The replay in `work/s172/master/` matched both outputs byte for byte.
  Comparing the two runs confirmed that the amendment changed only
  version classification, N2 and the checks that use it. The original
  private scorer outputs remain unverified. No baseline changes.

## Session 173

2026-12-21, `s173-paper-and-explanation` from local master `9dce5811`.
[Brief](brief-173.md), [checklist and commands](session-173-checklist.md),
[claims](publication/paper/claims.md), [numbers](publication/paper/check.md)
and [primary texts](publication/paper/prior-work.md).

- The fourth website draft, findings and questions lead with the public
  recipe. The paired analyses use the same plays. The recipe now gives
  both commands and distinguishes these checks from the public kit.
  The private comparison keeps the registered sign and settings and
  reports both shared panels at the thresholds actually compared.
- The guide shows winning bands on the measured 0882 example, using the
  saved indices before display rounding. With the play starting at 10 s,
  633 of 648 count initially, then 644. Fifteen join and four leave.
- Independent read-only Codex gpt-6.2-sol high review confirmed the main
  comparisons. Clarified replay spans versus the CLI, shared index size,
  the Table 5 reference and the registered versus additional thresholds.
  Labelled the verdict per grid and tested the reverse case at 5.0 s.
- The extended number check reproduces the baseline of 528. All 665
  checked numbers in the revision have sources. Checked the rendered
  figures and tables separately. Two Python tests, Node 24 checks,
  four unit tests, the ten-page build and all 16 browser checks pass.
  npm ci reported five moderate vulnerabilities. Dependencies unchanged.
  The full project suite reads excluded data and was outside this task.
- Main checkout `work/s173/` holds logs and captures. See `screens/pages/`
  for 1280 and 390 px in both modes and `detail/` for the grid, figures,
  tables and review changes. Keep scratch local. No new experiments,
  baselines, product, validation or release changes.
- Integrated `8aafcad9` locally. Repeated the number, unit, build and
  16 browser checks. Clarified the two 15 s crossfades in the findings
  and the private scoring rule in the paper. Rebuilt and checked the two
  pages at four widths in both modes. The rendered tables and figure
  counts matched again. See `work/s173/master/`. No baseline changes.
- The site remains a draft. D1 and D21–22 still apply. The remaining
  empirical questions need independent shared passages and real short
  plays timed before searching.

## Session 175

2026-12-21, `s175-ddj-annotation` from local master `476f9a6d`.
[Brief](brief-175.md), [checks and commands](session-175-checklist.md),
[DJ checklist and listener card](../evaluation/stereo/README.md),
[format](../evaluation/stereo/format.md).

- Open [Stereo notes](../evaluation/stereo/index.html) directly in
  desktop Chrome or Chromium. Keep the two scripts and style sheet
  beside it. Choose the unedited stereo WAV and coded roles. Save and
  verify downloads locally. Reopen with matching WAV and JSON. Sealing
  preserves first-pass intervals before optional aided identification.
- Start with a separate DDJ-400 and rekordbox sound check in the page.
  Check the blend and that a headphones-only cue stays out of the WAV.
  Keep 15 minutes of ordinary mixing separate from any five-minute
  exercise. A DJ's own review checks usability only. Stereo listening
  can leave masked layers and versions unresolved.
- Independent read-only Codex gpt-6.2-sol high review found two medium
  and two low issues. Reject overlapping best times on a single layer,
  check recorder compatibility before a full take, cap the overview
  and allow disabling character shortcuts. Added regressions for all four.
- Repeated the offline Chromium check on generated WAVs. It passed.
  Main checkout `work/s175/test.log` and `work/s175/stereo-J8zG1c/`
  hold results and screenshots, including laptop.png, narrow.png,
  bounds.png, review.png and busy-1280.png. No actual listening, hardware,
  macOS or screen reader checks. The full suite reads excluded inputs.
- No new recordings, scores, registrations, roles, stores, baselines,
  builds, product or release changes. Keep D1, D5, D6 and D21–22.
- Integrated `ddaf0755` locally. Repeated the offline tests, then ran
  them on the unpacked page with a generated 15-minute 44.1 kHz 16-bit
  take and a short 48 kHz 24-bit example. Both runs passed. See
  `work/s175/master/` for the logs, screenshots and `stereo-notes.zip`.
  The ZIP includes the listener card and omits the DJ exercise instructions.

## Session 174

2026-12-21, `s174-shared-passage-feasibility` from local master
`476f9a6d`. [Brief](brief-174.md), [checks](session-174-checklist.md)
and [audit](research/2026-12-21-shared-passage-feasibility.md).

- Registration 1050 at `fb05667a` stopped before counts on unequal
  floating-point fields. The 1051 amendment at `80aae4d1` verified
  identical decisions across all registered cutoffs. The inventory
  exited 0. No new searches or access to audio, judgments or validation.
- [1052](experiments/1052-passage-inventory-results.md) finds no overlap
  between the reconstructed absolute-span leads and the measured links
  of 0940. Neither historical number can be recovered exactly here.
  Ten groups remain outside the known exclusions. The detector chose
  them. No independent families are certified.
- In the main checkout, `work/s174/` holds both registration markers,
  `run.log`, `run-1051.log`, `aggregate.json` and private `exclusions.json`.
  The latter adds role lists to the pinned 153 ledger, without copying
  its examples. It does not update the ledger. Reconcile aliases, old
  detections, later use and eligibility before drawing anything.
  No panel, candidate list, build, shared store or baseline changes.
- Independent read-only reviews by Codex gpt-6.2-sol high before
  registration, amendment and final report. See the checklist for
  fixes and test scope.
- Leave both shared validation halves for D1. For a separate benchmark
  ask first for permission to audit a fresh catalogue frame and trial
  the masked procedure on disjoint development pairs. No data roles,
  publication, product changes or change to D5, D6 or D21–22.
- Integrated `c89cfce7` locally after session 175. Verified both
  registration revisions and exit lines, repeated the 13 synthetic
  tests and checked the reported counts against the saved aggregate.
  No new inventory run or baseline change.

## Session 176

2026-12-21, `s176-public-paper-reproduction` from local master `c90d5f64`.
[Brief](brief-176.md), [checks](session-176-checklist.md),
[recipe](publication/unmixdb-window-test.md) and
[results and command](experiments/1062-public-repeat-results.md).

- Registered 1060 at `99a21e60`. Independent Sol high review before
  `5619322d` led to host selection, bounded downloads, reporting both
  values and more tests. That run stopped before indexing (1061).
  A second Sol high review cleared the ZIP correction at `1ac54319`.
- The offline repeat matched all digests, controls and paired results.
  Main checkout work/s176 holds both attempts and logs. Preserve locally.
  No baselines changed. No kit, keys, paper or release changes.
- A future public Git checkout needs the three Rust crates including
  embedded resources, workspace manifests, Cargo.lock, stable toolchain,
  the recipe, docs/experiments/data/0854-unmixdb-window-digests.txt and
  the runner with its analysis scripts. Keep unmixdb_window_plays,
  unmixdb_window_score, public_rescues, fixed_hit_replay and their
  imports unmixdb_truth, equal_cost, mix_pieces, nas_panel, query_ledger,
  rule_candidates, window_rule and window_rules. No panel or ledger
  inputs are needed. Check that checkout separately before release.
- Final independent Sol high review confirmed the claims and identified
  the Python 3.11 minimum. Added an early check and regression test.
  All 44 tests and the rendered recipe checks passed. S/verify.log
  confirms the score digest. Linux only, with simulated downloads.
- Integrated `40539314` locally. Repeated the 44 tests, the 34 aggregate
  comparisons and the recipe render and shell checks. Reconciled the
  four paired counts with both scores and checked the digests of the
  audio list, design and score file against 1021. See `work/s176/master/`.
  No new searches or baseline changes.

## Session 177

2026-12-22, `s177-hit-sufficiency` from local master `6fd16b53`.
[Handoff for session 178](research/2026-12-22-hit-sufficiency.md),
[commands and checks](session-177-checklist.md).

- [1070](experiments/1070-hit-sufficiency.md) at `ddaed4f2` after
  independent Sol high review. Added a comparison to surviving IDs
  and a test where an extra entry changes the winning band.
- [1071](experiments/1071-frozen-entries.md) separates sufficiency
  (94/96) from strict C (48/96) and actual selection.
  [1072](experiments/1072-paired-pooling.md) verifies four private
  additions at 240 and one public addition.
- Main checkout `work/s177` holds the two aggregate JSON files, logs
  and registration. Inputs remain the 1062 repeat and the 0794 part
  of 1040. No new search, validation, shared replay or paper edit.
  Preserve D1, D5, D6, D21–22 and defaults.
- A fresh Sol high review confirmed the aggregates and 38 synthetic
  tests. Clarified the unit of the earlier shared-passage counts.
- Integrated `253e725b` locally. Repeated the 38 tests, checked the
  paired totals and duration and join tables against both saved
  aggregates, and verified the new links. See `work/s177/master/`.
  No new searches or baseline changes.

## Session 178

2026-12-22, `s178-fifth-draft` from local master `9067ab85`.
[Brief](brief-178.md), [commands and checks](session-178-checklist.md),
[claims](publication/paper/claims.md), [audit](publication/paper/check.md)
and [primary texts](publication/paper/prior-work.md).

- The [fifth website draft](publication/paper/draft.md) leads with
  the paired result from 1011. It separates selection, strict retention
  (1031) and sufficiency with losses (1071), then compares two windows
  with pooling at equal and unequal thresholds (1072). The revised
  error tables distinguish historical and replayed settings (1042).
  [Methods](publication/paper/methods.md) cover candidate selection.
- [Engine comparison](publication/paper/engines.md) is a separate
  draft at `/research/comparing-fingerprints/`. Kept existing URLs
  and revised the companion, questions, plots and research listings.
  The [recipe](publication/unmixdb-window-test.md) distinguishes the
  34 runner checks, subsequent replay and separate kit’s 40 checks.
- Two independent read-only Sol high reviews before commit. The first
  corrected calibration eligibility, unresolved names, minimum counts
  and linkage, and prompted checker regressions. The second corrected
  the registered population for 469/476 (all 5,600 plays), fixed audio
  versus fixed evidence, phase labels and two ambiguous denominators.
  The 4,000 shorter plays remain the primary comparison with pooling.
- Scoped checks passed. Both papers matched 716 numerical tokens.
  Four checker tests, Node 24 checks including four unit tests,
  11 built pages and 17 browser checks. Inspected both themes at
  390 and 1280 px, including the measured example. Compared tables,
  plotted coordinates and recipe commands with sources. Logs and
  captures in the main checkout’s `work/s178/`, including `screens/`.
- No new experiments, searches, Rust suite, changes to detection,
  stores, release settings or decisions. D1, D5–7 and D21–22 stand.
  The three UnmixDB files remain withheld. Verify any public checkout
  before release. Effects on independently timed live plays remain
  unknown.
- Integrated `c9f60330` locally. Clarified which plays were private
  in the companion and how each search was checked on its own grid
  in the paper. Repeated the number check, checker tests, site checks,
  build, rendered comparisons and plot checks. The first browser run
  ended with status 143. All 17 checks passed on the revised build.
  See `work/s178/master/run.log` and the logs beside it.

## Session 179

2026-12-24, `s179-publication-audit` from local master `f04595d6`.
[Brief](brief-179.md), [checks](session-179-checklist.md) and
[publication audit](publication/audit-179.md).

- Keep both studies as website drafts. Corrected the random-passage
  comparisons, calibration wording, Wang references, kit and recipe
  instructions, description of saved candidates and PCM margins.
  No change to detection, labels, workflow, licences or release flags.
- The first independent Sol high review found no scientific blocker.
  It prompted explicit exclusions of same-name-only files from Table 5,
  the union of additions for the five-recording floor and the choice
  of primary ceilings on development data.
- The second independent Sol high review confirmed the hold. Figure 1
  needs 0851 both to build and as a source link. The audit describes
  the alternative if only bins are approved. Removed the wider
  manifest and internal brief links from the material page, credited
  the examples directly and repaired the 0980 summary.
- The locked build used tracked inputs with cached dependencies.
  Rechecked saved comparisons, both rendered papers, plots and the
  browser controls. The final build passed all 20 site checks.
  No data runs, full Rust suite or bundle checks
  on actual tables. Scratch, logs and screenshots are under
  `work/s179/` in the main checkout.
- The author decides when to publish. Review the longer PCM input,
  figure data, repository links and sanitised distribution separately.
  Keep D1, D5–7 and D21–22. No change to stores or scoring snapshots.
- Integrated `aacb926f` locally. Rechecked the 716 numbers, four
  paper tests, 34 saved comparisons, site build, four unit tests and
  20 site checks. Verified 417 local references, download contents and
  the Figure 1 source link. Logs in `work/s179/master/`. Clarified
  the existing D22 approval and remaining D21 question in the audit.

## Session 181

2026-12-24, local master from `9786c5a6`.
[Brief](brief-181.md), [checks](session-181-checklist.md) and
[storage guide](session-storage.md).

- Reserve scratch and mark it active before launch. At integration,
  sign off the audited worker tip before merging. The first sign-off
  installs local hooks if available. A deferred cleanup leaves the
  branch and evidence in place.
- Checked retrospective selection through 179 without applying it.
  The estimate covers recognised disposable caches only. Review job
  ownership and exceptional older heads before a live batch.
- No changes to detection, stored formats, decisions or evaluation
  baselines. No collection or listening runs. Only disposable
  repositories exercised the hooks and deletion paths.

## Session 180

2026-12-24, `s180-repository-audit` from local master `9786c5a6`.
[Brief](brief-180.md), [checks](session-180-checklist.md) and
[repository audit](publication/audit-180.md).

- Keep the original history private. The audited master had 1,872 commits and
  8,764 distinct blobs, 3,000 closed to content inspection. The local
  remote-tracking tip was three commits behind at the audit base. Check existing
  access separately. No host checks or publication.
- The first independent Sol high review prompted stricter path and
  direct-tree exclusions, all candidate lines for credential patterns,
  alias and tag tests and a separate path check. Both graph walks and
  the independent Git inventory agreed.
- The second independent Sol high review confirmed the hold. Separated
  the three alias fixtures, counted opaque strings and clarified checks
  on the isolated object store and the destination. The fixture and
  documentation checks passed again.
- Scratch is in the original checkout's `work/s180`. No builds, data
  evaluations, remediation or changes to D21–22. The owner decides
  attribution and permitted disclosure. Check the actual public history,
  provenance links, tests, recipe and website inputs before any release.
- Integrated `81b18838` locally after session 181. Repeated the
  synthetic tests, checked all four exit lines, verified the counts
  against Git and checked the merged documentation. The audit covers
  the pinned revision. Review subsequent changes before distribution.

## Session 183

2026-12-25, `s183-source-credits` from local master `626c9c38`.
[Brief](brief-183.md), [checks](session-183-checklist.md) and
[source audit](publication/sources-183.md).

- The two Redmann files have different page notices. The grid now reads
  the five-source credit file alongside the unchanged measurement exports.
  The guide and material page credit the remix, edits and sample sources.
- All 141 development excerpts match attribution entries. Of these, 61
  lack a licence field. Check underlying rights, the use of timing data,
  catalogue joins, Polish remuneration and any tips before release.
- The first independent Sol high review prompted explicit JKU and Mixotic
  notices, qualification of the EP tags and review of filenames and
  sorted identifiers in the digest list. All offline site checks passed
  with playback APIs stubbed. Scratch and evidence in primary work/s183.
- D21–22, release holds, private history and scoring remain unchanged.
  No audio, detection, evaluation or publication changes.
- The final independent Sol high review found no blocker. Clarified
  which part of the PCM the mono control plays and which three of
  the 21 indexed files the rights audit covers.
- Integration of `d16ecd81` confirmed the five file digests, the 4,
  11 and 46 missing fields in sets 044, 222 and 281 respectively,
  and all 65 download comparisons. Astro removed spaces at line breaks
  next to links. The site test now checks the rendered sentences.

## Session 182

- [Scope](brief-182.md), [verification](session-182-checklist.md)
  and [schema](publication/study-tables.md). Base 626c9c38. No change
  to detection, experiments, licences, draft status or release switches.
- The 702 local rows match 0851. The 20 pooled public bins reproduce
  the SVG and browser markers. A single pinned checksum verifies the
  local list. The legacy kit still uses names, now allowed from a
  verified local list. Never distribute its local export by mistake.
- First Sol high review exposed the exact timing join. Even without
  the key, all 117 phases recover target order with the public recipe.
  Reassess the combined files before any decision on full precision.
  The first review also prompted the standalone recount, explicit
  alternate inventory and stricter bin checks.
- Keep primary work/s182/candidate and the separate private directory
  local. The table-only check covers 12 settings. See the checklist
  for the 34 saved comparisons, 40 fresh kit checks and omitted report.
  The original source records still exist in the private repository.
  Check history, links, checkout dependencies and the complete runner
  on the actual proposed distribution. D21 and D22 still apply.
- Final Sol high review prompted rejection of extra fields in linked
  bins and checks for shared onset. A unanimous bin can reveal outcomes
  by ordinal. Both final test runs passed. Of 716 source matches,
  215 also match a recomputed bundle value. See the checklist for scope.
- Integrated `99e0ddb4` after the source audit. The combined build
  reproduced Figure 1 without either inventory. An independent check
  matched all 702 rows without the study key. Keep the candidate local
  and review the [inferences from the plot](publication/study-tables.md#recounts-and-limits)
  along with the remaining source and history questions.

## Session 185

2026-12-25, `s185-threshold-stability` from local master `3c68abb0`.
[Brief](brief-185.md), [checks](session-185-checklist.md),
[1090 registration](experiments/1090-threshold-stability.md) at
`d686f341`, [1091 results](experiments/1091-threshold-stability-results.md)
and [protocol and analysis](research/2026-12-25-threshold-stability.md).

- The first independent Sol high review prompted paired comparisons
  with fixed exclusions on the same files, eligibility by rule and
  checked batch recovery. Nine new synthetic checks and 24 unchanged
  tests passed. No changes to the CLI, core, harness or shared scripts.
- Both selected groups reached the minimum. The default had no
  opportunity at 17 s. Adding files gained one correct answer at
  each duration. Keeping the original first-pass exclusions removed
  both changes. No confident wrong file with targets present or absent.
- Final independent Sol high review confirmed the aggregates and
  paired intervals. Added the noisy-only redraw medians and documented
  that recovery assumes batches left in place by the same run. No
  restart or change to the frozen analysis.
- S is primary work/s185. S/run holds all renders, digests, membership,
  filters' posting counts, searches, selection and summary. S/verify.py
  checked the row-level answers independently. Keep results local.
  No baseline changes, private inputs, reserved data or full suite.
- D1, D5, D11 and publication decisions stand. Seek independent
  shared material and real missed short plays under separate approval.
  Repeating this stress test at collection scale remains open.
- Integrated `45500e35` locally on `3c68abb0`. Verified the registration,
  both reviews, the uninterrupted run and all three binary digests.
  All 33 scoped Linux tests passed again and the saved recount matched.
  A separate check of the search rows confirmed the gains and losses,
  including two distinct gains after adding files and no wrong names.
  All 356 delayed inputs added exactly 40 zero samples. With exclusions
  fixed, the original target detections matched the baseline in each
  of the three changed libraries. Both verdict diffs were empty.

## Session 186

2026-12-25, `s186-public-tests` from local master `3c68abb0`.
[Brief](brief-186.md), [checks](session-186-checklist.md) and
[fixture instructions](evaluation.md#a-first-check).

- At `61032329`, run `scripts/check-public.sh` without any collection,
  research exports or original plans, judgments or display cases.
  The default Rust tests still require those four files. They read
  them at run time. Keep `scripts/check.sh` for full verification.
- The first independent Sol high review prompted checking every export
  path and digest, exclusive temporary file creation, separate plan
  checks and synthetic roots. A fresh export passed both Clippy runs,
  1,145 Rust tests, 14 Node tests and 45 Python tests without skips.
  In that tree each private test failed on its own missing input.
- Main checkout work/s186 holds scripts, input digests, logs and
  the clean scoring fixture. Keep out/repeat local. The fixture
  masks two unused path defaults and withholds the private pair
  expectation. It has its own Git revision and no original history.
- The same 224 source files reproduced [1062](experiments/1062-public-repeat-results.md)
  from the three local ZIPs. All 34 comparisons, the generated audio
  list, design and score digests matched. The two paired replays
  agreed. The check used Linux and cached host dependencies.
- Final independent Sol high review confirmed the results and flagged
  the earlier inventory requirement. The [verified dependency list](session-186-checklist.md#building-the-test-tree)
  supersedes [session 176](#session-176) for the one-command repeat.
  The runner checks the generated list against a pinned digest.
  Omit both the 0854 list and the named 0851 rows from distribution.
- Run the default suite privately at integration with authorised
  access. Check the actual distribution separately, including source
  literals, history, links and the recipe's Git revision. No macOS
  or download run, kit check or release. D21–22, product defaults,
  scoring, detection, baselines and both validation panels stand.
- Integrated `78e0b891` locally after session 185. Verified both reviews,
  the scope of the Rust changes, both export manifests and the four
  expected failures. Repeated formatting, ShellCheck, 14 Node tests
  and 45 Python tests. Rechecked the digests and recomputed all 34
  comparisons from the isolated score and paired reports. Both verdict
  diffs were empty. The private suite remains outside this assignment.

## Session 184

2026-12-25, `s184-mixing-conditions` from local master `3c68abb0`.
[Scope](brief-184.md), [commands and checks](session-184-checklist.md),
[registration](experiments/1080-mixing-conditions.md) and
[results](experiments/1081-mixing-results.md).

- Before `66719982`, independent Sol high review prompted the 40-target
  support floor, competing-file margins, measurements of both ramps and
  a regression for separate frozen and full-event credit. 59 scoped
  tests passed. The offline locked release control reproduced 1062.
- [Analysis](research/2026-12-25-mixing-conditions.md) on 5,616 paired
  queries and matched omissions. The 90% test remains unresolved.
  The recount kept 631 of 691 recoveries overall, 291 of 317 on 7 s
  fades. Very few 15 s plays survived those fades. No wrong names.
- A fresh independent Sol high review confirmed the unresolved outcome.
  Recorded the control score digest check and clarified the scale
  factor. A direct recount matched all six result rows. Repeated all
  59 targeted tests. Removed the scratch build after verification.
- In primary work/s184 keep REGISTERED, run.log (EXIT=0), resources.log,
  control, control-check.json, study/{0,1,2}, result.json and verification
  logs local. The control created isolated stores under control/L.
  No baselines, shared stores, validation, defaults or paper changes.
- Keep D1 and D21–22. The next distinct question is recovery on real
  mixes with short plays independently timed by ear, subject to access.
- Integrated `2dd22919` locally on December 26 after sessions 185 and
  186. Verified both reviews, registration before scoring, the control
  digest and all 34 comparisons. The 59 scoped tests passed again.
  Rescoring the saved searches reproduced the result file byte for
  byte. A separate recount from the detections matched the four
  primary interval endpoints for each population. Both verdict diffs
  were empty. The private suite was outside scope.

## Session 189

2026-12-26, `s189-explain-shifted` from local master `031569aa`.
[Brief](brief-189.md), [checks and commands](session-189-checklist.md)
and [worked example](cli.md#explaining-a-short-play).

- At `ab3f295a`, `explain --window-rule shifted` traces a search
  with the same window rule as `identify`. One synthetic 18 s play
  goes from possible to confident with 547 hits in two original
  windows and 547 in three shifted windows. The first-pass trace has
  202 and 242 hits. Its lines stay on the original grid. The trace
  has no fitted per-window breakdown. A shorter excerpt has one
  line and no retained candidate.
- Match the decoded excerpt, matcher, index and playback when comparing
  individual segments. For `explain --playback gaps`, compare with
  `identify --playback both`. Grouping, masking and gap selection
  cannot be inferred from this diagnostic.
- The first independent Sol high review prompted the check for
  identical first-pass rows, explicit playback comparison and
  priority for displayed chains when other candidates are hidden.
  All five completion scripts, help and the manual include the option.
- A fresh Sol high review confirmed the rescue and prompted a width
  check for hour-long timestamps and the list of settings to match
  when comparing with `identify`. The table now wraps long chain
  labels. The final [checks](session-189-checklist.md#final-review)
  passed on Linux with 1,151 Rust, 14 Node and 45 Python tests and
  no skips. Both verdict diffs were empty.
- Primary `work/s189` holds the synthetic examples (`old`, `verified`,
  `verified-shifted`, `verified-short`, `verified-report.json`) and logs.
  See `signoff.log`, `postreview.log` and `postreview.resources`.
  We used synthetic fixtures only. Detection, report formats, baselines,
  shared stores, defaults and publication decisions remain unchanged.
  D1 and both validation holds stand. Keep the full private suite
  for separate authorised verification.
- Integrated `46ad6ded` locally on `031569aa`. Verified both reviews
  and the fixture run. All six diagnostic unit tests and both end-to-end
  checks passed on a fresh offline build. The three synthetic transcripts,
  help, manual and five completion scripts matched the reviewed versions.

## Session 188

2026-12-26, `s188-blend-diagnosis` from local master `031569aa`.
[Scope](brief-188.md), [checks](session-188-checklist.md),
[registration](experiments/1110-blend-diagnosis.md) at `d0956597`,
[result](experiments/1111-blend-results.md) and
[analysis](research/2026-12-26-blend-diagnosis.md).

- Before registration, independent Sol high review prompted checking
  refined peak order, native overlap credit, compatibility of counted
  fits, additional placement witnesses and sensitivity to the edges.
  One Rust fixture and 68 scoped Python tests passed.
- Both 1081 scores reproduced. The 916 misses include 661 with
  compatible fits. Removing the overlap recovered fewer plays than
  undoing the ramps in isolation. Keep the 240 and three-window rule.
- The final independent Sol high review confirmed both primary
  comparisons. Added the context sensitivity ranges, separate time-scale
  errors by fit selection and the overlap of the two placement checks.
  Verified all six tables and repeated the scoped tests.
- In primary work/s188 keep REGISTERED, run.log (EXIT=0), resources.log,
  run/{0,1,2} with designs and traces, run/diagnosis.json, run/tables.json
  and verification logs. The 184 development inputs stayed read-only.
  Removed temporary audio. No set scans or validation. Shared stores,
  baselines, detection, publication holds and decisions are unchanged.
- A separate registration could test the absolute peak floor during
  refinement. Require a gain in actual mixtures with no new wrong names.
  Related versions and the sweep restriction still apply.
- Integrated `5a95a4d6` on `6cd2ae7e`. Rechecked both reviews, the
  Rust fixture and 68 Python tests. Replaying all three batches from
  saved traces reproduced both JSON outputs byte for byte. A separate
  recount matched both paired intervals. The raw counts or time span
  ruled out every window placement on 795 of the 916 true-map vectors.

## Session 187

2026-12-26, `s187-window-statistics` from local master `031569aa`.
[Brief](brief-187.md), [checks](session-187-checklist.md),
[offline recipe](research/2026-12-26-repeat-mixing.md) and
[paired analysis](research/2026-12-26-window-statistics.md).

- Registered [1100](experiments/1100-window-audit.md) at `fdc117ce`.
  Independent Sol high review prompted checks of both A and B against
  survivors and discarded entries, separate hit and window counts,
  an interval check on pooled 7 s fades and reference tool versions.
- [1101](experiments/1101-window-audit-results.md) reproduced 1062 and
  1081 in a reduced offline checkout without the original inventories.
  The extension's 90% criterion remains unresolved. Of 691 rescues
  the frozen winners sufficed on 619, survived intact on 366 and
  matched the unrestricted selection on 272. Both score definitions
  agree throughout. The original raw and two-window counts cover
  the same 166 misses, of which 164 were feasible on in-label hits.
- Primary work/s187 holds the registration, fixture source manifest,
  detached run log, checks and out/repeat. Preserve both studies'
  reports, evidence, scores and detailed distributions locally.
  The other sessions' inputs remain untouched.
- No changes to the earlier analyses, drafts, products, defaults or
  baselines. Preserve D1, D5, D21–22 and the validation halves.
  Carry the aggregate distinctions into the next paper revision.
  Check the actual distribution separately before any release.
- The final independent Sol high review confirmed the comparisons,
  context deletions, fixed-denominator intervals and historical error
  units. Both verdict diffs were empty. The reduced fixture suite
  passed along with 82 targeted Python tests. The command was verified
  on Linux only. Retained the evidence after removing regenerable copies.
- Integrated `5dc8ea54` on `8180b5fb`. Verified both reviews, the
  232-file export and the matches against 184. Replayed all statistics
  from the retained evidence, checked all seven tables and repeated
  the 82 targeted tests. No new audio run during integration.

## Session 192

2026-12-26, `s192-shared-fixtures` from local master `05f649bd`.
[Brief](brief-192.md), [checks and replay](session-192-checklist.md),
[design and analysis](research/2026-12-26-shared-signals.md).

- Before [1150](experiments/1150-shared-signals.md) at `78299e9d`,
  independent Sol high review caught the missing seed for additions
  in paired comparisons. Separated compatible alternatives, saved
  both grid counts for strong relatives and checked the stopping rules.
  The public fixture suite and 18 targeted tests passed.
- [1151](experiments/1151-shared-signal-results.md) reached the
  informativeness floor in both indexes. On 576 partial cues in 24
  synthetic families shifted gained 105 source credits and added 202
  wrong query-file pairs on either arm. It lost no source credit.
  Adding the source to the index changed no confident relative there.
  Keep the 288 identical cues separate.
- Keep primary work/s192/ACTIVE for audit, REGISTERED, run.log (EXIT=0),
  run.resources, score.resources, run, score, checksum lists and local
  verification scripts. The scorer replays saved reports without WAVs.
  See the checklist for details. Keep everything local.
- No changes to the product, stores, historical scores, decisions,
  publication holds or validation. No collection or private suite.
  Leave the unused seed range for a separately authorised frozen
  comparison. Independent real passages remain open.
- Final independent Sol high review reproduced the report counts and
  sensitivity comparisons with no findings. Repeated the tests and
  replayed both score files byte for byte after removing generated
  audio. S/signoff.log records the checks. The build was disposable.
- Integrated `692e6a0b` on `05f649bd`. Verified both reviews, all six
  registered checks and both score files against the saved reports.
  Repeated 18 tests, four boundary cases and 14 paired comparisons.
  Of the 202 added wrong pairs per index, 192 involved 24 s queries.

## Session 190

2026-12-26, `s190-sixth-draft` from local master `05f649bd`.
[Brief](brief-190.md), [checks](session-190-checklist.md) and
[publication audit](publication/paper/check.md#9-session-190-sixth-website-draft-and-methods).

- The [sixth draft](publication/paper/draft.md) at `eab57fcd` follows a
  single fit through two confidence decisions. The recount retained
  94 of 96 gains from searching again, missed two and added six. On
  5,616 new plays of the same recordings it retained 631 of 691,
  missed 60 and added 29. Both registered retention intervals cross
  90%. Each method found 19 of 936 short plays with long fades,
  20 between them.
- [Methods](publication/paper/methods.md) cover the hit selections,
  uncertainty, controls and version errors. Updated the guide, findings,
  questions and [engine comparison](publication/paper/engines.md).
  The later listening conclusion concerns selected examples. We kept
  all counts and the original scoring units. Check provenance separately
  before using any later judgements quantitatively.
- The [recipe](publication/unmixdb-window-test.md) keeps the original
  route and adds the extended offline repeat from 1101. We checked
  instructions against the source and recorded results. We ran no
  searches and opened no private evidence or listening records.
- Primary `work/s190` holds the local audit, logs and phone and desktop
  captures. No changes to the detector, baselines, stores or audio.
  The first independent review led to checks for signed differences
  and absolute blend counts, clearer baselines and a narrower claim
  for the selected stress test.
- The second review confirmed the interpretation and exhibits. Added
  checks on all four signed interval endpoints, specified the level
  matching before the fades and made the remaining listening analysis
  explicit. Both reviews used independent read-only Sol sessions at
  high effort. See the [audit](publication/paper/check.md#second-review-of-the-sixth-draft).
- Keep D1 and D21–22. Before release, check the actual distribution,
  source terms and reduced tables. The personal page awaits the author.
  Independent timings and versions in real mixes remain open.
- Integrated `f8748170` on `caa88b06`. Verified both reviews, the
  paired counts against saved aggregates, 1,168 numbers against source
  text, five Python tests, 96 rendered table rows, both plots and 12
  recipe blocks. Checked the site logs and narrow tables. The paper
  and website sources match the tested branch.

## Session 191

2026-12-26, `s191-refinement-gain` from local master `05f649bd`.
[Scope](brief-191.md), [commands](session-191-checklist.md),
[protocol](research/2026-12-26-refinement-protocol.md) and
[analysis](research/2026-12-26-refinement-gain.md).

- Before [1140](experiments/1140-refinement-gain.md), independent
  Sol high review prompted counting actual pair endpoints, measuring
  replay cost and context reuse and checking negative maxima before
  suppression. The public fixture suite passed. Three Rust probe tests
  and 68 scoped Python tests passed on the revised comparison.
- Registered `3ad52c20`. Both 1081 scores reproduced. All 117 historical
  controls and all 1,872 new paired plays with omissions passed replay.
  [1141](experiments/1141-refinement-results.md) meets the development
  criteria on the same recordings. Gain recovered ten mixed plays
  on five targets with no loss or wrong name. Most still failed.
- The fresh independent Sol high review confirmed the decision and
  the seven window and three hit shortfalls. Rescoring reproduced the
  summary byte for byte. Verified all seven tables and repeated the
  three probe tests and 68 scoped Python tests without skips.
- Keep primary work/s191/REGISTERED, run.log (EXIT=0), resources.log,
  build/probe.diff, run with all plans and traces, summary and
  verification logs local. The scratch build alone exposes the fits.
  No product, shared store, baseline, decision or release change.
- A separate assignment could apply the frozen test across offsets
  on independent related versions. Keep both validation halves closed
  and the staged regression requirements in force.
- Integrated `3ce7e8bc` on `f5dc008f`. Verified both reviews and the
  registered probe digest. Repeated three Rust and 68 Python tests.
  Rescoring all 1,872 saved plays reproduced the summary byte for
  byte. A separate recount confirmed the paired intervals and the
  seven window and three hit shortfalls. All seven tables matched.

## Session 193

2026-12-26, `s193-listening-audit` from local master `544b6d70`.
[Brief](brief-193.md), [checks and access incidents](session-193-checklist.md),
[analysis](research/2026-12-26-listening-audit.md).

- [1160](experiments/1160-listening-protocol.md) at `1f24f136` froze
  the retrospective checks. The first read-only review led to separate
  file and query additions, checks of the sample order, post-cut undos
  and earlier decisions, and bounds on changes in d2 events. The first
  run stopped on an attribute assignment in the producer text.
  [1161](experiments/1161-listening-reader.md) at `596be4b2` fixed
  that reader before opening the scores.
- [1162](experiments/1162-listening-results.md) verifies 87 answers.
  One omitted source in 0794, one in 0921 and four in 0941 had indexed
  copies. These counts overlap across studies. In 0921 the second
  search's two additions include a pending title credit. All four
  0941 readings remain untested. At the companion's own rules each
  engine has one title credit among the other false names.
- Preserve registered comparisons, labels, baselines, clusters, stores,
  product and publication decisions. No builds, audio or live evaluation.
  The private scratch holds the approval summary by pack and number,
  registration, argument map, input digests, comparisons and logs.
  Keep the two unsure answers open. Decide how to separate chance
  from evidence of a documented relation before applying any decisions.
  Obtain separate authorisation for the missing per-query evidence.
- Both independent reviews used the assigned Sol model at high effort.
  The second reproduced the aggregate counts. We removed a case locator
  and clarified the 0921 file comparison. All 18 synthetic tests and the
  byte comparison passed. The full suite was outside the assignment.
- Integrated `b36f0261` on `544b6d70`. Repeated all 18 tests, 31 link
  checks and the read-only replay. The audit and private answer list
  matched byte for byte. Both label files remain unchanged.
  [D23](decisions-queue.md#listening) records the open question.

## Session 194

2026-12-26, `s194-spectral-verification` from local master `c353e1e6`.
[Scope](brief-194.md), [checks](session-194-checklist.md),
[protocol](research/2026-12-26-spectral-protocol.md) and
[analysis](research/2026-12-26-spectral-results.md).

- Before [1170](experiments/1170-spectral-protocol.md) at `00c8d0e7`,
  independent Sol high review prompted reconstruction of joint misses,
  a partial-copy exposure requirement and native PCM checks. Public
  fixtures passed. The scratch core adds fit observations only.
- [1171](experiments/1171-spectral-reach.md) at `44aa962e` reproduced
  385 opportunities on the old 936 placements. Each retained detection
  agreed with native search. One development batch, 60 targets from 184
  with reuse checked against the earlier draws including 191.
- After all searches, [1172](experiments/1172-spectral-counter.md) at
  `04eca655` repaired a counter and added a full synthetic matrix.
  Scored the same blind results. Independent recount and byte replay
  passed. See primary work/s194 for REGISTERED, pinned digests, build,
  reach and pilot evidence, resource logs and verification scripts.
- [1173](experiments/1173-spectral-results.md) fails. The best primary
  score tied a complete synthetic copy on the same query. No additional
  clean plays against the required 12. The strict control gained one.
  Keep the negative result and stop. No selection, calibration or
  confirmation. Nearly all passage time was reused. No inference
  about actual relatives. Keep the gain study and product separate.
- A fresh independent Sol high review confirmed the stop. Counts
  refer to files. All 12 study tests passed again. Keep ACTIVE and
  check WORK-DONE against the branch before integration.
- Integrated `e38562b3` on `c353e1e6`. Verified both reviews, the
  registered probe and 30 trace digests. Both summaries and the
  pilot ledger reproduced byte for byte. Repeated the 12 tests
  and checked all 70 catalogue and rule combinations. The tie
  occurred on the same query with the original and the 15 s copy.

## Session 195

2026-12-26, `s195-gain-shared-passages` from local master `6a3bb645`.
[Scope](brief-195.md), [checks](session-195-checklist.md),
[protocol](research/2026-12-26-gain-passages.md) and
[results](research/2026-12-26-gain-passage-results.md).

- Before [1180](experiments/1180-gain-passages.md), independent
  Sol high review prompted input link checks, complete overlap
  comparisons and event-specific attribution. Public fixtures,
  three original probe tests and 14 study tests passed.
- Registered `da7bd3f0`. One run, all 5,280 exposures. Both native
  grids and the first-search recount matched. All historical L and
  B comparisons passed. No change to either calibration index's
  confident files under any rule. On the pilot the only new clean
  blend under B and L+S also led to a new co-report and substitution
  on the full copy. L gained nothing. [1181](experiments/1181-gain-passage-results.md)
  fails. Stop this replacement. No test on natural relatives.
- Keep primary work/s195/ACTIVE for audit, REGISTERED, pinned,
  run.log (EXIT=0), run.time, score.time, build195 probe and diff,
  run traces and frozen digests, result.json and verification scripts.
  Independent recount and byte replay passed. No product, shared
  store, decision, release or validation change.
- Final independent Sol high review confirmed the stop. Clarified
  which two challenges used partial copies. Repeated all study
  checks and byte replay after cleanup. Keep ACTIVE for integration.
- Integrated `960ba542` on `6a3bb645`. Verified both reviews, the
  pinned probe and all 78 trace digests. Repeated 14 study tests,
  three probe tests, 1,184 recount checks and the five table checks.
  The score matched byte for byte. All changed pilot decisions
  came from one query across different catalogues.

## Session 196

2026-12-26, `s196-research-revision` from local master `83658273`.
[Brief](brief-196.md), [checks and replay](session-196-checklist.md)
and [audit](publication/paper/check.md#10-session-196-tracklist-errors).

- At `630eadd2` the [sixth draft](publication/paper/draft.md) retains
  the paired comparison on fixed fits and both unresolved retention
  tests. The [note](publication/paper/shared-passages.md) separates
  source credit from clean answers, distinguishes partial and complete
  copies and reports why the two recovery proposals stopped. On 576
  partial cues the shifted rule gained 105 source credits and six clean
  answers on balance. Duration and shared length changed together.
- The [engine comparison](publication/paper/engines.md) and methods
  use 1162 to explain the original counts. Strongest candidates alone
  cannot establish corrected curves. No changes to scores, labels,
  decisions, detection, stores, distribution or release.
- The first independent Sol high review led to the sample procedure,
  separate counts for ambiguous assertions, stronger number checks
  and accessible table names and row headers. The second corrected
  the unit for intact excerpts and prompted checks on the gain replay.
  See the checklist for the two review transcript filtering incidents.
- The locked build and checks ran offline on Node 24.18.0. The six
  Python tests, five site unit tests and 23 site checks passed. Primary
  work/s196 holds dist, scripts, logs and captures. Run S/verify final
  from this checkout. Only the integrator releases ACTIVE.
- Keep D1 and D21–23 open where applicable. Independent evidence on
  real versions and short plays is still missing. Check the actual
  distribution and source terms separately before release.
- Integrated `a0212393` on `83658273`. Verified both reviews and the
  corrections. Repeated the stored build audit, number checks and six
  Python tests. Compared the note with 1151, 1162, 1173 and 1181 and
  checked both new tables at 320 px. See S/verification-master.log.

## Session 197

2026-12-26, `s197-shared-length` from local master `089a6d80`.
[Brief](brief-197.md), [checks and commands](session-197-checklist.md)
and [paired results](research/2026-12-26-shared-length.md).

- Before [1200](experiments/1200-shared-length.md), independent
  Sol high review prompted explicit swap counts, paired changes across
  rules, same-segment grid checks and restricted roots. Public fixtures
  and 14 synthetic tests passed. The first public fixtures briefly used
  the checkout's hard-coded work/tests before redirection to scratch.
- Registered `1560b79d`. One run with the unchanged release CLI.
  Both scores from 1150 and the repeated 18 s evidence matched.
  [1201](experiments/1201-shared-length-results.md) found 195 fewer
  affected queries under shifted with 12 copied seconds. Both rules
  identified A on all 288 queries. Placement matters at fixed length.
  The short copies do not establish a minimum or a field rate.
- Keep primary work/s197/ACTIVE for audit, REGISTERED, S/job.log,
  search.log, score.log (EXIT=0), timings, pinned, results.sha256,
  run and result.json. The scorer regenerates input digests from
  calibration and replays the saved reports. No private suite, set
  scan, product, baseline, shared store, validation or release change.
  Keep D1 and D7 open. Seek independent real passages separately.
- Final independent Sol high review confirmed the aggregates. Clarified
  the checkout for full reproduction. See the checklist for filtering
  and fixture-path caveats. Repeated the 14 tests, byte replay,
  independent recount and diagnostic checks after removing generated
  audio, scratch stores and build files. S/after-cleanup.log ended
  EXIT=0. Leave ACTIVE for integration.
- Integrated `8a74d769` on `089a6d80`. Verified both reviews and the
  registration. Rechecked query and reference digests across 192
  groups. The 14 tests, 14,756 recount checks, diagnostic summaries,
  tables and byte replay passed. See S/master-audit.log.

## Session 198

2026-12-26, `s198-cue-placement` from local master `d85e2332`.
[Brief](brief-198.md), [checks and commands](session-198-checklist.md)
and [paired results](research/2026-12-26-cue-placement.md).

- Before [1210](experiments/1210-cue-placement.md), independent
  Sol high review prompted cue-relative position checks, separate
  count comparisons and explicit treatment of grouped evidence.
  Public fixtures and 25 targeted tests passed.
- Registered `b886dd18`. The search completed once. The summary
  stopped on a missing shifted field in an original-grid report.
  [1211](experiments/1211-original-grid-reader.md) at `71f6ba44`
  fixed the reader. All 26 tests passed. Reused the frozen reports.
- [1212](experiments/1212-cue-placement-results.md) found both
  crossovers and nine shifted exceptions per arm to the prediction
  from the nominal interval. The first-grid and additional-grid
  counts agree with the reported decisions. No claim about hidden
  hits, field rates or minimum duration. Keep the product, D1, D7,
  the reserve, validation and release decisions unchanged.
- Keep primary work/s198/ACTIVE through integration, REGISTERED,
  job.log and score.log (EXIT=1), search.log and score2.log (EXIT=0),
  timings, pinned, results.sha256, run, result.json and local audits.
  No shared store or baseline changes. Independent real passages
  would require a separate assignment.
- Final independent Sol high review found no issues in the code,
  conclusions or 505 aggregate checks. The score reproduced byte for
  byte before and after cleanup. The 26 tests, independent recount
  and grid checks passed again. See S/after-cleanup.log. Leave ACTIVE
  for integration.
- Integrated `474e1c86` on `d85e2332`. Verified both reviews, registration,
  the default-grid reader correction and the original search digest.
  Repeated 26 tests, 60,192 recount checks, diagnostics and byte replay.
  Checked both paired transitions and the nominal exceptions by arm.
  See S/master-audit.log.

## Session 199

2026-12-26, `s199-boundary-hits` from local master `6a1660d7`.
[Brief](brief-199.md), [checks and commands](session-199-checklist.md)
and [analysis](research/2026-12-26-boundary-hits.md).

- Before [1220](experiments/1220-boundary-hits.md), independent
  Sol high review prompted per-window checks, additional-grid
  denominators and verification of registered helper bytes. The
  public fixtures and 36 targeted tests passed.
- Registered `b88ddf13`. One instrumented release run on group 6.
  [1221](experiments/1221-boundary-results.md) matched all 3,456
  reports. In all nine exceptions per index, two peaks in one
  frame supplied the four hits in [5,15) s. Excluding crossing
  hits on each fit cost a window and left at least 240 hits.
  The same two families account for both indexes.
- The failed 1212 prediction stands. Frame overlap cannot establish
  spectral origin. Use the measured geometry if illustrating this
  example. Keep the product, D1, D7, reserve, validation and release
  decisions unchanged. Independent real passages remain open.
- Keep primary work/s199/ACTIVE through integration, REGISTERED,
  run with all cli.log traces, src with probe.diff, result.json,
  digests, scripts and logs. No shared store or baseline changes.
- Final independent Sol high review confirmed the fixed-fit account.
  We clarified file-level shortage counts and added all changes
  among misses. The saved score matched all 14 table rows.
- After cleanup the 36 tests, byte replay, direct recount, geometry
  and table checks passed. See S/after-cleanup.log and the checklist.
  Leave ACTIVE for integration.
- Integrated `bbea59fa` on `6a1660d7`. Verified both reviews, registration,
  probe and report digests. Repeated the 36 tests, byte replay, direct
  hit recount, frame checks and all 14 table rows. Both indexes gave
  the same nine exceptions. See S/master-audit.log.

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
