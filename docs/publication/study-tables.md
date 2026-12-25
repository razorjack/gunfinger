# UnmixDB study tables, version 1

**Local candidate.** The site uses [20 aggregate bins](paper/figures/figure-1-bins.json)
for the public panels of Figure 1. The [publication decision](../decisions-queue.md#decided)
includes the 702 results with exact timings. Review the reduced material
and opportunity fields before release. Keep the key, original named rows,
digest list and legacy kit private.

The [recipe](unmixdb-window-test.md) uses sets 044, 222 and 281 of
[UnmixDB v1](https://doi.org/10.5281/zenodo.1422385) by Diemo Schwarz
and Dominique Fourer (2018), based on the [JKU Mixotic collection](https://www.cp.jku.at/datasets/fingerprinting/).
See also Sonnleitner, Arzt and Widmer (2016), *Landmark-based Audio
Fingerprinting for DJ Mix Monitoring*. The deposit lists CC BY-NC-ND 4.0.
Gunfinger selected and joined the excerpts, varied the duration and fades
and measured the results. Source rights and any permission to distribute
these outputs remain separate questions.

## Local procedure

From the checkout root with Python 3.11 or newer, set `R` to the saved
1062 run and `S` to a protected scratch directory. Use a fresh study key
outside the output directory. Never use a bundle key. The first command
creates a new directory and bins file and creates the key if absent.

```sh
umask 077
tool=scripts/analysis/study_tables.py
plot=docs/publication/paper/figures/figure-1-bins.json
python3 -IBS "$tool" make "$R" "$S/candidate" --key "$S/private/key" \
  --original docs/experiments/data/0851-unmixdb-window-plays.json --bins "$S/figure-1-bins.json"
cmp "$S/figure-1-bins.json" "$plot"
python3 -IBS "$tool" verify "$R" "$S/candidate" --key "$S/private/key" --bins "$plot"
python3 -IBS "$tool" recount "$S/candidate" --bins "$plot"
```

Only the archival comparison uses `--original`. The generator pins the design,
whole digest list, score and concatenation of the six JSONL files in
present, fold 0 through 4 order. Other byte layouts need separate review.
Verification rebuilds and compares every byte, including the manifest and
directory membership. No search runs. Keep the key to reproduce the IDs.
Losing it requires a new export. No mapping is written.

## What each row means

Files use UTF-8 JSON Lines, sorted by serialized bytes with sorted object
keys and LF endings. The manifest fixes the version, settings, row counts,
byte counts and SHA-256 values. IDs use the first 128 bits of HMAC-SHA256
with distinct domains for renders, target groups and files within a render
and arm. The key stays local. Neither keys nor row positions encode catalogue
order. Identical candidate summaries retain their multiplicity.

- **study-material.jsonl** has 702 unique `query` IDs and 117 `target`
  groups. Each group has one `cut` and one `fade` at each `length_seconds`
  of 15, 20 and 25. `start_sample` counts from zero in the generated
  query at 44,100 Hz. The label starts at the splice, including the first
  sample of a fade. Linear fades occupy the first and last three seconds
  inside the label. Playback speed is 0.97 times normal throughout.
  Each group shares one phase and surrounding passage. Context IDs,
  source positions, fold numbers and input labels stay local.
- **study-plays.jsonl** joins once by `query`. `phase_seconds` is label
  onset in seconds modulo ten, rounded to six decimals as in 0851.
  `found` has nine binary positive-overlap results on indexed targets.
  Zero means no credited event. There are no missing outcomes.
  `share_of_grid_starts_L240` and `share_of_grid_starts_either_L240`
  integrate the passing fraction over one ten-second period, for a
  single start and for that start or five seconds later. Use the first
  search's measured target hits inside the label, split at every window
  crossing and half-period counterpart, test interval midpoints and
  weight by interval length. No such fit gives zero. Both shares retain
  all six decimals from `window_rules.found_shares`.
- **study-opportunity.jsonl** has one row per query, arm (`indexed`
  or target fold `omitted`) and search grid (`first` or `second`, shifted
  by five seconds), including empty candidate lists. The position within
  `candidates` identifies a fit. `file` links fits across both searches
  only within that query and arm. `target` means the exact file.
  `hits`, `windows`, query-relative `start_seconds` and `end_seconds`,
  fitted speed ratio `speed` and `key_locked` describe the native detection.
  All retained detections are included. The kit floor is three hits.
  `measured` indicates a vector was available locally (40 entries within
  ±25 frames, no clamps here). Only measured first fits have `replay`.
  Each rule has a list of [strength, span] pairs with span in query seconds
  or null for no span. Zero strength cannot pass. No hit vectors,
  reference times or residuals are included.

## Recounts and limits

For each setting in the manifest, accept a span when strength reaches
the number after `@`. Merge overlapping spans per file. Credit a target
on positive overlap or, separately, intersection over union at least 0.30.
See [methods](paper/methods.md) and [scorer](../../scripts/analysis/unmixdb_window_score.py).
The nine flags use these settings.

| Setting | Strength |
|---|---|
| L@240, L@187 | Native first hits in at least three windows |
| L+S@240 | Same test on each native search, union of passing spans |
| L2r@240 | First fit recounted at zero and five seconds, three windows on either grid |
| W2@187 | First grid hits in at least two windows |
| V3@200 | Distinct entries across both placements on one fit with at least three occupied windows combined |
| A15@187 | First grid hits spanning at least 15 seconds |
| S15@187 | First grid hits occupying at least 15 one-second bins from the first counted hit |
| Z20@114 | Largest count in 20 seconds in the densest residual band without grid selection |

Recount also tests L2r@198, W2@240 and V3@240. It needs only the tables,
manifest, plot bins and analysis code. It checks the file digests, group
sizes, both scores, control outcomes, totals, selected condition counts,
paired rescues and pooling, placement count and all public markers.
The manifest detects accidental changes. Authenticating the inputs requires
the separate local verification. The plot pools cuts and fades by duration
and phase in [s, s+1) for integer s from 0 through 9. It includes the
468 renders of 15 and 20 seconds. The 25-second renders do not appear.

The recipe reconstructs bin membership by target ordinal. When a rule
finds every play in a bin or misses them all, the count reveals each
play's outcome. For example, L@240 misses all 22 renders of 15 seconds
in [0, 1). Of the 80 plotted counts, 15 are zero or equal to the bin
size. Summing the sizes for those counts gives 354 of 1,872 play and
rule outcomes. Counting each affected bin once across rules gives 186
of 468 plays with at least one inferable outcome. The same inference
is possible from the chart's existing counts table.

The six renders share a target. Original bootstrap draws index sorted
source names. Sorting by opaque ID changes which targets the same random
indices select. Local verification restores the original order in memory
for the two overall contrasts. Use the original scorer and paired scripts
for exact historical intervals and all 27 settings. Verifying hit selection,
continuous placement, frozen-entry tests or strict retention needs local
vectors. Unretained candidates cannot be reconstructed. Neither the 34
runner checks nor the 40 legacy checks are a property of the reduced files.

**Linkage is reproducible.** The published seed and draw order recover
all 117 target ordinals from either exact onset or six-decimal phase.
With the source archives a reader can associate them with filenames.
The key cannot prevent this. Counts, spans and speeds also allow joins
to other outputs. Review all proposed files together, including history,
old manifests, source links, archives and caches. On 25 December the
author accepted this linkage for the UnmixDB measurements. Check the
actual release files and credits. Do not describe the rows as anonymous.
