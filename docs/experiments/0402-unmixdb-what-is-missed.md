# 0402: UnmixDB's open half, what is missed and why

**Question** (brief 97, step 5). Of the whole plays not found confidently in 0401, how many does each cause account for, by counts?
**Method.** No new search: 0401's reports (3,573 whole plays, 117 distinct recordings, 1,212 mixes). For each play missed, the strongest matching evidence (`scripts/analysis/unmixdb_tables.py`): a detection of 2 windows with the rule's hits (the window condition), possible, weak, or nothing; crossed with the labels' speed and the effect. Peak counts per excerpt from the ladder's store log; the excerpts are split into thirds by peaks (under 1,181, 1,181-1,488, 1,489 or more). No listening claims.

| Missed whole plays | ladder | v0 | query-dense |
|---|--:|--:|--:|
| speed past 8% (208 plays), any evidence | 198 | 194 | 194 |
| within 8%: window condition (2 windows, rule's hits) | 9 | 86 | 74 |
| within 8%: possible | 782 | 47 | 47 |
| within 8%: weak | 170 | 262 | 306 |
| within 8%: nothing | 46 | 188 | 163 |
| **all missed** | **1,205** | **777** | **784** |

- **Speed past 8%** (208 plays of 22 recordings, at 1.08-2.10 or 0.45-0.88 against the seed tempo; 108 stretched, 100 resampled): lost by every system, as registered (E2); the 10-14 found are at 1.080-1.089. Both engines search the ladder's speeds only. Every whole play under 30 s is one of these.
- **The ladder stops at possible** (782 plays within 8%, 547 of them distorted; best detection median 141 hits, mostly 4-5 windows, against the rule's 200, or 240 for a detection of the second pass: 134 of the 782 have 200-239 hits). It depends on the excerpt's peak count and the effect. Within 8%, found by the ladder (v0) of plays:

| Excerpt peaks | none | bass | compressor | distortion |
|---|--:|--:|--:|--:|
| sparse third | 260 (294) of 305 | 185 (270) of 305 | 254 (272) of 290 | 47 (195) of 305 |
| middle third | 255 (258) of 258 | 215 (249) of 258 | 234 (234) of 242 | 12 (75) of 258 |
| dense third | 287 (287) of 292 | 278 (276) of 292 | 258 (248) of 268 | 73 (124) of 292 |

  The excerpts hold 28.7 ladder peaks per second against the 262-track collection's 37.3 (and 38 invariant event points per second against 49.5), and a play is about 40 s with 7 s fades, which is consistent with fewer hits reaching a 3-window chain than in drum & bass; the density was not varied, so this is not shown to be the cause. Bass costs the ladder 75, 40 and 9 plays on sparse, middle and dense excerpts; the invariant engine 24, 9 and 11.
- **Distortion** (+20 dB saturation) is the largest single cause for every system: within 8%, the ladder misses 723 of 855 distorted plays (547 possible; matching detections' best hits median 105), v0 461 (70 possible, 236 weak, 155 with no matching detection; median 26 where one matches). The invariant engine keeps more of them (394 found against 132), and holds fewer of the rest as possible.
- **Where the engines differ.** Both find 2,286 whole plays; v0 alone 510 (distortion 303, bass 139, compressor 21, none 47), 493 of which the ladder holds as possible; the ladder alone 82 (distortion 39, bass 22, compressor 12, none 9). The window condition costs the invariant engine more (86 against 9: its chains reach the rule's 40 hits in 2 windows more often).
- **Recordings.** The ladder misses at least one play of 113 recordings, v0 of 99; one recording is never found confidently in any play by each: for the ladder Cint - Bluescreen (set 044, 265 peaks, the sparsest excerpt; possible at native speed in 20 plays, nothing at 0.75-0.79), for v0 Brandon Plank - The Architect (set 281; possible, weak or nothing in all 12).
- **Defective renders** (D6), all `resample-compressor`. The 63 clipped plays (D3): none found; in 22 of the 41 short mixes the audio stays below -70 dBFS after the first track's fade-out (FFmpeg `silencedetect`, 2 s), so track 2 is not heard. In 31 further mixes of full length, track 2's span is below -70 dBFS for at least half its length: 31 whole plays that no system finds or holds as possible. Without them, resample-compressor holds 209 audible whole plays (ladder 193, v0 192, query-dense 193) and the open half 3,542 (ladder 2,368, 66.9%; v0 2,796, 78.9%; query-dense 2,789, 78.7%).

**Conclusion.** Three counts explain most misses: speed past the ladder's 8% (about 195 per system, 5% of whole plays), distortion (the ladder's 723 and v0's 461 within 8%), and, for the ladder alone, hit counts short of its rule (782 possible, most of them distorted), more often on excerpts with few peaks. The window condition is small for the ladder and about 2% for the invariant engine; 31 misses of every system are silent renders (D6). Limits: one dataset of 117 recordings, paired variants; the peak thirds are a correlate, not a test of cause.
