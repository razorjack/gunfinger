# 0514: the secondaries on the NAS-scale panel, quota 40 and the range 0.80-1.30

**Question** (brief 109, step 2, secondary; D12). On the same registered panel and renders as 0512, how do quota 40 under its NAS rule and version 1 on 0.80..1.30 score? No bar is judged on them.
**Method.** `work/s109/secondary.sh` (build `work/bin/s109-a/`, `5854be9`), both at once, each run once, each log ending `exit 0`: quota 40 (`--invariant-variant query-dense+quota-40 --invariant-rule 128,123`) took 1:51:28 (index 209 s, 17.1 s of search per query, 13.1 GiB resident), and version 1 on 0.80..1.30 (`--invariant-speeds 0.80..1.30`, rule 50) took 1:30:59 (index 169 s, 13.8 s per query against the primary's 6.1 s). Both used `--chain-windows`, beside other sessions' runs. The audit passed in both. `nas_panel.py score --quota 40 --own 128` and `--speeds 0.80..1.30` checked each report's configuration text exactly (`score-q40.*`, `score-wide.*`). At quota 40, A58 and T3-44 apply to hits scaled by 20/40, which equals 116 raw hits and 88 in counted windows of at least 10. Rests on **540 recordings in 540 clusters** (80 present, 400 absent, 60 relatives).

| Present (640 queries, 80 clusters) | R128 (q40) | A58 (q40) | U (q40) | U (v1, 0512) |
|---|--:|--:|--:|--:|
| Right; clean of 160; damaged of 480 | 366; 160; 206 | 382; 160; 222 | **452; 160; 292** | 453; 158; 295 |
| Clipping; high-pass; blend (160 each) | 71; 27; 108 | 75; 30; 117 | 100; 54; 138 | 104; 44; 147 |
| Confident (d): detections; queries; clusters | 12; 6; 1 | 12; 6; 1 | 13; 7; 1 | 14; 8; 2 |

| Absent (3,200, 400) and relatives (480, 60) | R128 | A58 | U |
|---|--:|--:|--:|
| Absent, confident (d): detections; queries; clusters | 12; 12; 2 | 12; 12; 2 | 15; 15; 2 |
| Relatives, confident (d): detections; queries; clusters | 86; 71; 26 | 97; 81; 27 | 128; 106; 31 |

- **Quota 40.** Under quota 40 the union answers 70 damaged queries more than A58, in 51 clusters, and 86 more than the own rule of 128, in 55 clusters. It loses no answer to either rule, clean or damaged. This gain is more than twice version 1's (+30 in 27 clusters), because A58 and R128 at quota 40 answer far fewer damaged queries than at quota 20. With the union, quota 40 and version 1 end level (452 and 453 answers).
- **Quota 40's errors.** On the absent and relatives arms no detection falls in group (a), (b) or (c), and on the present arm none in (b) or (c). On the absent arm two of version 1's three recordings are confident on another file: "Technical Itch - Relic" on the MSXEP005 rip and "PFM & Tayla - Submarine Tune (Mikes 4 To The Floor Mix)" on its Piano Version. "Halogenix - Blej (Synergy Bootleg)" is not confident at quota 40. The union makes 3 detections confident that A58 does not, all damaged queries of those two recordings: Submarine Tune clipped and high-passed at -5% (106 and 98 raw hits), and Relic high-passed at +4% (112). On the present arm it adds one, "Pathogen" high-passed at +4% on the `[ER-1636]` rip (94 hits). The four detections are of three pairs, all named in 0512. The strongest unresolved detection has 516 raw hits on the absent arm (Submarine Tune) and 529 on the present arm (Pathogen).
- **The range 0.80..1.30.** Every confident count, pair and named detection equals the primary's in every arm, rule and group. The two runs differ only in weaker detections: the sets of detected files differ on 1,058 of 4,320 queries (1,116 when every field of a detection is compared), and hits differ on 329 detections found by both. At -5% and +4% the wider search gains nothing on this panel and costs 2.3 times the search time.

**Conclusion.** Secondary, and no bar was judged. Under quota 40 the union's gain on damaged audio is larger than under version 1, and its absent-arm errors are two of the same unresolved same-title pairs, in two clusters instead of three. On this panel the range 0.80..1.30 changes no outcome. Nothing in 0513 moves, and no default changes.
