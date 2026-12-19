# 0841: the published tables of 0712, 0742, 0760-0762 and 0802-0803 regenerated from the evidence bundle alone

**Question** (brief 143, step 4). Can every published total of the two findings that the saved reports support be recomputed from a bundle that holds no audio, peak, hash, title or path, by a program that reads only the bundle?
**Material.** The bundle `work/release/2026-12-20/` (schema `gunfinger-evidence/1`, `docs/publication/evidence-schema.md`; not committed: releasing is the user's decision), written by `evidence_bundle.py export` from the saved reports of 0840: 22,749 queries (22,330 of the six NAS panels of 0800, 419 of the shared panels at 262 tracks), 54,736 searches, 4,525 timed candidates. Its manifest's SHA-256 is `6c054198...`.
**Method.** `evidence_bundle.py check BUNDLE` (standard library only; it opens nothing outside the bundle) recomputes each value from the candidates (levels, classes, rules, sides, audio seconds) and compares it with the value printed in the experiment file, held as a constant in the program, rounded to the digits the file prints; it fails on any difference. It also checks the bundle's own consistency (table digests and row counts, one row per key, every timed candidate announced and every announcement backed, every rule at or above the floor of each configuration it reads) and the denominators (900 brief plays on 150 recordings, 150 per cell; 419 shared queries; 22,330 NAS queries; 2,100 queries per configuration of session 137's run), and replays every timed candidate on its own grid. Output `work/s143/check.txt` and `check.json` (SHA-256 `42643356...`); about 23 s and 0.8 GB on a loaded machine, indicative.

| Published value (experiment) | Published | From the bundle |
|---|--:|--:|
| 0712: brief plays found, L / L+2 / R / R+2 / B(15) of 900 | 636 / 777 / 580 / 716 / 599 | 636 / 777 / 580 / 716 / 599 |
| 0712 and 0761: the 6 cells (15, 20, 25 s; cut, faded) of each of 10 systems | 60 cells | 60 equal |
| 0760: matched rules H\* / H2\* / k\* / k2\* | 187 / 249 / -23 / +5 | 187 / 249 / -23 / +5 |
| 0760-0761: related versions named of 419 (10 systems) | 105, 107, 109, 105, 106, 106, 181, 197, 197, 178 | equal |
| 0761: L at 187, L+2 at 249, L or B(15) | 637 / 776 / 689 | 637 / 776 / 689 |
| 0761 primary: L+2 at 240 against L at 187 | +15.6 points [+13.3, +17.8]; 141 against 1 | +15.6 [+13.3, +17.8]; 141 against 1 |
| 0762: (c) and (d) pairs on 0712's absent, relatives and present arms (10 systems); strongest (d), absent | 40 pairs of counts; 114 hits | equal; 114 |
| 0742: (c) and (d) recording-file and query-file pairs, absent and relatives arms, 6 ladder and 2 R rules | 28 pairs of counts | equal |
| 0802: sides (queries, hours; excluded) | 9,629, 96.97 h; 9,777, 97.90 h; 2,924 | equal |
| 0802: 8 budget readings: rules, test-side risks per hour, R - L at 30 and 60 s | 40 values (B4 strict: 75 / 17; 3.51 / 2.17; 0.255 / 0.490; -9.5; -0.2) | equal (-9.55, -0.21) |
| 0802: primary recall at 30 / 60 s, L and R | 82.95, 73.41 / 95.85, 95.64 | equal |
| 0802: own rules (recall at 30, 60, 90 s and brief; risks) | 12 values | equal |
| 0803: curve rows (7 ladder and 7 R thresholds, 4 values each) | 56 values | equal |
| Timed candidates replayed on their own grid give their search's hits, windows and span | 4,525 | 4,525 |

**Result.** 239 of 239 comparisons (each a published value, a pair of values or a denominator) are recomputed from the bundle (`check` exits 0). Two points needed a stated convention, not a change of number:
- **0742's absent arms** include one pair the bundle classes (a): Technical Itch - Relic's other upload, which the frozen cluster map puts in the played recording's own cluster (0800). 0742 took clusters from the panel file and grouped it (d). `check` counts an (a) detection on an absent arm as (d) to regenerate 0742 and requires that exactly this pair is affected (1 recording-file pair, 8 query-file pairs for the ladder, 7 for R, at every rule).
- **Intervals.** 0761's interval is recomputed by 0761's method (10,000 draws over recording clusters, seed 2320) and comes out equal after rounding, though the draws follow the opaque identifiers' order; it is reported, not checked. 0802's intervals (1,000 draws with the calibration repeated) are not recomputed tonight.
- **Not reproduced by reading.** No value is read from `work/s129/panel-score.json`, `s134/score.json` or `s138/score.json`; a bundle with one candidate's class changed fails 18 values (a 20 s faded play), and a table changed without a new digest is refused.

**Not covered.** 0741's answer tables, 0802's intervals and by-condition table, 0803's by-condition readings, 0703-0705, 0710 and 0713 (0840 says where each is saved). **Limits.** The classes were computed at export from private names; a reader checks the arithmetic, the rules and the pairing, not the labels, the extraction or the searches.
