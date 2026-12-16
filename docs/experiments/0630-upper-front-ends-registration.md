# 0630: front ends for steadier upper event points, registered before the screening

**Question** (brief 121, steps 2-4; registered in the commit that adds this file, before any scored run). Version 0's top octave loses about a third of its event points even on clean audio (0590). Do front ends that sample the upper octaves otherwise keep more points there, and with them more true hits under a 1 kHz high-pass and a bass kill, without losing clean or damaged matches, and does the winner hold on other recordings and in the 262-track protocol?
**Why these four.** Step 1's diagnostic (`event-survival --lost-points`, seen data, base only, development build `s121-a`): at speed 1.00 the top octave loses 1.8% of its points when the excerpt starts on the reference's grid of steps and 30.9% half a step (4 ms) off it, 27.2% over the sweep's whole-bin speeds; most lost points are beaten in their tile by another value by under 3 dB. The grid's phase, not the speed, loses them. Each candidate changes how a step samples the upper octaves (`Profile::upper`, `--invariant-front-end`): `atoms-216` (atoms from 880 Hz up as long as 880 Hz's, 58 ms; Q four times at the top; the transform is no longer covariant with speed above 880 Hz), `atoms-288` (the same from 1,760 Hz, 29 ms), `pooled-3` (each step the largest of three analyses 21 samples apart), `smoothed-216` (from 880 Hz the mean of three steps). Densities at the tile of +-11 steps (12 files, seed 2026): 48.5 base, 48.2, 48.3, 47.7, 47.8 per second, all within 5%, so the tile stays (brief D4, D6).
**Screening** (build `s121-c`, this commit's code, reviewed by Codex `gpt-6.2-sol`, brief D5). `event-survival --seed 2026 --files 24 --before-quota --lost-points` (0441's 24 recordings, seen), the base `query-dense+quota-40` and the four as `query-dense+quota-40@NAME` on the same renders; scored by `data/0632-screen_table.py`. True hits per second pooled per group, against the base:

| Bar | Holds when |
|---|---|
| S1 high-pass 1 kHz | at least +25% |
| S2 bass kill -26 dB | above the base |
| S3 each clean group (whole-bin, half-bin, key lock) | at least -2% |
| S4 each other damage (broadcast, blend 0 dB, bass boost, clipping, low-pass 2 kHz) | at least -5% |
| S5 postings per second of reference | within 5% |
| S6 the choice | of those passing S1-S5, the largest high-pass gain |
| C1 confirmation: the winner and the base, seed 2210, 24 recordings none of the screening's (`--avoid`, by duplicate cluster) | the winner passes S1-S5 again |

**Protocol at 262 tracks** (only after C1), the winner's store of the 262 tracks against `work/invariant/peaks-262`, fresh seeds, each run under the union "A58 or T3-44" (primary) and under rule 100,95: P1 `robust --seed 2214` confidently right at least base + 15; P2 `mixes --seed 2215 --count 16` plays at least base - 2; P3 sweeps 2212 and 2213 at the sweep and half-bin speeds at least base; P4 at most 15 answers lost over P1-P3; P5 no confident wrong, held-out or class (iii) detection in any candidate run, every confident group (d) pair listed; P6 shared panels' development halves (seen) under rule 100,95: at most 92 queries naming a related version with the played file left out (0470's bars B1-B5 and S1).

- **Selection.** Four candidates on 24 recordings: the scorer prints a bootstrap over recordings of each high-pass gain; C1 on other recordings decides whether the winner's gain is more than selection.
- Rests on: 24 recordings (screening), 24 others (C1); the protocol's panels are counted when run.

**Conclusion.** Registered before any scored run; results in 0631 (why upper points are lost, base), 0632 (screening), 0633 (confirmation) and 0635 onwards (protocol); the NAS-scale panel added at the orchestrating thread's request is registered in 0634.
