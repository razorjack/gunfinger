# 0364: the confirmation pass on the shared panels: related versions against plays

**Question** (brief 94, step 4c; R4 registered in `93a43c3`). With the played file indexed and left out, how often does a related version (remix, VIP, edit) become confident under the pass and 0360's rule, against version 0's 149 of 419 queries, and do the confirmed count or the share of eligible points confirmed tell related versions from plays?
**Method.** Build `work/bin/s94-a` (`83645db`); `work/s94/protocol.sh` in `work/s94/p`: `shared` on the development halves of both panels (`--other-peaks-dir work/s85/stores/other --invariant-other-peaks-dir work/s91/invariant-other`, `--engine invariant --invariant-confirm --invariant-rule 585,580`), on the renders of session 93's version 0 protocol. Shares come from `confirmations.jsonl`, joined to every report detection by asset, span and evidence (all joined; one key matches two log rows of shares 0.388 and 0.391, which changes no figure shown), `work/s94/shared_dist.py`. **22 recordings in 9 families** (0320). Validation halves not named.

| | Panel 1 (250 queries) | Panel 2 (169) | Both |
|---|--:|--:|--:|
| Related version confident, played left out: version 0 (0320) | 103 | 46 | 149 |
| The same, the pass (**R4: at most 149**) | **85** | **9** | **94** |
| The same, the ladder (0320) | 99 | 6 | 105 |
| Played file confident, everything indexed: version 0; the pass | 182; 182 | 123; 123 | |

Every detection of the played file (everything indexed) and of a related version (played left out), confirmed evidence and share of eligible points confirmed, quantiles 0 / 10 / 50 / 90 / 100%:

| | Detections | Evidence | Share | Share 0.5 or more |
|---|--:|---|---|--:|
| Panel 1, played | 418 | 431 / 628 / 1,620 / 5,690 / 8,770 | 0.47 / 0.61 / 0.84 / 0.93 / 0.96 | 413 |
| Panel 1, related | 329 | 77 / 262 / 589 / 1,340 / 1,980 | 0.12 / 0.25 / 0.32 / 0.46 / 0.58 | 8 |
| Panel 2, played | 381 | 413 / 706 / 1,230 / 2,320 / 3,570 | 0.43 / 0.60 / 0.72 / 0.90 / 0.97 | 373 |
| Panel 2, related | 300 | 78 / 266 / 424 / 517 / 948 | 0.15 / 0.27 / 0.35 / 0.48 / 0.52 | 21 |

- **R4 holds**: 94 of 419 queries name a related version confidently, against version 0's 149 and the ladder's 105; no play is lost (182 and 123 as version 0).
- **The count does not separate them.** On panel 1, half the related detections hold 589 points or more, above the weakest play (431) and the rule; 168 of 329 reach 585 (on panel 2, 12 of 300). A related version confirms the points of the passage it shares, and a long shared passage holds as many as a short play.
- **The share nearly does.** A play confirms most of its span's points (medians 0.84 and 0.72); a related version far fewer (medians 0.32 and 0.35); whether its confirmed points lie only in the shared passage was not checked. At a share of 0.5, 786 of 799 play detections lie at or above it and 600 of 629 related ones below; of the 94 queries named confidently, 2 hold a confident related detection at 0.5 or more. This is described, not registered: the threshold was read off these data.

**Conclusion.** The pass names related versions less often than version 0 (94 against 149 of 419, the ladder 105) through its higher rule (at 40 points in 3 windows it would name 191), not because its count tells versions apart: by count, related versions and plays overlap widely. The share of eligible points confirmed separates them on these two panels (a play above 0.5 in 98% of detections, a related version below it in 95%), which a count cannot. Limits: 9 families, development halves only; 262 tracks plus 109 files; a share rule would need its own registration and the validation halves.
