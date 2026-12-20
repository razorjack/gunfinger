# 0792: what each window rule costs in related versions, and wrong files by grid start

**Question** (brief 137, step 3, decisions D2-D3; **seen**). How many related versions does each rule name on the shared panels, at which threshold does each one-search rule name no more than the second grid, and do the windows' placement change the wrong files named as it changes the plays found?

**Material.** The shared panels' development halves, played file left out (419 queries, 22 recordings in 9 families: Fire 98 and Phantom Force 101 queries, the others 28-34), 262 tracks; validation halves unsearched. Each query names a played recording, a related recording (a different version sharing material) and, in blends, a partner; a file of another recording is role `other`.

**Method.** Build `s137-c`, `shared --only-index "played left out" --ladder-evidence` (`work/s137/shared.sh`, 6 jobs); every first-grid detection equals session 134's run query by query; all 2,125 saved candidates of both grids replay exactly. Scored by `window_rules.py cost` (`work/s137/cost.json`, SHA-256 `521fd594...`): a query costs one when a related-role file passes the rule; matching as 0790 states.

| Rule | L | L+S | L2r | W2 | V3, V4 | A15 | S15 | Z20 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| related named at 240 (of 419) | 105 | **108** | 106 | 106 | 106 | 106 | 106 | 21 |
| `other` files at 240 (queries) | 59 | 61 | 61 | 61 | 61 | 61 | 61 | 28 |
| matched H (cost; spread) | 187 (107; 181-198) | | 198 (108) | 187 (108; 185-214) | 200 (108; 187-216) | 187 (108; 185-214) | 187 (108; 185-214) | 114 (108; 105-125) |
| `other` files at matched H | 60 | | 61 | 62 | 63 | 62 | 62 | 89 |

- **On these panels, relaxing the windows costs almost nothing at 240 hits.** W2, V3, A15 and S15 each name 106 related versions, one more than L and two fewer than L+S. The scenarios share passages of 10 s and more (the panels' design); here a related version that reaches 240 hits nearly always does so in 3 windows. So the matching lowers every one-search rule below 240 to reach L+S's 108 (to 187-200 hits).
- **Z20 behaves otherwise**: 240 aligned hits within 20 s are rare for a related version (21 queries), but its cost climbs steeply below 160 hits (36 at 160, 136 at 100); at its matched 114 hits it names `other` files on 89 queries against L+S's 61.
- **The second search's own evidence** names 2 related query-file pairs that the replayed second decision (L2r) does not (Phantom Force 1 named as Phantom 2018 on two queries); otherwise L2r's related pairs are L+S's.
- **Wrong files by grid start (D3)** (today's rule at 240, windows from g s on the first grid's evidence): `other` files on 59 queries (105 query-file pairs) at start 0, 61 queries (107 pairs) at every start from 1 to 9; related versions on 105 queries at starts 0 and 8, 106 at the others (144-145 pairs). On these panels placement moves wrong files by 2 queries, against the 34 short plays of 900 it moves on 0712's panel (0791: 606-640).

**Conclusion.** Matched in related versions named on the shared panels, every one-search rule sits near 190-200 hits, except Z20 (114). The shared panels separate the rules little at 240; by inference because their related passages are long, so that the cost of relaxing the windows would show on short related passages, which these panels hold few of. Strangers are 0793's. Limits: 9 families, two of which hold 199 of 419 queries; 262 tracks; roles from the panels' design, not verdicts.
