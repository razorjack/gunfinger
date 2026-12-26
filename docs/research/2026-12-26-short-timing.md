# A full window later, the same cue can give a different name

[1260](../experiments/1260-short-timing.md) and [commands](../session-203-checklist.md).
The two 10 s grids keep their positions relative to a cue delayed by 10 s.
The search also has to find a chain and measure it again. In the primary
comparison, shifted with A and no extra samples, 28 of 40 changes in
whether the source appeared involved a chain at only one placement.
For ten more, moving the first refinement frame back by less than a hop
on the later fit restored the earlier winning hits and threshold result.
This answers a question about a local count. We never changed a report.

The starting phase matters even when both members of a pair share it.
On the side with unique samples first, adding 64 samples **increased**
early shifted credits from 93 to 138. On the other side it **decreased**
them from 140 to 97. Both higher counts occurred when the cue lined up
with A. Across the two sides the totals of 233 and 235 almost hide this
reversal. See [1263](../experiments/1263-short-phase.md) for what the
experiment can separate.

## What appeared in each answer

Each row represents 288 pairs in 24 reused synthetic families. A is the
source. B and C both contain the same 12 s of the 15 s play. A blank
has no confident file. Count each role once, including copies reported
alongside A. Columns give early → late query counts. Phase is the extra
samples added to both placements. See [1261](../experiments/1261-short-results.md)
for changes in B and C and [1262](../experiments/1262-short-fits.md)
for attribution.

| Index | Rule | Phase | A alone | A with copies | Copies alone | Blank | Filled | New blank | Changed | Families changed |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| With A | Default | 0 | 116 → 113 | 12 → 10 | 0 → 1 | 160 → 164 | 5 | 9 | 17 | 13 |
| With A | Default | 64 | 120 → 117 | 11 → 9 | 0 → 0 | 157 → 162 | 5 | 10 | 16 | 13 |
| With A | Shifted | 0 | 218 → 207 | 15 → 12 | 5 → 7 | 50 → 62 | 13 | 25 | 44 | 20 |
| With A | Shifted | 64 | 215 → 207 | 20 → 13 | 0 → 0 | 53 → 68 | 20 | 35 | 63 | 21 |
| Without A | Default | 0 | 0 → 0 | 0 → 0 | 12 → 11 | 276 → 277 | 1 | 2 | 5 | 3 |
| Without A | Default | 64 | 0 → 0 | 0 → 0 | 14 → 9 | 274 → 279 | 0 | 5 | 5 | 3 |
| Without A | Shifted | 0 | 0 → 0 | 0 → 0 | 20 → 19 | 268 → 269 | 2 | 3 | 9 | 4 |
| Without A | Shifted | 64 | 0 → 0 | 0 → 0 | 23 → 13 | 265 → 275 | 1 | 11 | 12 | 5 |

Omitting A changed no confident B/C set at phase 0. At +64 the early
search without A named an extra copy on three queries under each rule.
The late sets agreed across catalogues. We searched both catalogues
separately because dropping a file can change discovery.

## Paired gains and losses

Read each cell as additions / drops of individual files. Each join
contributes 96 pairs, each onset 144. The first onset is 2 s and the
second 6.992 s before adding the phase and the 10 s delay. All unplayed
copies were on the side with 3 s unique first. These repeated cuts,
fades and blends do not give independent trials.

| Index | Rule | Phase | Files | Cut | Fade | Blend | First onset | Second onset |
|---|---|---:|---|---:|---:|---:|---:|---:|
| With A | Default | 0 | A | 0/2 | 1/1 | 3/6 | 0/0 | 4/9 |
| With A | Default | 0 | B/C | 1/1 | 1/1 | 1/0 | 0/0 | 3/2 |
| With A | Default | 64 | A | 0/0 | 1/0 | 4/10 | 0/0 | 5/10 |
| With A | Default | 64 | B/C | 0/0 | 0/0 | 0/2 | 0/0 | 0/2 |
| With A | Shifted | 0 | A | 4/6 | 6/5 | 3/16 | 9/18 | 4/9 |
| With A | Shifted | 0 | B/C | 2/2 | 1/3 | 1/0 | 1/3 | 3/2 |
| With A | Shifted | 64 | A | 5/7 | 7/7 | 8/21 | 15/25 | 5/10 |
| With A | Shifted | 64 | B/C | 1/2 | 0/2 | 0/4 | 1/6 | 0/2 |
| Without A | Default | 0 | B/C | 1/1 | 1/1 | 1/0 | 0/0 | 3/2 |
| Without A | Default | 64 | B/C | 0/1 | 0/1 | 0/3 | 0/0 | 0/5 |
| Without A | Shifted | 0 | B/C | 2/2 | 1/3 | 1/0 | 1/3 | 3/2 |
| Without A | Shifted | 64 | B/C | 1/3 | 0/3 | 0/5 | 1/6 | 0/5 |

At both phases every default change on partial cues occurred at the
second onset. At the first onset the 15 s cue occupies two original-grid
windows at either placement within the 33 s query. The second grid
can still count three windows there.

## Controls

Both rules reproduced all 48 historical clean 24 s positives. Across
2,880 short comparisons with the original duration, adding 10 s only
at the end changed no reported segment. No unrelated name appeared.
Each row below repeats 144 pairs per control in the same 24 families.
Unrelated cues always gave blanks, as did unshared cues without A.

| Rule | Phase | Unshared A early → late | Gained | Lost |
|---|---:|---:|---:|---:|
| Default | 0 | 67 → 62 | 0 | 5 |
| Default | 64 | 58 → 61 | 5 | 2 |
| Shifted | 0 | 134 → 125 | 0 | 9 |
| Shifted | 64 | 84 → 94 | 19 | 9 |

On fully shared cues all indexed versions of the passage are compatible.
Any one of them reproduces the observation. The files column counts
query-file pairs. Changed counts queries where the set differs.

| Index | Rule | Phase | Files early → late | Added | Dropped | Changed | Blank early → late | Filled | New blank |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| With A | Default | 0 | 198 → 192 | 0 | 6 | 3 | 76 → 79 | 0 | 3 |
| With A | Default | 64 | 174 → 182 | 15 | 7 | 12 | 80 → 80 | 2 | 2 |
| With A | Shifted | 0 | 390 → 379 | 3 | 14 | 11 | 9 → 15 | 0 | 6 |
| With A | Shifted | 64 | 289 → 312 | 50 | 27 | 42 | 16 → 18 | 3 | 5 |
| Without A | Default | 0 | 131 → 127 | 0 | 4 | 3 | 76 → 79 | 0 | 3 |
| Without A | Default | 64 | 119 → 122 | 8 | 5 | 12 | 80 → 80 | 2 | 2 |
| Without A | Shifted | 0 | 256 → 251 | 3 | 8 | 10 | 9 → 15 | 0 | 6 |
| Without A | Shifted | 64 | 206 → 217 | 26 | 15 | 40 | 17 → 18 | 4 | 5 |

These observations measure sensitivity on the original synthetic
calibration material. They establish neither a field rate nor a
preference between rules. The two placements share the same samples.
The two phases differ in analysis alignment and distance from exact
window boundaries.
