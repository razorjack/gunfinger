# 1261. Moving a short play by one window changes confident names

[1260](1260-short-timing.md) at `1eb8d44f`, [commands](../session-203-checklist.md)
and [breakdowns](../research/2026-12-26-short-timing.md). All checks
passed on 17,280 reports. No exclusions. Each row pairs the same 288
partial cues from 24 synthetic families. Phase is the extra delay in
samples on both sides of the comparison. Move the cue 10 s within 33 s.
Count queries changing any confident file and families with a change.

| A indexed | Phase | Changed | Families | A early | Late | Gained | Lost | Blanks early → late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Default | 0 | 17 | 13 | 128 | 123 | 4 | 9 | 160 → 164 |
| Default | 64 | 16 | 13 | 131 | 126 | 5 | 10 | 157 → 162 |
| Shifted | 0 | 44 | 20 | 233 | 219 | 13 | 27 | 50 → 62 |
| Shifted | 64 | 63 | 21 | 235 | 220 | 20 | 35 | 53 → 68 |

The primary prediction of a source change held. Of 44 changed answers
35 changed A alone, four changed copies alone and five changed both.
One replaced B with A. Two lost A and C together, leaving only B.
There were 25 new blanks and 13 filled. A alone fell from 218 to 207.
The [majority recovery prediction failed](1262-short-fits.md).

Count B and C separately even beside A. All confident copies occurred
with the shared part last. No B-for-C swaps. Affected means either copy.

| Index | Rule | Phase | Files early → late | Added | Dropped | Affected early → late | New | Cleared |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| With A | Default | 0 | 12 → 13 | 3 | 2 | 12 → 11 | 1 | 2 |
| With A | Default | 64 | 14 → 12 | 0 | 2 | 11 → 9 | 0 | 2 |
| With A | Shifted | 0 | 22 → 21 | 4 | 5 | 20 → 19 | 2 | 3 |
| With A | Shifted | 64 | 23 → 16 | 1 | 8 | 20 → 13 | 1 | 8 |
| Without A | Default | 0 | 12 → 13 | 3 | 2 | 12 → 11 | 1 | 2 |
| Without A | Default | 64 | 17 → 12 | 0 | 5 | 14 → 9 | 0 | 5 |
| Without A | Shifted | 0 | 22 → 21 | 4 | 5 | 20 → 19 | 2 | 3 |
| Without A | Shifted | 64 | 26 → 16 | 1 | 11 | 23 → 13 | 1 | 11 |

On omission every unaffected answer was blank. See [1263](1263-short-phase.md)
for alignment. No estimate of field rates or change to D1 or D7.
