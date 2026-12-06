# 0392: how specific each engine's hash is at the NAS collection's size

**Question** (brief 96, step 4; an analysis, no bar). How many of the invariant hash's 2^25 values do the collection's postings use, how do they crowd, how many bits does the hash carry in effect, and how many chance hits should one (asset, 10 s window) pair collect from what a query-second reads, beside the ladder's 21-bit pair hash; and how does the expectation compare with the null measured in 0391?
**Method.** `invariant-nas specificity --ladder-index work/indexes/library-nas-dnb-peaks.index` (build `s96-b`, `5339230`; `invariant::specificity`) in `work/s96/nas`: the invariant index of the corpus and the collection (40,688 assets, no record missing) and the ladder's saved NAS index (40,688 assets), loaded read-only. A value is a whole hash (for the invariant engine a bucket's run of one ratio). Query side: version 1's and version 0's NAS sweeps of seed 2026 (fingerprints per query and the census, 0331, 0391). The index rests on the whole collection; the query figures on seed 2026's **79 distinct recordings**. Times are not measured (session 97 shared the machine).

| | Invariant (triplets) | Ladder (pairs) |
|---|--:|--:|
| Bits per hash on paper | 25 (19 bucket + 6 ratio) | 21 |
| Values used; share of all values | 2,902,380; 8.6% | 1,086,456; 51.8% |
| Postings | 302.6 million | 1,140.8 million |
| Postings per used value: median; 99th percentile; largest | 19; 1,416; 77,111 | 249; 9,937; 141,174 |
| Share of postings in the fullest 1%; 10% of used values | 30.1%; 65.1% | 18.7%; 57.1% |
| Entropy of a posting's value (Shannon); collision entropy, bits | 19.31; 17.40 | 18.36; 17.27 |
| Postings an exact lookup reads, `sum n^2 / N` | 1,749 | 7,213 (before the fullest 1% are set aside) |
| Postings a query's lookup reads as searched | 4,975 (version 1; version 0 5,709): the ratio's window of ±2 | about 7,213 per rung (estimate) |
| **Bits in effect per lookup**, `log2(N / read)` | **15.9** (version 0 15.7) | **17.3** (estimate) |
| Lookups per second of query | 49.8 (version 1); 20.0 (version 0) | 74.4 pairs per rung, 41 turntable rungs |
| **Postings read per query-second** | **247,500** (version 1); 114,100 | **536,400 per rung** (an estimate) |
| **Expected chance hits per (asset, 10 s window)**: read per window over assets | **61.0** (version 1); 28.1 | **132 per rung** (an estimate) |
| Measured: mean hits of the pairs with any hit (census) | 61.1; 29.0 | not counted |
| Measured null after alignment, per query, indexed: median; 99th pct; largest (0391) | 6-7; 28-32; 44-77 | 9-10; 50-74; 64-100 |
| Weakest right answer (0391) | 58-77 | 527-704 |

- **Bits.** The invariant hash keeps 15.9 of its 25 bits per lookup. Crowding costs 7.6 (collision entropy 17.4: 91% of the values are never used, and the fullest 1% of the used ones hold 30% of the postings), and the ratio's window 1.5 more in effect (2.3 on paper: 5 of 64 levels read). The ladder's pair hash keeps 17.3 of 21 per exact lookup, more where its fullest lists are set aside (lists over 9,932 postings, 18.7% of them). Per lookup, by this estimate, the ladder's hash is the more specific by about 1.4 bits, and its index holds 3.8 times the postings.
- **Expected against measured.** A query-second of version 1 reads 247,500 postings, so a 10 s window spreads 61 chance hits over each asset on average (version 0: 28). The census divides the same total by the pairs with any hit (61.1 and 29.0), so it confirms only that nearly every pair has one: 99.5% of all (asset, window) pairs under version 1, 90.2% under version 0, and of the pairs with a hit 99.6% and 93.0% hold the first filter's 3 hits (0331). After the alignment, a query's strongest chance detection holds a median of 6-7 aligned hits (0391), against those 61 raw hits per pair; the window condition does the rest. The two figures are different statistics (a mean per pair, a median of per-query maxima) and measure no ratio.
- **What sets the margin** is the right answers' evidence more than chance: aligned chance is of the same order for both engines (medians 6-7 and 9-10), but a right answer gathers 58-77 aligned hits at the weakest under version 1 against 527-704 for the ladder, which reads twice the postings per query-second per rung over 41 rungs.

**Conclusion.** For the candidates of the design note (§4): a wider hash would cut raw chance hits by half per effective bit, but raw chance is already removed by the alignment, and the top of the null is related material (0391), which no width separates; its bits pay only if they survive a change of speed. Finer frequency (interval classes below 67 cents, item 1 and 7) adds bits where values crowd most, at the cost of survival unless event points are refined below a bin. A stricter first filter by count cannot work at this size, since chance alone gives 61 hits per pair; filtering is the alignment's job. What would widen the margin is more true aligned hits per right answer (denser reference triplets, finer-resolved points) and a window condition the rule weighs. Limits: the ladder's figures are estimates under a model (the reference's posting density for the query's pairs, a lookup read weighted by postings, the set-aside not modelled), not measurements and not bounds; one collection; the query figures from one seed.
