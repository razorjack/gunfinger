# 0654: the analysis' cost of pooled steps with refined places, and what would cut it

**Question** (brief 123, step 4). What does the pair's front end cost against the base's and pooled-3's, and can it be made cheaper with identical event points?
**Method.** A probe in core tests, not committed (`work/s123/probe/cost-probe.diff`, output `cost-probe.txt`): event points of a 60 s synthetic track (`search::test_audio::track`), version 0's 360 bins, one thread, release build, four repeats at a load near 10 (a repeat under a load near 90 gave 1.9-17 s for the same work and was discarded). Two cuts tried: (1) one FFT per step for the three analyses, each shifted analysis read with its atom's spectrum rotated by `exp(2 pi i j o / N)` (exact while the shifted atom stays inside the 4,096-sample frame, which holds for every bin); (2) as (1), with the bins from 216 (880 Hz) analysed in a frame of their own of 512 samples (their longest atom is 468). The pair's 262-track store (265 files, build `s123-a`, 6 jobs, load near 10): `work/s123/logs/store-262.log`. Times indicative (shared machine).

| Front end (60 s of audio) | Seconds | Event points | Equal to pooled-3's |
|---|--:|--:|--:|
| base (one analysis per step) | 0.23 | | |
| pooled-3 | 0.66-0.70 | 1,738 | all |
| (1) one FFT, rotated kernels | 0.60-0.65 | 1,738 | 1,738, in order |
| (2) one FFT for the bins below 216, three 512-sample FFTs from bin 216 | 0.25-0.26 | 1,735 | 1,729 in place and level |

- **The pair costs what pooled-3 costs.** The refinement adds two parabolas per event point (about 50 per second) to an analysis of 125 steps x 360 bins x 3 analyses per second; it builds no transform. The pair's store of the 262 tracks took 3 min 55 s with 6 jobs, 1,556 CPU seconds (1,475 user, 81 system), 5.9 CPU seconds per file.
- **Identical output saves 4-10%.** Pooled-3 makes three analyses per step, 2.9-3.0 times the base's time here (0632's 2.5 on 12 library files). The FFT is a small part of an analysis: one FFT for the three saves 0.03-0.07 s of 0.66-0.70 in the four repeats (7.7% of the summed times), and its event points are the same. The rest is the kernels' products, most of them in the upper octaves, whose atoms are short and so wide in a frame sized for 110 Hz.
- **A shorter frame for the upper bins makes pooled-3 nearly as cheap as the base**, 0.25-0.26 s, 2.6 times faster, but changes 9 of 1,738 points (0.5%): the kernels lose their tails differently in a 512-sample frame (the same `KERNEL_FLOOR`), so a near-tie can turn. It is a front end of its own, with records of its own: it needs its own screening before a store is built with it, and the same cut would make the base's analysis cheaper too.
- **Only the bins from 880 Hz need three analyses**, as the session's file suggests, but pooling only those is not identical either (not measured: a lower bin's largest of three analyses can exceed its one analysis, and a tile maximum can then move); and it saves little, since the lower bins' kernels are narrow.

**Conclusion.** The pair's analysis costs pooled-3's, about 2.5-3.0 times the base's; with identical event points it can be cut by 4-10% (one FFT per step). The large cut, a short frame for the upper octaves, changes 0.5% of points and needs a screening of its own. Limits: a synthetic track for the probe; times on a shared machine.
