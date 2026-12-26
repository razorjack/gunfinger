# Status

## Working state

**Priority.** About two thirds of the effort goes to sharing the research,
one third to the product. The interactive explanation comes first on the
[website](website.md). The [sixth draft](publication/paper/draft.md) and
[engine comparison](publication/paper/engines.md) are for the site alone.
The author still has to revise the personal draft and decide when to
publish. The author approved the 702 UnmixDB results with exact timings.
Review the reduced tables before release. Keep the original kit withheld.
The credited 20.88 s analysis input is approved. Keep the mix audio,
private evidence and keys local.
See [decisions 21 and 22](decisions-queue.md#publication).

**Product.** The ladder defaults to `--playback both` and one grid.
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
Verify provenance before use. Seven known NAS sweep errors still
**stop scans** (decision 5). A strict comparison cannot waive the bar.

**Listening.** [December 17's 13 verdict and seven same-title lines](history/decisions-queue-161.md#decided) were
approved on December 20, including **no** same-title credit for Morning
Light and its bootleg. They are unapplied. The [pack 13 and 14 audit](research/2026-12-26-listening-audit.md)
found copies in omission trials. Decide [how to handle chance](decisions-queue.md#listening) before
applying new judgements. New verdict lines, a cluster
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
counts as exposure remains open.

## Index

Search dated headings for subjects and sessions, including decisions
between sessions. See [handoffs](session-notes.md) for builds and jobs.

- [October 5–23](history/status-2026-10-05-to-10-23.md) covers the original report through session 39.
- [October 23–31](history/status-2026-10-23-to-10-31.md) covers sessions 40–70, listening and decisions.
- [November 2 through December 20, through session 161](history/status-2026-11-02-to-12-20.md)
  includes the earlier listening index, store changes, the December 19 batch
  and decisions after it. Session 157 prepared pack 14 without a tracked handoff.

## 2026-12-20, session 162, startup and recovery

Measured four reading paths, separated current decisions from evidence and
preserved the records through `ecbd78dd`. See [brief 162](brief-162.md),
[measurements and replay command](context-162.md) and the
[handoff](session-notes.md#session-162). Merged locally after verifying `deb004b6`.

## 2026-12-21, session 163, Knowledge Magazine credits

The example uses separate copies for the tags of 18 files, with the
original measurements from 0981. See the [handoff](session-notes.md#session-163)
for verification. Any change to name comparison remains a proposal.

## 2026-12-21, session 167, evidence for a particular version

[0990](experiments/0990-version-order.md) found that order can distinguish
two known arrangements but can also name an unplayed version in a
controlled splice. Integrated at `ac76bfb4` without changing detection.
[D7](decisions-queue.md) remains open. See the
[handoff](session-notes.md#session-167) for checks.

## 2026-12-21, session 165, installation and the first tracklist

The [installed CLI](../README.md#getting-started) and an extracted
Linux x86-64 archive reproduced the previous first tracklist on generated
audio. Settings now come before indexing in the guides. Store selection
is unchanged. Integrated `7ca82fbf` locally after session 167.
The [manual builds](cli-archives.md) await a hosted test
and a distribution decision. See the [handoff](session-notes.md#session-165)
and [checks](session-165-checklist.md).

## 2026-12-21, session 168, version evidence on music

[1000](experiments/1000-version-waveform.md) registers paired searches of
both shared development plans on isolated indexes. D5 still stops set scans.
[1001](experiments/1001-version-results.md) lost 137 of 279 correct
names on development renders. Integrated `083bf3a1` locally after
checking the counts against the saved searches. Stop the waveform rule. See the
[handoff](session-notes.md#session-168) and D7 on presentation.

## 2026-12-21, session 164, names within a tracklist entry

[ADR 0030](adr/0030-tracklist-names.md) changes the printed names
only. Of 301 authored pairs sharing an entry, 39 lose a repeated
name and three regain a hidden one. The curated eleven lines match
the README exactly. See the [handoff](session-notes.md#session-164)
for warning counts and [checks](session-164-checklist.md) for replay.
The review led to four regression tests, including a check on the
origins of overlapping confident segments. The full suite passed on
`b55902bf`. Integrated `31965bd2` locally and kept the single-line
Side Effects credit after replaying the original tags. The full
suite passed again. Check independent examples before widening the rules.

## 2026-12-21, session 166, home page

The [home page](../website/src/pages/index.astro) introduces the Rust CLI
and shows the complete tracklist beside the mix details on desktop.
The [decision](decisions-queue.md#decided) leaves publication unchanged.
Both unit tests and all 15 browser checks passed after review. See the
[handoff](session-notes.md#session-166) for screenshots and review fixes.
Integrated `2546d226` locally and separated the timeline labels on narrow phones.

## 2026-12-21, session 169, paired public rescues

[1011](experiments/1011-public-rescue-results.md) finds that 94 of 96
second-search rescues survive on the first search's evidence in the
702 generated public queries. The [paired analysis](research/2026-12-21-public-rescues.md)
is retrospective. See the [handoff](session-notes.md#session-169)
for checks. Integrated `ea731a43` locally after reproducing the paired
counts. Session 170 repeated the analysis on fresh recipe outputs.
Independent real short plays remain open.

## 2026-12-21, session 170, public reproduction

[1020](experiments/1020-public-reproduction.md) registered the clean run.
[1021](experiments/1021-public-reproduction-result.md) reproduced the
702 queries and all 40 public checks. See the [audit](research/2026-12-21-public-reproduction.md)
and [handoff](session-notes.md#session-170). The checkout remains necessary
to generate the evidence. Integrated `30c8a6f7` locally and reproduced
the 94/96 result from 1011. Release still waits for D21.

## 2026-12-21, session 171, counting the same hits

[1031](experiments/1031-fixed-hit-results.md) found that 94 of 96
second-search rescues pass on first-search hits timed inside the label.
Requiring every previously counted in-label entry to survive gives 48.
See the [analysis](research/2026-12-21-fixed-hit-replay.md) and
[handoff](session-notes.md#session-171). Keep these retrospective
claims separate in the next paper revision. D1 and D21–22 stand.
Integrated `cb21dd0e` locally after reproducing both replay outputs.

## 2026-12-21, session 172, private scoring audit

[1040](experiments/1040-scoring-registration.md) and the
[1041 amendment](experiments/1041-scoring-replay.md) led to
[1042](experiments/1042-scoring-results.md). Exact credit preserves the
469/476 overlap. On the first shared panel V200 and W187 retain all
204 wrong pairs and add 54 and 77 respectively. See the
[audit](research/2026-12-21-scoring-audit.md) and
[handoff](session-notes.md#session-172). Use the corrected comparison
when revising the draft. Independent shared passages remain open.
Integrated `bab9195e` locally after reproducing both audit outputs.

## 2026-12-21, session 173, window placement on the website

The [fourth draft](publication/paper/draft.md) distinguishes recovering
94 of 96 plays on the first search’s hits from retaining every previously
counted in-label entry on 48. The measured figure shows which hits change.
After review the [audit](publication/paper/check.md) accounts for 665 numbers
and all 16 browser checks pass. See the [handoff](session-notes.md#session-173)
for review and screenshots. Integrated `8aafcad9` locally and verified
the rendered tables and figures. D1 and D21–22 stand.

## 2026-12-21, session 175, stereo annotation

[Brief](brief-175.md) and [checks](session-175-checklist.md) for a
feasibility pilot. Start with a separate sound check and preserve unaided
marks before any identification. The [offline page](../evaluation/stereo/README.md)
passed the synthetic Chromium check after review, including 40 intervals.
See the [handoff](session-notes.md#session-175). The DJ can check playback
and headphone isolation before an ordinary take. No recording or search.
Integrated `ddaf0755` locally and verified the portable copy offline.

## 2026-12-21, session 174, shared-passage inventory

[1050](experiments/1050-passage-inventory.md) registers an audit of
saved metadata to distinguish unused pairs from independent families.
[Checks and commands](session-174-checklist.md). Both shared validation
halves remain reserved.
The first run stopped before counting. [1051](experiments/1051-passage-measurements.md)
checks adjacent floating-point values for identical cutoff decisions
before repeating the inventory.
[1052](experiments/1052-passage-inventory-results.md) leaves ten
detector-selected families and no independently verified examples.
Keep both halves closed. Seek permission for a separate catalogue
screen before any broader version study. See the
[handoff](session-notes.md#session-174).
Integrated `c89cfce7` locally after session 175 and verified the
aggregate counts and all 13 synthetic tests.

## 2026-12-21, session 176, one public reproduction command

[1060](experiments/1060-public-repeat.md) registered a repeat of 1021
through scoring plus the two paired replays. The first run stopped
before indexing. [1061](experiments/1061-public-zip-names.md) corrected
how the [runner](../scripts/analysis/reproduce_public.py) reads UTF-8 ZIP
names and kept the original checks.
[1062](experiments/1062-public-repeat-results.md) matched both scores
and the two paired analyses offline. See the [recipe](publication/unmixdb-window-test.md)
and [handoff](session-notes.md#session-176). Keep D21 and D22 unchanged.
Final review corrected the Python minimum to 3.11. All 44 targeted
tests passed. Integrated `40539314` locally and repeated the
[checks](session-176-checklist.md) on the saved results. Verify the
contents of any future public checkout.

## 2026-12-22, session 177, previously counted hits

[1070](experiments/1070-hit-sufficiency.md) registers a retrospective
check on saved development evidence. See [commands](session-177-checklist.md).
At `ddaed4f2` the public replay passed all 34 original checks.
[1071](experiments/1071-frozen-entries.md) finds 94 of 96 rescues with
losses allowed.
[1072](experiments/1072-paired-pooling.md) verifies four private and
one public addition at 240. See the [handoff for 178](research/2026-12-22-hit-sufficiency.md).
Both reviews and 38 targeted tests passed. Leave the paper for 178.
Integrated `253e725b` locally and verified the tests and paired tables
against the saved results.

## 2026-12-22, session 178, research drafts

The [fifth draft](publication/paper/draft.md) separates 94 shared
recoveries from 48 retaining every previously counted in-play entry.
It includes 1071–1072. The [engine comparison](publication/paper/engines.md)
now has its own draft. The [audit](publication/paper/check.md) covers
both articles and the [checks](session-178-checklist.md) include all
17 browser tests. See the [handoff](session-notes.md#session-178) for
both reviews. Keep D1 and D21–22. Verify any public checkout before release.
Integrated `c9f60330` locally. Rechecked the numbers, rendered tables,
plots, recipe commands and all 17 browser checks after clarifying the
replay and the populations in the companion.

## 2026-12-24, session 179, publication audit

The [audit](publication/audit-179.md) supports both draft comparisons.
Keep the site local pending the personal page, D21–22, the PCM margins
and a verified distribution. The [checks](session-179-checklist.md)
include a locked offline build, 95 synthetic Python tests and all 34
comparisons on saved public results. See the [handoff](session-notes.md#session-179).
Integrated `aacb926f` locally. Repeated the paper and saved-result
checks and verified the rebuilt site's downloads, links and 20 site checks.

## 2026-12-24, publication decisions after the audit

The [author’s decisions](decisions-queue.md#decided) cover the analysis
margins, a free project with optional tips still undecided, and preserving
development history. Assess the remaining uses from Poland, including
a possible quotation from the mix. No release or audio change.

## 2026-12-24, session 181, disk space

The [storage guide](session-storage.md) covers job budgets, active
sessions, automatic retirement after integration and retrospective
cleanup. The [checks](session-181-checklist.md) include a read-only
plan through session 179. Actual deletion tests used disposable Git
repositories. See the [handoff](session-notes.md#session-181).

## 2026-12-24, session 180, repository privacy and history

[Scope](brief-180.md) and [checks](session-180-checklist.md) at
`9786c5a6` include the decisions after 179. [Hold the repository](publication/audit-180.md).
The tip alone includes material outside the site review. Local
remote-tracking refs reach 1,869 of 1,872 master commits. Preserve
the private original and verify access before planning a public copy.
Integrated `81b18838` locally after session 181. Verified the pinned
counts, synthetic fixture and [handoff](session-notes.md#session-180).

## 2026-12-25, session 183, recording credits

The [source audit](publication/sources-183.md) distinguishes the two
Redmann releases and finds 61 of 141 development excerpts without a
licence field in the attribution list. Keep the release holds. See
[checks](session-183-checklist.md) for the website and archive checks.
Integrated `d16ecd81` locally. Rechecked the attribution counts and
corrected the spacing around credit links in the rendered pages.

## 2026-12-25, session 182, study tables

The [local candidate](publication/study-tables.md) preserves all 702
plays. Both phase and onset recover the original target order. Keep
the tables local. Figure 1 uses only aggregate public counts. The
legacy kit passed 40 checks without the archival digest list.
See the [checks](session-182-checklist.md) for the saved comparisons.
Integrated `99e0ddb4` locally after session 183. The recipe and
unanimous bins reveal at least one outcome for 186 of the 468 plotted
plays. Review that disclosure before release.

## 2026-12-25, publication scope after sessions 182 and 183

The author accepts the linkage of public study results to recordings
and the references to music collecting described in [Decided](decisions-queue.md#decided).
The remaining [repository review](publication/audit-180.md) concerns
specific files, personal details and evaluation records. The eight
unclassified Rust matches were the Base64 alphabet. No release or rewrite.

## 2026-12-25, session 185, stability near 240

[1090](experiments/1090-threshold-stability.md) registers a public
development stress test on graded excerpts. See the [protocol](research/2026-12-25-threshold-stability.md)
and [checks](session-185-checklist.md). At `d686f341`, adding 12
files gained one answer per selected duration. With the original
first-pass filter neither changed. [1091](experiments/1091-threshold-stability-results.md)
reports both rules and the [handoff](session-notes.md#session-185)
covers verification. D1, D5, D11 and the publication holds stand.
Integrated `45500e35` locally. A 5 ms delay changed 20 of 69 selected
answers at 20 s and 23 of 58 at 17 s, against 1 and 2 of 117 random
controls respectively. Selection near 240 limits the comparison.

## 2026-12-25, session 186, testing with public inputs

[Scope](brief-186.md) and [checks](session-186-checklist.md).
The [fixture suite](evaluation.md#a-first-check) passed in an offline
export. All four checks that need the original inputs failed there
as expected. The same 224 files reproduced the window study offline
through both scores and all 34 comparisons. See the [handoff](session-notes.md#session-186).
Verify the actual distribution separately and keep the repository private.
Integrated `78e0b891` locally. Rechecked the digests and all 34
comparisons. The recipe works without the original 0854 inventory.

## 2026-12-25, session 184, window placement in longer blends

[1080](experiments/1080-mixing-conditions.md) registers paired onsets
and longer fades on the same development recordings after a 1062 control.
The [control](session-184-checklist.md) reproduced 94 of 96 rescues
and 48 strict. [1081](experiments/1081-mixing-results.md) found 631 of
691 on the new renders. The 90% criterion remains unresolved. See the
[analysis](research/2026-12-25-mixing-conditions.md) and
[handoff](session-notes.md#session-184). No change to D1 or D21–22.
Integrated `2dd22919` locally on December 26. The verified recount
retained 631 of 691 recoveries with all hits, 622 with in-label hits
and 366 with strict retention. For 15 s plays with 7 s fades, each
extension found just 19 of 936 plays.

## 2026-12-26, session 189, explaining shifted confidence

[Scope](brief-189.md) and [checks](session-189-checklist.md).
The trace retains first-pass lines even when fitted counts decide
confidence. On a synthetic 18 s play, both commands count 547 hits in two
original windows and three shifted windows. The [CLI example](cli.md#explaining-a-short-play)
shows the resulting change from possible to confident. Both reviews
confirmed the fitted comparison. See the [handoff](session-notes.md#session-189)
for the scope of excerpt and playback comparisons. D1 remains open.
Integrated `46ad6ded` locally. A fresh offline build reproduced the
three synthetic examples and the matching segment in the JSON report.

## 2026-12-26, session 188, evidence in short blends

[1110](experiments/1110-blend-diagnosis.md) registers paired controls
for the 916 heavy 15 s misses in 1081. Compare removal of competing
music to supplying the true alignment and to undoing the ramps.
See the [protocol](research/2026-12-26-blend-protocol.md) and
[checks](session-188-checklist.md).
At `d0956597`, [1111](experiments/1111-blend-results.md) contradicts
the hypothesis. Removing overlap recovered 224 and undoing isolated
ramps gained 346. See the [analysis](research/2026-12-26-blend-diagnosis.md)
and [handoff](session-notes.md#session-188). Test whether more faded
peaks survive refinement without promoting related versions.
Integrated `5a95a4d6` locally. The saved traces reproduced both paired
intervals and all six tables. The confidence rule is unchanged.

## 2026-12-26, session 187, auditing the window studies

[1100](experiments/1100-window-audit.md) registers a retrospective
check of both public window studies. [Scope](brief-187.md) and
[offline command](session-187-checklist.md). The [repeat](experiments/1101-window-audit-results.md)
matched both studies from reduced sources. The [paired audit](research/2026-12-26-window-statistics.md)
found 619 sufficient subsets and 272 exact selections in 691 extension
rescues. Preserve 1080's unresolved result for the next draft.
Integrated `5dc8ea54` locally. The saved evidence reproduced every
statistic and all seven tables.

## 2026-12-26, session 192, controlled shared passages

[1150](experiments/1150-shared-signals.md) registers paired default
and shifted searches on synthetic signals. [Commands and checks](session-192-checklist.md).
Keep the second seed range unused. Both validation panels remain closed.
On 576 partial cues in 24 synthetic families, shifted identified the
source on 105 more queries and added 202 wrong query-file pairs per index
([1151](experiments/1151-shared-signal-results.md)). See the [analysis](research/2026-12-26-shared-signals.md)
and [handoff](session-notes.md#session-192). Seek independent real
passages separately. D1 and D7 stand.
Integrated `692e6a0b` locally. Replaying all 5,760 saved reports
confirmed 104 newly affected partial queries per index.

## 2026-12-26, session 190, window study and website

[Scope](brief-190.md) and [checks](session-190-checklist.md). The
[sixth draft](publication/paper/draft.md) pairs the original 94 of 96
recoveries with 631 of 691 on new renders of the same recordings.
The [methods](publication/paper/methods.md) separate sufficient hits
from identical selections. Both registered retention intervals cross
90%. Keep the publication holds and the default rule.
The [audit](publication/paper/check.md#9-session-190-sixth-website-draft-and-methods)
covers both articles, the offline instructions and the companion
pages. All 23 site checks passed. See the [handoff](session-notes.md#session-190).
Verify the distribution separately before release.
Integrated `f8748170` locally. The paired counts match the saved
aggregates. The author completed both listening packs. Keep the
observations qualitative pending a separate audit of the scoring units.

## 2026-12-26, session 191, gain at refinement

[1140](experiments/1140-refinement-gain.md) registers +6 dB for the
second pass alone on generated 15 s plays. Check endpoint recovery
and paired long-fade credit, with cut and omitted controls.
[Protocol](research/2026-12-26-refinement-protocol.md) and
[commands](session-191-checklist.md).
At `3ad52c20`, [1141](experiments/1141-refinement-results.md) gained
ten of 936 mixed plays on five targets without losing credit.
[Analysis](research/2026-12-26-refinement-gain.md) and
[handoff](session-notes.md#session-191). Seek separate authorisation
for an independent related-version test. Leave the product unchanged.
Integrated `3ce7e8bc` locally. The saved searches reproduced the
paired intervals and all seven tables. Both validation panels remain closed.

## 2026-12-26, session 193, historical listening audit

[1160](experiments/1160-listening-protocol.md) specifies the retrospective
checks on the two completed packs and four saved summaries. Preserve
the original scores. See [commands and access incidents](session-193-checklist.md).
[1161](experiments/1161-listening-reader.md) corrects a producer text
reader before the first score read. The protocol is unchanged.
[1162](experiments/1162-listening-results.md) verifies 87 answers and
checks direct links to the saved evidence. At least four sources in 0941 had indexed copies.
Keep the historical scores and decide whether chance should prevent
a duplicate join without creating a documented relation. See the
[analysis](research/2026-12-26-listening-audit.md) and
[handoff](session-notes.md#session-193).
Integrated `b36f0261` locally. The replay matched the saved audit and
the private answer list. [Startup](session-rules.md#start-or-resume)
now selects numbered notes explicitly to avoid the closed ledger.

## 2026-12-26, session 194, spectral verification

[1170](experiments/1170-spectral-protocol.md) and
[1171](experiments/1171-spectral-reach.md) verified 385 reachable
placements in 936 old blends. After a [counter repair](experiments/1172-spectral-counter.md),
[1173](experiments/1173-spectral-results.md) found no additional clean
plays in 240. The highest contrast tied a synthetic copy. Stop this
branch. See [checks](session-194-checklist.md) and the
[handoff](session-notes.md#session-194).
Integrated `e38562b3` locally. Replaying all 2,400 exposures confirmed
the tie and the failed development screen. No change to detection.

## 2026-12-26, session 195, gain on shared passages

[1180](experiments/1180-gain-passages.md) tests the fixed 1140
replacement on 1150 calibration and the existing 1173 pilot.
Both native searches and the recount passed the replay checks.
[Protocol](research/2026-12-26-gain-passages.md) and
[checks](session-195-checklist.md).
[1181](experiments/1181-gain-passage-results.md) found no change in
confident files on 576 partial cues per index. The shifted rule and
the two-search comparator each gained one clean heavy blend but
also named a full copy on the same query.
Stop this replacement. See the [handoff](session-notes.md#session-195).
Integrated `960ba542` locally. The saved traces reproduced the
registered decision and all five tables. No change to detection.

## 2026-12-26, session 196, tracklist errors in the research drafts

[Scope](brief-196.md) and [checks](session-196-checklist.md).
The [shared-passage note](publication/paper/shared-passages.md) separates
105 extra source credits from six net clean answers in the fixed
synthetic test. Both articles keep the original scores and explain
[what listening changes](research/2026-12-26-listening-audit.md).
The [audit](publication/paper/check.md#10-session-196-tracklist-errors)
covers both reviews and the number and site checks. See the
[handoff](session-notes.md#session-196) for the retained build and
review limits. Verify the proposed distribution separately before release.
Integrated `a0212393` locally. Rechecked the source and clean counts,
all 1,251 number references, 93 rendered table rows and both new
tables at 320 px. The draft and release decisions are unchanged.

## 2026-12-26, session 197, length of the shared passage

[Scope](brief-197.md) and [checks](session-197-checklist.md).
[1200](experiments/1200-shared-length.md) pairs the same 24 s queries
of 1150 across changes to the unplayed files. The original evidence
reproduced. Shortening both copies from 18 to 12 s reduced shifted
co-reports from 288 to 93 with no lost source credits
([1201](experiments/1201-shared-length-results.md)). See the
[analysis](research/2026-12-26-shared-length.md) and
[handoff](session-notes.md#session-197). D1 and D7 remain open.
Integrated `8a74d769` locally. Verified the same query bytes across
all four copy lengths and reproduced the score from 13,824 reports.
At 12 s all 93 shifted co-reports had the shared part at the end.

## 2026-12-26, session 198, silence before a cue

[1210](experiments/1210-cue-placement.md) and the
[reader correction](experiments/1211-original-grid-reader.md) led to
[1212](experiments/1212-cue-placement-results.md). Moving each fixed
cue two seconds later cleared 47 shifted co-reports on one side and
added 53 on the other. Nine pairs per arm passed outside the nominal
opportunity. See the [analysis](research/2026-12-26-cue-placement.md),
[checks](session-198-checklist.md) and [handoff](session-notes.md#session-198).
Keep D1 and D7 open. Independent real passages remain unresolved.
Integrated `474e1c86` locally. The corrected scorer reproduced both
crossovers and the nine exceptions per arm from 24,192 frozen reports.

## 2026-12-26, session 199, hits at the copied edge

[1220](experiments/1220-boundary-hits.md) traces the fitted lines at
the two adjacent onsets in 1212. [1221](experiments/1221-boundary-results.md)
found four hits from one crossing frame in every extra window.
Removing crossing hits left enough hits but only two windows.
See the [analysis](research/2026-12-26-boundary-hits.md),
[checks](session-199-checklist.md) and [handoff](session-notes.md#session-199).
Keep D1 and D7 open. The spectral origin remains unknown.
Integrated `bbea59fa` locally. The replay matched all 3,456 reports.
Each of the nine exceptions per index lost the third window on
exclusion and retained 261–406 hits on the same fit.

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
