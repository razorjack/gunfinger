# 0510: the query ledger, and how much of the record a fresh seed renews

**Question** (brief 109, step 1). Which recording clusters have served as queries or been inspected, in which panels, seeds and roles, and which decisions rested on them? Does the outside adviser's count (`work/advice/astra-2026-12-15.md`, "Freshness") reproduce: of session 108's two fresh NAS sweeps, how many clusters had appeared before?
**Method.** `scripts/analysis/query_ledger.py` (written by a child task from brief D1 and D2, read here before use; test `test_query_ledger.py`). `clusters`: the union of the corpus clusters, the NAS clusters in use and session 86's library-wide clusters (0295): 4,909 clusters with duplicates, 11,429 files. `ledger`: a cluster is exposed when it holds a corpus library file (265 files), a file named in a panel (`docs/panels/*.json` and `work/s*/panels/*.json`, 294 files, 67 distinct; shared panels read whole for their file lists only, validation halves included), a file the three development sets' manifests reference (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`), or a file of a line of `docs/pair-verdicts.txt` or `docs/same-titles.txt`. Each exposure keeps its source, kind, seed, role and, for NAS-scale sweep seeds, the experiments that used it (`NAS_DECISIONS`). `adviser`: the v1 NAS sweeps listed in `work/s108/m.json` (calibration) and `work/s108/fresh.json` (evaluation), the first report of each, rows deduplicated by file and start, clusters by `work/reports/duplicate-clusters.json`. Outputs in `work/s109/ledger/` (`ledger.json`, `summary.json`, `exposed-clusters.txt`, `exposed-files.txt`, `adviser.json`).

| Session 108's fresh NAS sweeps against the earlier ones | Adviser | This count |
|---|--:|--:|
| Earlier draws; their files; clusters (sweeps 2026, 2031-2036, 2070, 2071) | 720; 252; 234 | 720; 252; 234 |
| New draws (2074, 2075); files; clusters | 160; 140; 131 | 160; 140; 131 |
| New files and clusters seen before | 133; 125 | 133; 125 |
| New held-out draws; clusters; seen before | 40; 39; 38 | 40; 39; 38 |
| New starts less than 30 s and 15 s from an earlier start on the same file | 78; 51 | 78; 51 (80; 53 counting earlier new draws too) |

| Exposed clusters (the union, D1) | Clusters |
|---|--:|
| All exposed; their files | **485**; 1,289 |
| Holding a corpus file | 245 |
| In a sweep panel | 245 |
| In the recall panel | 161 (157 by it alone) |
| In a shared-material panel; the shared-mixes panels | 72; 49 |
| In a development set's manifest | 41 |
| In a verdict line; a same-title line | 88 (12 alone); 2 |
| Of NAS files only; singletons | 240; 152 |

- **The adviser's count reproduces exactly**, under the corpus clusters, the clusters in use and the union alike: a fresh sweep seed draws excerpts of the corpus's recordings, so 125 of its 131 clusters and 38 of its 39 held-out clusters were already in rule development. Every NAS-scale registration so far (0393, 0413, 0451, 0482, 0486, 0491, 0503) rests on these recordings.
- **The exposed part of the collection is small.** 485 of the union's clusters are exposed; the collection's 40,423 indexed files fall in 34,381 clusters, 446 of them exposed, so almost every NAS recording outside the corpus has never served as a query.
- The bound the adviser quotes reproduces: 1 - 0.05^(1/n) is 7.39% for n = 39 and 2.26% for n = 131 (`zero_event_bound`).

**Conclusion.** The adviser's count holds: fresh seeds of the NAS sweep renew excerpts and speeds of the same recordings, not recordings. The ledger lists the 485 exposed recording clusters (1,289 member files) before session 109's panel with every source; a panel drawn outside them tests new recordings. Rests on every panel file in the tree and in `work/`, the 265 corpus files in 245 clusters and the 40,423 indexed collection files. Limits: the diagnostic searches of every file (`clusters --library-wide`, `parts`) are not counted as queries; the held-out test set's manifest is not read, so a NAS recording it plays is not marked.
