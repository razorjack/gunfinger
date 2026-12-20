# 0960: two windows at a higher threshold, replayed from saved evidence: method and the check at 240

**Question** (brief 155, step 1). Combined with today's rule (240 hits in 3 windows of 10 s on the first grid) or with `shifted` (240 hits in 3 windows of either grid, ADR 0028), does a clause "H first-grid hits in 2 windows or more" keep the gain of two windows on short plays at an H above 240, while naming no more wrong versions on shared passages than 0831's bars allow? This experiment states the method and checks that the replay reproduces the published counts at H = 240. **Exploratory**: nothing here was registered, and H is read on seen panels (0962).

**Material, all saved by earlier sessions; no search and no render.**
- The shared panels' development halves (22 recordings in 9 families, **seen**; validation halves unsearched): session 148's three runs with `--window-rule shifted-240` (0905), 750 queries at 10 offsets, 1,120 + 760 results; every detection carries its first-grid hits and windows and its later grid's.
- Session 137's fresh panel (0794): 4,000 plays of 11.0-25 s on 400 recordings, 200 absent recordings; evidence of both grids.
- Session 151's 3,000 new absent recordings, control excerpts (0921).
- Session 153's 1,400 new recordings with an indexed relative, plays of 10, 15 and 20 s on both arms (0941).

**Method.** `scripts/analysis/two_window_threshold.py` (tests `test_two_window_threshold.py`) adds the rule to each session's own scorer at run time and calls that scorer's row builder and counts: `window_vote.shared_rows` and `shifted_safety.count_shared` (units and bars of 0831), `window_rules.panel_rows`, `fresh_strangers.rule_counts`, `relatives_by_placement.arm_table`. Each scorer's own checks run (report against panel, evidence against report, the frozen snapshot, the registered panel files, the first grid against session 142's on all 1,880 shared results). "Today or H in 2 windows": `hits >= 240 and windows >= 3`, or `hits >= H and windows >= 2` (first grid). "`shifted` or H in 2 windows": `shifted`'s 240 in 3 windows of either grid, or the same clause. H runs from 240 to 600 in steps of 20. Output `work/s155/replay.json`; log `work/s155/replay.log` (`exit 0`, about 2 min of one thread on a shared machine, indicative).

**The check at H = 240** (at 240 the clause contains today's rule, so the first form equals `two-windows` by definition; the `shifted` form can also name a file by 3 windows of the later grid below 240 first-grid hits, and here gives the same counts). Every count reproduces its source:

| Source | Published (two windows at 240) | Replay |
|---|---|---|
| 0905, first shared panel | 204 wrong result-file pairs, 35 added over today, 22 passages wrong, 4 newly, 573 true plays of 660; N1 and N3 fail, N2 holds | the same |
| 0905, second shared panel | 0 wrong, 389 true plays of 470 | the same |
| 0905, references | today 169 and 388; `shifted` 175 and 414 | the same |
| 0908/0909, 137's fresh panel | 3,643 of 4,000 plays of 11.0-25 s | 3,643 |
| 0921, 151's absent recordings | 0 recordings beyond today | 0 |
| 0941, present arm | 3,918 of 4,200 (1,134 / 1,388 / 1,396); 0 newly wrong | the same |
| 0941, absent arm | 1 play with a relative newly named | 1 |
| 0941, references | today 1,927, `shifted` 2,623, second search 2,624 | the same |

The second search's 179 wrong pairs and 415 + 306 true plays on the shared panels come from 0905; its evidence is another run and is not replayed here.

**Limits.** A replay of saved evidence, valid as far as each scorer's replay is (0794, 0921, 0941 checked it against the searches: 0 candidates differ); the product computes the two-window clause only at 240 (`two-windows`), so another H exists only in this replay.
