# 0313: what Panako's remaining misses are (exploratory)

**Question.** Session 90: how far do Panako's answers vary between runs, and what are the
queries the tuned settings (0311's T') still miss? Exploratory: not registered, decides
nothing.

**Method.** Seed 2026 (540 indexed queries, 59 recordings), 265-file index. (1) Repeat runs
at the defaults with the same and with other indexes and batches of queries per `query` run.
(2) T''s misses at 13, classed by a run of the 720 queries with the acceptance opened (T'
plus `PANAKO_MIN_HITS_UNFILTERED=1`, `PANAKO_MIN_HITS_FILTERED=0`,
`PANAKO_MIN_MATCH_DURATION=0`, factors 0.5-2.0; `panako_compare.py misses`).

**(1) Answers vary between runs.** Eight runs of seed 2026's renders at the defaults printed
one of two answer sets, A (333 recalled) or C (336). A: the 720 renders against 265 files
(three runs, on 1 and on 8 processors) and the 540 M128 renders at 14:05. C: the 720 renders
against 262 files (twice), the 540 sweep renders alone against 265 files, and the same 540
M128 renders at 12:09, which decode to the same samples as at 14:05. The two sets print
other lines for 254 of the 540 queries (mostly scores); C loses 4 of A's recalls and gains
7. Draw 000 at 0% scores 507 in some runs and gets no match in others. Which set a run gives
was not predictable from its inputs. So a single run's recall is uncertain by a few queries,
and differences of that size (0311's A2.2 against A2.1, the 4 ms delay at T' in 0312) are not
readable.

**(2) T''s misses.** T' misses 169 queries of 48 recordings (none at every speed); per speed
-8 ... +8: 22, 23, 23, 13, 5, 20, 20, 15, 28. In the opened run:

| T''s misses at 13 | Queries | Recordings | At 0% |
|---|--:|--:|--:|
| No printed answer names the right file | 124 | 42 | 3 |
| The right file is the strongest answer | 40 | 26 | 1 |
| The right file ties with or scores below another file | 5 | 3 | 1 |

Of the 40, 28 score below 13 in the opened run and 12 score 13-25 (median 11), so the opened
settings also change which right answers pass. 1 of the 169 gets no answer at all.

**Conclusion.** Three quarters of T''s misses get no answer naming the right file even with
every acceptance setting opened as far as the runs tried; a quarter get a weak right answer.
Those misses lie mostly at speeds other than 0% (0312). More prints (0311's group B) raised
the strongest wrong scores more than the recall. Run-to-run variation of a few queries
applies to every count here.
