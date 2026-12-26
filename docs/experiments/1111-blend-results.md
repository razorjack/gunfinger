# 1111. The ramps alone cost more plays than the overlapping music

**Contradicted.** [1110](1110-blend-diagnosis.md), `d0956597`.
[Protocol](../research/2026-12-26-blend-protocol.md),
[commands](../session-188-checklist.md) and
[analysis](../research/2026-12-26-blend-diagnosis.md).
Both 1081 scores reproduced on 5,616 plays from 117 targets. On the
936 heavy 15 s plays, L found 10, L+S and L2r 19 each, 20 in union.
The 916 joint misses include all 117 targets.

| L+S search on the misses | Found | Targets |
|---|---:|---:|
| Restore skipped postings | 0 | 0 |
| Add the true rung | 8 | 4 |
| Remove overlapping music only | 224 | 39 |
| Also taper both outer flanks | 224 | 39 |
| Ramped target alone | 222 | 38 |
| Flat target alone | 568 | 85 |

Undoing ramps in isolation gained 346 on 62 targets, losing none.
Removing competing samples gained 224, 13.32 percentage points less
[−25.05, −1.43]. It gained 23.47 points more [16.95, 30.32] than
the nine true-map witnesses on six targets. Same result with tapered
flanks. Paired 95% target intervals. No wrong or omitted names.

Of 916, 661 had compatible fitted detections. Of those, 547 fell short
on hits and windows, 90 on windows and 24 on hits alone. At the true
map 768 had fewer than 240 in-label entries, 609 spanned at most 10 s,
582 met both conditions. No placement can rescue those 795 vectors.
Free placement added 48 plays on saved in-label fits and 71 at truth.

Test whether a bounded gain change at refinement retains more endpoint
peaks on fresh blends without promoting related versions. A gain in
isolation alone is insufficient. Neither oracle shows deployable recall.
Keep the existing rule, holds and validation boundaries.
