# 0401: UnmixDB's open half, the results by system and variant

**Question** (brief 97, registration). How do the frozen engines, untuned, score on public generated mixes they have never seen?
**Method.** The registered runs, once each, build `s97-b` (`fdaa111`; engine code of `08e1c9f`): `gunfinger-eval external-mixes` over the open half (sets 044, 222, 281: 1,212 mixes, 3,573 whole plays of 117 distinct recordings; 63 clipped plays apart, D3), library of the 141 excerpts only, one cluster per file (D2). S1 `ladder` (both playbacks), S2 `key-lock` (stretch mixes only), S3 `v0` (rule 40), S4 `query-dense` (rule 50). Tables by `scripts/analysis/unmixdb_tables.py` (`work/s97/tables-registered.md`); seconds by `gunfinger-eval seconds`. The reproduction: `docs/research/2026-12-06-unmixdb-reproduction.md`.

Whole plays found confidently, by timescale and effect (possible in brackets; 303 plays per cell, 240 for resample-compressor):

| Variant | ladder | key-lock | v0 | query-dense |
|---|--:|--:|--:|--:|
| none-none | 290 (13) | | 300 (2) | 298 (4) |
| none-bass | 251 (50) | | 286 (13) | 290 (8) |
| none-compressor | 298 (5) | | 298 (4) | 299 (3) |
| none-distortion | 51 (197) | | 150 (24) | 145 (24) |
| resample-none | 267 (12) | | 274 (4) | 274 (5) |
| resample-bass | 229 (48) | | 260 (15) | 265 (9) |
| resample-compressor | 193 (3) | | 192 (3) | 193 (2) |
| resample-distortion | 45 (181) | | 125 (23) | 120 (20) |
| stretch-none | 249 (30) | 249 (30) | 270 (5) | 269 (6) |
| stretch-bass | 202 (71) | 202 (71) | 253 (13) | 253 (15) |
| stretch-compressor | 257 (18) | 258 (17) | 267 (5) | 266 (6) |
| stretch-distortion | 36 (172) | 36 (172) | 121 (23) | 117 (21) |
| **all, of 3,573** | **2,368 (800)** | 745 of 1,212 (290) | **2,796 (134)** | **2,789 (123)** |
| without distortion, of 2,664 | 2,236 (250) | 709 of 909 (118) | 2,400 (64) | 2,407 (58) |

- **Wrong entries: none** for any system, in 1,212 mixes (404 for key-lock; possible ones: ladder 9, key-lock 3, invariant 0). Per second (`seconds`, all mixes): ladder 64.3% of indexed seconds correct, 20.2% possible; v0 70.7%, 2.0%; query-dense 71.7%, 2.0%; mislabelled seconds 42, 4 and 4 of 126,354; specificity 100% on 43 s with no track.
- **By set** (found of whole plays): ladder 1,030 of 1,557, 88 of 139, 1,250 of 1,877 (044, 222, 281); v0 1,243, 99, 1,454. **By position**: the first track (native speed, no fade-in partner) is found most: ladder 901 of 1,212, v0 1,028.
- **By speed**: native 1,491 (ladder) and 1,718 (v0) of 2,020; otherwise within 8% 867 and 1,064 of 1,345 (with native, 2,358 and 2,782 of 3,365); past 8% 10 and 14 of 208, all of them at 1.080-1.089, the ladder's edge (a fitted speed). Every whole play under 30 s (60) plays at 1.32-2.10, shortened by its speed: none is found.
- **Speed and position** of the plays found: the reported speed equals the labels' (median signed error 0.00000-0.00001; absolute 95th percentile 0.0002, maximum 0.0042, none over 1%); position error median -0.02 to -0.03 s; at least 1 s in 2, 2, 2 and 4 plays (maximum 1.8 s for the ladder, 7.6 s for the invariant engine). The truth's placement is confirmed.
- **The key-lock option** finds every stretched play both playbacks find, and one more (745 against 744).

**Surprises against the registration's E1-E7.** E1 fails for every system: on the `none` timescale the ladder finds 890 of 1,212 (73%), v0 1,034 (85%), query-dense 1,032 (85%), because of distortion and, for the ladder, bass; without effects 290, 300 and 298 of 303. E2 holds (at most 14 of 208 past 8%). E3 holds for the ladder (non-native within 8%: resample 427 of 645, 66%; stretch 440 of 700, 63%) and **fails for the invariant engine**, which finds stretched plays at least as often as resampled ones (v0: 561 of 700, 80%, against 503 of 645, 78%; with native plays 904 of 1,104 against 844 of 1,049). E4 fails for the ladder: bass costs 39 plays against `none` (290 to 251, 13 points); distortion costs most for every system. E5 holds. E6 holds. E7 holds for the ladder (the window condition loses 9 whole plays, 0.3%) and fails narrowly for the invariant engine (86 for v0, 2.4%; 74 for query-dense, 2.1%; 0402). The largest surprise is not registered as one: the invariant engine finds 428 more whole plays than the ladder, mostly where the ladder stops at possible (0402).

**Conclusion.** On 117 public recordings no system made a confident wrong entry. The invariant engine (either profile) finds 78% of whole plays and the ladder 66%; without distortion 90% against 84%. Nearly every play found is placed within 1 s at the labelled speed. The counts rest on 117 recordings in 303 playlist positions, each rendered 12 ways, so variants are paired, not independent; timings (5:39 for the ladder, 1:50 and 1:47 for the invariant runs, 16 jobs) shared the machine with another session and are indicative only.
