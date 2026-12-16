# 0643: A40 or T3-36 for quota 40 on new recordings at NAS scale: every bar holds

**Question** (brief 122, step 4; registration 0642, committed in `bae1b66` at 04:42 before any query of the panel was searched; the scorer reviewed and committed with it). Does quota 40 under A40 or T3-36 gain over the union on recordings never used as queries, with no new unresolved confident detection, no answer lost and relatives within 20?
**Method.** Panel seed 2220 (`work/s122/panels/s122-panel-seed-2220.json`, SHA-256 `9559ccee4e40...`): 777 recordings in 777 clusters, present 150, absent 600 (removed whole), relatives 27; 5,439 queries per configuration. The ledger left out every cluster used before session 114 and those reserved tonight, but 5 relatives-arm recordings had been queried by sessions 120 and 116 tonight (their pools): 772 are new, all 750 of the present and absent arms among them. `work/s122/panel.sh` with build `s114-final`: version 1 and `query-dense+quota-40`, both with `--invariant-rule a58-or-t3-44` and `--chain-windows`, on the same renders, 05:01-05:39, each run once, both logs ending `exit 0` (25:57 and 37:06 wall on a shared machine, peaks 6.2 and 11.2 GB; indicative only). `rule_after_listening.py pool work/s122/pool-fresh.json` (panel hash, run rule, all 5,439 queries in order, no left-out file detected), then `registered` (output `work/s122/registered.txt`).

| Bar (quota 40, A40T36 against the union) | Measured | Holds |
|---|---|:-:|
| B1, no new confident group (d) outside the relatives arm's own relations | 0 | yes |
| B2, no present answer of the union lost | 0 | yes |
| B3, present gain at least 33 (half of 66) | **+61** queries in **50 clusters** | yes |
| B4, queries naming a relative at most 20 more | 53 to 63 (**+10**, as predicted), all on the relatives arm | yes |

| Present arm, right of 150 | Version 1, union | Quota 40, union | Quota 40, A40T36 | Gain over the union |
|---|--:|--:|--:|--:|
| control (-4%); clean +5% | 149; 150 | 150; 150 | 150; 150 | 0; 0 |
| high-pass 1 kHz | 41 | 46 | **72** | +26 |
| clipping 12 dB | 91 | 81 | **95** | +14 |
| beatmatched 0 dB; -6 dB | 61; 131 | 50; 121 | 57; 127 | +7; +6 |
| pink noise 0 dB | 36 | 17 | 25 | +8 |
| all 1,050 (damaged 750) | 659 (360) | 615 (315) | **676 (376)** | +61 |

- **Against version 1 under the union** on the same renders, quota 40 under A40T36 is right on 45 queries (43 clusters) where version 1 is not, and misses 28 (27 clusters) that version 1 answers: net +17. It leads on high-pass (+31) and clipping (+4) and trails on noise (-11) and both blends (-4 each). Under the union quota 40 trailed version 1 by 44.
- **Group (d) by name.** One unresolved pair is confident on the absent arm under the union in both configurations and so under A40T36 too, not new: Ilk - The Heather (Ilk's BS7 Mix) found Ilk - The Heather, both rootzdnb uploads, on the clean +5% query (113 scaled hits for version 1, 65.5 for quota 40), with no record of shared audio. The 13 new confident detections on the relatives arm (11 pairs; recorded relations of the played cluster, so B4's) are other rips and edits of the played tracks: Solman X and Soloman X - Headwreck (3), two Noisia & Phace - Homeworld rips, Total Science - Cashflow, DJ Trace - Final Chapta (Rollers Mix) and its CD rip, Rayner - Roadnight, two Inner City Life versions against the Radio Edit, Prisoners Of Technology - Sweet Vibrations, DJ Vital - Brassik, and Konverge - Quicksand against the DSCI4 minimix.
- **Strangers on this panel** (3 counted windows, no record): the strongest is the Ilk pair above (113 and 65.5), two mixes of one track by their titles, confident under the union already; among pairs whose titles name no relation version 1 reaches 41 (Ras - Intracept found Rogue Unit - Urban Blues, control), then 37 (two remixes of High Contrast - Music Is Everything), 35 and 34; quota 40 reaches 21.5 on the same Ras pair. Version 1's T3-44 again sat 3 scaled hits above such a stranger; A40T36 applied to version 1 (not registered) would add 2 confident strangers on the absent arm.

**Conclusion.** On 777 recordings, 772 of them never queried before, quota 40 under A40 or T3-36 met all four registered bars: 61 more right damaged queries than under the union in 50 clusters (92% of the predicted 66), none lost, no new unresolved detection outside the relatives arm, and 10 more queries naming a relative, all of them recorded relatives of a left-out recording (also +10, 52 to 62, on the 22 relatives clusters never queried before). Limits: one panel and one seed; seven conditions at two speeds, no broadcast; 27 relatives clusters; the run rule was the union, the frozen rule a scoring of the saved chains.
