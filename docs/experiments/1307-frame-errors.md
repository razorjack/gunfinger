# 1307. Clearing old errors does not offset adding new ones

[1300](1300-frame-support.md), [commands](../session-208-checklist.md).
Each row covers 576 partial placements in 24 synthetic families.
Count wrong query-file pairs, then reports with any such file.
Filtering alone drops the old pairs shown and clears the reports
shown. The combination also adds the surviving new errors. Parentheses
count families. The final column counts wrong pairs after both changes.

| Rule | Phase | A | Prior pairs / reports | Dropped | Cleared | New from 1280 → surviving | Final |
|---|---:|---|---|---|---|---|---|
| Shifted | 0 | Either | 43 / 39 | 29 (4) | 25 (4) | 7 → 0 | 14 (2) |
| | 64 | In | 39 / 33 | 30 (5) | 24 (5) | 9 → 3 | 12 (1) |
| | 64 | Out | 42 / 36 | 33 (5) | 27 (5) | 9 → 3 | 12 (1) |
| Default | 0 | Either | 25 / 23 | 17 (3) | 15 (3) | 1 → 0 | 8 (2) |
| | 64 | In | 26 / 20 | 23 (4) | 17 (4) | 8 → 3 | 6 (1) |
| | 64 | Out | 29 / 23 | 26 (5) | 20 (5) | 8 → 3 | 6 (1) |

All remaining wrong names were B, one per affected report. Each
surviving addition affected a previously unaffected query. None
added a second wrong file or swapped wrong files. The same three
additions on two cue pairs in one family survived both commands at
+64. All were co-reports with A and substitutions without it. All
other omitted reports after both changes were blank. The final wrong
pairs matched by query and file between catalogues in each row.

Each lost call lost one of its three windows. One prior shifted error
at zero per catalogue also fell below 240. All others kept enough hits.
No alternative grid or segment passed. No A loss. Under shifted at
zero the filter removed 104 winning entries on ordinary selection
and 126 with the pair (127 on omission). At +64 the corresponding
counts were 102 and 125 (111 and 134 omitted). These are posting
entries on passing grids. Each confident file had one passing grid.

The predictions of clearing older errors and removing seven and six
new shifted errors held. The [clean losses](1306-frame-synthetic.md)
remain a veto. No tuning or second draw.
