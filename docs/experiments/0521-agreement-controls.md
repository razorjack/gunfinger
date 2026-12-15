# 0521: the agreement clause G on controls chosen to break it (seen data)

**Question** (brief 110, step 3; registration in `4311970`). On queries where a related recording is indexed, does "J or G" accept a file of group (c) or (d) that J does not, and does the timing test reject anything that co-occurrence (G0) admits?
**Method.** Build `s110-a` (the code of `e6100ae` before one comment's removal; brief D5, D6), `work/s110/nas.sh`, `shared-wide.sh`; version 1 over 0.80..1.30 with `--ladder-count` and `--positions`, the ladder with `--positions`; scored by `scripts/analysis/agreement.py` (outputs `work/s110/control-*.txt`). Each control was written here before the next was read.

## Control 1: NAS sweep 2031 (seen), 720 queries of 80 files (79 recording clusters)

| Indexed queries (540); files accepted by group | (a) | (b) | (c) | (d) |
|---|--:|--:|--:|--:|
| J | 1,420 | 0 | 0 | 0 |
| J or G0 | 1,486 | 0 | 9 | 0 |
| J or G | 1,479 | 0 | 9 | 0 |
| A or I (ceiling) | 1,505 | 0 | 9 | 0 |

The 180 held-out queries accept nothing under any rule.
- **G fails here.** On The Nine's query (`extra/A-Bad_Company-The_Nine-dmz.mp3`) at all nine speeds, "J or G" accepts Bad Company - The Nine (Evol Intent VIP) (verdict `different`, group c), which J does not: version 1 holds 58-133 hits in 3 windows, the ladder 183-231 hits in 3 windows (possible, below its 240), the two spans share 27.6-28.7 s, and the two engines' file positions differ by 0.002-0.017 s at the ends. These are the nine class (ii) detections the outside review named.
- **Timing rejects only right answers.** G0 admits and G rejects 8 files, all of group (a), 7 of them not accepted by J: two uploads of Ed Rush, Optical & Fierce - Alien Girl on five queries, where the two engines align a repeated section 11.3 s apart, and three plays at -8% where the ladder's rung (0.920) differs from version 1's fitted speed (0.910-0.931), so the ends drift apart by 0.19-1.07 s. Timing rejects no file of group (c) or (d).
- **The disagreement does not separate the VIP.** Over pairs sharing query time, right files (1,452 pairs) differ in position by a median of 0.009 s (90th percentile 0.012 s), the VIP's 9 pairs by 0.009-0.017 s; speeds differ by a median of 0.005% for right files (90th percentile 0.016%) and 0.012-0.061% for the VIP.

## Control 2: the shared development panels (22 recordings in 9 families; development halves only)

Queries accepting a related version (group c); version 1 over 0.80..1.30 (the saved run at the ladder's range gives the same counts: only 4 of 605 results differ); J is clause A alone (brief D3). No file of group (d) is accepted on either panel under any rule.

| Panel, index (queries) | J | J or G0 | J or G | A or I |
|---|--:|--:|--:|--:|
| 1, everything; played left out (250 each) | 110; 109 | 124; 124 | 124; 124 | 124; 124 |
| 1, source left out (105) | 47 | 57 | 57 | 57 |
| 2, everything; played left out (169 each) | 8; 7 | 49; 48 | 46; 45 | 49; 48 |
| 2, source left out (102) | 4 | 29 | 26 | 29 |

- **G fails here too.** "J or G" accepts 297 related files that J does not (138 on panel 1, 159 on panel 2), with the played file left out on 53 more queries than J (169 against 116 of 419). By family, played left out: dozer 16 to 18, fire 58 to 68, sonar 13 to 16, pyro 22, playground-shades and watermelon 0 (panel 1); phantom-force 7 to 10, star-trails 0 to 18, we-r-the-ones 0 to 17 (panel 2). The files include Demolition Man - Fire (Rogue Unit VIP Remix) and three other versions of Fire, DJ Trace - Sonar (Mark System Revision) and the original Sonar, the Wormhole reissue of Dozer, Kemal & Rob Data - Star Trails and its Synergy Remix, Digital & Spirit - Phantom Force, and Klute - We R The Ones (Klute Remix, VIP and We R The Ones 3).
- **Timing rejects related files only where material repeats.** Panel 2: G0 admits and G rejects 33 files, all group (c), 27 of them not accepted by J, all in we-r-the-ones: the engines align the same audio a phrase apart (positions 22.2, 62.4 or 66.8 s apart), or the ladder drifts 0.21 s at -8% (VIP). The same files pass G on other queries; G0's 48 played-left-out queries fall to 45. Panel 1: 9 rejections, all group (a). The blend's partner (Skynet & Stakka - Decoy) is added 5 and 2 times, not an error.
- **Disagreement**, pairs sharing query time, median and 90th percentile of the larger end difference: panel 1 right 0.001 and 0.157 s (453 pairs), related 0.007 and 0.020 s (773); panel 2 right 0.006 and 0.076 s (431), related 0.014 and 22.2 s (266, the phrase repeats). Speeds: right median 0.001-0.003%, related 0.003-0.020%.

## Control 3: the NAS scans of `stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23` (40 referenced tracks; brief D1)

Each entry is scored by its own span (G's by the shared span) against the tracklist's windows as the scan's scorer builds them. Every entry of every rule is group (a) or (b); none is (c) or (d). G adds 2 entries over J, both in `razorjack-2003-03-29` and right: two uploads of Future Cut - The Specialist (version 1 113-134 hits, the ladder 195-197, ends 0.011-0.022 s apart); G0 adds the same 2. G0 admits and G rejects 17 pairs, all group (a): 14 where the engines' positions differ by 0.10-1.34 s, an offset or a drift over hundreds of seconds of a mix (Kontempt, Star Trails, Into Music, Slipstream, Phantom Force), 2 where they align Sex Drive 2.8 s apart, and 1 by the overlap.

## Control 4: the named related recordings (control 1; NAS sweeps 2026 and 2073, seen, rerun; brief D7)

- **The Nine and its Evol Intent VIP:** G accepts the VIP on all nine speeds (control 1); J does not.
- **The Nine and Bullet Time (Maldini VIP) [CUT]** (sweep 2031): version 1 holds 14-77 hits in 2 windows only, so I fails and neither G0 nor G admits it.
- **Aphrodite - Cool Rock Stuff, held out, and Mobb Deep vs Urban Takeover - Cool Rock Shook Ones** (sweep 2026, group c): J already accepts the remix through clause A on 7 of the 9 speeds (257-282 ladder hits); G adds nothing, though its 7 pairs agree within 0.008 s. At +5% and +8% the ladder has no detection of 60 hits on it, so only "A or I" accepts it (9 against 7).
- **China Cup, both files held out** (sweep 2073): the 16 files accepted on the held-out queries are same-title credits (group b) under every rule; G adds none there and 16 right files on indexed queries.

**Conclusion.** The test of failure is met on controls 1 and 2: "J or G" accepts files of group (c) that J does not (the VIP on 9 NAS queries; 297 related files on the shared panels, 53 more played-left-out queries than J), and none of group (d) anywhere. Where the ladder holds a related version at 60 hits or more, the two engines agree on it as closely as on the played recording (ends within 0.02 s), so agreement adds no defence against shared audio. The positions rejected only right files and, on panel 2, related files aligned a phrase apart that pass G on other queries. Rests on 79 recording clusters (sweep 2031), 22 recordings in 9 families (panels), 40 tracks (scans), and sweeps 2026 and 2073 (80 files each).
