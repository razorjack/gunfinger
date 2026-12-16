# 0620: the bound on a blend's quieter record, with the louder record's event points taken out

**Question** (brief 120, step 1). Under a blend, how many more true hits would the quieter record get if the louder record's event points were left out of the partners, or removed, at their true places, and what does it cost the quieter record's own points? Stop below about 20%.
**Method.** Build `work/bin/s120-a` (uncommitted tree on `afc29e8`, the measurement of brief D1; reviewed with the session's code before commit). `gunfinger-eval --work work/s120/bound event-survival --seed 2026 --files 24 --variants query-dense,query-dense+quota-40 --second-record` (`work/s120/bound.sh`): the screening's **24 seen recordings** (0340, 0441), each excerpt the louder record of its blends over the next one drawn, at 0, -6 and -10 dB; plain (both at the louder record's speed, 0.95 or 1.03) and beatmatched (`robust`'s recipe: 22 of 24 partners matched at each speed). A query point within 2 steps and 1 bin of a mapped point of the louder record is marked (33-62% of the query's points). True hits: query hashes anchored in the interior that meet the quieter record's reference at its true alignment (`survival`'s tolerances), per second of query, pooled over both speeds. Data `data/0620-second-record-bound.json`.

| Base (`query-dense+quota-40`) | today (hits/s) | marked left out of partners | marked removed | quieter points found | of them marked (cost) | query hashes after removal |
|---|--:|--:|--:|--:|--:|--:|
| plain 0 dB | 3.74 | +20.7% | +19.3% | 37.3% | 1.9% | 0.66 |
| plain -6 dB | 1.35 | +35.7% | +34.4% | 21.5% | 3.4% | 0.49 |
| plain -10 dB | 0.63 | +50.8% | +48.3% | 13.8% | 5.5% | 0.38 |
| beatmatched 0 dB | 3.39 | +18.3% | +16.4% | 37.1% | 2.7% | 0.66 |
| beatmatched -6 dB | 1.21 | +38.5% | +35.5% | 21.4% | 4.6% | 0.49 |
| beatmatched -10 dB | 0.56 | +57.5% | +54.0% | 13.7% | 7.5% | 0.39 |

- **Pooled by level, removal:** the base +17.9% at 0 dB, +34.9% at -6 dB, +51.0% at -10 dB; version 1 (quota 20) +13.4%, +31.2%, +45.0%. Leaving the marked points as anchors adds 1-4 points more: they are the quieter record's own points that coincide with the louder's.
- **Where the gain is.** The removal frees partner slots; it cannot bring back a maximum the louder record hides: only 37%, 21% and 14% of the quieter record's points survive as maxima at 0, -6 and -10 dB, so the relative gain grows as the quieter record fades while its rate stays low (the base's 0.86-0.93 hits/s at -10 dB after removal, against 14.6-19.6 on clean audio in 0441).
- **Per blend.** With removal the quieter record gains in 15-23 of 24 blends per condition and loses in at most 4 (3 under the base): at 0 dB by its own coinciding points, and in one plain -10 dB blend at speed 1.03, from 1 hit to 0 under both profiles.
- **Against the rule (a proxy).** Counting the base's true hits over the 26 s interior against 101 hits (116 hits over 30 s: A58's 58 scaled hits at quota 40), 31 of 96 quieter records lie above it at 0 dB today and 13 more would cross with removal, none fall; at -6 dB 1 crosses (8 above), at -10 dB none (4 above). This ignores windows, the second clause and chance hits.

**Conclusion.** Over all blends the bound is above the stop line (+25.5% true hits for the base, pooled over every blend), at 0 dB just under it (+18%): the session builds the second pass. The gain in hits is largest where the quieter record is faintest, but the gain in answers is expected at equal level, where quieter records lie near the threshold: about 13 of 96 by the proxy, 1 at -6 dB and none at -10 dB. Limits: 24 seen recordings, one excerpt each, lossless renders, true alignments rather than a detection's lines; the beatmatched partner is rendered by seeking timestamps (`robust`'s recipe) while its reference lies on the decoded timeline, and its points are found as often as the plain blends' (37.1% against 37.3%).
