# Decisions waiting for the user

Read the [working state](status.md#working-state) first. Numbers here
are permanent and independent of [roadmap positions](roadmap.md).
Each numbered heading links to its full evidence and recommendations
through session 161. Recommendations are proposals. Check [Decided](#decided)
and later dated entries before acting.

## Open

### [1. The window rule for short plays: what is still open (since 2026-10-27)](history/decisions-queue-161.md#1-the-window-rule-for-short-plays-what-is-still-open-since-2026-10-27)

A default needs [ADR 0028's checks](adr/0028-windows-every-5-s-on-one-search.md#what-is-missing-before-a-default-could-change),
including unseen shared passages, real missed plays and near-threshold perturbations.
Decide on a two-window clause above 240 before releasing validation for one registered
test. The 380 candidate is exploratory (0960–0962). Offer it only after a pass.
See also the [earlier proposals](history/decisions-queue-item-1-2026-10-27-to-12-20.md).

### [2. `identify --under` on by default (ADR 0025, Proposed)](history/decisions-queue-161.md#2-identify---under-on-by-default-adr-0025-proposed)

The user favours enabling it subject to cost. Are 17 extra seconds per hour
and 2.4 GiB more memory acceptable? First check a real annotated double drop. The
time and mistaken-foreground bars failed (0281–0284). Preserve the
[November 2 choices](history/status-2026-11-02-to-12-20.md#2026-11-02-the-users-answers-on-a-quiet-track-under-an-identified-one).

### [3. The inverted-channel repair (since 2026-10-31)](history/decisions-queue-161.md#3-the-inverted-channel-repair-since-2026-10-31)

The pilot kept as-ripped and repaired matches (0288–0289). Decide
whether to pay for indexing two records per flagged file. An ADR must
cover provenance and one output per file. Partial inversion needs a
separate test.

### [4. A command that lists the tracks using a break (since 2026-11-02)](history/decisions-queue-161.md#4-a-command-that-lists-the-tracks-using-a-break-since-2026-11-02)

Decide whether to offer break search. Precision needs the user's
32 judgments from session 86 and rescoring (0296). Replacing the NAS
clusters with the library-wide trial (0295) needs separate approval.

### [6. Real mixes for development and a new held-out set](history/decisions-queue-161.md#6-real-mixes-for-development-and-a-new-held-out-set)

Assign roles before search. The proposal is four to six development
mixes and three or four new held-out mixes, with independent truth
and an amendment to ADR 0004. No fifth evaluation. See also 18.

### [7. Presentation of related versions instead of a statistic](history/decisions-queue-161.md#7-presentation-of-related-versions-instead-of-a-statistic)

Confirm whether to stop statistic work and show shared passages
instead (0294). A related version can be useful to the listener.
[0990](research/2026-12-21-version-evidence.md) shows why even a distinctive
transition can belong to an unindexed edit.
[1001](research/2026-12-21-real-versions.md) lost nearly half the correct
names when requiring waveform agreement. Keep the current tracklist
while deciding whether to describe shared passages in detail.
Scoring still requires explicit credit (ADR 0022). See 19 and 20.

### [8. Diagnostic code kept after a negative result](history/decisions-queue-161.md#8-diagnostic-code-kept-after-a-negative-result)

Decide whether diagnostics may stay with a named next use and
deletion condition. Pending cleanup includes `--rarity` (0294).
Keep the existing deletion rule and ADR 0026's exception.

### [9. Smaller ones](history/decisions-queue-161.md#9-smaller-ones)

- Worker default on Linux remains a question. 0167 and 0169 reversed
  0158's advantage for 16 workers.
- A `gaps` default needs a real master-tempo set, fresh recordings and
  [checks on covered time](adr/0029-key-lock-searched-over-the-gaps.md#what-would-have-to-hold-for-it-to-become-the-default) (0862–0864).
- Decide when and with which frozen systems to use the reserved
  public material. Mixotic and UnmixDB share one final test. Mixotic is unavailable. Toucan 2017 needs a working
  download and one volume 3 source is missing (0820–0822).
- The Planet Dust (DC Breaks Remix) cut remains unsure.
- The documentation questions are settled (session 161).

### [10. The band profile after its retest (since 2026-11-08)](history/decisions-queue-161.md#10-the-band-profile-after-its-retest-since-2026-11-08)

Close or register a revised test on unused material. Both variants
failed (0290–0291). No NAS extraction on the strength of those results.

### [11. A set-aside threshold by posting count (since 2026-11-08)](history/decisions-queue-161.md#11-a-set-aside-threshold-by-posting-count-since-2026-11-08)

The recommendation is to keep ADR 0014's share cut unless prune
checks warrant a fixed threshold. 0298 passed but moved more fits in some cases. Changing
the header and growth policy needs an ADR.

## Invariant research and related product choices

### [12. The invariant engine's reference quota (since 2026-12-06)](history/decisions-queue-161.md#12-the-invariant-engines-reference-quota-since-2026-12-06)

Decide 19 first. Quota 40 doubles the index. Whether to adopt it
with refined pooled points as a new default version remains open
(0410–0413, 0682, 0735). A front-end recommendation does not change
the research base. See 14 and 17.

### [13. The invariant engine's search past 8% of speed (since 2026-12-06)](history/decisions-queue-161.md#13-the-invariant-engines-search-past-8-of-speed-since-2026-12-06)

Decide whether to make 0.80–1.30 the default range. Version 1 passed but
quota 40 failed two bars (0430–0435). Resolve 12 before changing that
profile. The ladder is separate.

### [14. The union "A58 or T3-44" as the invariant engine's rule (since 2026-12-15)](history/decisions-queue-161.md#14-the-union-a58-or-t3-44-as-the-invariant-engines-rule-since-2026-12-15)

Keep the union optional pending a stronger margin test and a bound
on relatives on unseen panels (0486, 0542, 0640–0644). Decide the
default per quota with 12. The research rule is settled separately.

### [15. The invariant engine as the ladder's first pass (sketch, since 2026-12-16)](history/decisions-queue-161.md#15-the-invariant-engine-as-the-ladders-first-pass-sketch-since-2026-12-16)

The proposed cascade missed its cost target (0600–0605, 0615).
Reconsider only with a much cheaper first pass on unused data.
Other joint searches depend on 19.

### [16. Pooling across a break beside quota 40's rule (since 2026-12-16)](history/decisions-queue-161.md#16-pooling-across-a-break-beside-quota-40s-rule-since-2026-12-16)

The base excludes pooling. Should invariant pooling go further?
The recommendation is to stop here (0613, 0663). K4 failed and
the later listening changes no registration. See 18 for the ladder.

### [17. What the next NAS store of the invariant engine holds (since 2026-12-16)](history/decisions-queue-161.md#17-what-the-next-nas-store-of-the-invariant-engine-holds-since-2026-12-16)

The refined pooled store was built and checked (0653, 0682).
Decide whether to keep it as the replacement, retain refinement alone
as a control and remove redundant stores. No deletion authorised.

### [18. Pooling across one break in the ladder (since 2026-12-16)](history/decisions-queue-161.md#18-pooling-across-one-break-in-the-ladder-since-2026-12-16)

The user approved a registered test. Release of specific live sets
still waits for roles (6). The proposal in 0674 calls for a higher
total after 0673, blind listening and three verified gains in three sets.
Adoption needs a separate decision, an ADR and both regressions.

### [19. The invariant engine's future after longer plays (since 2026-12-17)](history/decisions-queue-161.md#19-the-invariant-engines-future-after-longer-plays-since-2026-12-17)

Decide whether to continue as a product candidate. The recommendation
is to keep a research record unless real noisy mixes justify a test
(0691, 0741, 0802–0803). This affects 12–16 and the joint searches.

### [20. A second, lower confidence level for the ladder (since 2026-12-17)](history/decisions-queue-161.md#20-a-second-lower-confidence-level-for-the-ladder-since-2026-12-17)

A lower level for 30 s plays needs a label, a margin and fresh absent,
relatives and present tests. No change recommended. 0771 found
apparently unrelated files up to 230 hits. See 7 and 0803.

## Listening

[Decision 23](#23-chance-matches-in-listening-decisions) settles how to
interpret chance matches. Applying the listening answers remains open.

## Publication

### [21. Releasing the evidence bundle (since 2026-12-20)](history/decisions-queue-161.md#21-releasing-the-evidence-bundle-since-2026-12-20)

The [December 25 decision](#decided) covers the 702 UnmixDB results
and their exact experimental timings. Figure 1 uses aggregate counts.
Review the fields in the [reduced tables](publication/study-tables.md)
and assess what a reader could reconstruct from detailed hit records.
Keep the original three kit files withheld. Check the actual distribution,
credits and [source terms](publication/sources-183.md) before release.
Hosting and timing remain open.

Decide whether to withhold, round or release private timing, which candidates
to include and how to prevent linkage to published counts (0843,
0933). Keep the key private in every case.

## Decided

- **2026-12-26, listening packs 13 and 14.** The author completed
  both packs and requested analysis of the answers. Compare them with
  the saved evidence in a separate audit. Keep the original scores,
  verdict files, clusters and baselines unchanged.
- **2026-12-25, research publication (D21–22).** Include both papers,
  the interactive figures and all 702 UnmixDB play results with exact
  experimental timings in the planned publication. The author accepts
  that the recipe and source archives can identify the recordings.
  Include reduced material and opportunity tables after field review.
  Review detailed hit evidence for reconstruction before deciding on it.
  Omit the original filename inventory, including the named play rows
  and per-file digest list. Withhold experimental audio renders and
  original recordings. The credited guide excerpt remains approved.
  Private collection evidence is a separate decision. No deployment,
  push, visibility change or history rewrite is authorised.
- **2026-12-25, repository history.** The author considers the risk
  from documenting music collecting in this scene low. Preserve mentions
  of YouTube channel downloads and `-sour` scene releases. These references
  alone need no redaction. This applies to repository documentation and
  history. It does not expand the website's scope or approve sharing
  recordings, private inventories or access details.

- **2026-12-24, publication planning.** Gunfinger stays free. Optional
  tips are under consideration only if they leave the material and site
  intact. Assess publication from Poland. Preserve development history
  and review it for disclosure before any release. The author approved
  the analysis margins in decision 22. Assess a Knowledge Magazine
  quotation separately. No permission to distribute mix audio, change
  repository visibility or publish the site follows from this decision.

- **2026-12-21, session 166.** The user wants the home page to introduce
  the Rust CLI and show why to try it through the complete tracklist.
  Keep the command before the timeline. Leave detailed qualifications to
  the guide and research. [Brief](brief-166.md). D21–22 still apply.

- **2026-12-21, session 164.** The user approved comparing displayed
  names within existing entries ([ADR 0030](adr/0030-tracklist-names.md)).
  Grouping and the separate question of showing shared passages in D7
  remain unchanged.

- **2026-12-20, session 162.** The user approved shorter startup and
  recovery with the operating state separate from the complete history.
  No engineering or research decision changed.
- [December 17–20 decisions in full](history/decisions-queue-161.md#decided)
  cover the invariant base, ladder pooling trial, listening and pending
  application, public splits, publication priorities, two-window control,
  night merge, product options, validation hold, website design, paper,
  disclosure, item 22 and the single project guide. For the licence
  hold read the December 20 qualification above the earlier permission.
- For earlier decisions search the [dated logs](status.md#index), including
  entries between sessions, and check [ADR status](adr/). The
  [October index](history/status-2026-11-02-to-12-20.md#index) points to
  the listening and user decisions. Do not infer consent from an old plan.

### [22. Publishing the figure data and an audio excerpt (since 2026-12-20)](history/decisions-queue-161.md#22-publishing-the-figure-data-and-an-audio-excerpt-since-2026-12-20)

Settled for the site with attribution (0880–0883). On 2026-12-24
the author approved the 20.88 s analysis input alongside the 20 s
playback excerpt, including 0.384 s before and 0.496 s after it.
This covers the credited Beat Doctor remix only.
The author confirmed the interactive figures on 25 December. Keep
the [source credits and use conditions](publication/sources-183.md).
Site publication and any additional audio need separate decisions.

### 23. Chance matches in listening decisions

On 2026-12-26 the author agreed that a chance match rules out joining
the two files as duplicates. The verdict alone establishes no relationship
between the recordings. It must not group them into a family or change
partner exclusions on that basis.

The [listening audit](research/2026-12-26-listening-audit.md#decisions-and-further-work)
found that the harness treats a generic `different` verdict as evidence
of a relationship. Keep both chance answers in the listening log until
the harness can preserve the distinction. Applying verdicts, rebuilding
clusters and replacing baselines still require separate approval.

### [5. The bar of zero wrong answers and the seven Cool Rock detections](history/decisions-queue-161.md#5-the-bar-of-zero-wrong-answers-and-the-seven-cool-rock-detections)

On 2026-12-26 the author approved keeping 240 hits in at least
three windows and requested the narrower regression procedure in
session 211. The accuracy requirement stays at zero wrong answers.
The [seven NAS errors](experiments/1323-anchor-nas.md) involve
one related pair at seven speeds. The strongest has 282 hits.
Count them as errors in every comparison.

For development regression only, allow the remaining scans when
the sweep meets the recall requirement and the only errors reproduce
the documented failures on the same frozen inputs. Check the actual
queries and wrong files. An equal count alone proves nothing.
Any new wrong identification or unverifiable comparison stops the run.
Report a failed sweep even when the comparison can continue.
This decision leaves the scoring snapshot and strict comparison
unchanged.

On 2026-12-26 the author separately approved the [window correction](experiments/1340-window-adoption.md)
after reviewing both comparisons. The seven errors still count.
The original frozen reports remain the reference for decision 5.

### 24. Embedding Gunfinger

On 2026-12-27 the author approved the following scope for
[libgunfinger](roadmap.md#libgunfinger).

- **L1.** Make embedding the matcher a project goal independent of
  any particular app. Use the CLI as the first client.
- **L2.** Separate identification from finding audio shared by files.
  A matching passage can occur in an unplayed version. Report where
  the audio matches, at what speed and with what evidence.
- **L3.** An app owns its catalogue, tag changes and any decisions
  carried between runs. Gunfinger neither assigns a permanent track
  identity to files nor chooses a title for the user.
- **L4.** Support Rust first. Defer foreign-language bindings.
- **L5.** Investigate an ID watcher first. An app remembers unidentified
  passages and asks Gunfinger to check them when files arrive.
- **L6.** Give the library first priority within the product work.
  Keep about two thirds of the overall effort on research publication.
- **L7.** Keep the restrictions on SIMD, GPU and `unsafe`.

On 2026-12-27 the author accepted [ADR 0031](adr/0031-embedding-gunfinger.md)
after the [independent client study](experiments/1401-library-results.md).
Share identification through grouped plays in the core. Require direct
CLI comparisons and full regression before adopting the implementation.
The public API and resource controls remain undecided. The CLI
still follows [ADR 0017](adr/0017-fire-and-forget.md), as amended
by 0019 and 0030. Decisions 3, 4 and 7 remain open. The confidence
rule, regression procedure and access to evaluation data are unchanged.
