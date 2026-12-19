# 0781: the product's shifted windows on 0712's brief plays, against the harness's grid

**Question** (brief 136, step 3; **seen**: 0712 scored this panel, so no bar and no registration). Does the product's second grid (`identify --shifted-windows`: the windows shifted by 5 s over the same peaks, merged by `search::merged_grids`) earn the gain of the harness's grid (5 s of silence in front, 0712: 777 of 900 brief plays against 636)?

**Method.** Session 129's registered panel file (`work/s129/panels/s129-panel-seed-2291.json`, seed 2291: 150 present and 120 absent recordings, new to 0712, and 30 seen relatives; control and plays of 15, 20 and 25 s, cut or with 3 s crossfades, at -3%) rendered again from the same file into `work/s136/panel/` (`work/s136/render.sh`, build `s134-c`), then searched by the ladder's default matcher with `--ladder-second-grid ... --ladder-grid-shifted` (build `s136-a`, `5fcb6d0`; `work/s136/panel.sh`, one NAS slot, 8 jobs): the grid file's `second` holds exactly what the product's merge adds. Scored by `short_plays.py panel` with 0712's R files beside, after the render paths were rewritten to session 129's in copies (`work/s136/score.sh`), and compared query by query with 0712's score by `shifted_grid.py` (`work/s136/scoring/compare.json`).

| Present arm, right of 150 | L | L+2 harness (0712) | L+2 product |
|---|--:|--:|--:|
| 15 s cut / faded | 67 / 27 | 131 / 47 | 131 / 46 |
| 20 s cut / faded | 143 / 101 | 150 / 149 | 150 / 149 |
| 25 s cut / faded | 150 / 148 | 150 / 150 | 150 / 150 |
| all brief plays (900) | 636 | 777 | **776** |
| control (intact 30 s) | 150 | 150 | 150 |

- **The first grid is reproduced exactly**: on all 2,100 queries the first grid's detection lists equal 0712's, evidence and spans included (the scoring script stops when the confident files differ), so the renders search as 0712's did.
- **Gain.** The product's grid adds 140 brief plays to L (95 recordings; 64 cut and 19 faded 15 s plays, 7 cut and 48 faded 20 s plays, 2 faded 25 s plays) and loses none; 0712's bars, computed by the same scorer, all hold (B1 140 against the registered 65; B2 0; B3 +1; B4 0), as a reading of seen data, not a registered test.
- **Against the harness's grid, paired:** the harness alone finds 1 brief play, the product alone none. The one is a faded 15 s play of "ECF⧸TS Records - Futurist Shock (174Hz)": 337 hits in 2 windows on the first grid; the harness's led search reached 250 hits in 3 windows; the product's merge added nothing (its grid file records only what the merge adds, so the second grid's own count is not kept). The harness's lead also moved the analysis frames (0710), so its second search sees slightly different peaks; at the confident level that differs here on 1 of 900.
- **Errors.** Group (d) recording-file pairs: L 13, L+2 harness 14, L+2 product 14 (the same pairs); groups (b) and (c): none for any. Query-file pairs of group (d): 55, 61 and 62. The product's one extra query-file pair is on the control of the new recording "Xenovictus & DB - Dark Shadows": its second grid names "Xenovictus - Dynamic Intervention" (242 hits in 4 windows) beside the played file, the pair the ladder's first grid already names on two other "Dark Shadows" queries (0712), so it is in both systems' results there; no new recording-file pair. Nothing is named on the absent arm by any system.
- **The trial verdict files** (`work/listening-2026-12-17/trial-*.txt`) change no count (`compare-trial.json`).
- **Cost** (indicative, a machine shared with two sessions): the ladder's run with both grids took 48:52 and 10.86 s of search per query (0712's harness run 54:42 and 12.10 s, under another load); peak memory 4.68 GiB with both grids (0712: 4.69 GiB).

**Conclusion.** The product's version finds as many brief plays as the harness's grid, but one: 776 of 900 brief plays against 777, 140 more than the ladder alone with none lost, the same 14 group (d) recording-file pairs as the harness's grid and nothing on the absent arm. The one play the harness alone finds sits at 250 hits, just over the rule on the harness's shifted frames. Limits: seen panel (0712's), one seed and speed (-3%), crossfades of 3 s, one partner per play; generated plays, not plays in real mixes.
