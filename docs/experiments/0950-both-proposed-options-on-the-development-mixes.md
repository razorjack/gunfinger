# 0950: the two proposed options together on the development mixes at NAS scale

**Question** (the orchestrating thread, 2026-12-20; not registered). `identify --playback gaps` (ADR 0029, proposed) and `--window-rule shifted` (ADR 0028, proposed) were each measured alone, and session 144 measured `gaps` beside `--shifted-windows`. With both on in the product's command, do the three development mixes keep the confident plays of `--playback both`, and what does the search cost against `both` (the product's default) and against `turntable` (the user's NAS configuration)?

**Material.** `stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`: seen, real mixes, none with a key-locked play or a known play under 30 s. The NAS collection's peak store.

**Method.** Build `work/bin/night-b` (`18ab7cb3`, the night branch with sessions 137-150). `gunfinger --jobs 14 --config nas-dnb.toml identify <mix> --store-only --verbose -f json` with `--playback turntable`, `--playback both` and `--playback gaps --window-rule shifted`, once each after one warm-up run, in that order per mix, 08:46-08:50, one-minute load average 8-12 on 32 threads (`work/night-2026-12-19/composed.sh`, outputs in `composed/`; the saved index in a scratch cache). Process CPU and wall time from `/usr/bin/time -v`; confident plays compared by file.

| Mix | Confident plays: turntable / both / gaps with shifted | CPU, s | Gaps with shifted against both | against turntable |
|---|--:|--:|--:|--:|
| Stakka | 29 / 29 / 29 | 229.0 / 409.7 / 230.1 | 0.56 | 1.00 |
| 2003 | 30 / 30 / 30 | 186.6 / 330.7 / 187.4 | 0.57 | 1.00 |
| Nocny | 39 / 39 / 39 | 291.6 / 523.6 / 305.7 | 0.58 | 1.05 |

Wall time follows: 19.3, 16.1 and 24.9 s with both options against 32.5, 26.7 and 40.3 s for `both` (0.60-0.62) and 19.2, 16.1 and 23.5 s for `turntable` (1.00-1.06).

**Conclusion.** On these mixes the two options together name the same confident files as `both`, none lost and none added, at the turntable search's cost: the window rule adds no measurable time, and key lock is searched only over Nocny's two unmatched stretches. One run per arm on a machine that was nearly idle, so the ratios are indicative. The mixes cannot show what the options find: they hold no key-locked play and no play the default misses (0713, 0864, 0907).
