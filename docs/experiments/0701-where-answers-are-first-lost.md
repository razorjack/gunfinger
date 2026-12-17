# 0701: where R and the ladder first lose an answer, on the true mapping

**Question** (brief 128, step 1; registered in 0700). When exactly one of R (quota 40 under A40 or T3-36, no pooling) and the ladder names a source, how far does the other engine's evidence get on the recipe's mapping: missing, too few windows, lines that do not link, or a linked chain under the rule?
**Method.** Session 119's present arm (150 excerpts at -3%, **seen**), searched again with build `s128-a` (`work/s128/seen.sh`): quota 40 under the union with chains and break lines, the ladder's default matcher with `--ladder-lines`. On the four saved conditions both reruns equal session 119's runs (600 of 600 queries: R's chains and lines, the ladder's detections). Classed by `first_loss.py panel` (D1, after review 1: chains placed only through a kept line, each file of a cluster on its own); output `work/s128/first-loss-panel.json`. The fresh mixes of seed 2191 (0614) from session 119's saved files, `first_loss.py mixes`. Each row of the panel rests on as many distinct recordings as it has queries (one excerpt per recording).

| Condition, source | Only the ladder | R's evidence: under the rule / do not link / too few windows / missing | Only R | The ladder's evidence: under the rule / do not link / too few windows / missing |
|---|--:|---|--:|---|
| broadcast, played | 40 | 31 / 0 / 1 / 8 | 4 | 4 / 0 / 0 / 0 |
| clipping 12 dB, played | 6 | 5 / 0 / 1 / 0 | 28 | 28 / 0 / 0 / 0 |
| blend 0 dB, played | 11 | 4 / 0 / 2 / 5 | 22 | 22 / 0 / 0 / 0 |
| blend 0 dB, partner | 14 | 6 / 0 / 1 / 7 | 28 | 28 / 0 / 0 / 0 |
| blend -6 dB, played | 6 | 4 / 0 / 0 / 2 | 18 | 18 / 0 / 0 / 0 |
| blend -6 dB, partner | 5 | 1 / 0 / 2 / 2 | 3 | 3 / 0 / 0 / 0 |
| **All** | **82** | **51 / 0 / 7 / 24** | **103** | **103 / 0 / 0 / 0** |

- **The first loss is the hit count, not the windows or the links.** No loss in either direction has lines on the true mapping in 3 windows without a chain that links them. Every one of the ladder's 103 losses is a chain of 3 windows on the mapping (its lines confirm the place) with fewer than 240 hits: median 102-184 by row, at most 239. R's 51 linked losses hold medians of 46-61 raw hits by row against the 80 of A40 (at most 75), often with 3 windows of 10 hits or more summing under T3-36's 72.
- **Broadcast**: R's 40 losses are 31 linked chains under the rule (median 60 raw hits, at most 71), 8 missing (median 30; 2 of them hold a chain of 3 windows at the right speed that no kept line places) and 1 with 116 hits in 2 windows.
- **Blends**: R's "missing" losses (5 played and 7 partners at 0 dB) are the partner or excerpt masked by the other: median 45 and 14 hits on the mapping. Scored for both sources, R names 61 played and 64 partners at 0 dB, the ladder 50 and 50; at -6 dB 132 and 6, against 120 and 8.
- **The five short plays** (fresh mixes, 26-30 s, ladder only): all five are **too few windows**. Each play's evidence on its mapping lies in the two windows it fills completely: 100 and 101, 92 and 55, 117 and 102, 98 and 110, 72 and 54 raw hits (126-219, all above A40's 80). The windows at its edges hold 1.7-8.0 s of a fade-in or fade-out (fades of 9-14 s), and the chain links no line of R there; the ladder's detections of the same plays span 3 or 4 windows (378-587 hits). Five plays: a description of these cases, not a rate.

**Conclusion.** On broadcast, clipping and the blends both engines lose answers in the same way: the hits of the true mapping are linked across 3 windows and fall short of the rule's total. No answer is lost to lines that fail to link. The short plays are lost differently, to windows: their faded edges give R no line in a third window. Limits: 150 seen recordings, one excerpt each, 30 s excerpts; R's lines under 10 hits are seen only through chains.
