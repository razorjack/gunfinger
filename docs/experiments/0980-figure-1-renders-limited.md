# 0980: figure 1's speed-only renders clipped; every render is now limited and the data exported again

**Question** (session 158, the website). In figure 1's data (0880, 0881) the excerpt at turntable 1.03 with no damage gave the ladder 772 hits, and the same render with a bass cut of 26 dB gave 975. Why does a damaged render hold more evidence than the undamaged one?

**Cause.** `figure-data speed` writes each render as 16-bit WAV. The damaged renders went through the harness's `limited` (one gain that brings the peak to 0.99); the 46 speed-only renders did not. The excerpt's decode passes full scale (it peaks at 1.498 at 8 kHz), so the speed-only renders were clipped, and clipping is a damage of its own. This was in the export since session 147 (`df594fca`).

**Change.** `figure_data.rs`: every render is limited before it is written. Harness only; no engine code and no default changed.

**Method.** Three exports of `gunfinger-eval --jobs 8 figure-data speed --source <T10 position 4> --start 140 --seconds 20`, in `work/s158/fig1/` of the main checkout: (a) the build of master `ec59a9b6` with session 158's `figure-data mix`, before the change; (b) the same after it. (a) is compared with the committed data, (b) with (a).

**Result.**

- (a) equals the committed data in all 52 renders and the list; `reference.json` differs only in the recorded command (`--jobs`).
- (b) differs from (a) in the 46 speed-only renders and in nothing else: the six damaged renders and the reference are byte-identical apart from the command.

| | clipped (0881) | limited |
|---|--:|--:|
| Turntable 1.00: ladder hits in the detection, of 1,534 reference pairs | 931 | 1,489 |
| Turntable 1.03, no damage | 772 | 1,078 |
| Turntable 1.04: line hits on the rung, pairs kept, peaks kept of 775 | 689, 730, 652 | 966, 1,008, 714 |
| Turntable 0.92-1.08: ladder's detection | 556-931 | 708-1,489 |
| Turntable 0.92-1.08: peaks kept at a speed on a rung, between two rungs | 632-681, 366-509 | 691-767, 404-564 |
| Key lock 0.92-1.08: ladder's detection | 279-788 | 343-1,096 |
| Turntable 0.92-1.08: invariant engine (R), detection | 190-450 | 243-705 |
| Turntable 1.03, no damage: R | 279 | 389 |
| Beyond the ladder (0.85-0.90, 1.10-1.15): ladder peaks kept | 2-13 | 4-9 |
| Renders with 240 ladder hits in 3 windows | 11 | 11 (the same) |

At turntable 1.03 the undamaged render now holds more than each damaged one (1,078 against 975, 578, 560, 80, 15 and none).

**Conclusion.** The counts of 0881 for speed-only renders are those of a clipped render and are replaced by the table above and the files in `docs/publication/figures/data/fig1-speed/`; 0881's counts for the six damaged renders stand, and so does what it says the figure must not be read as. Its comparison of the engines under damage at 1.03 now has the right baseline (R 389 undamaged against 36 after the high-pass and 133 after the bass cut). One excerpt remains an illustration of the mechanism, not a rate. No published table of the paper or the evidence bundle reads this data.
