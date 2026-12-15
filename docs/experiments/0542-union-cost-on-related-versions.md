# 0542: the union's cost on related versions, from saved chains

**Question** (brief 112, step 5; the outside advice of 2026-12-15, "The union trades specificity for recovery", counted as an exploratory replay). On the shared development panels with the played file left out, how many queries name a related version confidently under each profile's own rule, A58, the union "A58 or T3-44" and T3-38, and does the adviser's table reproduce?
**Method.** No search: session 105's saved protocol reports and chains of version 1 and quota 40 (`work/s105/p-v1/`, `p-q40/`; `--chain-windows`), read by `scripts/analysis/window_rule.py table work/s105/stage1.json T3=44` and `T3=38` (outputs `work/s112/related-T3-44.txt`, `related-T3-38.txt`). `window_rule.py` gained `related_by_panel` and `shared_queries` in its protocol rows for this (D8); a query counts once when any detection of role `related` passes. Seen data: the panels' development halves only. Rests on 419 queries (250 and 169) of 26 scenario pairs over **22 distinct recordings** (14 and 8) in nine families.

| Rule | Version 1, panel 1 + 2 | Quota 40, panel 1 + 2 | Adviser's count |
|---|--:|--:|---|
| Own rule (50; 100) | 104 + 43 = 147 | 77 + 10 = 87 | same |
| A58 | 91 + 29 = 120 | 62 + 3 = 65 | same |
| A58 or T3-44 | 108 + 51 = 159 | 95 + 29 = 124 | same |
| T3-44 alone | 108 + 51 = 159 | 95 + 29 = 124 | (not given) |
| T3-38 | 112 + 58 = 170 | 114 + 53 = 167 | same |
| Queries | 250 + 169 = 419 | 250 + 169 = 419 | same |

The ladder names a related version on 105 of the 419 (0343).

- **The table reproduces exactly**, every cell and the denominators; the own-rule and A58 rows also equal session 105's `work/s105/stage1.txt` and 0481.
- **The union's related-version cost is T3-44's.** T3-44 alone gives the union's counts at both profiles: no query that A58 makes name a related version escapes T3-44, and every query the union adds over A58 comes from its second clause.
- **Against the own rules** the union names a related version on 12 more queries for version 1 (159 against 147) and 37 more for quota 40 (124 against 87); against A58, 39 and 59 more. Quota 40 under its own rule names fewer related versions than version 1 (87 against 147); under the union most of that difference goes (124 against 159).

**Conclusion.** Reproduced from saved chains: on panels built to contain shared audio, the union names a related version on 159 and 124 of 419 queries, more than either profile's own rule and than A58, and the whole increase over A58 is T3-44's. These counts are no estimate of wrong entries in a mix, and session 108's fresh bars (0486), which had no such panel, could not see this cost. It is stated in `docs/calibration.md` beside the union and goes with the decision on the union as a default (`docs/decisions-queue.md`, item 14). Limits: seen panels; nine families; one seed of passages.
