# 0421: Panako 2.1 on UnmixDB's open half, beside the two engines

**Question** (brief 99, steps 2-4). Untuned, how does Panako score on the public mixes 0401 scored, at its defaults and at session 90's T'?
**Method.** As registered (0420; `docs/brief-99.md`): 1,212 mixes, 3,573 whole plays of 117 recordings (63 clipped apart), library of the 141 excerpts, each mix whole with `monitor`, once per setting, scored at a match score of at least 13 by `scripts/analysis/panako_unmixdb.py` (`a142d88`; tables `work/s99/scores/tables.md`, `tables.json`). The engines' columns are 0401's (confident only). Panako has no possible level; every printed answer in brackets.

| Variant (303 plays; 240 for resample-compressor) | ladder | v0 | query-dense | Panako D | Panako T' |
|---|--:|--:|--:|--:|--:|
| none-none | 290 | 300 | 298 | 283 (290) | 288 (297) |
| none-bass | 251 | 286 | 290 | 267 (273) | 267 (273) |
| none-compressor | 298 | 298 | 299 | 279 (287) | 282 (287) |
| none-distortion | 51 | 150 | 145 | 111 (149) | 118 (156) |
| resample-none | 267 | 274 | 274 | 251 (260) | 255 (262) |
| resample-bass | 229 | 260 | 265 | 231 (246) | 236 (248) |
| resample-compressor | 193 | 192 | 193 | 174 (183) | 172 (180) |
| resample-distortion | 45 | 125 | 120 | 92 (120) | 94 (120) |
| stretch-none | 249 | 270 | 269 | 250 (259) | 252 (260) |
| stretch-bass | 202 | 253 | 253 | 229 (240) | 239 (251) |
| stretch-compressor | 257 | 267 | 266 | 250 (257) | 247 (255) |
| stretch-distortion | 36 | 121 | 117 | 88 (122) | 93 (121) |
| **all, of 3,573** | **2,368** | **2,796** | **2,789** | **2,505 (2,686)** | **2,543 (2,710)** |
| without distortion, of 2,664 | 2,236 | 2,400 | 2,407 | 2,214 (2,295) | 2,238 (2,313) |

- **Wrong entries: none at 13** for either setting. At every printed answer, D 8 detections in 8 mixes (2 excerpts, strongest score 11), T' 7 in 7 (1 excerpt, 11): every one names Andreas Florin's "Anxious" where its Steve Pain remix plays, or the remix where the original plays (set 281). The strongest wrong score, 11, sits below the threshold of 13.
- **Recordings.** 115 of 117 found at least once; never found by either setting: Nico Grubert "Like This" (the fewest prints per second in `refs-tprime`, which records 36 s of its 46.5 s; 0420) and Lukas Lehmann "Memento Mori", 35 whole plays each (20 at native speed), each printed below 13 at least once. Clipped plays: 0 of 63 found.
- **By speed** (D; T'): native 1,574 and 1,600 of 2,020; otherwise within 8% 891 and 901 of 1,345; past 8% within Panako's factor range 0.8-1.2, 36 and 38 of 78; outside it, 4 of 130 (one stretched play whose truth speed is 0.793, in 4 variants; Panako printed time factors of 0.826-0.830 for it); past 8% in all, 40 and 42 of 208. Within 8%, stretched 473 of 700 (67.6%) and resampled 418 of 645 (64.8%); T' 480 and 421.
- **By position**: the first track 951 of 1,212 (D), the second 758 of 1,190, the third 796 of 1,171. No play under 30 s is found (60, all past 8%).
- **Speed and position** of the plays found (D; T' alike): speed over the truth's minus 1, median 0.00000, 95th percentile 0.27%, over 1% in 5 plays (T': 2), maximum 13.6% (16.3%); position error median -0.022 s (T': -0.023 s), over 2 s in 43 plays (T': 48), up to 27.0 s. Of plays more than 3% off native, Panako's printed frequency factor follows the speed for resampled plays and has a median of 1.000 for stretched ones (127 of 146 at exactly 1.000; median (factor - 1)/(speed - 1) 1.01 and 0.00): its output tells the two timescales apart.
- **Variation between runs** (122 mixes, every tenth; 356 whole plays): R1, the same store again, finds 251 as the main run, with 1 play gained and 1 lost; R2, the second store, finds the same 251 plays; neither makes a wrong entry; 48 (R1) and 51 (R2) of the 122 mixes print other rows.

**Surprises against P1-P8.** P1 holds (70.1% and 71.2%, fewer than v0's 2,796). P2, P3 (T' +38), P4 (2.8 points), P7 and P8 (2 of 356 plays) hold. **P5 fails narrowly**: bass costs 6.3 points against no effect over all timescales at the defaults and 5.8 at T' (on the native timescale 5.3 and 6.9); distortion still costs most. **P6 fails twice**: past 8% within 0.8-1.2, Panako finds 46.2% (T': 48.7%) against 66.2% (67.0%) of non-native plays within 8%; and it finds a play whose truth speed, 0.793, lies outside 0.8-1.2, though the time factor it prints for it (0.83) lies inside.

**Conclusion.** On 117 public recordings Panako, untuned, finds 70-71% of whole plays without a wrong entry at 13: more than the ladder (66%), fewer than the invariant engine (78%). Without distortion it equals the ladder (2,214-2,238 against 2,236). T' adds 38 plays. Repeats move single plays, not counts. Timings shared the machine with session 98 (0420).
