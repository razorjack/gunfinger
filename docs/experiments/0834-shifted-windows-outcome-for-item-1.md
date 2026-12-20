# 0834: `identify --shifted-windows`: the outcome for decisions queue item 1

**From 0830-0833** (registered in 0831; all **seen** material at 262 tracks). The question for the user: does the opt-in option (a second search with the 10 s windows shifted by 5 s, merged by `search::merged_grids`; ADR 0027) enter the product, off by default?

| | Today's rule (L) | With the option (L+S) | Source |
|---|--:|--:|---|
| Brief plays of 15-25 s found, 150 recordings new to 0712 (seen by 0781) | 636 of 900 | 776 | 0781 |
| Shared passages, every offset: wrong answers (result-file pairs) | 169 of 1,120 | 179 | 0832 |
| the same: results with a wrong file; passages wrong; recording-file pairs; unrelated files | 149; 18; 5; 0 | 159; 18; 5; 0 | 0832 |
| Shared passages, the played recording kept: results that find it | 388 + 286 of 660 + 470 | 415 + 306 | 0832 |
| Grid plays of 10-25 s: confident answers that flip when 399 records are added, then 100 removed | 0; 0 of 640 | 0; 0 | 0833 |
| Search time | one search | about twice | 0780, 0782 |

- **What it finds:** short plays whose third window today depends on where the 10 s grid falls: 140 of 900 generated brief plays on recordings new to 0712 (0781), 81 of 640 grid queries here, 47 shared-passage results; it loses none anywhere measured.
- **What it costs on shared material:** 10 more wrong result-file pairs over 1,120 results (159 results with a wrong file instead of 149) on the first shared panel (+6%), all related versions (Fire's remixes, Time Is Broken, Ignorance) in passages today's rule already gets wrong at other offsets, mostly where a 20 s passage starts on a window border; no new passage, file or recording pair, nothing unrelated, nothing on the second panel. 0831's bars (N1-N3) all hold: no worse over a uniform start.
- **Stability:** no confident answer flips for either system under the library changes of 0285; the plays the option adds hold 357 hits or more, far from the rule, so the test is weak exactly at the threshold.

**Recommendation, by the rule fixed in 0831: merge opt-in.** The help text may still say what 0832 shows, since a user meets it: on records that share a passage, the option names a related version at a few more starting positions of that passage than the plain search (it names no record the plain search never names there). Change no default and no threshold. Before a default could change, ADR 0027's "What is missing" stands: the shared panels' validation halves, 0783's fresh NAS panel, real mixes with short plays, a perturbation panel with plays decided near 240 hits, NAS-scale repeats of 0832 and 0833, and both regressions with the option on.

**Limits.** Every number here except 0781's (recordings new to 0712, at NAS scale) and the timing (0782, the development mixes at NAS scale) rests on seen recordings (22 in 9 families on the shared panels, wrong answers in 2 of them; 8 on the grid), at 262 tracks, with passages after silence and generated plays rather than plays in real mixes. The development mixes show no change either way (0780, 0782).
