# 0907: the one-search count's cost at NAS scale, and the development mixes with `shifted`

**Question** (0900 part 5; 0904 part C and its part 4 for the recommended rule). What does counting the second grid in the second pass cost against the second search of `--shifted-windows`, and does `--window-rule shifted` change any play of the three development mixes at NAS scale?

**Cost** (Stakka, 56:09, `identify --store-only` with the NAS configuration, 4 jobs, `--verbose`, runs alternated; the machine was shared with other sessions, load 27-75; times indicative). Time is `--verbose`'s search line, which includes decoding (3.9-9.9 s per run); peak memory from `/usr/bin/time -v`.

| Series | Option | Search and decoding (s) | Mean (s) | Against off | Peak memory (GiB) |
|---|---|---|--:|--:|--:|
| s148-a (0900 part 5, 04:21-04:33) | off | 102.2, 91.0 | 96.6 | 1.00 | 4.61 |
| | `--overlapping-windows` (V3 count) | 93.2, 99.5 | 96.4 | 1.00 | 4.63 |
| | `--shifted-windows` | 153.0, 167.0 | 160.0 | 1.66 | 4.73 |
| s148-b (0904 part C, 05:03-05:15) | off | 95.4, 87.3 | 91.4 | 1.00 | 4.62 |
| | `--window-rule shifted` | 94.2, 90.4 | 92.3 | 1.01 | 4.63 |
| | `--shifted-windows` | 160.1, 162.3 | 161.2 | 1.76 | 4.73 |

The count adds no search time that these runs resolve (within the spread of the off runs, 8-11 s); the second search adds 63-70 s on this mix, 68-75 s per hour of mix at 4 jobs, as 0812 found (1.80); without decoding, as 0812 measured, the second search takes 1.76 (s148-a) and 1.79 (s148-b) times as long, 71-74 s more per hour, and `shifted` 1.00 times. Peak memory: +0.01-0.02 GiB with the count, +0.11-0.12 with the second search. Every value of `--window-rule` computes the same counts, so the cost of `shifted` stands for the other two. The reports of runs of the same option are byte-identical within each series, and s148-b's reports without the option and with `--shifted-windows` are identical to s148-a's.

**The development mixes at NAS scale** (`devnas-b.sh`, Razorjack and Nocny off and with `--window-rule shifted`; Stakka from the cost runs; `window_vote.py devmix`, `work/s148/scoring/devnas-b.json`). Every confident play without the option is confident with it, and the option adds none: Stakka 29 of 31 plays confident in both, Razorjack 30 of 32, Nocny 39 of 42 with 1 gap in both. With s148-a's V3 count at 200, Stakka's plays and levels are the same as without (29 of 31). At 262 tracks (0901's runs) none of the three values changes a confident play, a play or a gap on the three mixes (13, 7 and 9 confident plays).

**Reading.** One search with the second grid's decision costs what today's search costs, to the resolution of a shared machine, where the second search costs two thirds to three quarters more; on the three development mixes, where every referenced line is already found (0713), it changes nothing.

**Limits.** One mix for the cost, two runs per option per series, a shared machine; the development mixes hold no short play today's rule misses, so they test only that nothing is lost.
