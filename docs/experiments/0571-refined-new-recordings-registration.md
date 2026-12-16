# 0571: refined event points on new recordings, registered: the panel, the systems and the bars

**Question** (brief 115, step 2). On recordings of the NAS collection that no panel has used as a query, does `refined+query-dense+quota-40` answer more damaged queries than the base `query-dense+quota-40` under the union "A58 or T3-44", with no clean answer lost, no new unresolved detection and few new related versions?
**Method, fixed before any query of the panel was searched** (brief 115, "The registration", committed in `5b27aac`; the drawn panel and its digest in the scorer in the commit that adds this file). `scripts/analysis/refined_panel.py draw --seed 2150 --present 200 --absent 300 --exposed work/night-2026-12-16/exposed-115.json` (session 109's draw and eligibility; the exposure file is session 114's ledger with every cluster reserved for tonight's other sessions), run once: `work/s115/panels/s115-panel-seed-2150.json`, SHA-256 `839872ce1ae5...`. 344 files left out (the absent clusters), no drawn cluster or partner in the exposure file, none in tonight's other panels on disk. One 30 s excerpt per cluster; 20 queries each: `control`, `clipping-12db`, `high-pass-1khz`, `broadcast`, `blend-0db`, `blend--6db`, `pink-noise-snr-6db`, `needle-skip-2s`, `pitch-ride-2pct` at -3.31% (a half-bin speed, 3.50 bins down) and +3% (3.07 bins up), and key lock at -5% and +5%. The sizes and the noise level came from a pilot on 12 seen recordings (brief D6, D7). The absent arm's clusters are left out of the index for both arms. Build `work/bin/s115-b/`; each system once, with `--chain-windows`; one panel file, so one set of renders and one index content per profile, checked by each run's audit.

| System | Profile | Rule in the report | Stores |
|---|---|---|---|
| base | `query-dense+quota-40` | 128,123 | `peaks-262`, `peaks-nas` |
| candidate | `refined+query-dense+quota-40` | 128,123 | `peaks-262-refined`, `peaks-nas-refined` |
| secondary base | `query-dense` (version 1) | 50,45 | the whole stores |
| secondary candidate | `refined+query-dense` | 50,45 | the refined stores |

**The bars** (primary rule U at quota 40, from the chain lines; A58 and the rule of 128 counted beside, deciding nothing; groups (a)-(d) by `nas_panel.group_of` with the present verdicts, same titles and clusters):

| Bar | Holds when |
|---|---|
| P1, present, damaged (3,600 queries) | candidate right minus base right at least 36 (1 point), and an exact one-sided sign test over clusters with a net change gives p <= 0.05 |
| P2, present, clean (control, 400) | candidate right at least base right |
| A1, both arms | no confident group (d) query-file pair under the candidate that the base does not make |
| A2, both arms | candidate's confident group (c) pairs at most the base's plus max(2, 10% of the base's, rounded up) |
| S1, shared development halves (seen, 262 tracks), played file left out | at most 129 queries name a related version (base 124 under U, 0542) |

Why (brief 115): P1 asks about 60% of the corpus's fresh gain (0471: +1.65 points of `robust`), at the collection's size; the sign test asks that the gain is spread over recordings. P2 guards the whole-bin play, where 0442 measured small losses. A1 is session 119's admission rule. The sign test is nominal (blends play other clusters' recordings); P1 without the blends is reported beside. A2 charges related versions as wrong titles, with an allowance from 0472 (+5 on 87), 0492 (+1 on 18) and 0570 (+1 on 9). S1 keeps 0440's form (base plus 5). The ratio of the weakest right answer to the strongest other detection is reported only.

**Secondary** (counts, no bars): `refined+query-dense` against version 1, the same tables under U, A58 and the rule of 50 at quota 20.

**Conclusion.** Registered: 500 new recordings in 500 clusters (200 present, 300 absent), 10,000 queries per system, four systems on the same renders. Every bar holding keeps `refined` on quota 40 as a candidate for session 119; any failure ends the variant and its code leaves the tree.
