# 0903: windows every 5 s on one search: the strongest strangers on session 135's absent recordings

**Question** (brief 148, step 3, second part; registered in 0900, commit `cd4a6e95`). Does the product's option `--overlapping-windows` (P: 200 distinct hits in 3 counted windows of two grids of 10 s windows, 5 s apart, on one search) name a file of group (c), (d1) or (d2) confidently where today's rule (L: 240 hits in 3 windows of the first grid) does not, on recordings left out of the index?

**Material.** Session 135's panel (0770): 3,000 recordings never exposed before it, each left out of the NAS-scale index with its cluster (3,493 files), one intact 30 s excerpt each and 996 equal-level blends, 3,996 queries. Selected from session 135's saved reports before any search with the option (`window_vote.py select --seed 2481 --random 300`): the 16 queries on which a file of group (c), (d1) or (d2) holds 150 hits or more under either grid (15 control, 1 blend) and 300 drawn from the other 3,980; 316 queries on 307 recordings, rendered again and searched with build `s148-a` (`strangers.sh`, 4 jobs). L is read from the same search's first-grid counts. Frozen snapshot only. Scored by `window_vote.py strangers` (`work/s148/scoring/strangers.json`).

**Result: the registered bar fails.** P names 7 query-file pairs of group (d1) or (d2) on 6 recordings that L does not name; all 7 lie in the 16 selected queries, none in the 300 drawn; no group (c) file is named by either rule. Each holds 7 counted windows under P and 3 first-grid windows:

| Played recording | File named | Group | P | L |
|---|---|---|--:|--:|
| Polarity - All Creation | Blackman Harris - Prophecy VIP | d2 | 241 | 204 |
| Spandangle Selection Volume 25 - Eternal Bass (preview) | Eternal Bass - Way Of The Future | d2 | 238 | 238 |
| Smith Inc. - Jungle (opus upload) | Smith Inc. - Jungle (m4a upload) | d1 | 231 | 191 |
| Special K & Ruff Cut - Chopsticks Track (VIP Mix) | the same, (Original) | d1 | 218 | 186 |
| Undercover Business - Opera | Ray Keith - I Bless The Day (scene release) | d2 | 216 | 216 |
| Undercover Business - Opera | Cyba Space feat. Shanie - I Bless The Day (Ray Keith Remix) | d2 | 210 | 210 |
| Giana Brotherz - Crossed Roots | the same, (Cativo Remix) | d1 | 200 | 200 |

As recording-file pairs: 7 on 6 recordings; with the replay below, which finds the same 7 on all 3,000 control excerpts, 6 of 3,000 recordings (one-sided 95% upper bound on the share 0.39%, Clopper-Pearson). By name (an agent's reading, no verdict): two are another upload or the preview of the same recording (Smith Inc., Spandangle), two are a remix or VIP of the played track (Special K & Ruff Cut, Giana Brotherz), and two recordings are apparently unrelated by name: Undercover Business - Opera (two files, 0772: one excerpt that names 13 files at 100-230 hits) and Polarity - All Creation, which shares a measured passage with Prophecy VIP over 23.7% of its length (0772). The strongest (d2) file under P is the misspelled Kileidoscope VIP (311 hits, margin -111 under 200), which L names too; the strongest (d1) is Krust - Bad Intentions (448 under P, margin -248; 431 under L); no group (c) file is a candidate in the selection.

**The registered pair.** P names none of these files from **242** distinct hits (the strongest, 241, plus one). What P at 242 finds on 0712's 900 plays is in 0902.

**The product's count against the replay** (secondary, registered without a bar): V3 at 200 replayed from session 137's saved evidence of all 3,000 control queries (`strangers-replay`; 1 clamped detection) names exactly the same 7 pairs at the same counts. So the 300 drawn queries and the selection at 150 hits missed nothing the replay finds on the control excerpts, and the product's count equals the replayed one on every pair named. Recordings with a (d1) file at or above 150, 175, 200 and 240 replayed hits: 8, 7, 6, 3; (d2): 5, 4, 4, 2.

**Reading.** At 200 the count over windows every 5 s names apparently unrelated or related files on 6 of 3,000 intact excerpts that today's rule does not. Its threshold was matched to the second grid's cost on 22 recordings of shared material, and 0790's absent arm (150 recordings) gave a margin of 85 hits; on 3,000 recordings the tail reaches 241. Under 0900's outcome (a), P at 200 is not offered, and the measurements of step 3 after this one stopped (the shared panels and the development mixes were not run).

**Limits.** One 30 s excerpt per recording; the blends were searched only where selected (1 of 16 selected, 73 drawn); groups by the snapshot and names, not by listening.
