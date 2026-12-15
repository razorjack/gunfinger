# 0530: where a NAS-scale query's search time goes, by stage

**Question** (brief 111, step 2; no bar). Of the invariant engine's search at the NAS collection's size, how much goes to the lookups, making hits, the sort, the groups and the line fit (slopes, clusters, allocations), and what does that say about the four cuts the outside review proposed?
**Method.** Build `s111-probe` (`e7157e4`, feature `search-profile`: `invariant::probe`'s timers per window, group and line sought; the fit's two parts timed on about one alignment in 17, scaled; counts exact). `work/s111/cost.sh`: `invariant-nas cost --seed 2031 --threads one` (90 queries of 30 s: the first 10 indexed excerpts of seed 2031's panel at the sweep's 9 speeds; **10 distinct recordings**), the index built on CPUs 12-15 and 28-31, every query searched alone on one thread pinned to CPU 13; version 1 over the ladder's range and 0.80..1.30 on one index (02:30-02:46), the quota of 40 over the ladder's (02:46-02:58). The probes cost time themselves (the `probe_only` row, and a little in every counter), so the seconds are the probe build's, not the product's; the machine was shared with three other sessions on other cores. Data: the reports in `work/s111/cost/profile-v1` and `profile-q40`; `work/s111/scripts/profile_table.py`.

| Per query (means of 90) | v1, ladder | v1, 0.80..1.30 | quota 40, ladder |
|---|--:|--:|--:|
| Search (median; 95th percentile) | 3.31 s (2.75; 7.06) | 4.76 s (4.17; 8.15) | 6.20 s (5.61; 11.44) |
| Fit: best alignment over the slopes | 2.40 s, **72.5%** | 3.17 s, **66.6%** | 4.37 s, **70.5%** |
| of which offsets filtered, collected, sorted (sampled) | about 1.45 s | 1.79 s | 2.60 s |
| of which clusters scanned and scored (sampled) | about 1.14 s | 1.51 s | 1.93 s |
| Sort of a window's hits | 0.53 s, 15.9% | 0.52 s, 11.0% | 1.09 s, 17.6% |
| Admitted slopes (`Fit::AdmittedSlopes`) | 0.003 s | 0.42 s, 8.7% | 0.003 s |
| Hits made; groups copied; lookups; lines; chains | 0.12; 0.010; 0.003; 0.002; 0.0003 s | 0.12; 0.011; 0.003; 0.003; 0.0003 s | 0.24; 0.015; 0.003; 0.004; 0.0004 s |
| The probe alone (a count over every hit and slope) | 0.20 s | 0.47 s | 0.39 s |
| Postings read (hits made); fingerprints | 7.07 M; 1,466 | 7.07 M; 1,466 | 14.66 M; 1,466 |
| **Hits whose spans agree with no slope** | **4.75 M (67.2%)** | **3.31 M (46.9%)** | **10.29 M (70.2%)** |
| Groups (asset, window); with 3 hits or more | 121,537; 99.6% | 121,537; 99.6% | 121,622; 99.99% |
| Lines sought; found | 124,588; 4,313 | 125,166; 4,974 | 127,323; 6,948 |
| Alignments computed (slope tries) | 5.11 M | 3.52 M | 5.22 M |
| Span tests; spans agreeing | 331 M; 28.1 M (8.5%) | 389 M; 41.2 M (10.6%) | 687 M; 52.8 M (7.7%) |
| **Clusters scored; of fewer than 3 hits** | 26.0 M; **98.9%** | 38.6 M; **99.1%** | 49.1 M; **98.9%** |
| Allocations in the fit (an upper bound) | 55.4 M | 81.1 M | 102.8 M |

- **The fit is two thirds to three quarters of the search**, about half in filtering and sorting each slope's offsets and half in scoring clusters; the sort of the hits is a sixth (a tenth over 0.80..1.30). Lookups and chains together are below 1%, and time outside the named stages is 1.1-1.4%. Nearly every group reaches the fit (99.6%), and about one line search in 29 (ladder) returns a line.
- **(1) A span table: worth trying.** Two thirds of the hits under the ladder's range (47% over 0.80..1.30, 70% for the quota of 40) can never join an alignment; each is made, sorted, copied and tested against every slope. Leaving them out would shrink the hits made, the sort and the span tests by up to that share (a prediction; 0532 measures it).
- **(4) Skipping clusters that cannot win: worth trying.** 99% of the clusters scored hold fewer than 3 hits before the shift's filter, and each costs two allocations and a sort in `of_one_shift`; the clusters' part is about a third of the search.
- **(2) Scratch buffers: little, after (4).** 94% of the fit's allocations are the two per scored cluster, which (4) removes; what remains is at most 3.4-4.6 M per query, about one per slope tried.
- **(3) Iterating each slope's hits: some, after (1).** 89-92% of span tests fail; after (1) fewer fail, and a test of the table's slope range would replace a multiplication. Whether it pays shows in the profile after (1) and (4).

**Conclusion.** The order is (1), then (4), then a new profile for (3) and (2). The fit and the sort hold 88% of the search over the ladder's range (both profiles) and 78% over 0.80..1.30, where the admitted slopes add 9%; the stages the review did not name (lookups, chains) hold under 1%. Limits: the probe build's times, on a shared machine; 10 recordings at 9 speeds.
