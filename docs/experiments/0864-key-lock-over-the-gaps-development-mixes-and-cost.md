# 0864: key lock over the gaps on the development mixes at NAS scale, and its cost (D, T)

**Question** (registered in 0860, `5b68532`). With the product's own command, does `identify --playback gaps` keep the confident plays of `--playback both` on the three development mixes at NAS scale, what does it change below the confident tier, and what does it cost? **Material.** `stakka-skynet-knowledge` (56:09), `razorjack-2003-03-29` (46:10), `nocny-trans-vertical-2002-08-23` (1:06:47), all seen; the NAS collection's peak store (`--store-only`, the saved index built once in `work/s144/cache`). Real mixes, none of them key-locked. **Method.** Build `s144-a` (`13ceabb`), `gunfinger --jobs 14 --config nas-dnb.toml identify <mix> --store-only --playback both|gaps --verbose -f json`, through the NAS slot script with `/usr/bin/time -v` inside it (`work/s144/queue2.sh`). Per mix a warm-up run (gaps, discarded), then both, gaps, both, gaps (04:00-04:11). D reads runs 1 and 2 with `gap_key_lock.py identify`; T reads all four with `gap_key_lock.py timing` (`work/s144/out/t/`, `out/d-*.json`, `logs/t-*.log`).

| | Stakka | 2003 | Nocny |
|---|--:|--:|--:|
| confident plays: both / gaps (kept, lost, added) | 29 / 29 (29, 0, 0) | 30 / 30 (30, 0, 0) | 39 / 39 (39, 0, 0) |
| plays below confident: both / gaps | 2 / 2 | 3 / 2 | 3 / 3 |
| key lock searched over (stretches, share of the mix) | 0, 0% | 0, 0% | 2, 244.8 s (6.1%) |
| process CPU, s: both (runs 1, 3) / gaps (runs 2, 4) | 682.2, 685.2 / 391.8, 392.7 | 548.7, 552.3 / 308.4, 317.1 | 848.6, 844.2 / 489.6, 514.3 |
| **CPU, gaps / both (medians)** | **0.574** | **0.568** | **0.593** |
| wall time, s: both / gaps (medians); ratio | 54.6 / 34.0; 0.623 | 44.0 / 26.3; 0.597 | 65.1 / 40.8; 0.627 |
| search time in `--verbose`, s: both / gaps | 53.6, 53.9 / 32.8, 33.1 | 42.8, 42.4 / 23.8, 25.7 | 64.3, 63.9 / 38.5, 41.2 |
| peak memory, GiB: both / gaps | 4.89-4.90 / 4.69-4.72 | 4.78-4.79 / 4.64-4.65 | 4.89-4.90 / 4.69-4.72 |

- **D.** Every confident play of both is kept by gaps, matched one to one, and no confident play is added; gaps and gap repeats are identical in all three reports. What differs: 6, 1 and 2 confident turntable plays move by up to 2 hits and less than 0.0001 in speed (the turntable ladder searched alone, without the key-locked rungs beside it, as 0293 saw in the harness); on the 2003 mix both's one possible key-locked play (Rift feat. Souldrop's "Meltdown", 98 hits in 5 windows, 751-795 s, under confident plays) is absent under gaps, which renumbers the later plays' cross-references (`other_titles`) in 13 confident plays of that report. Repeated runs give byte-identical reports (run 1 = 3, 2 = 4 = warm-up, every mix).
- **T, the load.** A machine shared with sessions 146 and 148 (their harness runs, several processes of 4.5 CPUs each, and builds): load average 29-40 on 32 threads during the series; each run got 11.4-13.0 CPUs of its 14 jobs. The two runs of each arm agree within 0.7% of CPU for both and 0.2-5% for gaps. The ratios are indicative, not product timings on an idle machine.
- **Against the registration.** K-C holds on every mix (0.568-0.593, at most 0.8 allowed); K-W's part here holds (every confident play of both kept). 0293's harness ratios for G were 0.562-0.581, at 32 workers with the scans run alone; the option costs about the turntable ladder's CPU on mixes the turntable ladder covers.

**Conclusion.** With the product's command the option keeps every confident play of both ladders on the three development mixes at NAS scale, changes nothing in the gaps, and costs 0.57-0.59 times their CPU and 0.60-0.63 times their wall time, at 0.2 GiB less memory. These mixes have no key-locked play, so they show the cost and the risk to turntable plays, not what key lock finds.
