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
one of two answer sets, A (333 recalled) or C (336). The sets print other lines for 254 of the 540
queries (mostly scores); C loses 4 of A's recalls and gains 7. Repeats with identical inputs gave
their set again: the 720 renders against 265 files gave A three times (on 1 and 8 processors),
against 262 files C twice. The index and the batch change the set reproducibly: the 540 sweep
renders alone against 265 files gave C, and draw 000 at 0% queried alone scores 507 against 265
files (twice) and gets no match against 262. One repeat changed sets: the 540 M128 renders gave C
at 12:09 and A at 14:05, rendered again in between (both decode to the sweep's samples; the two
were not compared byte for byte). The cause is unknown. So a single run's recall is uncertain by
a few queries, and differences of that size (0311's A2.2 against A2.1, the 4 ms delay at T' in
0312) are not readable.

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
the settings listed under Method opened; a quarter get a weak right answer. Those misses lie
mostly at speeds other than 0% (0312). Group B's settings stored more prints and lowered recall
(0311). Run-to-run variation of a few queries applies to every count here.
