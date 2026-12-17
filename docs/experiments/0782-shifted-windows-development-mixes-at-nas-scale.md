# 0782: `identify --shifted-windows` on the development mixes at NAS scale: what changes, and the cost

**Question** (brief 136, step 3; **seen**, no bar). At NAS scale, what does the option change in the three development mixes' tracklists, levels, gaps and gap estimates, and what does it cost in search time and memory, off and on in alternation?

**Method.** Build `s136-a` (`5fcb6d0`). `work/s136/nasdev.sh`: `gunfinger --config ~/.config/gunfinger/nas-dnb.toml identify MIX --store-only --verbose -f json --jobs 8`, the NAS peak store (40,666 records indexed; library revision `0bd3f0c23fabc698` in the reports), the saved index in `work/s136/cache` (built by a warm-up run, 52 s, left out of the comparison; the user's cache untouched), one NAS slot per run. Stakka off, on, on, off; then `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23` off and on. Reports in `work/s136/devnas/`, logs `work/s136/logs/nas-*.log`. The start build was not run at this scale (time); 0780 compares it at 262 tracks.

**What changes: nothing but the setting.** On each mix the report with the option equals the one without it in every byte but the search settings' added `second_grid` line: the same plays (Stakka 31, 29 confident; razorjack 32, 30; Nocny Trans 42, 39), spans, levels, segments, gaps and gap repeats (and so the gaps' estimates, which `show` computes from them). The repeated Stakka runs give byte-identical reports, off and on. As with the harness's grid (0713), the second grid makes no play confident on these mixes, whose referenced lines are all found already.

**Cost** (search = the time `--verbose` reports less decoding; a machine shared with other sessions, so indicative):

| Mix | Search off, s | Search on, s | On / off | Peak memory off / on, GiB |
|---|--:|--:|--:|---|
| stakka-skynet-knowledge (56:09) | 26.8, 29.6 | 62.2, 53.6 | 2.1 | 4.66, 4.66 / 4.67, 4.68 |
| razorjack-2003-03-29 (46:10) | 21.7 | 43.0 | 2.0 | 4.58 / 4.58 |
| nocny-trans-vertical-2002-08-23 (1:06:47) | 33.7 | 66.7 | 2.0 | 4.62 / 4.66 |

Loading the saved index (2.7-3.0 s) and decoding (2.4-3.2 s) take the same time off and on, within 0.2 s. Peak memory rises by at most 0.04 GiB: the searches run one after the other, and the index (4,569 MB) is shared.

**Conclusion.** At NAS scale on the three development mixes the option changes no output but its own setting and costs a second search: about twice the search time (the means of each mix's runs), 28-32 s more per hour of mix here, and at most 0.04 GiB more memory. Whether it adds plays in real mixes needs mixes with short plays the ladder now misses; on these three every referenced line is already found (0713), and the option adds no confident play. Limits: 3 seen mixes, one or two runs each, a shared machine.
