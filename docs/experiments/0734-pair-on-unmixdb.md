# 0734: the pair on UnmixDB's open half: 40 more audible plays than R, no wrong entry

**Question** (0730, step 4; no bar). On public generated mixes, which plays does P2 find that R or the ladder do not, and the reverse, and does it make a wrong entry? **UnmixDB's open half is seen data** (0401-0403, 0434, 0487, 0705); sets 123, 230 and 275 were not opened. P2 had never been run on it.
**Method.** Build `s127-reg`. P2's store of the open half's 141 excerpts (`invariant-store` on `work/s97/corpus`, `--invariant-variant refined+query-dense+quota-40 --invariant-front-end pooled-3`; 2.1 MiB, `work/s131/unmix/store-p2`), then `external-mixes --truth work/s97/truth/truth.json` under A58 or T3-44 with `--chain-windows` (`work/s131/small.sh`), read as A40 or T3-36 from the chains by `unmixdb_r.r_found`, as 0705 reads R. R and the ladder are session 128's reports (build `s128-a`, 0705). `pair_everywhere.py unmixdb` (commit `571ce19`; `work/s131/score-unmixdb.sh`, output `work/s131/score/unmixdb.txt`, `.json`): every report's plays checked against the truth, one chain line per mix; R's and the ladder's counts equal 0705's (`work/s128/unmixdb-r.json`). P2's report SHA-256 `8b6641b3...`, chains `4d9154b8...`.

| Audible whole plays (3,542 of 3,636; 1,212 mixes) | Plays | P2 | R | Ladder | P2 not R / R not P2 | P2 not L / L not P2 |
|---|--:|--:|--:|--:|--:|--:|
| **all** | 3,542 | **2,835** | 2,795 | 2,368 | 79 / 39 | 499 / 32 |
| effect: none | 909 | 861 | 852 | 806 | 9 / 0 | 55 / 0 |
| bass (+6 dB below 100 Hz) | 909 | 829 | 810 | 682 | 27 / 8 | 150 / 3 |
| compressor (3:1) | 815 | 774 | 765 | 748 | 10 / 1 | 27 / 1 |
| distortion (+20 dB) | 909 | 371 | 368 | 132 | 33 / 30 | 267 / 28 |
| timescale: none / resample / stretch | 1,212 / 1,118 / 1,212 | 1,046 / 861 / 928 | 1,029 / 849 / 917 | 890 / 734 / 744 | 31/14, 20/8, 28/17 | 168/12, 138/11, 193/9 |
| speed: native (within 0.5%) | 2,356 | 2,039 | 2,015 | 1,734 | 52 / 28 | 327 / 22 |
| more than 0.5%, at most 8% | 983 | 780 | 763 | 624 | 27 / 10 | 166 / 10 |
| past 8% | 203 | 16 | 17 | 10 | 0 / 1 | 6 / 0 |

- **No wrong entry** by any of the three in 1,212 mixes. Clipped (63) and silent (31) plays: none found by any system.
- **P2 against R: +79 -39 plays** (net +40, 1.1 points of 3,542), on 30 recordings gained and 23 lost. Half of the change is under distortion, where it nearly cancels (+33 -30); the net gain lies in bass (+19), compressor (+9) and no effect (+9).
- **P2 against the ladder: +499 -32** (80.0% of audible whole plays against 66.9%), the gains spread over 76 recordings, the losses over 10.
- **Cost** (indicative; shared machine, load near 30): P2 3,325 CPU s at 4 jobs, R 1,628 s and the ladder 4,343 s at 8 jobs (session 128's runs); peak resident set size 89, 156 and 134 MiB. Each mix is analysed afresh as a query, so P2's slower analysis (0654) shows here; the jobs differ, so the ratio is not a measured cost.

**Conclusion.** On UnmixDB the pair adds a small net gain to R's lead over the ladder (2,835 against 2,795 and 2,368), with no wrong entry from any system; it does not change what R is good for here (distortion and bass). Limits: seen data. Units: each query is a whole generated mix of about 51-198 s; each indexed source is an excerpt of about 40 s, and a play is one such excerpt inside a mix. 117 source recordings in 303 playlist positions; each of 101 base mixes is rendered in 12 variants, so the variants are paired, not independent.
