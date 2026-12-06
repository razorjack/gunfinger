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
| Postings a query's lookup reads as searched | 4,975 (version 1; version 0 5,709): the ratio's window of ±2 | at most 7,213 per rung |
| **Bits in effect per lookup**, `log2(N / read)` | **15.9** (version 0 15.7) | **17.3 or more** |
| Lookups per second of query | 49.8 (version 1); 20.0 (version 0) | 74.4 pairs per rung, 41 turntable rungs |
| **Postings read per query-second** | **247,600** (version 1); 114,100 | **536,600 per rung** (at most) |
| **Expected chance hits per (asset, 10 s window)**: read per window over assets | **61.0** (version 1); 28.1 | **132 per rung** (at most) |
| Measured: mean hits of the pairs with any hit (census) | 61.1; 29.0 | not counted |
| Measured null after alignment, per query, indexed: median; 99th pct; largest (0391) | 6-7; 28-32; 44-77 | 9-10; 50-74; 64-100 |
| Weakest right answer (0391) | 58-77 | 527-704 |

- **Bits.** The invariant hash keeps 15.9 of its 25 bits per lookup: the ratio's window costs 2.3 (5 of 64 levels), and crowding costs the rest (91% of the values are never used, and the fullest 1% of the used ones hold 30% of the postings). The ladder's pair hash keeps 17.3 of 21 per exact lookup, more where its fullest lists are set aside (lists over 9,932 postings, 18.7% of them). Per lookup the ladder's hash is the more specific by about 1.4 bits, and its index holds 3.8 times the postings.
- **Expected against measured.** The census matches the expectation (61.1 against 61.0 hits per pair; version 0 29.0 against 28.1): chance hits fall on assets as the postings' spread predicts, so 99.6% of the pairs pass the first filter of 3 hits (0331: 93% under version 0). The alignment then keeps about a tenth of them (null median 6-7 aligned hits per query under version 1), and the window condition the rest (0391).
- **What sets the margin** is the right answers' evidence more than chance: aligned chance is of the same order for both engines (medians 6-7 and 9-10), but a right answer gathers 58-77 aligned hits at the weakest under version 1 against 527-704 for the ladder, which reads twice the postings per query-second per rung over 41 rungs.

**Conclusion.** For the candidates of the design note (§4): a wider hash would cut raw chance hits by half per effective bit, but raw chance is already removed by the alignment, and the top of the null is related material (0391), which no width separates; its bits pay only if they survive a change of speed. Finer frequency (interval classes below 67 cents, item 1 and 7) adds bits where values crowd most, at the cost of survival unless event points are refined below a bin. A stricter first filter by count cannot work at this size, since chance alone gives 61 hits per pair; filtering is the alignment's job. What would widen the margin is more true aligned hits per right answer (denser reference triplets, finer-resolved points) and a window condition the rule weighs. Limits: the ladder's read is an upper bound (set-aside not modelled); one collection; the query figures from one seed.
