# 0581: pooling and the second grid on the three development mixes at NAS scale

**Question** (brief 116, steps 1 and 5). On real mixes against the NAS collection, does the pooled rule or the second grid name a file where U names none, and how strong do other files' pairs and moved-grid detections get?
**Method.** `work/s116/dev.sh`, build `s116-b` (`912a13f`), the dense query at quota 40 under the union with `--chain-windows`, `--break-lines` and `--second-grid`, `invariant-nas scan` of `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23` (**seen**: development mixes, 40 referenced tracks), each once, logs ending `exit 0`. `breaks.py mixes` with the registered rule (D10): a file counts as added when the pooled rule passes or a moved-grid detection passes U where no confident U detection of that file overlaps, and as credited when a detection the scan credits to the tracklist covers it.

| Mix | U identified | Added by U+pool | Added by U+grid2 | Files with lines in 2 windows | Strongest uncredited moved-grid detection |
|---|--:|--:|--:|--:|--:|
| `stakka-skynet-knowledge` (56 min) | 11 of 11 | 0 | 0 | 51 | 34.5 scaled hits |
| `razorjack-2003-03-29` (46 min) | 12 of 12 | 0 | 0 | 51 | none |
| `nocny-trans-vertical-2002-08-23` (67 min) | 16 of 17 | 0 | 0 | 314 | 31.5 scaled hits |

- **Other files' pairs.** No file outside a confident U detection forms a pair of two-window segments on any mix, except two on Nocny whose jump is under 0.5 s (the chains would link them); with no total threshold, no pair reaches the total test.
- **The moved grid** finds nothing confident that U misses: its strongest detection on audio the scan does not credit holds 34.5 scaled hits, under U's 44 and 58.
- **Cost.** The second search of the same fingerprints took 30.2, 20.3 and 50.5 s against 22.2, 28.6 and 56.7 s for the first (12 threads, shared machine); peak memory 10.2-10.6 GiB per run.

**Conclusion.** On the development mixes both variants add nothing, right or wrong: neither variant names the one track U misses on Nocny, and neither adds a chance detection over 46-67 minutes of real mixing at the collection's scale. Whether the mixes hold breaks the variants could recover is not shown: `credited` overlaps a credited detection of the same file (a proxy for the tracklist), and only the strongest pair per file is reported. Limits: three seen mixes, one configuration.
