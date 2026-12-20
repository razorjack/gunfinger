# 0941: wrong versions by window placement on new recordings with an indexed relative: the registered result

**As registered in 0940** (commit `87253182`). Every chunk searched (c1-c7, 07:20-08:23; K = 7 by `relatives_by_placement.py cutoff`): 1,400 recordings new to the ledger, each with an indexed relative by name, one passage each at a uniformly drawn start, played for 10, 15 and 20 s at -3% between passages of an absent recording, the play's phase continuous against the window grid; 4,200 plays per arm, the same renders on both arms. Build `s153-a`, `--ladder-evidence`, two queues of 10 jobs beside other sessions (load 18.7-36.5 by `uptime` at 07:24-07:40, read in the session, not logged). Scored once by `work/s153/score.sh` at 08:38 (`work/s153/score.json`, SHA-256 `c5c42bb0...`; frozen snapshot). Replay check (`window_rules.py check`): 0 of 14,940 measured candidates differ from their search; 2 clamped, none with 40 hits or more; no group file unsettled.

**Present arm (played recording indexed; 4,200 plays, 1,400 recordings).** Counts as plays (recordings); 95% intervals from resampling recordings.

| Rule | Played named [95%] | of 10 / 15 / 20 s (1,400 each) | Wrong version | Relative beside it | Relative named, newly over today | `same-name` named | (d1), (d2) |
|---|--:|---|--:|--:|--:|--:|--:|
| today, 240 in 3 windows | 1,927 [1,883, 1,972] | 0 / 617 / 1,310 | 1 (1) | 5 (4) | - | 5 (5) | 0, 0 |
| second grid (two searches) | 2,624 [2,598, 2,648] | 0 / 1,228 / 1,396 | 0 | 6 (5) | 0 | 8 (6) | 0, 0 |
| **shifted, 240** | 2,623 [2,597, 2,647] | 0 / 1,227 / 1,396 | 0 | 7 (6) | 1 (1) | 8 (6) | 0, 0 |
| **two windows, 240** | 3,918 [3,885, 3,949] | 1,134 / 1,388 / 1,396 | 0 | 7 (6) | 1 (1) | 10 (6) | 0, 0 |
| overlapping, 200 | 4,023 [3,996, 4,048] | 1,231 / 1,393 / 1,399 | 0 | 9 (6) | 3 (2) | 14 (6) | 0, 0 |
| overlapping, 242 or today | 3,919 [3,886, 3,951] | 1,135 / 1,388 / 1,396 | 0 | 7 (6) | 1 (1) | 10 (6) | 0, 0 |
| shifted, 198 (not registered) | 2,630 | 0 / 1,231 / 1,399 | 0 | 8 (6) | 2 (1) | 11 (6) | 0, 0 |
| two windows, 187 (not registered) | 4,033 | 1,239 / 1,395 / 1,399 | 0 | 10 (6) | 4 (3) | 14 (6) | 0, 0 |

Plays newly wrong over today's rule (the readings' unit): 0 for every rule; the interval [0, 0] reflects zero observed additions and gives no upper bound. The one wrong version is today's own: the 20 s play of Trust - P.H.I.L.L.Y names its VIP (244 hits in 3 first-grid windows) and not the played recording (775 hits in 2); every other rule names both.

**Absent arm (played recording left out with its cluster; same plays).** Relative named, plays [95%] (recordings): today 6 [1, 12] (5); second grid 6 [1, 12] (5); shifted 240 7 [2, 13] (6); two windows 240 7 [2, 13] (6); overlapping 200 9 [2, 18] (6); overlapping 242 7 [2, 13] (6). Newly over today: 0; 0; 1 [0, 3] (1); 1 [0, 3] (1); 3 [0, 8] (2); 1 [0, 3] (1). (d1) and (d2): 0 under every rule.

**Registered readings.** All four are **not tested**: the floor (the two rules together add on at least 5 recordings of the arm) is not reached. 1 (present, shifted against second grid): 0 against 0. 2 (present, two windows against second grid): 0 against 0. 3a and 3b (absent): shifted 1 and two windows 1 against the second grid's 0, the same play (Royce & Freesteppa - Galactica, its 20 s play, naming the Zeal & Litta VIP); difference interval [0, 3]. 0905's verdict: untested on both arms.
**How often the test could bite.** A relative held 60 collected hits or more on 116 present-arm plays of 55 recordings (117 plays, 55 recordings absent); some registered rule named a (c) or (r, version) relative on 6 recordings. Random 10-20 s passages of these 1,400 recordings put a relative over the threshold rarely, and the rules differ on fewer still.

**Product check** (0940's bar; `work/s153/panel-check.json`, SHA-256 `c151683a...`): chunk c1's present arm, 600 plays, searched again with `--window-rule shifted-240`, 07:20-07:44. **The bar holds:** identical first-grid detections on all 600; no file differs from 40 hits up; confident files agree for each of the five rules checked (the second search and the unregistered rules are not part of it; today 355, shifted 487, two windows 700, overlapping 200 749, overlapping 242 701, counted over every file named, the played recordings included).

**Pairs named** (an agent's reading of names, none heard; every rule unless stated). Name-labelled versions: Noisia - Deception VIP as Deception; Stranjah - Redemption VIP as Redemption; Trust - P.H.I.L.L.Y as the VIP; War - Heat as its VIP; Death In Vegas - Rocco (DRVRSLZ Edit) as the Sing For A Drink Mix; Royce & Freesteppa - Galactica as the Zeal & Litta VIP (not by today's rule or the second grid). `same-name`: SUV - Parklands, Audio & Illusive - Vader, Kosheen - Yes Men (Decoder Remix) (two copies), Krust - Bad Intentions (two), Krust - Freak Show (two, not by today's rule), Twisted Anger - Judder as Judder Dub.
**Limits.** Generated plays at -3%, not plays in mixes; the relation and its version label are name rules; four of the played files (P.H.I.L.L.Y, Redemption VIP, Parklands, Vader) appear by name among the files that sessions 137 and 151 saw detected, which the ledger does not record (it lists played files and relations); one collection.
