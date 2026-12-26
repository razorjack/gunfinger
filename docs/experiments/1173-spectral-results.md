# 1173. The strongest true contrast ties an indistinguishable copy

**Stop.** [1170](1170-spectral-protocol.md), `00c8d0e7`, after
[1171](1171-spectral-reach.md). [Scoring repair](1172-spectral-counter.md)
at `04eca655`. [Commands](../session-194-checklist.md) and
[analysis](../research/2026-12-26-spectral-results.md).

We used 60 target files, 20 background files and 20 donor files.
Across four 15 s blends per target, native L found two plays and
shifted B found four. Both identified two target files. Of the B
misses, 123 on 45 target files reached verification.
All 123 proposed spans would earn exact-file credit. The largest
primary and unsafe contrasts occurred on the same query.

| Addition to B | Best primary | Unsafe maximum | Clean / 240 | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| Projected contrast | 9/28 | 9/28 | 4 | 0 | 0 |
| Strict peaks | 5/12 | 19/48 | 5 | 1 | 0 |
| Hits | 484 | 610 | 4 | 0 | 0 |

Across 2,400 exposures, 495 wrong proposals reached scoring on
181 synthetic files. With the source omitted, 359 came from the
8, 10 and 12 s partial copies. All rules added zero wrong events.
Both baselines already erred on 15 s indistinguishable cues. B
co-reported the copy four times and substituted it four times on
omission. L did each twice. No errors on partial cues.

T failed the 12-play minimum, the comparison with strict peaks and
the requirement for a gain needing outer contrast without a strict
peak. Keep the existing rules. No fallback selection or further draw.
The observed cuts use these same challenges. No independent safety
claim, natural relatives, calibration or confirmation.
