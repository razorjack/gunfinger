# 0791: window rules replayed on fixed evidence, on 0712's seen plays

**Question** (brief 137, steps 1-2; **seen**: 0712 scored this panel). With the ladder's hits held fixed, are short plays lost to where the 10 s windows fall, and what do rules of fewer windows find on the same evidence?

**Material.** Session 129's registered panel (seed 2291: 150 present and 120 absent recordings, new to 0712, and 30 seen relatives; control and plays of 15, 20 and 25 s between two passages of a recording that is not indexed, cut or with 3 s crossfades, at -3%; 2,100 queries), rendered again from its panel file (`work/s137/render-seen.sh`, build `s134-c`, as session 136 did). 900 plays on 150 recordings.

**Method.** Build `s137-c` (`--ladder-evidence`, the code of `bce17c8`; `work/s137/seen.sh`, 6 jobs, one NAS slot, 54:14 wall clock, peak 4.98 GB, a machine shared with other sessions, indicative). Each query is searched on both grids (`Grid::First`, `Grid::Second`) before any merge; each second-pass candidate with 40 hits or more within 25 frames of its alignment is saved with its timed hits. Scored by `window_rules.py panel` (`work/s137/score-seen.sh`; `seen-score.json`, `seen-score-full.json` with the continuous start; the trial verdict files of 2026-12-17 in `seen-score-trial.json`, identical counts). Rules as 0790 states them.

**The replay reproduces the search.** All 4,525 saved candidates of both grids, replayed at their own grid, give their search's hits, windows and span exactly; no alignment was clamped. The first grid's detections equal 0712's on all 2,100 queries (asset, hits, windows, level). L+S (the two searches' confident files) finds 776 plays, as the product's option did in 0781; the replay of the second decision on the first grid's evidence (L2r) finds 778.

| Plays found of 150 (all of 900) | L 240 | L+S 240 | L2r 240 | W2 240 | V3 240 | A15 240 | S15 240 | Z20 240 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 15 s cut / faded | 67 / 27 | 131 / 46 | 133 / 46 | 150 / 141 | 150 / 142 | 5 / 2 | 150 / 3 | 148 / 141 |
| 20 s cut / faded | 143 / 101 | 150 / 149 | 150 / 149 | 150 / 150 | 150 / 150 | 150 / 142 | 150 / 150 | 150 / 149 |
| 25 s cut / faded | 150 / 148 | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 150 |
| all | 636 | 776 | 778 | 891 | 892 | 599 | 753 | 888 |

- **Why the first grid misses.** Of the 264 plays L misses, 255 already hold 240 hits or more on the first grid and fail only the 3-window condition (83 cut and 114 faded 15 s plays, 7 cut and 49 faded 20 s plays, 2 faded 25 s plays); 9 (faded 15 s) have fewer than 240 hits; none lacks a candidate of the right file, and all 264 have saved evidence.
- **Evidence crossed with decisions (D4).** Of L+S's 140 rescues, 139 are made by the start-5 decision on the first grid's unchanged evidence (share 0.993, [0.977, 1.000] resampling 124 recordings with a missed play; 95 recordings have a rescue); 1 needs the second grid's own evidence; 3 more plays are rescued in the replay but not by the product. So the grid's gain lies in the decision, not in the candidates or alignments the second search finds. This concerns the alignments each search kept (0790's limit).
- **Grid start alone** (today's rule at 240 on the first grid's evidence, windows from 0-9 s): 606-640 plays of 900; 15 s cut plays 56-74, 20 s faded 89-101.
- **Two names for "B(15)".** A15 (the span; 0761's "B(15)") finds 5 and 2 of the 15 s plays; S15 (supported seconds; 0136's B(15)) finds 150 cut but 3 faded 15 s plays: a faded play's first and last 3 s hold too few hits to support 15 distinct seconds.
- **At 240 hits every rule that relaxes the windows** (W2, V3, V4, Z20) finds 888-892 plays, 112-116 more than L+S, with none lost against L.

**Conclusion.** On these seen plays the misses are almost all window placement with the evidence in hand: 255 of 264 missed plays hold 240 hits, and 139 of the second grid's 140 rescues come from the second decision on unchanged evidence. Rules that ask for fewer windows find more of these plays than the second grid at 240 hits; their cost is 0792's. Limits: one seed, one speed (-3%), crossfades of 3 s, generated plays (not real mixes); seen recordings.
