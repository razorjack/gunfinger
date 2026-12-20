# 0841: the published tables of 0712, 0742, 0760-0762 and 0802-0803 regenerated from the evidence bundle alone

**Question** (brief 143, step 4). Can every published total of the two findings that the saved reports support be recomputed from a bundle that holds no audio, peak, hash, title or path, by a program that reads only the bundle?
**Material.** The bundle `work/release/2026-12-20/` (schema `gunfinger-evidence/1`, `docs/publication/evidence-schema.md`; not committed: releasing is the user's decision), written by `evidence_bundle.py export` from the saved reports of 0840: 22,749 queries (22,330 of the six NAS panels of 0800, 419 of the shared panels at 262 tracks), 55,574 searches, 6,650 timed candidates. Manifest SHA-256 `9878b044...`.
**Method.** `evidence_bundle.py check BUNDLE` (standard library only; it opens nothing outside the bundle) recomputes each value from the candidates (levels, classes, rules, sides, audio seconds) and compares it with the value printed in the experiment file, held as a constant in the program, at the digits the file prints; a published zero must be zero. It fails on any difference. It also checks the bundle's consistency (table digests and row counts, one row per key, every timed candidate announced and every announcement backed, every rule at or above the floor of each configuration it reads), the denominators, and replays every timed candidate on its own grid. Output `work/s143/check.txt`, `check.json` (SHA-256 `184b4b7b...`); about 30 s and 0.9 GB on a loaded machine, indicative.

| Comparisons (experiment) | Published | From the bundle |
|---|--:|--:|
| 0712: brief plays found, L / L+2 / R / R+2 / B(15) of 900 | 636 / 777 / 580 / 716 / 599 | 636 / 777 / 580 / 716 / 599 |
| 0712 and 0761: 10 systems, the 6 cells (15, 20, 25 s; cut, faded) and the total of each: 70 comparisons | | all equal |
| 0760: matched rules H\* / H2\* / k\* / k2\* | 187 / 249 / -23 / +5 | 187 / 249 / -23 / +5 |
| 0760-0761: related versions named of 419, 10 systems | 105, 107, 109, 105, 106, 106, 181, 197, 197, 178 | equal |
| 0761 primary: L+2 at 240 against L at 187 (3 comparisons) | +15.6 points; 141 against 1 | +15.6; 141 against 1 |
| 0762 on 0712's arms, 10 systems: (d) recording-file and query-file pairs on the relatives and present arms, (c) and (d) recording-file pairs on the absent arm, (c) on the relatives arm (40 comparisons); the strongest (d) on the absent arm, ladder, first grid, 3 windows | e.g. L 240: 12 (53), 1 (2), 0 and 0, 0; 114 hits | equal; 114 |
| 0742 (6 ladder and 2 R rules, of which 0762 adds the ladder's 187 and 249): (c) and (d) pairs on the absent and relatives arms (28 comparisons; one query-file count, 0762's (c) at 187, is not published and not compared) | e.g. ladder 131: absent 1 (4), 6 (35); relatives 1 (7), 94 (522) | equal |
| 0802: sides (5 comparisons) | 9,629 and 96.97 h; 9,777 and 97.90 h; 2,924 excluded | equal |
| 0802: 8 budget readings, rules, test-side risks per hour, R - L at 30 and 60 s (40 comparisons, 64 values) | B4 strict: 75 / 17; 3.51 / 2.17; 0.255 / 0.490; -9.5; -0.2 | equal (-9.55, -0.21) |
| 0802: primary recall (2) and own rules (6) | 82.95, 73.41 / 95.85, 95.64; ... | equal |
| 0803: curve rows, 7 ladder and 7 R thresholds (14 comparisons, 56 values) | | equal |
| Denominators: 900 plays, 150 recordings, 150 per cell, 419 shared, 22,330 NAS queries; session 137's runs 2,100 and 419 queries per configuration (10) | | equal |
| Timed candidates replayed on their own grid give their search's hits, windows and span | 6,650 | 6,650 |

**Result.** 241 of 241 comparisons pass (`check` exits 0). Points that needed a stated convention, not a change of number:
- **0742's absent arms** include one pair the bundle classes (a): Technical Itch - Relic's other upload, which the frozen cluster map puts in the played recording's own cluster (0800). 0742 took clusters from the panel file and grouped it (d). `check` counts an (a) detection on an absent arm as (d) to regenerate 0742, and 8 further comparisons require that this affects exactly 1 recording-file pair (8 query-file pairs for the ladder, 7 for R) at every rule; they test the counts, not the pair's identity.
- **Intervals.** 0761's interval is recomputed by 0761's method (10,000 draws over recording clusters, seed 2320) and prints [+13.3, +17.8] as published, though the draws follow the opaque identifiers' order; it is reported, not compared. 0802's intervals are not recomputed.
- **Not reproduced by reading.** No value is read from `work/s129/panel-score.json`, `s134/score.json` or `s138/score.json`. With one candidate's class changed from (a) to (d2) on a 20 s faded play, 6 comparisons fail (the play is still found through another file of its cluster, and 0762's present-arm (d) counts rise); with that table but the original manifest, the bundle is refused (`work/s143/mutation.txt`).

**Not covered.** 0741's answer tables, 0802's intervals and by-condition table, 0803's by-condition readings, 0703-0705, 0710 and 0713 (0840 says where each is saved). **Limits.** The classes were computed at export from private names; a reader checks the arithmetic, the rules and the pairing, not the labels, the extraction or the searches.
