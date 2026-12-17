# 0713: the second grid on the three development mixes at NAS scale

**Question** (brief 129, step 5; **seen**, no bar, named in 0711). On the three development mixes, what does the second grid add to each engine, right and wrong, and what does it cost in search work?
**Method.** Build `s129-a` (`77797c4`), `work/s129/dev.sh`, one NAS slot: for `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, R (quota 40 under A40 or T3-36) with chains and its second grid (`--break-lines --second-grid`); the ladder's default matcher (`scan`), plain and led by 5 s of silence (`--scan-lead 5`, its own work directory; the report records `lead_seconds`). Scored by `short_plays.py dev` (`work/s129/score-dev.sh`, output `dev-score.json`): an entry is credited when its file or recording cluster is one that any of the scans credits to a tracklist line and it overlaps that line's stretch widened by 60 s (`cascade.py`'s slots and slack), one test for every system and grid; overlapping uncredited entries of one file are one.

| Mix (referenced lines) | L | L+2 | R | R+2 | uncredited entries, any system | credited seconds, R / R+2 |
|---|--:|--:|--:|--:|--:|--:|
| stakka-skynet-knowledge (11) | 11 | 11 | 11 | 11 | 0 | 3,338.0 / 3,347.3 |
| razorjack-2003-03-29 (12) | 12 | 12 | 12 | 12 | 0 | 2,747.4 / 2,753.3 |
| nocny-trans-vertical-2002-08-23 (17) | 17 | 17 | 17 | 17 | 0 | 3,684.2 / 3,699.5 |

- **Nothing to add, nothing wrong.** Every system identifies all 40 referenced lines, so the 40 referenced lines leave no headroom for a gain (0581 and 0614); no system makes an entry that no line credits. The led ladder scans name the same confident files as the plain ones (40, 40 and 42 confident entries against 40, 41 and 42; no file only one names) and the same identified and wrong counts (0 wrong). The ladder's credited seconds do not change with the grid; R's grow by 5.9-15.3 s per mix, where second-grid detections reach past a play's first-grid span.
- **Cost** (a shared machine, indicative). R's second grid searches as long as its first: 23.5, 14.8 and 18.7 s against 20.0, 14.3 and 19.2 s, so about double the search. The ladder's led scans took 66.0, 48.6 and 133.3 s against 94.5, 48.9 and 75.9 s, decoding and search together; the times vary by more than the grid on this loaded machine, and the second search is the same search on 5 s more audio, so its cost is that of a second scan.

**Conclusion.** On the seen development mixes the second grid neither finds nor breaks anything for either engine; it only extends R's credited spans a little, at the cost of a second search. These mixes cannot show a gain: the evidence for the grid is the registered panel (0712), and a mix with short plays the engines now miss would be needed to see one in a real set. Limits: 3 seen mixes, 40 referenced lines, all found already.
