# 0313: what Panako's remaining misses are (exploratory)

**Question.** Session 90: after tuning (0311) and the format (0312), what are the queries
Panako still misses? Exploratory: not registered, decides nothing.

**Method.** Seed 2026 (540 indexed queries, 59 recordings), 265-file index. (1) Repeat
runs at the defaults with other indexes and other batches of queries per `query` run.
(2) T's misses at S*_T = 12, classed by a run of the 720 queries with the acceptance opened
(T plus `PANAKO_MIN_HITS_UNFILTERED=1`, `PANAKO_MIN_HITS_FILTERED=0`,
`PANAKO_MIN_MATCH_DURATION=0`, factors 0.5-2.0; `panako_compare.py misses`).

**(1) Answers depend on the index and on the batch.** Each run is deterministic: the
same index and the same list of queries print the same answers on 1 and 8 processors and
when run again. But the 720 renders against the 262-file index and the 540 indexed
renders alone against the 265-file index print identical answers, while the 720 against
265 print other lines for 254 of the 540 queries (scores mostly) and recall 333, not 336.
Draw 000 at 0% against the 265-file index: score 507 alone, and in a run with its four
slower renders; no match within the 540-query run; no match alone against 262 files. The
3 files that make 262 into 265 are named by no query and no answer. So answers move with
things unrelated to them, by about 3 of 540 in recall; smaller differences (0311's A2.2
against A2.1, the 4 ms delay at T in 0312) are not readable.

**(2) Most misses have no candidate.** T misses 162 queries of 46 recordings (none at every
speed); per speed -8 ... +8: 24, 22, 24, 11, 7, 18, 14, 16, 26.

| T's misses | Queries | Recordings | At 0% |
|---|--:|--:|--:|
| No answer naming the right file, even with the acceptance opened | 124 | 42 | 5 |
| The right file is the strongest answer, but scores below 12 | 37 | 25 | 2 |
| The right file is answered, but another file scores higher | 1 | 1 | 0 |

Weak right answers score 10.5 at the median (29 at most); 2 of the 162 get no answer at all.

**Conclusion.** Three quarters of what T misses never becomes a candidate for the right
file, so no acceptance setting recovers it; those misses lie mostly off speed (0312:
lossless at T finds 55 of 60 at 0%, 36-37 at +-8%), and more prints (0311's group B) raise
wrong answers' scores faster than right ones'. The other quarter is weak evidence just
below the threshold the wrong answers set. The gap to Gunfinger is in how much evidence
for the right recording survives a change of speed, not in the acceptance. Run-to-run
sensitivity of about 3 of 540 bounds every comparison here.
