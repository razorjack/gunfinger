# 0490: the refined NAS store, and refined event points' margin on the seen NAS seeds (bar N1)

**Question** (brief 106, steps 1 and 2; bar N1 registered in 0470, `7fe7013`, by session 104). Is the refined store of the NAS collection complete and of the candidate's front end, and does `refined+query-dense+quota-40` widen the margin of the weakest right answer over the strongest detection with no known relation (class iii) on the seen sweep seeds, against the base `query-dense+quota-40` (2.10, 0412), to at least 2.31 with at most 1 miss?
**Method.** The store: `work/s106/scripts/store_check.py` reads each record's header (magic, version, profile, source path) in `work/invariant/peaks-nas-refined` and in the ladder's NAS store (`work/s106/store-check.txt`). N1: build `work/bin/s106-a/` (`5ad19dc`), `invariant-nas sweep --seed S` for seeds 2026 and 2031-2034 (panels `work/s96/panels`, 720 queries each, 540 indexed) with `--invariant-variant refined+query-dense+quota-40 --invariant-rule 128,123 --invariant-peaks-dir work/invariant/peaks-262-refined --collection-peaks-dir work/invariant/peaks-nas-refined --chain-windows` (`work/s106/seen.sh`, 08:32-09:29, 12 jobs beside two other queues and session 108: times indicative only); each run once, every log `exit 0`. The base's figures are session 98's reports (`work/s98/nas`), as registered. Margins by `work/s98/margins.py` and session 96's classes, both unchanged, through `work/s106/scripts/score_nas.py n1` (output `work/s106/n1.txt`), which reproduces 0412's base figures exactly. Rests on the seen seeds' **203 distinct recordings** (by the duplicate clusters; 0470).

**The store.** 40,666 records and 40,666 tag files, the same names, source paths and source sizes and times as the ladder's NAS store (40,666 records); every record of the candidate's front end (`... blur=3x3 refine=parabola`); no source names `EM_1999` or `Ed_Rush_Optical.mp3`; 3,756,269,984 bytes; listing digest (sorted name and size) `41d836a087b8...`, store digest by session 107's method `cca19690980d...`.

| Seen seed | Base: weakest right; strongest (iii); margin | Candidate: weakest right; strongest (iii); margin | Candidate over base: weakest; (iii); margin |
|---|---|---|---|
| 2026 | 208; 47/2; 4.43 | 255; 70/2; 3.64 | 1.23; 1.49; 0.82 |
| 2031 | 221; 105/2; **2.10** | 210; 125/**3**; **1.68** | 0.95; 1.19; 0.80 |
| 2032 | 159; 47/2; 3.38 | 230; 45/2; 5.11 | 1.45; 0.96; 1.51 |
| 2033 | 198; 76/2; 2.61 | 259; 63/2; 4.11 | 1.31; 0.83; 1.58 |
| 2034 | 155; 62/3; 2.50 (1 miss) | 218; 69/3; 3.16 (0 misses) | 1.41; 1.11; 1.26 |
| **N1**: smallest margin; misses | 2.10; 1 | **1.68; 0** | **fails** (at least 2.31) |

- **Seed 2031 decides it.** The candidate's weakest right answer falls from 221 to 210 hits, and the top of class (iii), Bad Company - Bullet Time (Maldini VIP) [CUT] on a rip of The Nine at +3%, rises from 105 hits in 2 windows to 125 in 3, 3 hits below the NAS rule of 128. The same pair tops class (iii) on seed 2031 under every invariant profile (0412).
- **Elsewhere the margin widens:** 1.26-1.58 times on seeds 2032-2034, where the weakest right answer rises 1.31-1.45 times and class (iii) moves 0.83-1.11 times. On seed 2026 it narrows (Aphrodite - Hazey Bass on Karma Sutra: 47 to 70 hits).
- **The registration's test of failure is met:** the smallest margin is at or below 2.10, while the true hits rise (0442) and a right answer's median hits rise 496 to 514 (pooled, 0492). The weakest right answer rose more than class (iii) on three seeds of five, so the finer places help most queries; they did not help on the pair that sets the margin.
- Strongest class (ii): The Nine's Evol Intent VIP on 4 seeds (212-320 hits, base 225-328) and Cool Rock Shook Ones on 2026 (165, base 174). The null's median per indexed query is 6-7 hits (base 7-8).

**Conclusion.** The refined store is complete and of the candidate's front end. N1 fails: the smallest margin over class (iii) on the seen seeds is 1.68, below the base's 2.10 and the registered 2.31, because on seed 2031 a recording by the same artists with no known relation to the query (Bullet Time (Maldini VIP); session 98 asked whether it shares material with The Nine) gathers more aligned hits under refined places (125 in 3 windows) and the weakest right answer fewer. Any failed bar ends the variant (0470); N2-N4 are in 0491.
