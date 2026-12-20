# 0871: both engines on two real public mixes at a public index of their source tracks

**Question.** Registered in 0870: on "Break the Mixter" Vol. 1 (B1) and "Toucan Music presents 2010" (T10), which tracklist positions does each system name confidently, in which order, and with which wrong names, when the index holds only the two mixes' public source tracks?

**Material.** B1 (3,359.92 s, 15 positions) and T10 (4,610.80 s, 18 positions), development mixes (0820, 0822). Index: 37 files, the 33 source tracks and the four second files of 0820; no other recording. Seen from this run on.

**Method.** As registered (0870), build `s145-a` (`e5301561`), stores and digests in brief 145 D5. L, L+shift, L+under: `gunfinger identify --saved-index off --format json` with the scratch store and library; R and P2: `gunfinger-eval scan` with each its store; L-scan: the harness's ladder scan. 6 jobs on a shared machine. Scorer `public_mixes.py score` (`67c589f3`); the score is `work/s145/score/public.json`, its text `public.txt`; the script lines in `work/s145/scripts/public.sh`, logs in `work/s145/logs/`.

**Result.**

| | B1 found | B1 LCS, out of order | T10 found | T10 LCS, out of order | wrong names |
|---|---|---|---|---|---|
| L | 14 of 15 | 14, 0 | 17 of 18 | 17, 0 | 0 |
| L+shift | 14 | 14, 0 | 17 | 17, 0 | 0 |
| L+under | 14 | 14, 0 | 17 | 17, 0 | 0 |
| R | 14 | 14, 0 | 17 | 17, 0 | 0 |
| P2 | 14 | 14, 0 | 17 | 17, 0 | 0 |

- Every system names the same 31 of 33 positions, in the tracklists' order, with no repeat, no displaced play and no wrong name. L+shift and L+under add nothing: their plays equal L's (the `--under` step ran and found nothing under any play).
- Missed by every system: **B1 #7** (Lasswell, "Get It On Mix", a 563.9 s upload) and **T10 #16** (Yakoozai, "Caribbean Dream (Hyperterminal remix)", file `caribbean_dream_jd.mp3`). No report holds any detection of B1 #7, the harness's ladder scan included (it keeps detections of 2 windows or more). For T10 #16 the only trace is L-scan's 6 hits in 2 windows at 74:10, inside #18's play. By the tracklists' order, each falls in its mix's one stretch of 45 s or more without a confident play: B1 23:39-26:13 (L; 154 s), T10 63:45-69:02 (317 s). That is where to listen; the detections do not locate either track or say which version is played. That the page's file is another version than the one played is one possibility; only listening can tell.
- Two candidate files (0820). B1 #15: both uploads match from 51:21, the first file with 11,332 hits over 275 s (L) and the second, with Tru Ski's vocal, with 6,482 over 197 s, ending 78 s earlier. T10 #2, #13 and #15: the release page's file is stronger than the mix page's at each (L 8,523 against 2,506; 7,868 against 382; 6,740 against 4,766; R and P2 alike). By hits, the mix plays the first file at B1 #15 and the release files in T10; both files share material, so all eight files are confident. This is an inference from hit counts, not a listening result.
- Listed for listening: the file question at B1 #15 and T10 #2, #13 and #15, where every system names both files (as above), and one disagreement in time, T10 #8 (Beat Doctor, "Nosedive"), which L starts at 23:42 and R and P2 at 24:35, 53.5 s apart.
- Weak plays: T10 #10 (Marc Burt, "36 Miles") is confident over 339 s and 35 windows with 1,144 hits (R 373), 33 hits per window, where every other position's strongest play holds 226 to 474 except T10 #6 and #7 (86 and 125, both short plays). T10 #6 (Beat Doctor, "Big Fat Star") is named twice: 19:03-19:49 (L, 46 s, 279 hits, under the end of #5's play) and 20:19-21:56 (951 hits).
- Cost (indicative, shared machine, wall time for B1 and T10): L 31 and 50 s; L+shift 55 and 78 s; L+under 60 and 100 s (1.3 and 1.7 GiB peak memory against 0.1 to 0.2); R 11 and 33 s; P2 27 and 45 s.

**Limits.** Two mixes, 33 positions; no times are known, so a confident play is counted as found by its file and order, and its start and end are not verified (the proposed times, `docs/experiments/data/0870-*-proposed-times.tsv`, are unchecked). An index of 37 files is far easier than a collection: 0873 puts the collection around it.
