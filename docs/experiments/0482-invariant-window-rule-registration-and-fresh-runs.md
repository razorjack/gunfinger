# 0482: T3-38 registered and run on fresh sweeps, mixes and `robust`

**Question** (brief 105, step 4; T3-38 and bars R1-R4 frozen in `a2b3e9f`, committed at 04:27:12, before the first fresh render at 04:27:18; the scoring code reviewed and committed before, `5ceacd2`, `7fb99c1`). Does T3-38 (at least 3 windows of at least 5 scaled hits, their sum at least 38: version 1 38 hits, quota 40 76) keep detections of no known relation out on data no session has seen, at no more than the registered cost against A58 on the same queries, and gain on damaged queries?
**Method.** Build `s105-a` (`1bdd51e`). Sweep seeds 2070 and 2071 (D2: in no document or report before) drawn by the ladder's 262-track sweep into `work/s105/panels/`; on the same renders version 1 (rule 50) and quota 40 (100) at 262 tracks, and the ladder, version 1 (50) and quota 40 (128) at NAS scale with `invariant-nas` (`work/s105/fresh-262.sh`, `fresh-nas.sh`, `fresh-nas-b.sh`, brief D7 and D10); generated mixes of seed 2072 (16 mixes) and `robust` of seed 2073 at 262 tracks for both profiles and the ladder. Every invariant run with `--chain-windows`; each run once, every log ending `exit 0`. `window_rule.py table work/s105/fresh.json T3=38` (output `work/s105/fresh.txt`; the 262-track runs first from `fresh-262only.json`, `fresh-262only.txt`, equal on every shared row); the ladder's counts by `work/s105/ladder_counts.py`. Classes with the fresh ladder reports as witness. Rests on the sweeps' **129 recordings** (79 and 78 per seed), the mixes' **125 recordings** (192 plays; 95 recordings and 143 plays indexed) and `robust`'s 50 draws of 49 recordings (40 indexed).

| Fresh data | v1 262 | q40 262 | v1 NAS | q40 NAS | bar | holds (v1; q40) |
|---|--:|--:|--:|--:|---|:-:|
| Sweeps, confident class (iii) under T3-38 | 0 | 0 | **1** (2071) | 0 | R1: 0 | **no**; yes |
| Sweeps, right of 1,080: own rule; A58; T3-38 | 1,067; 1,065; 1,069 | 1,078; 1,078; 1,078 | 1,072 (67 hits: 1,068); 1,070; 1,074 | 1,078; 1,078; 1,078 | | |
| Sweeps, T3-38 against A58 (both seeds): change; answers lost | +4; 0 | 0; 0 | +4; 0 | 0; 0 | R2: change at least -2 | yes; yes |
| Mixes 2072, indexed plays confident: own; A58; T3-38; ladder | 133; 133; 132; 137 | 134; 134; 129; 137 | | | R3: A58 less 4; less 8 | yes; yes |
| Mixes 2072, brief plays (under 40 s, 75 indexed): own; A58; T3-38; ladder | 65; 65; 64; 69 | 66; 66; 61; 69 | | | (reported) | |
| Mixes 2072, wrong entries under T3-38 | 0 | 0 | | | R1: 0 | yes; yes |
| `robust` 2073, right: own; A58; **T3-38** (lost; gained against A58); ladder | 1,777; 1,735; **1,839 (11; 115)**; 1,874 | 1,797; 1,740; **1,852 (22; 134)**; 1,874 | | | R4: A58 + 60, at most 20 lost | yes; **no** |
| `robust` 2073, needle skips of 80: A58; T3-38; ladder | 1; 1; 26 | 1; 0; 26 | | | (reported) | |
| `robust` 2073, confident wrong detections under T3-38 | 0 | 0 | | | R1: 0 | yes; yes |

- **R1 fails for version 1 at NAS scale.** On sweep 2071 a query of Bad Company's "The Nine" found "Bullet Time (Maldini VIP)" with 38 hits in windows of 10, 19 and 9 over 18 s: class (iii), at exactly the setting. The same recording was the strongest class (iii) detection under W2 at stage one (windows 41 and 36). Whether the two share material is for listening; no verdict is written. Quota 40 at NAS scale made none confident; at 262 tracks neither profile did.
- **R4 fails for quota 40.** `robust` 2073 lost 22 answers against A58, the limit 20 (speech inserts 9, blends and beatmatched mixes at 0 dB 8, five other conditions 1 each): in the saved chains each of the 22, and each of version 1's 11, has fewer than 3 windows of 5 scaled hits. The net gain, 112, clears A58 + 60. Version 1 lost 11 and gained 115.
- **R2 and R3 hold.** No sweep answer lost against A58 at either size; T3-38 gains 4 at NAS scale for version 1 (1,074 against 1,070). Mixes lose 1 and 5 plays against A58, within 4 and 8; brief plays 64 and 61 against 65 and 66, the ladder 69.
- At NAS scale T3-38 makes 18 and 18 class (ii) detections confident against A58's 16 and 16.

**Conclusion.** T3-38 failed its registration on two bars: one class (iii) detection at NAS scale for version 1, at exactly the setting, and 22 answers lost against A58 in `robust` for quota 40, 2 over the limit. It held the null, the sweeps and the mixes at 262 tracks and gained damaged queries. By the registration it is not a candidate statement of the rule; A58 stays (0484). Limits: one fresh seed per panel kind and two for the sweeps; the classes are bookkeeping.
