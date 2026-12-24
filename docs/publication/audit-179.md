# Publication audit, 24 December 2026

**Hold the site.** Both papers can stand as accounts of development
comparisons, with the corrections below. Keep all draft marks. The author
still has to rewrite the [personal page](../../website/src/pages/why/index.astro)
and decide what to release. A local build cannot establish what a reader
can obtain. [Checks and recovery](../session-179-checklist.md).

## Short plays, fifth draft

The [article](paper/draft.md), methods, companion and questions can report
the following. See the [claim map](paper/claims.md) and
[editorial review record](paper/check.md#8-session-178-fifth-website-draft-and-separate-engine-comparison).

- The plan in 0850 and [results in 0851](../experiments/0851-unmixdb-window-test-result.md)
  cover the second search and placement comparisons. Pairing the 239 misses,
  restricting the entries and tracing their survival came later
  (1010–1011, 1030–1031, 1070–1071). Of 96 gains, 94 also pass with
  only the previously counted in-label entries available. Only 48 retain
  them all. The other 46 lose entries when a different residual band
  wins. These are checks on retained fits. The product keeps the
  original span. Neither the labels nor the best phase for each miss
  were available to the search.
- Each target supplied six dependent plays. All three methods found
  the same 114 of 117 targets at least once. Coverage counts seconds.
  Event matching requires one-to-one overlap at IoU 0.30. Equal play counts under both scores
  imply neither equal boundaries nor six independent observations.
  Resampling targets accounts for repetition within a target. Pooling
  joins by onset in Figure 1 does not randomise phase within a target.
- [1072](../experiments/1072-paired-pooling.md) separates four additional
  private plays and one public play at 240 from the two-way private
  difference at 187/200. The 469 of 476 agreement uses all 5,600 private
  plays. The planned second-search minus pooling comparison uses 4,000.
  The calibration count of 108 concerns 419 queries in nine families.
  Matching that count does not equalise errors elsewhere.
- Tables 4–5 separate pairs from affected results and recordings from
  plays. The historical second search was not rescored in 1042.
  Pooling at 242 with fallback differs from pooling at 240 or 200.
  We clarified what counts as an addition on each omitted arm. We
  corrected the scope of the exploratory two-window rule at 187.
  [0942](../experiments/0942-relatives-by-placement-outcome.md) records
  ten plays with a relative named when the target was absent. No
  registered random-passage comparison reached its five-recording floor.

## Comparing fingerprints, first standalone draft

The [article](paper/engines.md) and its listing now qualify the early
lead by setting. On 1,080 queries at 30 s the triplet lead was 739 − 621,
or +10.9 points. At equal counts of related queries, triplets answered
739 and pairs 763. The difference of −2.2 points agrees with 163
versus 187 exclusive answers (0740–0743). Neither primary criterion
passed. Reversing calibration changes the result. The public comparison
transfers the settings and reuses recordings. Zero wrong entries there cannot
establish equal risk.

The family split retained 9,629 + 9,777 of 22,330 queries after excluding
2,924 with a partner across the split (0800–0803). The primary test
difference at 30 s is (116 − 326) / 2,200, or −9.5 points, with
recalibration in each bootstrap draw. The two error rates count affected
queries per hour. The primary settings met both tolerances with 25
versus 48 queries with other errors in 97.90 hours. Family links,
condition weights and the 60 recordings at 60 s limit the comparison.

## Sources

Checked the cited passages, dates, authors and bibliographic links
against the primary texts listed in the two articles. Wang, Ellis and
the two Six papers support the design comparisons. Sonnleitner,
Schwarz and Fourer, Quirante Catalán, Cortès and Ayari concern different
material, tasks or scoring. Keep the distinctions in the
[source notes](paper/prior-work.md). No priority claim or external
implementation comparison. The Columbia link for Wang failed here.
We linked the same paper at Princeton in both articles and the guide.

## Repeating the work

**The tested route needs a complete checkout and the three original
archives. Public availability remains unverified.** The
[recipe](unmixdb-window-test.md) distinguishes three checks.

- [1062](../experiments/1062-public-repeat-results.md) built six indexes
  offline at `1ac54319`. Since then the runner acquired its Python 3.11
  check and the later replay gained its own script and tests. The Rust
  workspace inputs and reference digest list are unchanged at `f04595d6`.
  Here a tracked subset built offline for the explicit Linux host target.
  The list has 843 entries and the expected digest. All 34 comparisons
  on the saved score and two replays match the recorded summary and
  versions. No fresh audio generation, indexing or searching.
- The [kit](README.md#the-public-half-as-a-kit) exports from the design
  and six evidence files. Its separate 40 comparisons passed in 1021.
  We clarified how to reach those inputs from each route. A new key
  changes identifiers. No export or bundle access in this audit.
- The subsequent [1070–1072 replay](../research/2026-12-22-hit-sufficiency.md)
  needs the complete runner directory and a particular score digest.
  We checked its saved aggregates. Private scoring, timing, judgements
  and the engine comparison cannot be independently regenerated from
  this kit. The saved 0931 check is a pool of values. Of 716 numerical
  tokens, 215 match that pool, 197 cite a covered study without a match
  and 304 cite other sources. All passed the text check. Added row
  checks catch swaps in the public column and the 187-hit baseline.

Before release, build and run from the exact sanitised distribution,
including Git metadata for the runner, workspace and lockfile, embedded
resources, Python imports and digests. Check the historical references,
source links and install commands there. The download route and macOS
remain untested end to end. Separate the website build inputs from
what readers need to generate and score queries.

## What the site would distribute

The static build contains 11 pages and 139 files. No maps, external
page requests, private evidence bundle, key or links to the three
withheld files were found. The material page renders manifest fields
and digests. Its manifest link points to the repository. The website
workflow publishes only on manual dispatch. Draft marks and `noindex`
are present on both articles, findings, questions and the personal page.
They offer no access control.

- **D21.** Keep `material.jsonl`, `opportunity.jsonl.gz` and
  `evidence.jsonl.gz` withheld. The window article’s Figure 1 needs a
  separate decision. [Astro reads](../../website/src/lib/research-figures.ts)
  the 0851 play rows at build time and [links to them](../../website/src/components/research/FigurePhase.astro)
  from the counts table. If only the plot is approved, build from
  approved phase bins and link to those bins. Verify both steps from
  the sanitised checkout. Figure 2 contains private aggregate margins.
  Review the links to its points and 0794 too.
- **Interactive guide.** [Decision 22](../decisions-queue.md#22-publishing-the-figure-data-and-an-audio-excerpt-since-2026-12-20)
  approves the figure data and credited 20 s excerpt for the site.
  The remaining licence question under D21 concerns the guide’s Figure 2.
  Its three `fig2-grid` downloads and `/data/grid.json` contain
  measurements from Toucan 2010 and Break the Mixter volume 1, including
  non-commercial sources. Figure 3 contains aggregate private rates.
- The Toucan release page credits the remix under CC BY 4.0. Opus and
  AAC contain the 20 s excerpt. The analysis PCM has 167,040 samples at
  8 kHz, including 0.384 s before and 0.496 s after the excerpt.
  We corrected its attribution and description. After the audit the
  author approved the margins on 24 December 2026. Keep the credit
  alongside all formats.
- The approved Knowledge Magazine example includes the tracklist and
  search output, without mix audio. The full Figure 4 download also
  includes the possible unplayed remix, anonymous weaker matches and
  a command using a link with the old year. Review these extra fields
  against the intended disclosure before release. The guide dates the
  mix to April 2001.
- **Source credits.** The material page now credits the five example
  files and links to the two downloads containing their source notices.
  We removed the links to the wider 0820 manifest and internal brief.
  Keep both out of the public distribution unless separately approved.
- The 60 figure files and four audio-directory files matched their
  source bytes. The browser also receives four smaller JSON files.
  Review the actual output again after any input change. The two
  download directories are copied recursively. Separately review
  source and history for private names, paths, links and derived data.
  The static build checks cannot clear a repository for publication.

## Reading the site

**Ready for author review.** The home example, usage, guide and research
pages worked in offline Chromium. Checked keyboard and touch controls,
reduced motion, local links and fragments, both themes, four widths
and captures at 390 and 1,280 px. The nine article tables, 160 phase
markers, 12 signed bars, kit commands and 11 recipe blocks agree with
their inputs. Both static plots and the point table regenerated exactly.
These checks do not certify every browser, assistive technology or
external URL. Repository links resolve to paths here. Their public
destinations were not tested.

**Optional polish.** Give the research links a stable revision once
the distribution exists. Check long tables on a physical phone and
read the figure alternatives with a screen reader.

**Future studies.** Independent short plays timed by ear, shared passages
from new families and a prospectively weighted engine comparison would
answer different questions. None is needed to describe these results.
Keep the reserved material closed and the product decisions unchanged.
