# 0441: the invariant engine's partners chosen by place, screened at a fixed density

**Question** (brief 101, R1, R3, R4; registered in `014ca7a` before this run). At the base `query-dense+quota-40`, do partners chosen by their place in the box give a query more true hits per second under damage than the base's two loudest points, without loss on clean audio, at the same postings per second?
**Method.** Build `work/bin/s101-a` (commit `e2f80cb`, reviewed by Codex `gpt-6.2-sol`, brief D3), FFmpeg 9.0.2. `work/s101/screen.sh`: `gunfinger-eval --work work/s101/screen event-survival --seed 2026 --files 24 --variants v0,query-dense,query-dense+quota-40,partners-nearest+B,partners-loudest-nearest+B,partners-loudest-of-8+B,partners-halves+B` (B the base), then `invariant-stats --invariant-variant NAME` for the base and each candidate. 0340's 24 recordings and renders, with two damages added after the three earlier ones (bass boost 12 dB, 12 dB clipping; D2); the version 0 and version 1 rows reproduce 0340 and 0411 exactly. True hits per second of query pooled per group; table `work/s101/screen_table.py` (output `screen_table.md`). Rests on **24 recordings**.

| True hits/s (against the base) | whole-bin | half-bin | key lock | high-pass | broadcast | blend 0 dB | bass boost | clipping | S1 | S2 | postings/s | lookup reads |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| version 1 (quota 20) | 10.86 | 7.89 | 9.68 | 1.80 | 2.06 | 2.37 | 8.24 | 3.15 | | | 19.86 | 44.4 |
| **base** `query-dense+quota-40` | **19.60** | **14.58** | **17.92** | **3.40** | **3.52** | **3.36** | **15.57** | **5.52** | | | **39.24** | **88.4** |
| `partners-nearest` | -20.4% | -22.2% | -25.7% | -15.0% | -22.6% | -44.6% | -14.4% | -34.1% | -26.2% | -25.7% | 39.28 | 90.9 |
| `partners-loudest-nearest` | -14.5% | -15.3% | -18.8% | -1.9% | -16.1% | -34.7% | -10.3% | -23.0% | -17.2% | -18.8% | 39.29 | 34.7 |
| `partners-loudest-of-8` | -7.9% | -9.1% | -12.1% | -20.3% | -11.0% | -25.3% | -7.1% | -16.1% | -16.0% | -12.1% | 39.30 | 72.2 |
| `partners-halves` | -1.0% | +0.8% | -1.6% | +2.3% | +10.9% | -5.8% | +1.2% | +2.0% | +2.1% | -1.6% | 39.23 | 76.4 |

- **Density held.** Every candidate stores 39.23-39.30 postings per second (S3: within 0.2% of the base) and its query hashes 50.7-50.9 triplets per second of clean audio (base 50.3).
- **The more of a choice is by place, the more it loses.** Taking both partners by place loses 20-26% on clean audio and most under the blend (-45%) and clipping (-34%); one loud and one near partner loses 15-19%; the loudest of the 8 nearest, 8-12%. An inference, not traced: a place-based choice changes whenever an earlier point of the box is lost or added, quiet points come and go most under damage, and the loudest points, the base's choice, survive best.
- **Halves** keeps both partners loud and only fixes which half each lies in: it matches the base within 2% on clean audio and gains under broadcast (+10.9%) but loses under the blend (-5.8%); its damaged mean is +2.1%.
- **Specificity.** One near partner makes lookups read 0.39 times the base's postings (probably because the near partner's interval and ratio spread hashes over more buckets; not traced), but the true hits fall faster.
- Against the base's clean whole-bin rate, the bass boost costs it 21%; high-pass, broadcast, the blend and clipping cost it 72-83%.

**Conclusion.** No candidate meets S1 (at least +10% over the five damages): the best is `partners-halves` at +2.1%; three lose more than 5% on a clean group (S2). By R4, position loses to loudness: the papers' energy rule, applied per anchor as version 0 does, is the best of the five choices at a fixed density, and none goes to the protocol. The choice does matter (three candidates lose 8-26%), so the result is not "partners do not matter". Limits: 24 recordings, one excerpt each, lossless renders; true hits at the true alignment, not a search's lines; one box and one gap (32 steps) per choice.
