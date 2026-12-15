# 0532: three cuts to the search, each giving the same lines, chains and detections

**Question** (brief 111, step 3 and bar I). Do the cuts the profile (0530) pointed to leave every line, chain and detection, and their order, as the base gives them, and what does each save, measured alone on top of the ones before it?
**Changes** (each reviewed by Codex `gpt-6.2-sol`, high, before its commit; no review found an input that changes a result). **A** (`d2ccc4c`): `lines::SpanTable` holds, per pair of spans 0-255, the first and last slope of the grid that `spans_agree` admits, from the same floating-point expression; `hits_of` makes no hit of a posting no slope admits, since no alignment can hold it, and leaving it out keeps the others' order. **B** (`ff7415d`): `alignment_among` skips a cluster of offsets of fewer raw hits than 3, than the best alignment of the slopes before or than the best cluster so far (equal sizes are scored; `last_end` and every tie-break kept). **C** (`9afded0`): per line sought, `BySlope` lists each slope's admitted hits once from the table, in the hits' order; an alignment reads its slope's list instead of testing every hit, `Fit::AdmittedSlopes` counts from the lists, and the buffers are reused within a window. Not tried (0530; brief D9): a radix sort of the hits, the runs of slopes stored in each hit.
**Identity, I-a.** The fit of `f1c6c8d` is kept verbatim as a test oracle (`lines/oracle.rs`); the changed fit equals it, `Vec<Line>` field for field, on 120 seeded sets of 24 groups and 120 sets of 6 groups built for ties (both grids, both `Fit`s, both `PitchRule`s; over 5,000 lines in all) and on fixtures for each tie (equal support and spread at two offsets, equal support at two slopes, a later slope as large and tighter, clusters ending at the same place with shifts 0, 9, 10, 11, a span exactly on the tolerance, three lines of one asset). The table equals the predicate for every pair of spans 0-255 and every slope of the ladder's grid (41) and of 0.80..1.30 (126), each pair's slopes one run. Mutations (`<=` for `<` in B, an exclusive run in C) fail at least 9 and 16 tests.
**Identity, I-b.** `work/s111/id.sh` per build, untimed; `work/s111/scripts/same_all.py` against `s111-base` (`f1c6c8d`): every report equal apart from timing fields, the raw census included, and the `--chain-windows` lines equal per search (the work directory's part of the label removed; brief D5). Panels (seen): the 262-track sweep of seed 2026 (80 files, 79 distinct recordings) at the sweep's speeds, half-bin speeds, under key lock and at the wide speeds over 0.80..1.30; the NAS sweep of seed 2031 (80 files, 79 distinct recordings) for version 1, version 1 over 0.80..1.30 and `query-dense+quota-40` (rule 128,123); the NAS scan of `nocny-trans-vertical-2002-08-23` (17 referenced tracks). The fresh seed 2120 is 0533's.

| Build (commit) | 262-track panels | NAS panels | Detections compared (base) |
|---|--:|--:|--:|
| `a` (`e7157e4`, probes compiled out; the timing base, D8) | 8 of 8 files equal | not run | 2,442 at 262 tracks |
| A (`d2ccc4c`) | 8 of 8 | 8 of 8 | 2,442 and 38,279 |
| A, B (`ff7415d`) | 8 of 8 | 8 of 8 | the same |
| A, B, C (`9afded0`) | 8 of 8 | 8 of 8 | the same |
| K (`3854b51`: A, B, C and the census compiled out; D10) | 8 of 8 | 8 of 8 | the same |

| Screen: one block each (A B B A), one thread, 90 queries, NAS scale | Ladder's range: median | 95th pct | 0.80..1.30: median | 95th pct |
|---|--:|--:|--:|--:|
| `a` (base search) | 2.099 s | 5.615 s | 3.078 s | 7.028 s |
| A alone, against `a` | 1.396 s (**0.67**) | 4.942 s (0.88) | 2.516 s (**0.82**) | 6.480 s (0.92) |
| B on top of A, against A | 0.862 s (**0.62**) | 3.051 s (0.62) | 1.705 s (**0.68**) | 4.308 s (0.66) |
| C on top of B, against B | 0.607 s (**0.70**) | 2.353 s (0.77) | 1.001 s (**0.59**) | 2.802 s (0.65) |

- Each figure is the median of a build's run medians in its block (2 runs; `a` and A appear in two blocks, the table gives the block against the build before). The runs of one build differ by 0.3-2.4% (`work/s111/scripts/blocks.py`), far below every gain, so all three are kept. Peak resident memory is 5.03 GB in every run. The machine was shared: three other sessions loaded the other cores (load average 55-130); the timed runs had CPUs 12-15 and 28-31 alone, the search pinned to CPU 13.
- **A** cuts the hits made by 67% (ladder) and 47% (wide; 0530), so the sort, the copies and the span tests shrink; **B** removes 99.5% of the clusters scored and 94% of the fit's allocations; **C** removes the span tests altogether (each slope reads only the hits it admits) and most of the admitted slopes' count, the larger part over the wide grid's 126 slopes.

**Conclusion.** All three cuts give the base's reports and chains on every seen panel and the old fit's lines on every test group, and each saves 18-41% of the search on top of the ones before it. Rests on the 79 distinct recordings of each seed's sweep and one mix; the screens on 10 recordings at 9 speeds.
