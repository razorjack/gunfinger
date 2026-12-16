# 0632: four front ends for the upper octaves, screened at quota 40

**Question** (brief 121, step 3; S1-S6 registered in 0630, `18566d0`, before the run). Against the base `query-dense+quota-40`, which front end that samples the upper octaves otherwise gives at least 25% more true hits per second under a 1 kHz high-pass, a gain under the bass kill, no clean group down more than 2%, no other damage down more than 5%, and postings per second within 5%?
**Method.** The run of 0631 (build `s121-c`, 0441's 24 recordings and renders with the bass kill and the low-pass at 2 kHz, seen data), five profiles on the same renders, each candidate as `query-dense+quota-40@NAME` with the tile of +-11 steps (densities within 5%, 0630). Scoring `data/0632-screen_table.py` (output `data/0632-screen-table.md`); it checks each profile's full identifier and the registered 24 recordings. Rests on **24 recordings**.

| True hits/s against the base | whole-bin | half-bin | key lock | high-pass (S1) | bass kill (S2) | broadcast | blend 0 dB | bass boost | clipping | low-pass 2 kHz | points/s | top octave lost: half step |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| base | 19.60 | 14.58 | 17.92 | 3.40 | 9.21 | 3.52 | 3.36 | 15.57 | 5.52 | 13.62 | 50.9 | 30.9% |
| `atoms-216` | +13.8% | +6.4% | +16.8% | **-0.3%** | +15.8% | +12.6% | +9.1% | +13.6% | +6.7% | +13.4% | -0.9% | 8.3% |
| `atoms-288` | +6.2% | +6.2% | +7.8% | **+25.0%** (below by rounding) | +13.0% | +8.3% | +4.9% | +7.8% | +4.1% | +2.0% | -0.5% | 17.4% |
| `pooled-3` | +14.0% | +11.8% | +17.7% | **+45.5%** | +26.6% | +3.1% | +11.3% | +15.7% | +4.7% | -1.3% | -1.6% | 8.1% |
| `smoothed-216` | +14.2% | +14.7% | +16.4% | **+30.4%** | +21.8% | +10.6% | +13.1% | +15.6% | +7.6% | +5.9% | -1.5% | 15.6% |

- **The bars.** `pooled-3` and `smoothed-216` pass S1-S5; `atoms-216` fails S1 (-0.3%) and `atoms-288` fails it by a hair (ratio just under 1.25, printed +25.0%). Postings per second are within 0.2% for all (S5). By S6 the winner is **`pooled-3`** (each step's energy the largest of three analyses 21 samples apart), the largest high-pass gain.
- **Selection.** Bootstrap over recordings: `pooled-3` +45.5% (SD 6.9%, 95% interval +34.2% to +61.4%; 23 of 24 recordings up), `smoothed-216` +30.4% (SD 6.6%; 20 up). The best of four equal candidates would lie about one SD (7 points) above their mean, far less than the 15 points between the two passing arms; 0633 checks the winner on other recordings.
- **It works as designed.** `pooled-3` cuts the top octave's loss half a step off the grid from 30.9% to 8.1% and over the whole-bin speeds from 27.2% to 14.0% (key lock 23.6% to 9.4%); the octave from 880 Hz from 9.7% to 6.3% (0631's table, `data/0631-lost-table.md`).
- **Longer atoms fix the sampling but not the hits under the high-pass.** `atoms-216` cuts the half-step loss to 8.3% yet gains nothing under the high-pass; an inference, not traced: its narrower bands above 880 Hz no longer move with a change of speed (the transform is not covariant there), and the high-pass leaves only those octaves, so its speed-shifted renders lose there what the steadier grid gains.
- **Every clean group gains** 6-18% under the two passing arms, so steadier upper points also raise the true hits where the engine already answers.
- **Cost.** `pooled-3` makes three analyses per step: its front end took about 2.5 times the base's time on 12 files (`event-density`, indicative, shared machine); the index and postings do not change in size.

**Conclusion.** `pooled-3` passes every screening bar with the largest gains (+45.5% under the high-pass, +26.6% under the bass kill, +12-18% on clean groups) and goes to the confirmation (0633). `smoothed-216` also passes and is kept as the second, untested further. The two longer-atom variants fail S1 and leave the tree. Limits: 24 recordings, one excerpt each, lossless renders, seen data; true hits at the true alignment, not a search's lines.
