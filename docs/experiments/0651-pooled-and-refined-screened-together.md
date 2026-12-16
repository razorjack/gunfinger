# 0651: refined places and pooled steps screened together: nearly multiplicative, and a registered failure under the low-pass

**Question** (brief 123, step 2; AU1-AU4 registered in `docs/brief-123.md`, commit `5e25e68`, before the run). Does the pair (refined places on pooled-3's energies) give at least 0.80 of the multiplicative gain of the two single changes in true hits per second at the half-bin speeds (AU1) and under the 1 kHz high-pass (AU2), at least 0.98 of the better single's ratio in every other group (AU3), and postings within 5% (AU4)?
**Method.** Build `s123-b`. `event-survival --before-quota --lost-points` at quota 40, the base, `refined`, `@pooled-3` and the pair on the same renders: set S, seed 2026 (0632's 24 recordings, 22 min) and set C, seed 2210 `--avoid` session 121's screening (0633's 24, 51 min; times indicative, a loaded machine). Scoring `data/0651-additivity.py` (output `data/0651-additivity.md`): ratios of hits pooled over both sets, s = (r_RP - 1) / (r_R r_P - 1), q = r_RP / max(r_R, r_P), joint bootstrap over recordings within each set. Rests on **48 recordings** (S seen by session 121's choice; C not). The base's and pooled-3's ratios equal 0632's and 0633's on every group printed there, so this build reproduces `s121-c`'s event points.

| True hits/s against the base, 48 recordings | refined | pooled-3 | pair | product | s | q |
|---|--:|--:|--:|--:|--:|--:|
| half-bin speeds (AU1) | +29.3% | +12.2% | **+43.6%** | +45.2% | **0.96** | 1.110 |
| high-pass 1 kHz (AU2) | +9.6% | +47.0% | **+59.5%** | +61.2% | **0.97** | 1.085 |
| whole-bin | +5.8% | +12.9% | +19.2% | +19.4% | 0.99 | 1.056 |
| key lock | -0.6% | +16.0% | +15.5% | +15.3% | 1.01 | 0.996 |
| bass kill | +11.5% | +25.7% | +39.2% | +40.2% | 0.97 | 1.107 |
| broadcast | +9.4% | +3.1% | +11.2% | +12.8% | 0.88 | 1.017 |
| blend 0 dB | +8.0% | +9.5% | +17.4% | +18.3% | 0.95 | 1.072 |
| bass boost | +11.5% | +14.7% | +27.3% | +27.8% | 0.98 | 1.110 |
| clipping | +7.8% | +3.1% | +12.1% | +11.1% | 1.09 | 1.040 |
| low-pass 2 kHz (AU3) | +12.4% | -2.3% | +9.8% | +9.8% | 1.00 | **0.977** |
| postings/s (AU4) | +0.0% | -0.2% | -0.2% | | | |

- **The bars.** AU1, AU2 and AU4 hold; **AU3 fails** on the low-pass at 2 kHz, where the pair keeps 0.977 of refined alone's ratio against the registered 0.98. By the registration the two do not add up. On set S alone every bar holds; on set C alone AU3 fails there too (0.971).
- **What fails.** Under the low-pass the pair is almost exactly the product of the two singles (+9.82% against +9.83%, s = 1.00): refined gains 12.4% and pooled-3 loses 2.3% there, as it did in 0632 and 0633 (-1.3%, -3.2%). The pair inherits pooled-3's loss; nothing in the combination costs extra. For a multiplicative pair, q is the gain of the part that does not lose, so a loss of more than 2% by one part fails a bar of 98% of the better single; here the bar measures pooled-3's own low-pass loss (set S alone passes, q 0.984, with pooled-3 at -1.3%).
- **Elsewhere they compose nearly multiplicatively.** s lies between 0.88 (broadcast) and 1.09 (clipping), 0.95-1.01 in eight of ten groups. Joint bootstrap: s at the half-bin speeds 0.94-0.99 (95%), under the high-pass 0.92-1.03; q 1.09-1.13 and 1.06-1.11. The pair beats both singles at the half-bin speeds on 23 and 22 of 24 recordings per set, under the high-pass on 20 and 18.
- **The second change is worth adding (W).** With pooled-3 in place, refinement adds 27.9% at the half-bin speeds (1.436 / 1.122; 29.3% alone) and 8.5% under the high-pass (9.6% alone); with refinement in place, pooling adds 11.0% at the half-bin speeds and 45.4% under the high-pass (12.2% and 47.0% alone). The pair beats the better single by q, whose 2.5% quantile is 1.088 at the half-bin speeds and 1.059 under the high-pass. Their errors are independent: refinement mends places between bins and steps, pooling the grid's phase in the top octave.

**Conclusion.** In true hits per second the two changes compose almost exactly multiplicatively (+43.6% at the half-bin speeds, +59.5% under the high-pass, +19.2% clean whole-bin). The registered bar AU3 fails on one group, the 2 kHz low-pass, by 0.3 points, because pooled-3 alone loses there; the failure is recorded as registered. Limits: true hits at the true alignment, not answers (0652); 48 recordings, one excerpt each.
