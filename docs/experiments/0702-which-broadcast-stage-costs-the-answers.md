# 0702: which stage of the broadcast processing costs the answers

**Question** (brief 128, step 2; registered in 0700). `robust`'s broadcast processing is a slow compressor (threshold 0.05, 6:1, attack 20 ms, makeup 4), a fast one (threshold 0.2, 20:1, attack 0.5 ms, makeup 2) and a limiter (0.7), encoded like every condition as MP3 at 128 kbit/s; it has no band limit or codec of its own (D3). Which stage costs R its answers against the ladder, and where are its candidates lost?
**Method.** Answers: the seen rerun of 0701 (session 119's 150 present excerpts at -3%, **seen**; build `s128-a`), each stage rendered alone and the chain without its fast compressor (`broadcast-without-fast`), both engines, scored by `broadcast_parts.py answers` (output `work/s128/broadcast-answers.json`). Candidates: `event-survival --seed 2026 --files 24 --variants query-dense+quota-40 --before-quota --broadcast-parts` on 0590's 24 recordings of the 262-track library (seen; other excerpts than the answers', D2), at 0.95 and 1.03, `broadcast_parts.py survival` (`work/s128/broadcast-survival.json`). Its rows for the earlier conditions equal 0590's to the second decimal.

| Render (150 recordings) | R | Ladder | Only R / only the ladder | Net deficit of R | R right here, not under the whole chain |
|---|--:|--:|--:|--:|--:|
| control (0613) | 150 | 150 | 0 / 0 | 0 | |
| slow compressor alone | 146 | 149 | 0 / 3 | 3 | 53 |
| fast compressor alone | 119 | 138 | 5 / 24 | 19 | 29 |
| limiter alone | 150 | 150 | 0 / 0 | 0 | 57 |
| without the fast compressor | 146 | 149 | 0 / 3 | 3 | 53 |
| the whole chain | 93 | 129 | 4 / 40 | 36 | |

| Per second of query, 24 recordings (of about 50 candidates) | anchor gone | partner gone | choice changed | field changed | quota | kept and alike | true hits/s |
|---|--:|--:|--:|--:|--:|--:|--:|
| clean (whole-bin speeds) | 7.04 | 4.07 | 8.69 | 7.54 | 3.78 | 19.09 | 19.60 |
| slow compressor alone | 13.14 | 9.88 | 13.10 | 6.06 | 1.08 | 6.44 | 7.07 |
| fast compressor alone | 19.12 | 11.08 | 10.25 | 4.09 | 0.58 | 4.59 | 5.18 |
| limiter alone | 10.17 | 7.13 | 11.30 | 8.12 | 1.90 | 11.08 | 11.68 |
| without the fast compressor | 13.09 | 9.75 | 13.44 | 6.02 | 1.06 | 6.34 | 6.94 |
| the whole chain | 21.35 | 11.88 | 9.72 | 3.33 | 0.42 | 3.02 | 3.52 |

- **The fast compressor costs the answers.** Alone it takes R from 150 to 119 and the ladder to 138 (R's net deficit 19); without it the chain costs R 4 answers and the ladder 1 (deficit 3). The whole chain costs more than the fast stage alone (93 and 129), probably because the slow stage's makeup gain lifts more of the signal above the fast stage's threshold (an inference, not traced). Removing the fast compressor recovers 33 of R's 36 net deficit; it is a change of the input, not of either engine.
- **The candidates go at the anchor, before the quota.** The fast stage alone loses 19.12 anchors per second (whole chain 21.35, clean 7.04) and 11.08 partners; the quota rejects 0.58. An index of every candidate would add 13% to its true hits (5.85 against 5.18): no re-ranking of the same candidates recovers the loss.
- **Hits do not translate one for one into answers.** The slow stage alone keeps 7.07 true hits per second against the limiter's 11.68, yet they leave R 146 and 150 answers; the fast stage alone keeps 5.18 and leaves 119. Where between these the answers start to go is not measured. (The survival renders are other excerpts at other speeds than the answers'; the two tables are compared by order, not by value.)
- **Lowering the rule is not a safe way back.** R's 31 linked broadcast losses (0701) hold at most 71 raw hits, 35.5 scaled; the strongest detection of no known relation seen when the union was set was 38 scaled (0485). A rule low enough to recover half of them would sit below it. Other configurations were not tried.

**Conclusion.** Broadcast's cost to R is the fast compressor's: a 0.5 ms attack at 20:1 removes the anchors of most candidates (by inference, the peaks of short transients that event points sit on), and the ladder's pair hashes lose fewer answers to it (138 against 119). The loss is at the front end, before any rule; recovering it would most likely need event points that survive fast compression rather than a change of rule. Limits: 150 seen recordings, one excerpt each at -3%, 30 s; survival on 24 other recordings.
