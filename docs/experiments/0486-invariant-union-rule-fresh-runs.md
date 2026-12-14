# 0486: the union "A58 or T3-44" on fresh sweeps, `robust` and mixes

**Question** (brief 108, step 2; the rule and bars U1-U4 frozen in `5058481` at 06:21:24, before the first fresh render at 06:21:52; the scoring change reviewed and committed in `d7b2a71` before any of its numbers was read). Does the union keep detections of no known relation out on data no session had seen, lose none of A58's answers, and gain enough on damaged queries to be worth a second clause?
**Method.** Build `work/bin/s108-a/` (a copy of `s105-final`; no change under `crates/`). Sweep seeds 2074 and 2075 drawn by the ladder's 262-track sweep into `work/s108/panels/`; on the same renders version 1 (rule 50) and quota 40 (100) at 262 tracks, and the ladder, version 1 and quota 40 (128) at NAS scale with `invariant-nas`; `robust` 2076 and generated mixes 2077 (16 mixes) at 262 tracks for both profiles (`work/s108/fresh-262.sh`, `fresh-nas.sh`; every NAS run alone, all under `nice -n 15`, 06:21-07:38). Every invariant run with `--chain-windows`, each once, every log ending `exit 0`. `window_rule.py table work/s108/fresh.json T3=44` (output `fresh.txt`; `make_fresh.py`; the 262-track part first from `fresh-262only.json`, equal on every shared row). Classes: session 96's, the fresh ladder reports as witness. Rests on the sweeps' **140 distinct files** (76 and 78 recording families per seed, 20 of them held out), `robust`'s 2,600 scoring queries of **40 recordings**, and the mixes' **128 recordings** (192 plays; 164 plays of 105 recordings indexed).

| Fresh data | v1 262 | q40 262 | v1 NAS | q40 NAS | Bar | Holds (v1; q40) |
|---|--:|--:|--:|--:|---|:-:|
| Sweeps, confident class (iii): union | 0 | 0 | 0 | 0 | U1: 0 | yes; yes |
| Sweeps, right of 1,080: own rule; A58; union | 1,072; 1,072; 1,072 | 1,077; 1,077; 1,077 | 1,077 (67 and 50); 1,077; 1,077 | 1,080; 1,080; 1,080 | U2: 0 lost | yes; yes |
| Sweeps, confident class (ii): A58; union | 0; 0 | 0; 0 | 16; 16 | 16; **18** | U4 (reported) | |
| Mixes 2077, indexed plays confident (of 164): own; A58; union; T3-44 alone | 143; 143; 143; 140 | 145; 145; 145; 143 | | | U2: 0 lost; no gain required | yes; yes |
| Mixes 2077, brief plays (under 40 s, 84): A58; union | 63; 63 | 65; 65 | | | (reported) | |
| Mixes 2077, wrong entries under the union | 0 | 0 | | | U1: 0 | yes; yes |
| `robust` 2076, right: own; A58; **union** (gained; lost against A58) | 1,759; 1,714; **1,797 (83; 0)** | 1,778; 1,703; **1,815 (112; 0)** | | | U3: A58 + 40 | yes; yes |
| `robust` 2076, union against the own rule (gained; lost) | 39; 1 | 42; 5 | | | (reported) | |
| `robust` 2076, confident wrong detections under the union | 0 | 0 | | | U1: 0 | yes; yes |

- **Every bar holds for both profiles.** No class (iii) detection, wrong mix entry or wrong `robust` detection is confident under the union at either size; no answer of A58's is lost anywhere (the check by construction holds); `robust` gains 83 and 112 answers over A58, against a bar of 40.
- **Where it gains.** Only `robust` gains: the sweeps' right answers are A58's at both sizes, and the mixes keep exactly A58's plays, so T3-44 adds no play there (T3-44 alone would have lost 3 and 2 plays).
- **Newly confident related detections (U4).** At 262 tracks none; at NAS scale for version 1 none; for quota 40 two, both of "Bad Company - The Nine (Evol Intent VIP)" on sweep 2074 at -8%: from a query of "extra/A- The_Nine.mp3" with 98 hits in windows of 40, 28, 30 (T3 49 scaled; the ladder 170 hits on the pair) and from "Bad Company - The Nine.mp3" with 107 hits in windows of 42, 35, 30 (T3 53.5; the ladder 156). Class (ii): a VIP of the played title, named by the ladder more strongly. No `robust` detection of role same title is newly confident.
- **Margin.** The strongest class (iii) detection on the fresh sweeps has a T3 statistic of 27 (Ink - Beneath The Surface, version 1 at NAS scale, windows 9, 10, 8 hits; `work/s108/fresh-strongest.txt`, read after the scoring), against the setting 44.

**Conclusion.** On fresh sweeps of two seeds at 262 tracks and at NAS scale, a fresh `robust` panel and fresh mixes, the union of A58 and T3-44 met all three bars for both profiles: no confident detection of no known relation, none of A58's answers lost, and 83 and 112 more `robust` answers than A58. Its only other effect was two class (ii) detections of a VIP of the played title made confident for quota 40 at NAS scale. Limits: one fresh seed per panel kind and two for the sweeps; the gain is in damaged queries only; the classes are bookkeeping.
