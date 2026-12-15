# 0512: the NAS-scale panel of new recordings, by arm, rule and group

**Question** (brief 109, steps 3-4). On the registered panel (0511), how many queries does each rule answer, and which confident detections of another recording does each make, by arm?
**Method.** `work/s109/panel.sh` (build `work/bin/s109-a/`, `5854be9`), each run once, every log ending `exit 0`: renders 7:53; version 1 with `--chain-windows` 43:31 (index 149 s, 6.1 s of search per query with 12 jobs) beside the ladder's default matcher on its saved index read as it is (1:04:37), both on 40,153 assets. The audit passed in both: 535 files left out, 39,888 of the collection's files present as expected, 265 corpus files. `nas_panel.py score` (output `work/s109/score-v1.json`, `score-v1.txt`) refused nothing: digests, configurations, every query once, every chain line joined, no detection of a left-out recording. Rests on **540 recordings in 540 clusters**, none used as a query before (80 present, 400 absent, 60 relatives).

| Present (640 queries, 80 clusters) | R50 | A58 | U | Ladder |
|---|--:|--:|--:|--:|
| Right; clean of 160; damaged of 480 | 439; 158; 281 | 423; 158; 265 | **453; 158; 295** | 565; 160; 405 |
| Clipping (160); high-pass (160); blend (160) | 97; 38; 146 | 92; 35; 138 | 104; 44; 147 | 107; 160; 138 |
| Confident (d): detections; queries; clusters | 13; 7; 2 | 12; 6; 1 | 14; 8; 2 | 18; 10; 2 |
| Partner detections (blends) | 11 | 6 | 14 | 13 |

| Absent (3,200 queries, 400 clusters) and relatives (480, 60) | R50 | A58 | U | Ladder |
|---|--:|--:|--:|--:|
| Absent, confident (d): detections; queries; **clusters** | 15; 15; **3** | 13; 13; **3** | 13; 13; **3** | 12; 12; **2** |
| Absent, confident (a), (b), (c) | 0; 0; 0 | 0; 0; 0 | 0; 0; 0 | 0; 0; 0 |
| Relatives, confident (d): detections; queries; clusters | 131; 112; 31 | 118; 99; 31 | 138; 117; 32 | 127; 104; 29 |

- **Paired, present.** U against A58: 30 gains in 27 clusters (clipping 12, high-pass 9, blend 9), no loss; U against R50: 14 gains in 14 clusters, no loss; A58 against R50: 16 losses in 16 clusters. In the absent and relatives arms the rules differ only in how many detections of the same pairs they pass: U makes no file confident there that A58 does not.
- **Every confident (d) detection, by pair** (no group (c) arose; all class (ii) by the ladder's hits on the same file and query; names for the user's listening, no verdict written). Present: "Kaos & Siren - Pathogen" (dfect-dnb upload) found "Siren & Kaos - Pathogen" on the ER-1636 rip (110-289 hits; ladder 459-887) and on another upload (105-250; ladder 349-684), a measured shared passage of session 86, unclustered; "The Mysterons - Untitled (Track A2)" found "Untitled (Track A1)" (53 hits, R50 and U only; the ladder 121 on that query, and confident on 2 others, 262 and 274). Absent: "Technical Itch - Relic" (upload) found the MSXEP005 scene rip of Relic (52-198; ladder 320-639, confident on all 8), measured passage, unclustered; "Halogenix - Blej (Synergy Bootleg)" found the CRIT099 upload of "Blej" (58, 64; ladder 172-182); "PFM & Tayla - Submarine Tune (Mikes 4 To The Floor Mix)" found "Submarine Tune (Piano Version)" (56-305; ladder 197-666, confident on 4), measured passage.
- **Strongest (d) per arm, by clause** (hits; over R50; over A58; counted windows and over T3's 44): present, Pathogen's ER-1636 rip, 289 in 3 windows (+239; +231; 3, +245); absent, Submarine Tune (Piano Version), 305 (+255; +247; 3, +261); relatives, E-Z Rollers "Science Funktion" vocal mix on another vocal mix of it, 306 (+256; +248; 3, +262). None is near a threshold.
- **Is the corpus typical?** Clean present queries against the corpus's fresh NAS sweeps 2074 and 2075 at -5%, +3% and +5% (`typical-v1.json`): strongest right detection 5th percentile 150 against 149, median 262.5 against 263.5, weakest 89 against 71 (nearest-rank percentiles; corrected after the review of D13); strongest other detection median 6 against 8, but largest 289 against 91, because rips and versions outside the corpus are unclustered or unrecorded.
- **High-pass at 1 kHz** is where the engines part: the ladder answers 160 of 160, version 1 38-44.

**Conclusion.** On 540 new recordings the union answers 30 more damaged queries than A58 (6.25 points, 27 clusters) and 14 more than R50, with no loss; it adds no confident detection of another file on the absent arm. Every rule, the ladder included, makes confident detections of another file on 2-3 of 400 absent recordings, each a same-titled rip, bootleg or version that no verdict records. Limits: one panel, one seed; the groups rest on the record, which holds few relations among recordings outside the corpus.
