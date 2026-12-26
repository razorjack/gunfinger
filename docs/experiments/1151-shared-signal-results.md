# 1151. An unplayed file beside a correct answer

[1150](1150-shared-signals.md), `78299e9d`, [commands](../session-192-checklist.md)
and [breakdowns](../research/2026-12-26-shared-signals.md). All checks
passed. 24 independent synthetic families, 1,440 WAV queries, 5,760
reports. Both rules found all 48 clean positives and named no unrelated
file. On the 288 negative queries neither index returned a confident
name. On 288 unshared cues the default found 211 and shifted 278.
Omitting the source left all 288 blank under both rules.

Partial overlap, 576 queries with 3 or 6 s of distinguishing samples.
Each arm and rule names an unplayed relative in all 24 families.
Count affected queries separately from wrong query-file pairs.

| Index | Rule | Source | Miss | Affected | Beside source | Wrong pairs | Blank |
|---|---|---:|---:|---:|---:|---:|---:|
| Present | Default | 416 | 160 | 204 | 204 | 396 | 160 |
| Present | Shifted | 521 | 55 | 308 | 303 | 598 | 50 |
| Omitted | Default | – | – | 204 | – | 396 | 372 |
| Omitted | Shifted | – | – | 308 | – | 598 | 268 |

Shifted gained 105 source credits with no loss. On either arm it added 202
wrong pairs on 104 newly affected queries and dropped none. All 105
gains came at 15 s. Of the 202 added pairs, 192 came at 24 s, where
both rules already found every indexed source. The strongest addition
held 866 hits in two original windows and 866 in three shifted windows.
Removing the source changed no confident relative on partial cues.

Separate 288 identical cues. Substituting either relative reproduces
every sample. With the source indexed, default and shifted returned
630 and 822 compatible query-file pairs respectively, including 211
and 278 exact origins. With it omitted they returned 419 and 544.
Both arms had 76 and nine blanks respectively. These alternatives
cannot be distinguished from the observation alone.

This is a calibration challenge for a later frozen comparison. It
measures no field rate. Leave the reserve, both validation panels,
thresholds, product and publication decisions unchanged.
