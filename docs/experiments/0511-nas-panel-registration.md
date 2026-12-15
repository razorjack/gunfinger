# 0511: a NAS-scale panel of recordings never used as queries, registered

**Question** (brief 109, step 2). Do the union "A58 or T3-44" and the rules beside it keep their behaviour on recordings of the NAS collection that no rule has seen: damaged with the recording indexed, absent with its whole cluster left out, and with related versions kept in the index?
**Method, fixed before any query of the panel was searched** (brief 109, "The registration", committed in `e9e855f`; decisions D1-D11). Clusters: the union of the clusters in use and session 86's library-wide clusters (D1). Eligible: a file the NAS index holds with a current invariant record of at least 60 s, outside experiment 0065's long files and its folders of mixed discs (joined share 0.30 or more), outside the NAS root and `sety/` (D3), in a cluster the ledger of 0510 does not list (D2; for the relatives arm a cluster exposed by a verdict line alone is allowed, D5), and, for a left-out arm, a cluster with no member outside the collection. One excerpt per cluster, 30 s starting uniformly between 15% and 85% less 30 s of the file, as the sweep draws. Conditions `control`, `clipping-12db`, `high-pass-1khz`, `blend--6db` (robust's recipes; the partner is the next excerpt of the same arm), each at -5% and +4% on a turntable (D7). The sizes came from a pilot on seen recordings (D8, D9). `scripts/analysis/nas_panel.py draw --seed 2100 --present 80 --absent 400 --relatives 60 work/s109/panels/s109-panel-seed-2100.json`, run once (`work/s109/panels/s109-panel-seed-2100.json`, SHA-256 `c0253657fb32...`). Searched by `gunfinger-eval invariant-nas panel` (build `work/bin/s109-a/`, the code of `5854be9`), which refuses a panel whose left-out clusters the index would keep in part and audits the index (no left-out file present, every other indexed collection file present).

| The panel | Present | Absent | Relatives |
|---|--:|--:|--:|
| Clusters (= files = excerpts) | 80 | 400 | 60 |
| Queries (4 conditions x 2 speeds) | 640 | 3,200 | 480 |
| Files left out of the index | 0 | 466 | 69 |
| Relation that qualifies | | | 57 measured passages, 3 verdicts |

**Groups, independent of either engine** (D6): a confident detection is (a) the played cluster, (b) a same-title credit (ADR 0022), (c) a `different` verdict to the played (or, marked, the partner's) cluster, or (d) unresolved; on a blend, the partner's cluster or same-title files are `partner`. Session 86's measured passages and the ladder's hits on the same file and query are columns; session 96's classes are reported beside. Rules from the same detections (`--chain-windows`): R50, A58, U = "A58 or T3-44"; the ladder under its own rule on the same renders, its saved NAS index read as it is.

| Bar | Holds when |
|---|---|
| P1 (present, damaged) | U's right answers exceed A58's by at least 2 percentage points |
| P2 (present, damaged) | U gains over A58 in at least 5 clusters |
| P3 (present, clean) | no answer of A58's lost under U |
| P4 (present, damaged) | U's gains less losses against R50 at least 0 |
| A1 (absent) | no confident (d) detection under R50, A58 or U |
| A2 (absent) | no confident (c) detection under U where R50 does not make the same file confident |

What the outcomes mean: P1-P4 holding says the union's damaged-audio gain (0486) transfers to recordings no rule has seen; a failure records a failure to transfer or a cost. A1 and A2 holding bound the share of absent recordings with a confident error at 1 - 0.05^(1/400) = 0.75% (corrected after the run, brief D14: the bound needs no confident (c) or (d) detection at all under the rule bounded, while A2 allows (c) detections that R50 also makes; the scorer gives the bound only then), under the idealisation of independent clusters with one risk (the clusters come from one collection, a cluster's eight queries are not independent, inspected families are excluded, and unclustered rips count as errors). A failure names the detections for listening, and the union cannot stand as the candidate without a new registration. The relatives arm has no bar.

**Conclusion.** Registered: 540 new recordings in 540 clusters, 4,320 queries, three arms scored apart. Rests on 540 distinct recordings and clusters, none of which has served as a query (0510).
