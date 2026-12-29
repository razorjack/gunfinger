# Status

## Working state

**Priority.** About two thirds of the effort goes to sharing the research,
one third to the product. [libgunfinger](roadmap.md#libgunfinger) comes
first in product work. The CLI now uses the core through grouped plays
([ADR 0031](adr/0031-embedding-gunfinger.md)).
The [index prototype](research/2026-12-28-index-updates.md) matched
clean rebuilds on three synthetic queries. Rerun search and grouping
after edits. [Prepared searches](research/2026-12-29-prepared-cancellation.md)
now support cancellation and report worker start failures. The index
remains usable. Rust callers can [limit five search buffer families](research/2026-12-29-search-buffer-budget.md)
across all workers in one request. Other allocations remain outside
the budget. The CLI and existing Rust calls keep their defaults.
The public interface remains open. The interactive explanation
comes first on the [website](website.md). The
[seventh draft](publication/paper/draft.md),
[engine comparison](publication/paper/engines.md) and
[note on identifying a recording](publication/paper/which-record-played.md)
are drafts for the site alone.
The author still has to revise the personal draft and decide when to
publish. The author approved the 702 UnmixDB results with exact timings.
The [offline rehearsal](experiments/1502-package-map.md) verified both
window studies without Git. Map public revisions and check the actual
packages and reduced tables before release. Keep the original kit withheld.
The credited 20.88 s analysis input is approved. Keep the mix audio,
private evidence and keys local.
See [decisions 21 and 22](decisions-queue.md#publication).

**Product.** The ladder defaults to `--playback both` and one grid.
[First-pass search](experiments/1340-window-adoption.md) assigns
each pair to its anchor's window (`lines-chains-v3`).
Confidence requires at least 240 hits in at least three 10 s windows.
Possible starts at 60. The options
`--window-rule shifted` (one search, ADR 0028), `--playback gaps`
(ADR 0029, accepted despite older help) and `--under` (ADR 0025,
Proposed) are off. A shifted match can shorten a gap enough to skip a
key-locked play. Session 156 removed the second search and the product
values `two-windows` and `overlapping`. See [CLI](cli.md) and
[decisions 1–9](decisions-queue.md#open).

The default tracklist compares names within each visible entry
([ADR 0030](adr/0030-tracklist-names.md)). Grouping and omissions
still follow ADRs 0017 and 0019.

**Scoring snapshot.** Use the [staged protocol](evaluation.md#before-changing-detection).
The Linux baselines in 0971 are `listening-2026-12-15-linux` and
`listening-2026-12-15-linux-nas`. [Session 88](history/session-notes-70-161.md#session-88)
records the ladder revisions. The small store `work/peaks` held
265 files in the “262 tracks” protocol (`526a3b978eb3e411`).
The NAS store held 40,666 (`0bd3f0c23fabc698`).
The [December 15 update](history/status-2026-11-02-to-12-20.md#2026-12-15-the-listening-of-the-invariant-engines-unresolved-pairs)
increased the count from 284 to 286 clusters and replaced the baselines.
Verify provenance before use. The seven known NAS errors still fail
the sweep. [Decision 5](decisions-queue.md#decided) permits a checked
development comparison. Use the [frozen sweep check](evaluation.md#check-the-frozen-development-sweep)
before the five scans.

**Listening.** [December 17's 13 verdict and seven same-title lines](history/decisions-queue-161.md#decided) were
approved on December 20, including **no** same-title credit for Morning
Light and its bootleg. They are unapplied. The [pack 13 and 14 audit](research/2026-12-26-listening-audit.md)
found copies in omission trials. [Decision 23](decisions-queue.md#23-chance-matches-in-listening-decisions)
awaits implementation. New verdict lines, a cluster
rebuild and replacement baselines still need the author’s approval.
Keep the registered scores frozen. Further study requires a separate
assignment. The shared validation halves still wait for the user’s
two-window decision and one registered test of a frozen rule. No new live
sets have roles.

**Research.** The invariant engine is harness-only (ADR 0026).
Version 1 is its default. Research starts from quota 40 under A40 or
T3-36 without break pooling, opt-in. Use the original event stores
`work/invariant/peaks-262` and `peaks-nas` for that comparison.
Refined pooled points are a separate candidate (decision 17).
Before a fresh draw account for [session 153](history/session-notes-70-161.md#session-153)
including its own draws and ledger extension. Whether detection alone
counts as exposure remains open. The [version study](research/2026-12-29-version-opportunities.md)
stopped before testing a paired score. The documented leads cannot
fill the calibration panel.

## Index

Search dated headings for subjects and sessions, including decisions
between sessions. See [handoffs](session-notes.md) for builds and jobs.

- [October 5–23](history/status-2026-10-05-to-10-23.md) covers the original report through session 39.
- [October 23–31](history/status-2026-10-23-to-10-31.md) covers sessions 40–70, listening and decisions.
- [November 2 through December 20, through session 161](history/status-2026-11-02-to-12-20.md)
  includes the earlier listening index, store changes, the December 19 batch
  and decisions after it. Session 157 prepared pack 14 without a tracked handoff.
- <a name="2026-12-20-session-162-startup-and-recovery"></a>
  <a name="2026-12-21-session-163-knowledge-magazine-credits"></a>
  <a name="2026-12-21-session-167-evidence-for-a-particular-version"></a>
  <a name="2026-12-21-session-165-installation-and-the-first-tracklist"></a>
  <a name="2026-12-21-session-168-version-evidence-on-music"></a>
  <a name="2026-12-21-session-164-names-within-a-tracklist-entry"></a>
  <a name="2026-12-21-session-166-home-page"></a>
  <a name="2026-12-21-session-169-paired-public-rescues"></a>
  <a name="2026-12-21-session-170-public-reproduction"></a>
  <a name="2026-12-21-session-171-counting-the-same-hits"></a>
  <a name="2026-12-21-session-172-private-scoring-audit"></a>
  <a name="2026-12-21-session-173-window-placement-on-the-website"></a>
  <a name="2026-12-21-session-175-stereo-annotation"></a>
  <a name="2026-12-21-session-174-shared-passage-inventory"></a>
  <a name="2026-12-21-session-176-one-public-reproduction-command"></a>
  <a name="2026-12-22-session-177-previously-counted-hits"></a>
  <a name="2026-12-22-session-178-research-drafts"></a>
  <a name="2026-12-24-session-179-publication-audit"></a>
  <a name="2026-12-24-publication-decisions-after-the-audit"></a>
  <a name="2026-12-24-session-181-disk-space"></a>
  <a name="2026-12-24-session-180-repository-privacy-and-history"></a>
  <a name="2026-12-25-session-183-recording-credits"></a>
  <a name="2026-12-25-session-182-study-tables"></a>
  <a name="2026-12-25-publication-scope-after-sessions-182-and-183"></a>
  <a name="2026-12-25-session-185-stability-near-240"></a>
  <a name="2026-12-25-session-186-testing-with-public-inputs"></a>
  <a name="2026-12-25-session-184-window-placement-in-longer-blends"></a>
  <a name="2026-12-26-session-189-explaining-shifted-confidence"></a>
  <a name="2026-12-26-session-188-evidence-in-short-blends"></a>
  <a name="2026-12-26-session-187-auditing-the-window-studies"></a>
  <a name="2026-12-26-session-192-controlled-shared-passages"></a>
  <a name="2026-12-26-session-190-window-study-and-website"></a>
  <a name="2026-12-26-session-191-gain-at-refinement"></a>
  <a name="2026-12-26-session-193-historical-listening-audit"></a>
  <a name="2026-12-26-session-194-spectral-verification"></a>
  <a name="2026-12-26-session-195-gain-on-shared-passages"></a>
  <a name="2026-12-26-session-196-tracklist-errors-in-the-research-drafts"></a>
  <a name="2026-12-26-session-197-length-of-the-shared-passage"></a>
  <a name="2026-12-26-session-198-silence-before-a-cue"></a>
  <a name="2026-12-26-session-199-hits-at-the-copied-edge"></a>
  [December 20–26, sessions 162–199](history/status-162-199.md)
  includes decisions on December 24 and 25.

## 2026-12-26, session 200, moving silence before a cue

[Scope](brief-200.md) and [checks](session-200-checklist.md).
The [shared-passage note](publication/paper/shared-passages.md)
shows how moving the same cue later cleared 47 affected queries on
one side and added 53 on the other (1212). The [audit](publication/paper/check.md#11-session-200-moving-silence-before-a-cue)
checks both states and the 1221 replay. Both reviews and all 25 site
checks are complete. See the [handoff](session-notes.md#session-200)
for the retained build. Verify the distribution separately before
release. The default and release decisions stand.
Integrated `11e2f1e4` locally. The two measured states agree with
1212. Rechecked the article, fallbacks and all 1,288 number references.

## 2026-12-26, session 201, session archives

Moved sessions 162–199 and intervening decisions in recorded order.
See the [checks and word counts](session-201-checklist.md) and
[handoff](session-notes.md#session-201). Integrated `9c6a815d` after verification.

## 2026-12-26, session 202, translating a cue by one window

[Scope](brief-202.md) and [checks](session-202-checklist.md).
[1250](experiments/1250-period-translation.md) tests whether the start
of refinement accounts for changed counts in 1212. On 140 of 144
partial query pairs A lost hits but stayed confident. Restoring frame
phase on those fits recovered every winning hit. See [1251](experiments/1251-period-results.md),
[copies](experiments/1252-period-copies.md) and [timing](experiments/1253-period-timing.md).
Check first-pass assignment separately. No product or decision changes.
Integrated `5c9cb5e3` locally. Replayed all 6,912 report comparisons
and verified all 140 source hit losses and recoveries on fixed fits.

## 2026-12-26, session 203, confident names on short cues

[Scope](brief-203.md) and [checks](session-203-checklist.md).
Test a one-window delay on the 15 s synthetic calibration cues.
Check alignment with the reference separately on each side.
[1260](experiments/1260-short-timing.md) registers the paired study
and fit checks after review, public fixtures and 66 targeted tests.
Under shifted with A, [44 of 288 answers changed](experiments/1261-short-results.md)
at the original phase. [1262](experiments/1262-short-fits.md) rejects
majority recovery. Of 40 source changes, 28 lacked a chain at one end.
[1263](experiments/1263-short-phase.md) separates alignment effects.
Both reviews and the post-cleanup replay passed. Check the first-pass
window assignment separately. No changes to detection or defaults.
Integrated `8d66f5d4` locally. Checked all 17,280 reports
and the 10 recoveries on fixed fits. Trace the missing chains next.

## 2026-12-26, session 204, discovery of short plays

[Scope](brief-204.md) and [checks](session-204-checklist.md).
Trace the missing chains in 1262 through line selection and linking.
[1270](experiments/1270-chain-discovery.md) registers the paired
analysis after independent review and 77 targeted tests. One public
fixture failed to launch a temporary decoder and passed in isolation.
The unchanged public suite passed on repeat.
The archived score matched byte for byte. On 28 original and 39
half-hop shifted changes, [distinct selection](experiments/1271-chain-results.md)
removed all usable links at one placement. [Exchanging four rungs](experiments/1273-chain-exchange.md)
reversed chain presence on 61 of 67. No changed report or product rule.
Both reviews and the post-cleanup replay passed. Check first-pass
window assignment separately.
Integrated `589277c4` locally. Verified the link losses and both
directions of the exchange. No altered chain entered a report.

## 2026-12-26, session 205, search timing on the website

[Scope](brief-205.md) and [checks](session-205-checklist.md).
The [draft](publication/paper/search-timing.md) distinguishes a fresh
search from a recount. Its example illustrates why the strongest lines
can fail to link (1272). After review we clarified the padding control,
line exchange and frame alignment. Checked 1,337 number references
against written sources and arithmetic. All 26 site checks passed.
Both reviews and the [retained build checks](session-205-checklist.md#final-review-and-cleanup)
are complete. See the [handoff](session-notes.md#session-205) before
integration. Check the planned distribution separately before release.
Integrated `e2f07d3c` locally. Rechecked the article, example and
retained draft site. Publication still awaits the author.

## 2026-12-26, listening decision after session 205

The author approved [decision 23](decisions-queue.md#23-chance-matches-in-listening-decisions).
A chance match rules out a duplicate join without establishing a
relationship for evaluation. Both answers remain in the listening log.
No verdicts, clusters or scores changed.

## 2026-12-26, session 206, compatible speeds on short cues

[Scope](brief-206.md) and [checks](session-206-checklist.md).
Test whether retaining a legal link can recover clean answers without
naming new unplayed files on the reused synthetic cues from 1260.
[1280](experiments/1280-compatible-speeds.md) registers the comparison
after independent review, six release fixtures and 88 targeted tests.
One public locking fixture failed, passed alone and passed again in
the unchanged public suite.
The archived 1260 score matched byte for byte. All 11,520 fresh baseline
reports and traces reproduced the unchanged searches.
[1281](experiments/1281-compatible-results.md) found 44 more clean
answers net in the primary comparison. [1282](experiments/1282-compatible-errors.md)
rejects the rule for seven newly affected queries, also on omission.
[1283](experiments/1283-compatible-chains.md) and [1284](experiments/1284-compatible-timing.md)
trace the recoveries. Stop the candidate. No product changes.
Both reviews, the public repeat and post-cleanup replay passed.
See the [handoff](session-notes.md#session-206) for retained evidence.
Integrated `9f6523b5` locally. The replay confirmed all seven new
wrong names on the same queries with and without the source.

## 2026-12-26, session 207, crossing frames on short cues

[Scope](brief-207.md) and [checks](session-207-checklist.md).
[1290](experiments/1290-splice-evidence.md) tests the four-hit pattern
from 1221 against the new errors and correct recoveries in 1280.
Independent review and 32 offline fixtures passed before registration.
The archived score matched byte for byte. All seven new errors needed
a crossing frame. None repeated the [four-hit pattern](experiments/1291-splice-results.md).
[1292](experiments/1292-splice-comparisons.md) checks both commands and
phases. Exclusion [left older errors](experiments/1293-splice-survivors.md)
and [lost correct names](experiments/1294-splice-source.md). Stop the
candidate. No detector, decision or baseline change.
Both reviews, the byte-identical replay and the [handoff](session-notes.md#session-207)
are complete.
Integrated `f328fc4b` locally. Rechecked the support in each window
against all 1,872 passing segment observations. The boundary positions
were known from the synthetic design.

## 2026-12-26, session 208, distinct anchor frames

[Scope](brief-208.md) and [checks](session-208-checklist.md).
Test a two-frame minimum on fixed fits from controlled music blends.
Keep the retrospective synthetic diagnostic separate.
[1300](experiments/1300-frame-support.md) registers both selections
and the scoring matrix after independent method review, public
fixtures, six release tests and 79 targeted Python tests.
The earlier scores reproduced. The [archive check](experiments/1301-frame-input.md)
stopped before the first search because the assigned ZIPs are links.
Verify their pinned bytes through the three assigned names.
Both music runs finished. [1302](experiments/1302-frame-command.md)
corrects the Python module path before scoring the frozen evidence.
[1303](experiments/1303-frame-music.md) rejects the filter alone
and with compatible pairs. Shifted gained eight clean music answers
with both changes but lost seven. [1304](experiments/1304-frame-windows.md)
traces the lost windows. [1305](experiments/1305-frame-copies.md)
found no change on the challenge. Three new synthetic errors
[remained at +64](experiments/1307-frame-errors.md). Keep the
product and baselines unchanged.
Both reviews and the post-cleanup replay passed. See the
[handoff](session-notes.md#session-208) for retained evidence.
Integrated `0e6a6b3a` locally. The score and loss audit reproduced
byte for byte. All 13 frame tests passed. Keep the current rule.

## 2026-12-26, session 209, assigning pairs to windows

[Scope](brief-209.md) and [checks](session-209-checklist.md).
Trace first-pass assignment through confidence on the earlier synthetic
cues and controlled music. Keep the product unchanged.
[1310](experiments/1310-anchor-windows.md) registers the comparison
after independent method review, public checks, six release fixtures
and 80 targeted Python tests. Verify the archived results before search.
The archived scores reproduced. The [six flags](experiments/1311-anchor-order.md)
came from three cues in one family. Both placements had the same errors.
Direct assignment [restored none](experiments/1312-anchor-cues.md)
of 1271's missing source chains. It changed [selected chains](experiments/1315-anchor-music.md)
on 207 of 5,616 blends and [event times](experiments/1316-anchor-intervals.md)
by up to 1.86 s. No confident file or credit changed on either command.
Consider a separate correction and regression study.
Both reviews, the final retest and byte-identical scoring replay are
complete. See the [handoff](session-notes.md#session-209) for evidence.
Integrated `7ea784d4` locally. Scoring reproduced byte for byte.
A separate count confirmed the same confident files in all 19,392
paired searches and the largest default endpoint change of 1.86 s.

## 2026-12-26, session 210, first-pass window assignment

[Scope](brief-210.md) and [checks](session-210-checklist.md).
The parent reproduced all six small reports apart from timing.
[1320](experiments/1320-anchor-start.md) confirms the seven NAS sweep
errors. Stop NAS scans. After independent method review,
63 release search tests and the full suite passed with five optional
Python skips. [1321](experiments/1321-anchor-correction.md) registers
the patch.
The [small comparison](experiments/1322-anchor-small.md) changed
evidence in five reports without changing a confident file. Strict
regression exited 1. The [candidate NAS sweep](experiments/1323-anchor-nas.md)
kept the same seven errors. No NAS scans. Both reviews, the recount
and patch checks are complete. The [handoff](session-notes.md#session-210)
retains the patch outside Git. Resolve decision 5 before further scans
at this scale.
Integrated the evidence at `158c93bf` locally. Reapplied the saved
patch in scratch and confirmed all 63 release search tests. The
correction remains outside the product.

## 2026-12-26, regression decision after session 210

Keep the 240-hit threshold and count all seven NAS errors.
[Decision 5](decisions-queue.md#decided) permits completing the
development comparison after verifying the known failures against
the frozen inputs. Stop on any new error. Session 211 will check
the saved correction on both scales. No change to detection or scores.

## 2026-12-26, session 211, known errors in development regression

[Scope](brief-211.md) and [checks](session-211-checklist.md).
[1330](experiments/1330-development-regression.md) registers the
two-scale comparison. [1331](experiments/1331-development-parent.md)
reproduced both Linux baselines apart from timing. The saved 1321
correction changed five [small reports](experiments/1332-development-small.md)
and all six [NAS reports](experiments/1334-development-scans.md).
All four candidate strict comparisons exited 1. No confident file or
credit changed. Both NAS sweeps [failed on the same seven errors](experiments/1333-development-nas.md).
Keep the correction outside the product pending the user's decision.
Both independent reviews, release tests, full suite with five optional
skips and post-cleanup replay are complete. The [handoff](session-notes.md#session-211)
records the final check and retained evidence.
Integrated `2f46199b` locally. Replayed all four sweep audits.
Of 207 confident detections across the ten paired scans, 19 changed
only in speed. No play span changed. The detector remains unchanged.

## 2026-12-26, session 212, adopting first-pass window assignment

The author approved the [correction](experiments/1321-anchor-correction.md)
after the [two-scale comparison](experiments/1334-development-scans.md).
Both parent strict comparisons reproduced. See [scope](brief-212.md)
and [checks](session-212-checklist.md).
[Adopted the exact patch](experiments/1340-window-adoption.md).
The checker recognises the corrected parent at each scale. Strict
differences from the original reports and the seven NAS errors
remain visible. No baseline, index or confidence changes.

## 2026-12-27, session 213, repeating the window studies

[Scope](brief-213.md) and [checks](session-213-checklist.md).
Repeat the public control and extension after 1340. Separate exact
file comparisons from changes in search evidence and credited plays.
[1350](experiments/1350-window-repeat.md) registers the paired checks
after method review and 89 synthetic tests.
The [historical run](experiments/1351-window-control.md) stopped
at paired margins. The recount lost one play net on the control.
Continue the registered diagnostic route separately.
The [diagnostic replay](experiments/1352-window-witness.md) also
found one more strict success. The interval still includes half.
The [diagnostic extension](experiments/1353-window-extension.md)
kept all three main decisions. One strict success was lost. Test
the versioned checks on both records and a fresh offline run.
The [fresh offline command](experiments/1354-window-verification.md)
and public fixtures passed. Both historical and corrected checks
reproduced from saved evidence. The [comparison](research/2026-12-27-window-repeat.md)
records the changed hit selections and intervals.
Both reviews, 96 targeted tests and the post-cleanup replay passed.
See the [handoff](session-notes.md#session-213) for paired evidence.
Check stability before updating the articles.
Integrated `2a3ae2d3` locally. The paired files reproduced byte for
byte. A separate count confirmed the one lost control recount and
unchanged extension credits under all three principal rules.

## 2026-12-27, session 214, moving the same blend five seconds

[Scope](brief-214.md) and [checks](session-214-checklist.md).
[1360](experiments/1360-placement-stability.md) registers a retrospective
comparison of the two extension starts after independent method review,
public fixtures and 108 targeted tests. The pinned evidence replayed
byte for byte. [1361](experiments/1361-placement-results.md) found
690 changes under Default, 71 with Search and 128 with Recount on
2,808 blends. The [paired analysis](research/2026-12-27-placement-stability.md)
separates completed pairs from newly reached blends. The earlier
retention test remains unresolved.
Both reviews, the independent counts and the byte-identical repeat
passed. See the [handoff](session-notes.md#session-214) for the
retained evidence and figure counts for the next draft.
Integrated `c90c25df` locally. Replayed both versions and confirmed
every transition independently. Of 660 extra recount credits, 611
completed a pair and 49 reached a previously missed blend.

## 2026-12-27, session 215, support within a window

[Scope](brief-215.md) and [checks](session-215-checklist.md).
[1370](experiments/1370-window-diversity.md) registers the historical
v2 comparison after method review, public fixtures, six release tests
and 106 targeted tests. Check the synthetic replay and music vectors
before interpreting diversity.
The synthetic replay and all 3,070 music captures matched. A
[reporting collision](experiments/1371-diversity-count.md) hid the
number of comparisons. Repeat the independent check after repair.
The corrected count and independent replay agreed. The
[synthetic first windows](experiments/1372-diversity-errors.md)
had no controls at equal hit counts. Of the 660 extra historical
[music credits](experiments/1373-diversity-music.md), three used
a single frame in a decisive window. Keep the 1080 result unresolved.
The final review prompted [separate comparison rows and stronger
observer checks](experiments/1374-diversity-verification.md).
The regenerated probe matched all 46 files. Check the comparison
table against the retained calls.
Both reviews and the post-cleanup replay passed. All 16
[comparison rows](research/2026-12-27-first-windows.csv) agreed
with the retained calls. See the [handoff](session-notes.md#session-215)
for the evidence to use in the drafts.
Integrated `c2ed30bd` locally. Both figure tables and both score
files reproduced byte for byte. The two-frame check still loses
correct music calls and leaves three new synthetic errors at +64.

## 2026-12-27, session 216, interruptions and engine rankings

[Scope](brief-216.md) and [checks](session-216-checklist.md).
Check how the mix of conditions affects recall at the fixed 0803
settings. Keep the original calibration and risk qualifications.
The public copied-store fixture failed with a scratch path containing
`..`. Repeat it with the canonical path. All 11 invented tests passed.
The canonical path worked in isolation and across the public suite.
[1380](experiments/1380-engine-weights.md) registers the mixtures
after independent method review and 13 synthetic tests.
[1381](experiments/1381-engine-results.md) reproduces the article's
reversal. At B4 joint, the gap crosses zero at 3.65% interruptions
with the original proportions inside each group. Check the figure
data and the limits on interpreting this weight.
Both independent reviews and the post-cleanup replay passed. The
portable audit checks family coverage as well as both tables. See
the [handoff](session-notes.md#session-216) for the next draft.
Integrated `90eb8052` locally. Both figure tables reproduced byte for
byte. The paired counts confirm the crossover at 67/1835 under
the historical B4 joint settings.

## 2026-12-27, embedding the matcher

The author approved [decision 24](decisions-queue.md#24-embedding-gunfinger).
After the article revision, session 218 will test the proposed Rust
interface with a small client. The first research application will ask
whether new files identify previously missed passages in old mixes.

## 2026-12-27, session 217, revising the research articles

[Scope](brief-217.md) and [checks](session-217-checklist.md).
The first review checked the plan against the aggregate results.
Preserve the historical endpoints and distinguish the corrected repeat.
The [seventh draft](publication/paper/draft.md) now reports both
starts and double misses. The [timing](publication/paper/search-timing.md)
and [engine](publication/paper/engines.md) figures separate the example
from measured outcomes and show how the chosen weights affect recall.
See the [audit](publication/paper/check.md#13-session-217-two-comparisons).
Both reviews are complete. The research listing now distinguishes
fixed thresholds from checking error rates. All 1,502 number checks
and 27 site checks passed again. See the [handoff](session-notes.md#session-217)
for the retained build and captures. Verify the proposed distribution
separately before release.
Integrated `7c435d9a` locally. Rechecked the paired totals, the
crossover, both figures in the retained site and the draft markers.
The release bundle still needs separate verification.

## 2026-12-27, session 218, embedding the matcher

[Scope](brief-218.md) and [checks](session-218-checklist.md).
[1400](experiments/1400-library-client.md) registers an independent
Rust client comparison after method review, three tests and offline
release builds. Check grouped plays against the CLI on generated noise.
[1401](experiments/1401-library-results.md) found identical grouped
plays in all ten pairs and the repeat. Single pass changed the evidence.
Review [proposed ADR 0031](adr/0031-embedding-gunfinger.md).
The [design](research/2026-12-27-libgunfinger.md) keeps app-facing
resource controls separate from the first extraction. The gap cases
cannot distinguish turntable alone. Portable checks passed.
All three reviews and the [post-cleanup replay](session-notes.md#session-218)
are complete. Check the confident-first gap join in the next fixtures.
No product change.
Integrated `3f9f6cbf` locally. Rechecked both sets of saved reports
and confirmed that the gap and turntable plays coincide on the positive.
ADR 0031 remains proposed.

## 2026-12-27, shared identification in the Rust core

The author accepted [ADR 0031](adr/0031-embedding-gunfinger.md)
under [decision 24](decisions-queue.md#24-embedding-gunfinger).
Start with direct tests of the existing CLI. Keep the public interface
open until the ID watcher study clarifies how an app will use the index.

## 2026-12-27, session 222, checking paired starts from one run

[Scope](brief-222.md) and [checks](session-222-checklist.md).
Check Table 3 and the extra Recount credits from each extended run
separately. The retained inventory and 63 focused tests passed.
After method review and 65 tests, [1440](experiments/1440-paired-check.md)
registers the reader command and the separate retained-file checks.
[1441](experiments/1441-paired-results.md) reproduced every transition
on each saved run. Both wrong matcher selections failed as expected.
The [recipe](publication/unmixdb-window-test.md#check-paired-starts-from-one-run)
now separates the reader check from the two-run comparison.
All 1,506 number references and eight paper tests passed.
Both reviews, 66 focused tests and the final replay passed. See the
[handoff](session-notes.md#session-222) for the retained checks.
Verify the rendered site and proposed distribution before release.
Integrated `60325f1a` locally. Replayed both versions separately.
Each reproduced the table and rejected the other matcher selection.

## 2026-12-27, session 219, testing the CLI before extraction

[Scope](brief-219.md) and [checks](session-219-checklist.md).
Compare the unchanged release CLI on synthetic inputs. Check searched
intervals and suppression separately in the core.
[1410](experiments/1410-cli-parity.md) registers the comparison
after independent method review, release builds and 11 checker tests.
[1411](experiments/1411-cli-results.md) passed 19 command pairs
and the fresh repeat. Gap search recovered a key-locked passage
missed by turntable and skipped it under coverage. Compare the
extraction with the parent and test the join before grouping.
Both reviews are complete. All 13 checker tests passed and the stricter
replay reproduced both runs. See the [handoff](session-notes.md#session-219).
Integrated `845e9be8` locally. Both captures replayed and the checker
rejected all three deliberate changes. The extracted operation and
its comparison with the parent remain ahead.

## 2026-12-27, session 220, shared identification

[Scope](brief-220.md) and [checks](session-220-checklist.md).
[1420](experiments/1420-shared-identification.md) registered the
comparison after independent method review. The [parent pairs](experiments/1421-parent-cli.md)
passed twice. The [sweeps](experiments/1422-parent-sweeps.md) and
[scans](experiments/1423-parent-scans.md) reproduced the adopted
correction before extraction. The CLI now uses the core through grouped
plays. All [19 CLI pairs and 17 Rust comparisons](experiments/1424-shared-cli.md)
matched. The full suite passed with five optional Python skips.
The [candidate reports](experiments/1425-shared-regression.md) matched
the fresh parent at both scales apart from scan wall time. Both builds
still differ from December 15 on five small and six NAS reports.
Both NAS sweeps failed on the same seven errors.
Both reviews and the [post-cleanup replay](session-notes.md#session-220)
are complete. Study the watcher before choosing how to reuse an index.
Integrated `c1bd29e7` locally. Verified the tested Rust patch and
replayed the CLI checks and regression comparisons. The public
interface remains open.

## 2026-12-27, session 223, local research packages

[Scope](brief-223.md) and [checks](session-223-checklist.md).
After method review, [1450](experiments/1450-window-packages.md)
registered the versioned checks. The [current](experiments/1451-package-current.md)
and [historical v2](experiments/1452-package-history.md) packages
reproduced both studies end to end on the same recordings. Historical
v3 built and replayed the saved statistics. All four fresh and saved
outputs reproduced Table 3. The [recipe](publication/unmixdb-window-test.md#run-from-a-local-source-package)
separates the source revision from the local fixture commit.
Both reviews, public fixtures, 1,506 number checks, the offline draft
build and post-cleanup replay passed. See the [handoff](session-notes.md#session-223)
before mapping the revisions and testing an eventual public distribution.
Integrated `b7ceef1c` locally. Rechecked all three packages, both
fresh results, the wrong-matcher controls and the draft links.

## 2026-12-27, session 221, checking old mixes after additions

[Scope](brief-221.md) and [checks](session-221-checklist.md).
Compare whole mixes with gaps on fresh synthetic inputs. Check the
effect of the library on candidate selection before deciding how an
app could reuse an index.
[1430](experiments/1430-id-watcher.md) registers eleven updates
per family after independent method review and 16 fixture tests.
Check the full skip list separately from retaining old detections.
[1431](experiments/1431-watcher-results.md) found 26 correct additions
on whole mixes and 14 on gaps, even with padding. The unplayed version
was named in eight updates.
[1432](experiments/1432-watcher-index.md) reproduced every new
detection with the full skip list. Keeping old evidence split six
copy groups. Both runs matched byte for byte.
Both independent reviews are complete. All 19 fixture tests and the
post-cleanup replay passed. See the [handoff](session-notes.md#session-221)
before testing incremental index updates against a clean rebuild.
Integrated `7cc735c4` locally. Replayed the score and tables and
checked the groups independently. Keep the whole-mix rebuild as
the reference for index updates.

## 2026-12-27, session 224, checking the window paper

[Scope](brief-224.md) and [checks](session-224-checklist.md).
After method review, [1460](experiments/1460-article-check.md)
registered separate replays and a comparison by play. We fixed
[interval formatting](experiments/1461-interval-format.md) and kept
[failed bands](experiments/1462-missing-bands.md) on the lost credit.
[1463](experiments/1463-article-results.md) confirms the control loss
and unchanged extension credits. Both retention intervals cross 90%.
Both reviews and the [final replay](session-224-checklist.md#final-review-and-retention)
are complete. The recipe separates allowing losses from observing them.
Verify the source mapping and proposed distribution before release.
Integrated `f6bc0735` locally. The independent replay confirmed one
lost Recount credit in the control. The three methods kept the same
extension credits play by play despite 201 changed first-search lists.

## 2026-12-27, session 227, checking the engine comparison

[Scope](brief-227.md) and [checks](session-227-checklist.md).
Separate the published counts from calculations on the historical
aggregate. Review the method before the comparison.
After method review and seven invented tests,
[1480](experiments/1480-engine-check.md) registers the historical
checks. Repeat the published weighting calculations separately.
The [first comparison](experiments/1481-engine-curves.md) stopped on
a missing union column. After repair both engine CSVs reproduced byte
for byte. Check the revised explanation and rendered table cells.
[1482](experiments/1482-engine-results.md) confirms all four joint
rows on the saved aggregate. The [reader check](publication/paper/check.md#17-checking-the-engine-comparison)
distinguishes the first two tables’ arithmetic from that comparison.
The offline build and static audit passed. Review the final draft.
Both reviews and the [post-cleanup check](session-227-checklist.md#final-review-and-retention)
are complete. See the [handoff](session-notes.md#session-227) before
checking a proposed distribution.
Integrated `ee886193` locally. Both CSVs reproduced byte for byte.
An independent count confirmed the pair lead of 210 on all 2,200
queries and the triplet lead of 28 after excluding interruptions.

## 2026-12-27, session 225, old evidence after additions

[Scope](brief-225.md) and [checks](session-225-checklist.md).
Exchange first-pass scan decisions in both directions on the
synthetic watcher updates. Check old files and copies separately.
[1470](experiments/1470-old-evidence.md) registers the paired study
after independent method review and 32 scoped tests.
[1471](experiments/1471-watcher-replay.md) reproduced the original
capture and score byte for byte. Check the policy exchanges next.
[1472](experiments/1472-scan-exchange.md) reproduced all 30 old
changes in both directions. Check the repeat and the separate fixtures.
The [fresh checks](experiments/1473-retaining-evidence.md) retained
one positive and one absence on a constructed update. All historical
old files were marked. Both captures and scores repeated exactly.
Both reviews and [the acceptance checks](experiments/1474-replay-acceptance.md)
are complete. The [study](research/2026-12-27-old-evidence.md)
sets out the next comparison against a clean rebuild.
All 34 scoped tests passed and the [retained replay](session-225-checklist.md#final-review)
matched. No product changes.
Integrated `f0913839` locally on December 28. The replay matched
both scores. A separate count confirmed that using stale detections
split all six old and new copy pairs. All six pairs of additions held.

## 2026-12-28, session 229, differences inside a shared passage

[Scope](brief-229.md) and [checks](session-229-checklist.md).
Compare the seven known errors on one pair with one-record traces
and controlled differences. Review the method before measurement.
After independent review and seven release tests,
[1510](experiments/1510-version-layers.md) registers the comparison.
Check agreement and selective differences within the fitted span.
[The one-record traces](experiments/1511-version-trace.md) pass at all
seven speeds with at most one hit difference from the saved errors.
[Selective excess](experiments/1512-version-differences.md) changes
direction within the passage. [Controls](experiments/1513-version-controls.md)
and [later audio](experiments/1514-version-context.md) limit attribution.
Review the [study](research/2026-12-28-version-layers.md) and repeat.
After final review [1515](experiments/1515-version-seconds.md) gives
agreement beside anchored differences for each second. Correct the
outside comparison for a failed projection before repeating the run.
[1516](experiments/1516-version-projection.md) keeps outside blocks
independent of query projection. Eight release fixtures passed.
Compare the revised build against the registered results.
Both reviews and the [final repeat](session-229-checklist.md#completion)
passed after correcting the scratch link check. All measurements
reproduced byte for byte. See the [handoff](session-notes.md#session-229).
Keep the seven errors. Any independent test needs new authorisation.
Integrated `5669806a` locally. A separate count confirmed that the
direction of the difference reversed in the final ten seconds at all
seven speeds. The largest later difference lay outside every query.

## 2026-12-28, session 226, updating an index

[Scope](brief-226.md) and [checks](session-226-checklist.md).
Compare incremental updates with clean rebuilds on generated inputs.
Check every posting and rerun the whole query after each edit.
The [standalone client](research/index-updates/README.md) compacts
and merges packed postings in a disposable copy. All 44 scoped tests
passed. Review the method and implementation before registration.
After independent review, [1490](experiments/1490-index-updates.md)
registers the comparison including query-level checks of the long
list. All 45 scoped tests passed. Run both captures and the fault.
The first run matched the clean search at all 18 states. A one-step
change to a weak source endpoint failed the ordered comparison.
Check repeatability and account for the surviving postings.
The [comparison](experiments/1491-index-parity.md) repeated exactly.
Reusing postings still required [moving most of them](experiments/1492-index-work.md).
Review the evidence and replay before integration.
The final review requested pinned Python tests and a reproducible
count by field. The [recipe](research/index-updates/README.md#replay)
now includes both. Recheck from a clean build.
Both independent reviews and the [clean replay](experiments/1493-index-replay.md)
are complete. All 47 tests passed. See the [handoff](session-notes.md#session-226)
before testing cancellation and resource limits.
Integrated `20113347` locally. Of 171 checks on retained files, 34
had detections after the edit. The independent count confirmed that
23 of those 34 changed evidence. No grade changed. Keep the prototype
in research.

## 2026-12-28, session 228, rehearsing the research distribution

[Scope](brief-228.md) and [checks](session-228-checklist.md).
Test source selection and both reader routes in local exports without Git.
Keep the public revision mapping open.
After independent review and 88 fixture tests,
[1500](experiments/1500-research-packages.md) registers the local
packages and comparisons. Check the original runner first.
[1501](experiments/1501-reader-sources.md) removes internal article
notes from the reader export. Repeat the checks with the new manifest.
[1502](experiments/1502-package-map.md) records the verified source
mapping. Both engine CSVs and the draft site checks passed. Verify
the two window repeats against the historical pins.
The [original runner](experiments/1503-original-package.md) and
reader checks passed on fresh outputs. The extension test remains
unresolved. Check individual credits against the corrected run.
The first corrected repeat [stopped during control scoring](experiments/1504-interrupted-control.md).
Keep the incomplete attempt separate. Check the entire fresh command
against the same pins.
The [corrected repeat](experiments/1505-corrected-package.md) and
paired comparison passed. Recount lost one control credit. All three
principal methods kept the same extension credits by play. Review
the packages and repeat the independent checks.
Both reviews and the [post-cleanup replay](session-228-checklist.md#final-review)
are complete. See the [handoff](session-notes.md#session-228).
Map public revisions and verify the actual distribution before release.
Integrated `f454313e` locally. The integration replay verified both
104-file inventories, the paper checks, the engine tables and all
four wrong-matcher rejections. An independent count confirmed one
lost control credit and unchanged extension totals. No release.

## 2026-12-29, session 232, shared resources for identification

[Scope](brief-232.md) and [checks](session-232-checklist.md).
Study progress, cancellation and shared allowances in an isolated
Rust client. Compare with clean builds and the unchanged search on
generated signals. Review the method before registration.
After independent review and seven scoped tests, [1540](experiments/1540-library-resources.md)
registers eight states with both worker budgets and interruptions
through publication. Run both captures and check the weak clock fault.
The first capture matched all eight clean states at one and three
workers. The altered weak source end failed comparison as required.
Check the repeat and recount the work in flight.
The [repeat](experiments/1541-resource-parity.md) reproduced every
answer. [1542](experiments/1542-resource-drain.md) verified cancellation
at 18 points and three computing roles under contention. Review the
[limits](research/2026-12-29-library-resources.md) before final replay.
The final review found gaps in slot lifetime and peak accounting.
[1543](experiments/1543-resource-lifetime.md) tests admission,
coordinator resumption and cancelled result disposal. Repeat the
registered checks with the revised client.
Both independent reviews and the [clean replay](experiments/1543-resource-lifetime.md)
are complete. All ten tests passed and the captures reproduced.
See the [handoff](session-notes.md#session-232) before a separately
authorized change to the internal worker loop.
Integrated `050a3c65` locally. A fifth capture matched all four earlier
runs, including the weak detection check. All 18 cancellation checks
passed again. The memory limit applies to reservations.

## 2026-12-29, session 230, opportunities to compare versions

[Scope](brief-230.md) and [checks](session-230-checklist.md).
Check the supply of independent families and measure ordinary second-file
nomination separately on the exposed development panel.
After independent review, two release builds, the generated omission
check and 15 tests passed. [1520](experiments/1520-version-opportunities.md)
registers both questions. Check the historical ceilings and replay the
development searches before interpreting coverage.
[1521](experiments/1521-transfer-capacity.md) leaves ten documented
leads and at most three with linked files that might supply transfers.
Stop the prospective route. Check the retrospective comparison separately.
The [capture](experiments/1522-nomination-replay.md) preserved all
462 ordered results. Of 18 version directions, [nine](experiments/1523-directed-nominations.md)
supplied both nominations with the pair and two with all files.
[Omissions](experiments/1524-omissions-and-blends.md) still returned
other nominees. Review the [study](research/2026-12-29-version-opportunities.md)
and replay the checks.
The final review found a [one-sample boundary case](experiments/1525-sample-intercept.md).
With the observer reporting offsets in samples, 17 tests passed.
Repeat the trace and check each displacement against the intended file.
Both independent reviews and the [post-cleanup replay](session-230-checklist.md#final-review)
are complete. No crop changed. All six displacements matched the
independent count. See the [handoff](session-notes.md#session-230).
Do not proceed to 231. The seven errors and validation restrictions stand.
Integrated `d6d217f2` locally. The integration replay verified the
inventory, both nomination counts and all six losses on hits.

## 2026-12-29, session 234, identifying a version

[Scope](brief-234.md) and [checks](session-234-checklist.md).
After method review, [1560](experiments/1560-version-article.md)
registers the article checks. Distinguish evidence for a passage from
identifying the recording. Check both playbacks on the same pair.
The [draft](publication/paper/which-record-played.md) shows identical
samples from two different plays. The initial arithmetic and static site
checks passed after correcting a stale recipe link assertion.
Review the counts and repeat the offline checks.
Both independent reviews and the [clean replay](experiments/1561-version-article-checks.md)
are complete. The builds matched byte for byte. See the
[handoff](session-notes.md#session-234) for remaining layout checks.
Publication still awaits the author.
Integrated `74ce735d` locally. The independent offline build reproduced
all 148 files. Both links to the article mark it as a draft.

## 2026-12-29, session 233, stopping prepared identification

[Scope](brief-233.md) and [checks](session-233-checklist.md).
After method review, [1550](experiments/1550-prepared-cancellation.md)
registered the [parent client](experiments/1551-parent-client.md) and
[both parent stages](experiments/1552-parent-comparison.md).
[Prepared identification](research/2026-12-29-prepared-cancellation.md)
now returns cancellation or a worker-start error after joining.
[Shutdown tests](experiments/1553-prepared-stop.md) passed.
[Direct checks](experiments/1554-prepared-parity.md) and all twelve
[development reports](experiments/1555-prepared-regression.md)
matched the parent. Both builds still differ from December 15 on
five small and six NAS reports. Both NAS sweeps failed on the same
seven errors. The full suite passed with five optional Python skips.
Both independent reviews and the [post-cleanup replay](session-233-checklist.md#final-review)
are complete. See the [handoff](session-notes.md#session-233).
Check temporary capacity before promising a memory bound.
Integrated `9f697cd5` locally. The replay confirmed all twelve reports
against the corrected parent and all four sweep audits. No baseline changed.

## 2026-12-29, session 235, temporary memory in prepared identification

[Scope](brief-235.md) and [checks](session-235-checklist.md).
Test the worker estimate on dense generated inputs and check refusal
before growth in a disposable copy. Review the method before registration.
After method review, both isolated release builds and five focused
tests passed. [1570](experiments/1570-dense-memory.md) registers
the comparison and limits. Check native growth before clean replay.
All six first captures matched. Each dense case exceeded the worker
estimate. Both negative controls failed as required. Repeat with
fresh processes and rebuilt indexes.
The [repeat](experiments/1571-dense-parity.md) matched every answer.
[Discovery and fitting](experiments/1572-dense-capacity.md) separately
exceeded 16 MiB. The [prototype](experiments/1573-growth-refusal.md)
refused growth and allowed an exact retry. Review the [study](research/2026-12-29-dense-memory.md)
and replay the checks.
Both independent reviews are complete. The [handoff](session-notes.md#session-235)
records the limits. Seek approval before testing production changes.
Integrated `65809328` locally. Rechecked both runs and repeated the
three-worker refusal, cancellation and retry against the clean answers.

## 2026-12-29, session 236, limiting search buffers

[Scope](brief-236.md) and [checks](session-236-checklist.md).
After method review, [1580](experiments/1580-search-buffer-budget.md)
registered the [parent fixtures](experiments/1581-budget-parent.md)
and [regression](experiments/1582-budget-regression-base.md).
[Prepared identification](research/2026-12-29-search-buffer-budget.md)
can now limit five buffer families across workers and recovery.
[Refusal and retry](experiments/1583-buffer-refusal.md) passed.
[Direct comparisons](experiments/1584-buffer-parity.md) and all twelve
[development reports](experiments/1585-buffer-regression.md) matched
the parent. Each build differs from December 15 on five small and
six NAS reports. All three NAS sweeps failed with the same seven errors.
After final review we [repeated the checks](experiments/1586-cluster-stop.md)
with an earlier stop on candidate-range refusal. The full suite passed
with five optional Python skips. Both reviews and the [retained checks](session-236-checklist.md#retained-checks)
are complete. See the [handoff](session-notes.md#session-236).
Integrated `830ae77a` locally. The replay verified the enabled callers,
refusals and retries, all four sweep audits and the strict comparisons.
