# 0307: `robust` under the invariant engine's rule, every condition, beside the ladder

**Question** (brief 91, steps 3c-3d). Under what clubs, DJs and broadcasts do to a record (filters, echo, clipping, noise, low bit rates, blends, speech, needle skips, rides, key lock), how many excerpts does the invariant engine name confidently, beside the ladder on the same renders, and does any condition make it wrong? Experiment 0014 expected triplets to keep about half the evidence of pairs under heavy damage.
**Method.** Build `work/bin/s91-b` (commit `fc4d25f`), `work/s91/w`: `--engine invariant robust --seed 2026`, and the ladder with `work/bin/s91-start` (default matcher, both ladders), same renders: seed 2026's first 40 indexed and 10 held-out excerpts (**50 distinct recordings**), 38 conditions, at speeds 0.95 and 1.03 unless the condition sets one (65 rows, 3,250 queries each). Rule 40 hits in 3 windows. "Retention" is `robust`'s: the median of each excerpt's best hits over its own control's, so each engine against itself. Table: `work/s91/tables.py robust`; data `data/0307-invariant-robust.json`.

| Condition (confident of 40, at 0.95 and 1.03) | Invariant | Ladder | Invariant retention | Ladder retention |
|---|--:|--:|--:|--:|
| control, +12 dB bass, MP3 64k, wow 0.55 and 0.75 Hz, key lock ±2, ±5, +8% | 40, 40 | 40, 40 | 0.66-1.18 | 0.50-1.01 |
| bass cut 250 Hz; low-pass 2 kHz; MP3 32k; AAC 48k; Opus 24k | 36-39 | 39-40 | 0.46-1.11 | 0.32-0.91 |
| pink noise at 10 dB SNR; at 0 dB | 37, 40; 6, 6 | 37, 38; 0, 0 | 0.45-0.61; 0.06-0.10 | 0.32; 0.04 |
| 2% pitch ride over the excerpt | **40, 40** | 10, 14 | 0.93-0.98 | 0.06-0.10 |
| beatmatched blend at -6 dB; at 0 dB | 34, 38; 9, 11 | 34, 35; 15, 13 | 0.36-0.49; 0.11-0.14 | 0.32; 0.10-0.12 |
| combined damage | 3, 3 | 2, 1 | 0.06-0.09 | 0.07-0.08 |
| blend at -6 dB; at 0 dB | 34, 35; 10, 12 | 36, 36; 16, 15 | 0.37-0.50; 0.11-0.15 | 0.32-0.34; 0.11-0.12 |
| telephone band; low-pass 800 Hz | 32, 34; 30, 33 | 40, 40; 40, 40 | 0.39-0.63; 0.49-0.79 | 0.96; 0.33 |
| voice-over; 8 s speech insert | 29, 37; 34, 36 | 40, 40; 40, 40 | 0.54-0.82 | 0.71-0.73 |
| echo; clipping +12 dB | 24, 25; 20, 25 | 37, 38; 31, 33 | 0.19-0.30 | 0.25-0.30 |
| broadcast processing | 13, 18 | 33, 33 | 0.12-0.17 | 0.31-0.33 |
| high-pass 1 kHz | **8, 13** | 40, 40 | 0.05-0.15 | 0.74 |
| needle skip of 2 s mid-excerpt | **0, 0** | 17, 14 | 0.44-0.63 | 0.37-0.38 |
| speed ±10, ±12, ±16% (off the ladder) | 0 | 0 | 0-0.08 | 0 |
| **All 65 rows** | **1,742** | **1,937** | | |

- **Wrong.** No confident wrong detection in any condition for either engine, and none on a held-out excerpt. The invariant engine's strongest wrong detection is 14 hits (on held-out excerpts 14; the ladder's 20, and 104 among indexed ones, the Clockwork remix).
- **Only one engine.** The ladder names 309 queries the invariant engine does not, chiefly under high-pass (59), broadcast (35), needle skips (31), echo (30), clipping (22), low-pass 800 Hz (17), the equal-level blends (32), the telephone band and speech (38); the invariant engine names 114 the ladder does not: 56 under the pitch ride, 12 under pink noise at 0 dB, 29 in the blends (most at -6 dB and beatmatched), the rest under echo, clipping, noise at 10 dB, combined damage and Opus 24k (one).
- **Why each loses.** Needle skips: every invariant answer has 53-194 hits but hits in 2 windows only; the skip moves the offset, the line splits into two chains of 14 s, and neither reaches a third window (the ladder bridges it 14-17 times of 40). High-pass at 1 kHz and broadcast processing remove the octaves from 110 to 880 Hz that hold 41% of its triplets (0300) and weaken the anchors' energies the quota ranks by; the ladder's band is wider. The pitch ride favours the invariant engine because its alignment tries each window's hits at every slope, so the speed may differ from window to window; the ladder's first pass needs one rung per stretch.
- **0014's expectation.** Under heavy damage the invariant engine keeps, against its own control, 0.66-0.70 times the ladder's retention under echo, about the same under clipping and equal-level blends, 1.4-2.9 times under noise, and 0.4-0.5 under broadcast processing: not half across the board. Where it loses, the loss follows the frequency band, not the damage's severity.

**Conclusion.** No condition makes either engine wrong. The invariant engine finds 1,742 of 2,600 indexed queries against the ladder's 1,937: better under a pitch ride (80 against 24) and loud noise, level under codecs, bass, wow and key lock (the ladder with its second ladder), and worse where the low octaves go (high-pass, broadcast, telephone) or a skip splits the chain. Variants that would address the losses: a band reaching higher or a quota per octave (high-pass, broadcast), and chains that tolerate an offset jump. Limits: 50 recordings, 30 s excerpts (the needle-skip loss is an excerpt effect: a longer play reaches its windows), one seed.
