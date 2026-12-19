# 0780: `identify --shifted-windows` off and on, on the development mixes at 262 tracks

**Question** (brief 136, steps 2 and 3; **seen**, no bar). With the option off, is every output of `identify` byte-identical to the build before it? With it on, what changes on the three development mixes, and what does it cost?

**Method.** Builds: `s136-start` (`085aaee`, session 134's head, before any change; `work/s136/start-src`) and `s136-a` (`5fcb6d0`). `work/s136/dev262b.sh`: `identify --verbose -f json`, `-f tracklist` and `-f human` of `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23` against the 262-track library (`work/peaks`, 265 indexed files; the saved index in `work/s136/cache`, the user's cache untouched), 8 jobs: the start build, `s136-a` off and `s136-a --shifted-windows`, standard output to `work/s136/dev262b/`, diagnostics to `work/s136/logs/b262-*.log`. The pre-review build gave the same comparison for JSON and tracklists once its diagnostics, saved in the same files, are left out (`work/s136/dev262/`).

**Off: byte-identical.** On all three mixes the start build's and `s136-a`'s JSON, tracklist and table are equal byte for byte (9 of 9 files). `gunfinger-eval regress listening-2026-12-15-linux --strict` with `s136-a` (the harness searches without the option), under `work/regress.lock`: every report equal to its baseline's apart from timing (the scans' `wall_seconds`; `work/s136/logs/regress-262.log`, 5:40). The NAS-scale regression was not run (its slot held the panel of 0781).

**On: no play changes.** The tracklists and tables equal the outputs without the option (6 of 6). The three JSON reports differ in one added line (and the comma before it), the search settings' `"second_grid": "second-grid-v1 shift=5s add=confident same-speed=0.006"`. On these mixes the second grid makes no play confident that the first grid left unconfident, as 0713 found with the harness's grid at NAS scale (there every referenced line was found).

**Cost** (search time = the time `--verbose` reports less decoding; three runs each, one per format, on a machine shared with two other sessions, so indicative only):

| Mix | Search off, s | Search on, s | Peak memory off / on, MiB |
|---|---|---|---|
| stakka-skynet-knowledge (56:09) | 15.2, 16.7, 12.8 | 29.0, 27.8, 26.2 | 163-166 / 165-166 |
| razorjack-2003-03-29 | 10.4, 9.1, 12.3 | 19.4, 19.5, 16.5 | 149-151 / 148-151 |
| nocny-trans-vertical-2002-08-23 | 13.4, 13.6, 13.5 | 22.7, 26.6, 27.4 | 195-198 / 195-199 |

The second search costs about as much as the first (the means of each mix's runs: 1.86, 1.74 and 1.89 times the search), and peak memory changes by at most 2 MiB: the two searches run one after the other, and the second list is small beside the index.

**Conclusion.** The option is inert while off, on all three outputs of the three mixes at this scale. On, it changes no entry of these mixes, as expected from 0713, and about doubles the search. The gain has to be measured where short plays are missed (0781). Limits: 3 seen mixes at 262 tracks; times on a loaded machine.
