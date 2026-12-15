# 0562: what the second engine is for on new recordings, by the registration, with the costs

**Question** (brief 114, steps 3-4). By the predictions registered in 0560, on which conditions does the invariant engine win against a ladder of the same range of speeds on recordings no rule has seen, on which does it lose, and what does each system cost?
**Method.** 0561's scores (`work/s114/score-primary.json`) and D7's secondary run (`work/s114/score-secondary.json`): the ladder with 55 extra rungs on the pitch ride, the noise and the two blends, run once because both queues ended by 09:15 (09:06-09:35, build `s114-b`, every log `exit 0`). Seconds are each query's analysis and search on one thread (decoding left out; for version 1 including the writing of its `--chain-windows` lines) from the reports, with 12 jobs per run and two NAS-scale runs at once beside sessions 111-113 (load average 40-90): indicative only, and measured on build `s114-b`, before session 111's cuts to the invariant search's time. Rests on **100 recordings in 100 clusters**, none used as a query before.

| Family | Predicted | U against the ladder of the same range | Verdict |
|---|---|--:|---|
| control | level | 0 points (`inv` against `ladder`) | confirmed |
| pitch ride 2% | invariant | +70.0 | confirmed |
| pink noise 0 dB | invariant | +22.0 | confirmed |
| beatmatched 0 dB | ladder | +12.5 | **reversed** (as 0503 pointed) |
| beatmatched -6 dB | invariant | -1.5 | not shown |
| key lock -5%, +5% | level | 0 | confirmed |
| needle skip 2 s | ladder | -36.0 | confirmed |
| turntable +-10, +-15% | `x55` ahead | -1.25 (`wide` against `x55`) | not shown |
| key lock +-10, +-15% | level | +1.0 | confirmed |
| both beyond families, against `ladder` | invariant | +97.5 and +96.0 | confirmed |

**The secondary** (D7; judged on the same margin, marked secondary): on the pitch ride, the noise and both blends the ladder of 0.70..1.30 answers exactly the queries the default ladder answers (58, 0, 65 and 172 of 200; its confident files differ on 5 of 800 queries, none right or wrong), so U on 0.80..1.30 against it gives the same points and verdicts: +70.0, +22.0, +12.5 (reversed) and -1.5. On those 800 queries the extended ladder takes 25.52 s per query, the default ladder 14.44, version 1 12.68 on 0.80..1.30 and 5.68 on the default range.

| System | What it searched | Queries | Seconds per query (inside; beyond) | Index | Peak process memory |
|---|---|--:|---|---|--:|
| `inv` (version 1) | 0.92..1.08 | 1,400 | 6.01 (6.01; -) | built from the stores, 154 s | 7.4 GiB |
| `wide` (version 1) | 0.80..1.30 | 2,200 | 13.55 (13.32; 13.96) | built, 214 s | 7.6 GiB |
| `ladder` | 82 rungs, 0.92..1.08 | 2,200 | 13.64 (14.08; 12.88) | saved index read, 7 s | 4.8 GiB |
| `x55` | 302 rungs, 0.70..1.30 | 800 | 36.27 (-; 36.27) | saved index read, 8 s | 4.9 GiB |

- **What the extra range costs.** On the same 800 queries beyond 8% the extended ladder takes 36.27 s per query against 13.96 s for version 1 on 0.80..1.30 (2.6 times), for as many answers within the margin (776 against 775 of 800; 31 queries are answered by one of the two only); on the inside queries of D7 it gains nothing over the default ladder at 1.8 times its time. Version 1's wider search costs 2.2 times its default search (13.32 s against 6.01 s on the inside queries) and changes no inside right answer. The reports do not record postings read. Session 111's search, merged after these runs, gives the same detections in about a third of the time (0534), so version 1's seconds here are those of the older search. Version 1 builds its own index from its store (154 and 214 s here; its runs peaked at 7.4-7.6 GiB of process memory against the ladder's 4.8-4.9); the ladder reads its saved index.
- **What the invariant engine adds** inside the range, where the extended ladder of D7 answered exactly what the default ladder answers: 140 pitch-ride answers (88 clusters), 44 under loud noise (29), 39 on equal-level blends against 14 lost (23 clusters ahead, 10 behind). What it loses: every needle skip the ladder answers (72 of 200, 46 clusters), and on the -6 dB blend 17 answers against 14 gained. 0512's panel adds the 1 kHz high-pass (44 against 160 of 160) and clipping (104 against 107).
- **At what risk.** The invariant engine makes 20 confident detections of unresolved files inside the range (32 over both ranges) in 3 clusters, against the ladder's 4 (and `x55`'s 3) in 2 and 1: a minimix holding the played track, a minimix holding a blend's partner, and two tracks of one artist (0561). No group (b) or (c) detection under any system.

**Conclusion.** Six predictions confirmed, two not shown (the -6 dB blend; the turntable beyond 8%, where the extended ladder's lead was 1.25 points), and one reversed (equal-level blends, where the invariant engine leads by 12.5 points, 9.9 on the fully beatmatched excerpts, post hoc). On new recordings the invariant engine answers more than the ladder under a 2% pitch ride, pink noise at 0 dB and equal-level blends, and the ladder extended by 55 rungs answers no more there than the default ladder; beyond 8% of speed version 1 answers as many plays as that extended ladder at 0.38 times its search time per query, but needs its own index. Under a needle skip, and on 0512's panel under a 1 kHz high-pass and clipping, it answers fewer. Why each wins is 0307's explanation, not measured here. The record so supports a second stage behind the ladder for those named conditions, untested as such, rather than a replacement; such a stage would carry the engine's confident detections of unresolved files (20 inside the range against the ladder's 4, 4 of them shared, in 3 clusters). No default changes. Limits: one panel and seed, 30 s excerpts, one machine shared with other runs.

**After the listening of 2026-12-15** (added later; no count above changed). The user judged that the minimix plays another version of Sketch Offender, and that the two Champa B tracks share one identical minute between different surroundings; both pairs are now `different` verdicts (group c), so these detections remain errors. Greater Wonders has no alignment with the minimix when the two are compared directly (`pair`), so its 2 detections came from the blend's partner, by inference.
