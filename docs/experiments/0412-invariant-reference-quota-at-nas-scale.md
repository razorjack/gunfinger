# 0412: a denser reference at the NAS collection's size, with its costs

**Question** (brief 98, R0.3, R2.1 and R2.3, registered in `ab2eeef`; cuts D5). At NAS scale on the seen sweep seeds, how far do reference quotas of 40 and 60 move the weakest right answer away from the strongest detection of a recording with no known relation (class iii) and of a related one (class ii), and at what cost?
**Method.** Build `s98-b` (`8f63147`), `invariant-nas sweep --seed S` with `--invariant-variant query-dense+quota-N --invariant-rule 50,45` in `work/s98/nas` (`nas3.sh`, `nasB.sh`, `nasC.sh`; the index of 40,545-40,563 assets built under the quota), panels `work/s96/panels/`. Quota 40 on seeds 2026 and 2031-2034; quota 60 on 2026 and 2031-2033 (its 2034 run was stopped, D7); scans and `stats` cut (D5). Version 1 is session 96's reports. `work/s98/margins.py` (session 96's classes, imported unchanged): per indexed query the strongest right detection in 3 windows or more, whatever the rule; output `work/s98/margins-seen.txt`. Costs: `work/s98/costs.py`; NAS index sizes are estimates: version 1's 302.6 million postings times the candidate's postings per second at 262 tracks over version 1's 19.86. Version 1 ran on 24 jobs, the candidates on 16, so times are descriptive only. Rests on five sweep panels of 77-79 recordings (167 distinct over seeds 2026-2032, 129 over 2033-2034).

| NAS scale | Version 1 (20) | Quota 40 | Quota 60 |
|---|--:|--:|--:|
| Weakest right, 2026 / 2031 / 2032 / 2033 / 2034 | 58 / 77 / 74 / 77 / 62 | 208 / 221 / 159 / 198 / 155 | 236 / 221 / 249 / 264 / - |
| Strongest class (iii), hits/windows | 46/2, 77/2, 44/2, 56/2, 42/2 | 47/2, 105/2, 47/2, 76/2, 62/3 | 48/2, 111/2, 47/2, 76/2, - |
| **Margin over class (iii)**; smallest (R2.1: at least 1.25) | 1.26, 1.00, 1.68, 1.38, 1.48; **1.00** | 4.43, 2.10, 3.38, 2.61, 2.50; **2.10** | 4.92, 1.99, 5.30, 3.47; **1.99** |
| Strongest class (ii); margin over it | 104-202; 0.38-0.58 | 174-328; 0.60-1.20 | 201-359; 0.74-1.17 |
| Misses (no right detection in 3 windows), of 2,700 | 2 | 1 | 0 (of 2,160) |
| Null, indexed: median; 99th percentile | 6-7; 28-32 | 7-8; 30-49 | 7-8; 31-54 |
| Postings per second at 262 tracks; NAS index (estimate) | 19.86; 302.6 M, 2.42 GB | 39.24; 598 M, 4.8 GB | 48.67; 742 M, 5.9 GB |
| Postings read per query-second, mean over the seeds run (R2.3: at most 618,750) | 239,766 | 485,953 | 610,794 |
| Search per 30 s query on 16 jobs; index build (indicative only) | 3.7-5.3 s; 42-69 s | 8.1-11.8 s; 84-153 s | 11.9-15.4 s; 121-176 s |

- **The weakest right answer rises more than class (iii).** Against version 1 on the same seed, the weakest right answer rises 2.15-3.59 times under quota 40 (2.87-4.07 under 60), and the margin over class (iii) 1.69-3.52 times (1.99-3.90). The top class (iii) pair is the same on seed 2031 (Bad Company - Bullet Time (Maldini VIP) [CUT] on The Nine at +3%: 77 to 105 and 111 hits) and on 2033 (Aphrodite - Hazey Bass on Karma Sutra: 56 to 76), and changes on others. The null's median rises by at most one hit; its 99th percentile by up to 1.7 times.
- **The strongest class (iii) detection in 3 windows**, seed 2034 under quota 40: Ed Rush & Optical - Funktion (Marky & Bungle Remix) [CUT] on Funktion at +1%, 62 hits (version 1: 41), the remix 0393 named.
- **Class (ii) stays above some right answers.** The Nine's Evol Intent VIP on The Nine's queries reaches 328 hits under quota 40 on seed 2033 (version 1: 202), above the weakest right answers (margin over class ii 0.60-1.20).
- **The miss**: DJ Hidden - Skektics at -8% of seed 2034 (223 hits in 2 windows under quota 40; version 1 151 in 2). Version 1's other, Subwave - Digital Symphony at -8% of 2026 (122 in 2), has 3 windows under both quotas.
- **The registered test does not refute density as the lever**: at 60 the screening's true hits rise by 104% (the mean over six groups) and the smallest margin over its four seeds is 1.99, above 1.10; a denser reference raised the margin over class (iii) on every seed run.

**Conclusion.** Quota 40 meets R2.1 (2.10; above version 1 on every seed; 1 miss) and R2.3 (39.24 postings per second, 485,953 read per query-second); with 0411 it meets R2 and is the candidate for the confirmation (0413). Quota 60 meets R2.1's margin thresholds on its four seeds (R2.1 asks five) and the cap on reading (610,794), but fails R2.3's cap of 47 postings per second (48.67). The cost is about twice version 1's index and reading, and twice its search time on this shared machine. Limits: five seeds of overlapping panels; no scans; quota 60 on four seeds; the classes are bookkeeping.
