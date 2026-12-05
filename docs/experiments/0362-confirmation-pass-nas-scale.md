# 0362: the confirmation pass at the NAS collection's size

**Question** (brief 94, R2, R3 and R5, registered in `93a43c3`). At NAS scale, does the confirmed evidence separate the weakest right answer from the strongest other detection by at least 3 times (the remix both engines name aside), where version 0's hits give 1.09 and the ladder 7, and does it keep every answer?
**Method.** Build `work/bin/s94-a` (`83645db`); `work/s94/nas.sh` in `work/s94/nas`: `invariant-nas --invariant-confirm --invariant-rule 585,580` (0360's rule) `sweep --seed 2026` and `scan` of `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, on session 92's index protocol (40,563 assets in the sweep, 40,688 in the scans) and its library map and clusters. Version 0: session 92's reports (`work/s92/w`, 0331); the ladder: 0335. "Other": any detection of another recording on an indexed query, any detection on a held-out one. The sweep rests on **79 distinct recordings** (59 indexed in 60 draws, 20 held out), the scans on **40 referenced tracks**. Data: the reports and `confirmations.jsonl`; `work/s94/compare.py`.

| At NAS scale | Ladder (0335) | Version 0 (0331) | Pass |
|---|--:|--:|--:|
| Sweep: answered of 540; confident wrong | 540; 7 (remix) | 540; 7 (remix) | 540; 7 (remix) |
| Weakest right; strongest other, remix aside | 704; 100 | 47; 43 | 768; 287 |
| **Ratio (R2: at least 3)** | 7.0 | 1.09 | **2.68** |
| Median right answer at 0% | 1,096 | 357 | 1,309 |
| Other detections over 720 queries | 31,459 | 3,531 | 557 |
| Scans: tracks of 40; wrong entries | 40; 0 | 40; 0 | 40; 0 |
| Scans: weakest right (Stakka, 2003, Nocny) | 1,764, 3,164, 386 | 619, 391, 54 | 5,020, 4,560, 1,352 |
| Scans: strongest file that does not play | 94, 146, 197 | 30, 23, 35 | 394, 337, 532 |
| Scans: ratio | 18.8, 21.7, 1.96 | 20.6, 17.0, 1.54 | 12.7, 13.5, 2.54 |

- **R2 fails: 2.68, not 3.** The strongest other detections in the sweep, in order: the held-out Cool Rock Stuff in Cool Rock Shook Ones (746-886 points at seven speeds, confident, share of eligible points confirmed 0.54-0.62, the remix set aside by R2); Aphrodite - Karma Sutra naming Aphrodite - Hazey Bass (287 and 263, share 0.28; the pair session 92 inferred to share material); Item Code - Protection (IBS Faction VIP remix) naming Item Code - Protection (174-225, share 0.21-0.29); Decoder - Dead Fall naming Trend - CQ (157, share 0.18); Ryme Tyme - Payback naming two rips of DJ Die - On Time (112-114, share 0.13). The first three are a remix, a VIP and a pair inferred to share material; Dead Fall and Trend - CQ meet again in the Nocny scan, under Dead Fall; the last pair has no known relation. With the remix, the VIP and the Karma Sutra pair aside, the ratio would be 768 / 157 = 4.9, but R2 did not set them aside, and apart from the Cool Rock pair (a listening verdict, `docs/history/session-notes-40-69.md`) nobody has listened to them.
- In the scans the strongest file that does not play is again related: Star Trails' Synergy remix in Stakka (394), Digital & Spirit - Phantom 2018 under Phantom Force in 2003 (337, 3 windows), Mampi Swift - 2000 under The Kraft (aka Mampi Swift) - Stab 2 Def in Nocny (532, 3 windows, 0.91 of the rule); shared audio there is an inference from the names.
- **R3 holds at this size and R5 holds**: every indexed query and every referenced track that version 0 answers is answered, with the same seven remix detections and nothing else confident. Other detections fall from version 0's 3,531 to 557 (detections of 10 first-pass hits or more enter the pass; 390 of the 557 keep 10 points or more), related versions included.
- The pass read 1,335 records from the collection's store for the 720 sweep queries (1.9 per query) and 142-283 per mix.

**Conclusion.** At NAS scale the pass raises the sweep's margin from 1.09 to 2.68 and Nocny's from 1.54 to 2.54, but not to R2's 3: what now limits it is related material (remixes, VIPs, the same producer's tracks), which confirms its shared passages' points as a play does, not chance. Limits: one seed and three mixes; the relations named are inferences from names.
