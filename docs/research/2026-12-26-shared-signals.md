# What a shared passage tells us about a file

[Registration 1150](../experiments/1150-shared-signals.md) and
[commands](../session-192-checklist.md).

In [0990](../experiments/0990-version-order.md) an unindexed splice
could reproduce the very transition that identified a version. On
music, requiring waveform agreement lost 137 of 279 correct names
([1001](../experiments/1001-version-results.md)). A correct file and a
wrong one can both appear in a single answer. Counting only whether
the correct file appears hides the second outcome
([1042](../experiments/1042-scoring-results.md)). The catalogue inventory
in [1052](../experiments/1052-passage-inventory-results.md) left no
independently verified families.

Here we know exactly what was copied. The generator assigns a separate
SHAKE256 stream to each seed and role. A family has four 84 s references,
A through D. A supplies 30 s of samples copied at two other offsets in B
and C. All the remaining audio is generated independently, including
an unindexed negative N and a second signal for the blends. The same
family supplies all five kinds of query. Each family has its own two
indexes, so an input in one family never enters another family's search.

| Cue | Source | Duration shared with each relative at 15 / 24 s | Evidence that distinguishes A |
|---|---|---|---|
| Before | A | 12 / 18 s | First 3 / 6 s |
| After | A | 12 / 18 s | Last 3 / 6 s |
| Identical | A | 15 / 24 s | None |
| Private | A | 0 / 0 s | Whole cue |
| Negative | N | 0 / 0 s | No indexed source |

On identical cues, substituting B or C at its known offset produces
exactly the same samples. The gain envelope, other signal and padding
are fixed. Even with A absent there are two indexed explanations for
the observed samples. In the partial cues both substitutions change
the result. This guarantees a sample difference at the aligned positions.
It does not guarantee that the matcher retains that evidence.

## What varies together

- The three groups of eight seeds have chirp starting frequencies in
  [220,3500), [200,1900) or [1650,3600) Hz. The sweep can move by up
  to 128 Hz. Pulse edges also contribute energy outside these ranges.
  These are different families, so a group difference cannot be
  attributed solely to frequency.
- At each duration we reuse the same cut for all joins and placements.
  Each fade takes 3 s at either end. The blend adds the complementary
  gain of one other signal during the ramps. It has no other context.
  The two placements differ by 312 analysis hops (4.992 s). The
  15 s cut can fit inside two original windows at the earlier onset.
  At that duration the distinguishing samples all lie in one ramp.
  Changing duration changes both the source interval and overlap length.
- Cues within a family overlap. The two sides of the common passage
  use its beginning and end. The identical cue starts at its beginning.
  The private and negative cuts start 2 s into their respective signals.
  Longer cuts can contain shorter ones. The counts describe a census
  of the fixed design. Repeated placements do not add independent families.

## What counts

The release CLI indexes each library separately. Removing A can change
first-pass posting exclusions, so we search the same WAV again.
The two rules each run a complete search. Within either index, the
shifted option recounts the first search's hits with another placement
([ADR 0028](../adr/0028-windows-every-5-s-on-one-search.md)).
It never adds hits from different placements to reach 240. A segment
needs three windows on the placement that supplies those hits.

We count files in confident plays in the JSON report, expanding
`same_audio` and counting a file once. There is one target per query,
and credit is for identifying the file anywhere in the query. There
is no timing tolerance or additional credit by title. An omitted file
is outside the recall denominator. A blank has no confident file.
The hit summaries use the maximum original-grid count per query and
file among the reported segments, including possible ones unless
restricted to confident segments. Unreported evidence is unknown.

## Partial overlap

[1151](../experiments/1151-shared-signal-results.md) gives the totals.
The table counts A with the source indexed. The last two columns apply
to each index separately. A query can contribute two B/C files, even
when A also appears. Rows within each block partition the same 576
partial queries. Each cell gives default / shifted.

| Condition | Queries | A | Queries with B or C | B/C file errors |
|---|---:|---:|---:|---:|
| 15 s | 288 | 128 / 233 | 12 / 20 | 12 / 22 |
| 24 s | 288 | 288 / 288 | 192 / 288 | 384 / 576 |
| Unique before | 288 | 202 / 237 | 132 / 164 | 252 / 310 |
| Unique after | 288 | 214 / 284 | 72 / 144 | 144 / 288 |
| Cut | 192 | 144 / 181 | 77 / 104 | 149 / 201 |
| Fade | 192 | 143 / 180 | 77 / 104 | 149 / 201 |
| Blend | 192 | 129 / 160 | 50 / 100 | 98 / 196 |
| Onset 2 s | 288 | 144 / 249 | 72 / 152 | 144 / 298 |
| Onset 6.992 s | 288 | 272 / 272 | 132 / 156 | 252 / 300 |
| Broad | 192 | 143 / 186 | 70 / 107 | 134 / 205 |
| Lower | 192 | 134 / 160 | 68 / 103 | 132 / 199 |
| Upper | 192 | 139 / 175 | 66 / 98 | 130 / 194 |

All 24 families gained source identifications and all 24 gained wrong
files. At 15 s only five families had wrong files under either rule,
and three had additions. At 24 s shifted named both relatives on every
partial query. The 18 shared seconds alone can support a strong match
even when another six seconds distinguish A from both alternatives.

A further cross-tabulation explains why counting only misses or only
replacements would give a different impression. Of 105 new A answers,
102 named A alone and three also named a relative. Of 212 previously
correct answers naming A alone, 96 acquired relatives. That leaves
116 still naming A alone and brings the total naming A alone to 218.
Five other queries in two families went from blank to a relative
without A. All five were 15 s cues with unique samples at the start.

## Sensitivity on the same cues

Each comparison counts changes in both directions. The file changes
again hold separately with and without A. Only the present arm has
an opportunity to identify A.

| Change | Rule | A gained | A lost | B/C added | B/C dropped | Newly affected queries |
|---|---|---:|---:|---:|---:|---:|
| Cut to fade | Default | 0 | 1 | 0 | 0 | 0 |
| Cut to fade | Shifted | 3 | 4 | 0 | 0 | 0 |
| Fade to blend | Default | 1 | 15 | 0 | 51 | 0 |
| Fade to blend | Shifted | 2 | 22 | 0 | 5 | 0 |
| Later onset | Default | 128 | 0 | 156 | 48 | 84 |
| Later onset | Shifted | 25 | 2 | 5 | 3 | 5 |

There are 192 paired queries per join comparison and 288 per placement
comparison. Isolation and competition had different effects here. The
blends in [1081](../experiments/1081-mixing-results.md) and
[1111](../experiments/1111-blend-results.md) used music, other ramp
lengths and surrounding audio. These counts cannot establish how a
change in the search would affect those blends.

## Evidence on partial cues

The median and maximum below use the original grid, even when the
shifted grid decided confidence. Each file contributes at most one
maximum per query. Counts include neither unreported candidates nor
zeros imputed for missing evidence.

| File and segment selection | Present count | Median | Maximum | Omitted count | Median | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| A, reported | 540 | 682 | 1,129 | – | – | – |
| B/C, reported | 1,051 | 414 | 866 | 1,050 | 415.5 | 866 |
| B/C, default confident | 396 | 531.5 | 866 | 396 | 533 | 866 |
| B/C, shifted confident | 598 | 527.5 | 866 | 598 | 529 | 866 |
| B/C, shifted additions | 202 | 518 | 866 | 202 | 518.5 | 866 |

For each addition the strongest confident segment had two original
windows and three shifted windows. In both indexes the strongest
addition was on a clean 24 s cue with the distinguishing 6 s at the end.
The segment began 4.5 ms before the copied interval and ended 17.779 s
after its start. The fitted start in the unplayed reference was within
0.3 ms of the known map. With the earlier onset, both grids counted
866 hits, but only the shifted grid reached three windows. With the
later onset the original grid reached three and the shifted grid two.
At 15 s the strongest addition reached 370 hits on each grid, again
in two and three windows respectively. These are counts, without a
claim that the two grids selected exactly the same hit entries.

## Reuse and limits

Keep partial cues separate from identical observations and retain the
unshared controls. A method that merely suppresses names can lose useful
credits, including on cues without shared samples. Compare the same
query-file pairs and source losses within families in any later study.
The scripts retain the diagnostic segments and both per-query outcomes
for that purpose. The reserve uses the same generation process with
different streams. It has not been generated or searched.

This small-library calibration uses digital copies at unit speed,
a single source direction and fixed offsets. It does not sample the
prevalence of sharing, losses across codecs, analogue playback or
unseen music. The 24 families are generated signals. They do not
supply the independent recordings required by D1 or D7.
