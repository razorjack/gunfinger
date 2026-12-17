# 0673: the ladder's pooling on the shared panels' development halves at NAS scale

**Question** (brief 125, steps 3 and 5; registered in 0670). On queries built to hold shared material (loops, context before and beyond a passage, weak rips, blends), does pooling across one break add a file of another recording, with the played recording indexed or left out?
**Method.** `shared` on `shared-material-seed-2026-development.json` and `shared-material-2-seed-2026-development.json` with the ladder's default matcher at NAS scale and `--ladder-lines`, build `s125-a` (`1cd32db`), each once (`work/s125/real2.sh`, 04:09-05:43, logs ending `exit 0`; 53 and 37 minutes of searching on a shared machine, indicative; panel 1 waited about 4 minutes for a NAS slot). Deviation from 0670 (brief D9): the untraced runs were dropped for time, so B1 is not compared on these panels; the traced detections equal the report's on every query, and the trace runs the same search as the untraced one (D1). Scored by `matched_pooling.py real` (`work/s125/score-real.json`, `.txt`). **Seen**: 22 recordings in 9 families; every planned query was rendered and searched under `everything` and `played left out` (250 and 169 queries per index), and under `source left out` where another rip is indexed (122 and 102).

| Panel, index | Queries | Pooling adds an occurrence to | Occurrences: (a) | (c) | (d) |
|---|--:|--:|--:|--:|--:|
| 1, everything | 250 | 7 | 2 | 2 | 4 |
| 1, played left out | 250 | 5 | 0 | 2 | 4 |
| 1, source left out | 122 | 3 | 2 | 1 | 0 |
| 2, everything | 169 | 4 | 6 | 0 | 0 |
| 2, played left out | 169 | 0 | 0 | 0 | 0 |
| 2, source left out | 102 | 1 | 1 | 0 | 0 |

- **The (c) and (d) additions** are 13 occurrences, 6 distinct query-file pairs (5 recording-file pairs, played file and named file), all in one family: Prizna & Demolition Man's Fire. Played Rogue Unit Remix, named Nasty Jungle Remix on `fire-2-looped-60s` (d); played Original Mix, named Nasty Jungle Remix on `fire-3-before-20s` (c); the reverse on `fire-4-before-20s` (c); played Demolition Man's Rogue Unit VIP Remix, named Urban Shakedown Remix on `fire-6-looped-60s` and `fire-6-weak-beyond-20s`, and a second rip of it on the latter (d). Each named file is one the ladder alone names confidently on another query of the same scenario under the same index, so no recording-file pair is new to its recording; each passing pair holds 242-272 hits against the total of 240. The proposed verdict lines of 2026-12-17 do not touch this family.
- **Right answers.** Pooling adds another rip of the played recording on 1 query where the ladder names none (`source left out`, the played file itself left out, a loop of Playground Shades); its other (a) occurrences fall on queries already right (loops of Playground Shades, Phantom Force and We R The Ones).
- **Distance to the rule** (played left out): on panel 1 a weaker side of 79.0 hits (Fire, Urban Shakedown Mix) and a total of 234 that failed (another Fire remix); on panel 2 a weaker side of 47.0, no total.

| Bar (0670) | Value | |
|---|---|---|
| B1 traced = untraced | not compared on the shared panels (D9); 6 of 6 scans equal (0671) | incomplete (the scorer prints `holds` with both panels listed as not run untraced) |
| B2 nothing lost | 6 of 6 scans; pooling only adds | holds |
| B3 no (c) or (d) occurrence added | 13 occurrences, 13 query-file pairs counted per index (6 distinct), 5 recording-file pairs, none new to its recording | **fails** |

**Conclusion.** B3 fails: on shared material the pooled rule names other remixes of Fire, all of which the ladder alone already names on other queries of the same scenarios, with totals only 2-32 hits above 240. Session 124 left the total at the scale's floor with no stranger near it; on these panels the floor is reached by related versions, so the rule as it stands admits more of the ladder's known shared-material errors on loops and context. Limits: seen material, one family, 22 recordings; the bar is the strictest of 0670's readings (session 124 counted recording-file pairs new to the recording, by which this would hold).
