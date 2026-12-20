# 0810: Where the search time goes, and what two grids of windows share

**Question** (brief 139, step 1; **seen**, no bar). `identify --shifted-windows` (ADR 0027) searches a recording on two grids of 10 s windows, the second shifted by 5 s. Which stages of the ladder's search are the same on both grids, and what share of one grid's search time do they take, at 262 tracks and at the NAS collection's size?

**Material.** `stakka-skynet-knowledge` (56:09), a development mix. The 262-track library (`work/peaks`, 265 files indexed) and the NAS peak store (`--store-only`, 40,666 records indexed); saved indexes in `work/s139/cache`.

**Method.** A scratch build of `ce14e84` (not committed: `work/s139/probe.patch`, `probe2.patch`) adds time counters around each stage; each counter sums `Instant` intervals over the worker threads, so its unit is thread seconds. A stage's share is its thread seconds over the sum of the first pass's analysis, its loop over the pairs, chains and the second pass (46.25 and 212.25 thread seconds); the row of pair hashes and lookups is the loop less the lines, so it holds the loop's other work too. `identify --jobs 4 -f json`, without and with the option (logs `work/s139/logs/probe*.log`). The machine was shared with two other sessions, so the seconds are indicative; the shares agree between the runs. The counters' own cost is not taken out.

**Result** (one grid, the option off; thread seconds and share of the search's thread time):

| Stage | 262 tracks | NAS scale |
|---|--:|--:|
| STFT and peaks, per rung and block of 12 windows | 41.2 (89%) | 40.6 (19%) |
| Pair hashes and posting-list lookups | 0.9 (2%) | 1.2 (0.5%) |
| Lines per window: taking hits off the lists, grouping them by asset, pre-filter and clusters | 2.1 (5%) | 163.1 (77%) |
| Chains and the first suppression | 0.0 | 0.1 |
| Second pass (each candidate's span analysed again; its STFT 1.9 and 6.0) | 2.0 (4%) | 7.3 (3%) |
| Search, wall clock, 4 jobs | 11.6 s | 53.3 s |

A second run at NAS scale, with counters inside the loop that add time, split the lines' 182 thread seconds of that run into 25.5 taking the hits off the posting lists, 93.5 grouping them by asset and about 63 for the pre-filter and the clusters (of the run's 235 thread seconds, 11%, 40% and 27%); one window of one rung holds about 1.8 million hits on average, 24.8 billion in the search. With the option on, the search took 22.9 s and 115.9 s, 2.0 and 2.2 times.

**What the grids share.** The STFT frames, peaks, pair hashes and posting lists of every rung are the same on both grids: the grid moves only the edges of the windows that group hits into lines. A grid's block of windows reads frames shifted by half a window from the other grid's, so a shared pass reads the union of the two ranges. Analysis and the loop's residual are 91% of one grid's search at 262 tracks and 20% at NAS scale. Each grid's windows hold different hits, so the lines, chains and second pass (whose candidates follow each grid's chains) differ.

**Conclusion.** A shared first pass can remove nearly all of the second search at 262 tracks and about a fifth of it at NAS scale, above the brief's stop rule (15% of the second search). At NAS scale most of the cost is making each window's lines, about half of all of it taking each window's hits off the lists and grouping them by asset; sharing that would need the hits grouped once by the intersections of the two grids' windows (5 s each), a new structure of the search's inner loop (brief 139, "Not chosen tonight"). Limits: one mix, counters on a shared machine, one run per setting.
