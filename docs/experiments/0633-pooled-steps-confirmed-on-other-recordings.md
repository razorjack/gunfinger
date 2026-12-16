# 0633: pooled steps confirmed on 24 other recordings

**Question** (brief 121, step 3; C1 registered in 0630, `18566d0`). Does `pooled-3`, the screening's winner (0632), pass S1-S5 again on 24 recordings none of which the screening used?
**Method.** Build `s121-c`. `work/s121/confirm.sh`: `event-survival --seed 2210 --files 24 --before-quota --lost-points --avoid` the screening's report (every file of the screening's duplicate clusters left out of the draw; no file in common, checked), the base `query-dense+quota-40` and `query-dense+quota-40@pooled-3` on the same renders (8 jobs, 15.5 min, indicative only). Scoring `data/0632-screen_table.py` with 24 registered (output `data/0633-confirm-table.md`). Rests on **24 recordings**, unseen by this session's choices (they belong to the corpus library, which earlier sessions' panels drew from).

| True hits/s | whole-bin | half-bin | key lock | high-pass (S1) | bass kill (S2) | broadcast | blend 0 dB | bass boost | clipping | low-pass 2 kHz | postings/s | points/s | top octave lost: half step |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| base | 19.06 | 13.77 | 17.71 | 2.84 | 9.15 | 3.64 | 2.88 | 15.42 | 4.87 | 13.98 | 39.37 | 51.1 | 31.4% |
| `pooled-3` | +11.8% | +12.7% | +14.3% | **+48.8%** | **+24.8%** | +3.1% | +7.4% | +13.6% | +1.3% | -3.2% | -0.1% | -1.8% | 9.9% |

- **C1 holds.** S1 +48.8% (bootstrap SD 9.3%, 95% interval +32.8% to +68.9%; 22 recordings up, 1 down), S2 +24.8%, S3 worst clean group +11.8%, S4 worst other damage -3.2% (the low-pass at 2 kHz, within -5%), S5 postings -0.1%.
- **The screening's gain carried over.** Under the high-pass +48.8% here against +45.5% on the screening's recordings, under the bass kill +24.8% against +26.6%, so selection among four candidates does not explain the winner's gain.
- **The mechanism again.** Half a step off the grid the top octave loses 9.9% of its points against the base's 31.4% (on the grid both 4.3%).
- **The one loss.** The low-pass at 2 kHz loses 3.2% here and 1.3% on the screening's recordings: an inference, not traced: below 2 kHz the gain of pooling is smaller and the filter removes the octave where it is largest.

**Conclusion.** `pooled-3` passes S1-S5 on recordings the screening did not use, with gains of the same size; it goes to the 262-track protocol (0634). Limits: 24 recordings, one excerpt each, lossless renders; true hits at the true alignment, not a search's detections.
