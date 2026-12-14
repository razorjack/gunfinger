# 0492: refined event points at NAS scale, counts that decide nothing: A58, costs and the hits a right answer gathers

**Question** (brief 106, step 3; no bar). On the NAS-scale runs of 0490 and 0491, what does the common statement A58 give on the fresh seeds, what does `refined+query-dense+quota-40` cost against the base `query-dense+quota-40`, and how many aligned hits does a right answer gather under each (the quantity 0392 said sets the margin)?
**Method.** No new search beyond `invariant-nas stats` for both profiles (`work/s106/stats.sh`, 09:29-09:33, one after the other, beside the fresh queue). A58 (hits x 20 / 40 at least 58 in 3 windows, so 116 hits) by `scripts/analysis/window_rule.py table work/s106/a58.json A58=58` on the four fresh seeds' reports and chain lines (`work/s106/a58.txt`); costs from the sweep reports by `score_nas.py costs` (`work/s106/costs.txt`, the census's postings per lookup times lookups per second, as `work/s98/costs.py`); hits by `score_nas.py hits` (`work/s106/hits.txt`): per indexed query its strongest right detection in 3 windows or more, whatever the rule. The seen base is session 98's reports (build `s98-b`, another night's load). Every time here is indicative only: two or three queues and session 108 shared the machine, and the fresh pairs ran A B B A in one queue as the load fell. Rests on 0490's 203 and 0491's 189 distinct recordings.

| NAS scale | Base | Candidate | Candidate / base |
|---|--:|--:|--:|
| A58, fresh seeds: right of 2,160; class (iii); class (ii) | 2,153; 0; 14 | 2,157; 0; 14 | |
| Rule 128, the same: right; class (iii); class (ii) | 2,153; 0; 10 | 2,157; 0; 11 | |
| Index: postings; bytes; build in `stats` | 596,976,786; 4,777.9 MB; 87 s | 596,976,786; 4,777.9 MB; 86 s | 1.00; 1.00; 0.99 |
| Buckets in use; largest; share in the fullest 1% | 97,128; 504,829; 46.3% | 97,431; 347,321; 45.7% | |
| A lookup of the index's own hashes reads (postings) | 11,227 | 9,410 | 0.84 |
| Postings read per query-second, fresh (mean; range) | 494,035; 485,706-499,435 | 440,131; 432,628-446,003 | 0.89 |
| The same, seen (base: session 98's runs) | 485,953 | 429,353 | 0.88 |
| Search per query, fresh, mean of four (A B B A) | 7.43 s | 5.35 s | 0.72 |
| Right answer's hits, seen: median; weakest; 10th percentile per seed | 496; 155; 315-330 | 514; 210; 366-376 | 1.04; 1.35 |
| The same, fresh | 494; 146; 302-328 | 514; 202; 354-372 | 1.04; 1.38 |
| Misses (no right detection in 3 windows), seen; fresh | 1; 7 | 0; 3 | |

- **A58 changes nothing here:** on the four fresh seeds it gives both profiles the right answers of the rule of 128 and no class (iii) detection; it adds 4 and 3 class (ii) detections (the same VIP and Cool Rock pairs, at 117-126 hits).
- **The index is the same size.** Refinement moves event points, not their number: 748,537,460 event points and the same postings under either profile. The refined hashes crowd a little less (the largest bucket 0.69 times the base's), so a lookup reads 11-16% fewer postings and the search ran about 0.7 times the base's on this shared machine. Indicative only; no timing comparison ran on an idle machine.
- **The hits a right answer gathers** rise modestly at the median (4%) and most at the bottom (the weakest by 1.35-1.38 times, the 10th percentile by about 1.15 times): refined places help the weak right answers most, which 0392 named as the lever. On seen seed 2031 the weakest right answer fell (221 to 210) and the class (iii) detection that sets the margin rose (0490).

**Conclusion.** Counts only. Under A58 or the rule of 128 the candidate's fresh results are the same. It costs no more index than the base and reads about 11% fewer postings per query-second. It raises a right answer's hits by about 4% at the median and by over a third at the weakest, yet the NAS margin bar failed on one seen seed (0490). The outcome is 0493.
