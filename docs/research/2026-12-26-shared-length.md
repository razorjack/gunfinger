# Shortening the copies without changing the observation

On the same 288 partial 24 s queries, shortening the shared interval
from 18 to 12 s gave **195 more clean answers under shifted** and
146 more under default. Both rules still identified the source every
time. All 93 affected queries under shifted had the unique part first.
The same length at the other end produced none.

[Registration](../experiments/1200-shared-length.md),
[results by index](../experiments/1201-shared-length-results.md)
and [commands and checks](../session-197-checklist.md).

## What changed

[1150](2026-12-26-shared-signals.md) generated 24 families of pulsed
tones. In each, A plays and B and C contain the same 30 s from A.
D is unrelated. We reused the two 24 s partial cues, each after 2 or
6.992 s of silence, as cuts, isolated fades and blends. Both ramps
last 3 s. The background, gains, padding and all query bytes are fixed.
The two placements differ by 312 hops. The frequency groups contain
eight different families each.

We changed only B and C, using separate catalogues for the two sides.
All times below are in A. The original copy covers [36,66) s in A,
starting at 40.5 s in B and 44.752 s in C. The offsets are exactly
36,000 and 70,016 samples at 8 kHz.

| Unique part | Cue in A | Original shared part in cue | Retained at 12 s | Restored |
|---|---|---|---|---|
| Before | [30,54) | [36,54) | [42,54) | [36,42) |
| After | [48,72) | [48,66) | [48,60) | [60,66) |

For each length the copy meets the same outer cue edge. We restored
the rest from each file’s own stream. All context outside the cue,
including another 12 shared seconds, stays identical. The unshared
part inside grows as the shared part shrinks. We also move a splice
relative to the windows, pulses and fades. The observation stays fixed
while the distribution of evidence in the references can change.

The generator checked whole references in cue coordinates. Substituting
either alternative with the original fades and bed matched the retained
interval exactly and always changed the whole cue's waveform somewhere.
A second check on the WAVs found 1,120 incidental equal values in
13,824,000 restored sample positions across both alternatives and all
edits, none directly against the retained edge. Copy length measures the
interval we edited. Some individual sample values can agree by chance.

## What we counted

The release CLI searched each four-file catalogue and its three-file
counterpart without A. Numbered inputs preserve file order. Each rule
ran separately. We froze reports before matching the numbers to roles.
We verified the 1150 hashes, both historical score files, every repeated
18 s file decision and segment evidence including the shifted counts.
Every side, length and rule returned all 144 unshared positives cleanly
with A, including 48 cuts. Without A all 144 were blank. All 144
unrelated controls were blank on both indexes. Controls repeat across
catalogues. There were no unrelated names anywhere.

Count each confident file once per query, expanding grouped copies.
Only indexed A earns credit. A clean answer names A alone. Every
affected query names B or C, sometimes both. With A present every error
was a co-report. With A omitted those calls stood alone and the rest
were blanks. There is no source credit opportunity on omission.

## Paired changes

Each row compares the same 288 queries with their 18 s answers.
No query gained a relative, swapped relatives or lost a source in these
comparisons. All 24 families lost wrong pairs and gained clean answers
under both rules at every shorter length. The two numbers in each
file column count drops with A present / omitted. Each query cleared
means one clean answer gained with A and one extra blank without A.

| Copy | Rule | Queries cleared | B dropped | C dropped |
|---:|---|---:|---:|---:|
| 15 s | Default | 72 | 73 / 73 | 72 / 72 |
| 15 s | Shifted | 48 | 50 / 49 | 48 / 48 |
| 12 s | Default | 146 | 152 / 152 | 147 / 147 |
| 12 s | Shifted | 195 | 218 / 217 | 198 / 198 |
| 9 s | Default | 192 | 192 / 192 | 192 / 192 |
| 9 s | Shifted | 288 | 288 / 288 | 288 / 288 |

At 12 s both rules cleared the same 99 queries. Default alone cleared
47, shifted alone 96 and neither 46. The 96 were already clean by
default at 18 s. The 47 still named relatives under shifted. The two
rules therefore differed by 49 in the number cleared. The same
transitions held without A, with blanks in place of clean answers.

Switching from default to shifted dropped no relative and gained or
lost no source. The added pairs below affected 24 families at 18 and
15 s and 23 at 12 s. Removing A changed no affected status or default
relative. Under shifted it added one B at 15 s and one at 12 s on
already affected queries, with no drops. Both added files were
unreported with A present. The reports cannot establish why.

| Copy | Newly affected | B added present / omitted | C added present / omitted |
|---:|---:|---:|---:|
| 18 s | 96 | 96 / 96 | 96 / 96 |
| 15 s | 120 | 119 / 120 | 120 / 120 |
| 12 s | 47 | 30 / 31 | 45 / 45 |
| 9 s | 0 | 0 / 0 | 0 / 0 |

## Which placements still named a relative?

Cells give **affected queries (wrong pairs)** with A. The blocks
partition the same queries. Each cell has the same counts without A
except the extra shifted B at 15 s (unique after, earlier blend, upper
band) and at 12 s (unique before, earlier cut, upper band). Both add
one pair only. At 9 s every cell was zero.

| Condition | Queries | Default 18 | Shifted 18 | Default 15 | Shifted 15 | Default 12 | Shifted 12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Before, 2 s | 72 | 72 (144) | 72 (144) | 0 (0) | 48 (96) | 0 (0) | 47 (75) |
| Before, 6.992 s | 72 | 48 (96) | 72 (144) | 48 (96) | 48 (96) | 46 (85) | 46 (85) |
| After, 2 s | 72 | 0 (0) | 72 (144) | 0 (0) | 72 (143) | 0 (0) | 0 (0) |
| After, 6.992 s | 72 | 72 (144) | 72 (144) | 72 (143) | 72 (143) | 0 (0) | 0 (0) |
| Cut | 96 | 72 (144) | 96 (192) | 48 (96) | 96 (192) | 23 (44) | 46 (84) |
| Fade | 96 | 72 (144) | 96 (192) | 48 (96) | 96 (192) | 23 (41) | 46 (75) |
| Blend | 96 | 48 (96) | 96 (192) | 24 (47) | 48 (94) | 0 (0) | 1 (1) |
| Broad | 96 | 64 (128) | 96 (192) | 40 (80) | 80 (160) | 16 (32) | 33 (65) |
| Lower | 96 | 64 (128) | 96 (192) | 40 (79) | 80 (159) | 14 (23) | 28 (43) |
| Upper | 96 | 64 (128) | 96 (192) | 40 (80) | 80 (159) | 16 (30) | 32 (52) |

## Third windows and boundary effects

[ADR 0028](../adr/0028-windows-every-5-s-on-one-search.md) requires
240 hits in at least three 10 s windows on one grid. The shifted rule
also accepts the grid offset by 5 s. Consider the 12 s copies in
query time.

- Unique before, early onset gives [14,26) s. Only the shifted grid
  has two internal boundaries, at 15 and 25 s. All 75 confident
  pairs with A had two original and three shifted windows.
- Unique before, later onset gives [18.992,30.992) s. The boundaries
  at 20 and 30 s are now on the original grid. All 85 confident pairs
  had three original and two shifted windows.
- Unique after gives [2,14) or [6.992,18.992) s. Neither grid has two
  internal boundaries. No relative passed on either index.

Every shifted addition over default at every length still had at least
240 original hits but too few original windows. At 18 s, 191 pairs
passed both placements on the same segment, 193 only the original
and 192 only the shifted placement, on each index. At 15 and 12 s
none passed both. No confident relative needed a grid on which the
digital copy itself intersected fewer than three windows.

For each pair lost against 18 s, inspect the shorter report for that
file. Count a window shortfall first if any eligible grid retained
240 hits. Otherwise count a hit shortfall if any grid had three windows.
“Both” means neither minimum was reached on any reported eligible grid.
Unreported files have unknown evidence. Each cell gives present / omitted.

| Copy | Rule | Windows | Hits | Both | Unreported |
|---:|---|---:|---:|---:|---:|
| 15 s | Default | 141 / 141 | 0 / 0 | 2 / 2 | 2 / 2 |
| 15 s | Shifted | 90 / 90 | 0 / 0 | 5 / 5 | 3 / 2 |
| 12 s | Default | 247 / 250 | 10 / 10 | 25 / 25 | 17 / 14 |
| 12 s | Shifted | 335 / 337 | 17 / 17 | 35 / 35 | 29 / 26 |
| 9 s | Default | 176 / 179 | 0 / 0 | 162 / 162 | 46 / 43 |
| 9 s | Shifted | 258 / 261 | 0 / 0 | 214 / 211 | 104 / 104 |

These are file comparisons. A new search can change discovery,
alignment, suppression and which hits count. The analysis uses 128 ms
Hann frames at 16 ms steps. Frames and peak pairs can cross a splice.
At 12 s, 104 of 160 confident relative segments with A extended past
a copied edge, by at most 52.75 ms. The reported track start minus
query start differed from the unit-speed map by at most 13.48 ms.
Segment spans do not locate the individual hits.

A descriptive check between the two shorter conditions illustrates
the limit of the counts. From 15 to 12 s default dropped 154 pairs
and added none per index. Shifted dropped 319 and added one per index.
The new call was in a blend and had fewer hits on both grids, but
the shifted count reached a third window. Nested digital copies need
not give nested decisions. No extra searches were run.

## Limits

The [earlier 15 s cues](2026-12-26-shared-signals.md) also shared 12 s.
Shifted gave 218 clean answers there, against 195 here. Those queries
had different intervals, ramps relative to the copy and only 3 s of
unique audio. The comparison between studies cannot isolate total
duration. This study changes the shared interval in the references
while keeping 24 s of observed audio fixed. It cannot determine an
exact minimum from four lengths and two placements. The same 24
synthetic families supply all conditions, with repeated cuts and
overlapping source intervals. There is no independent confirmation
or estimate for real mixes, natural versions or larger catalogues.
Keep D1, D7 and the reserve unchanged.
