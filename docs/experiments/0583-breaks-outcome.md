# 0583: the outcome: the bars, the ladder's case and what session 119 can admit

**Question** (brief 116, steps 5-6). Which registered bars hold, would the same pooling help the ladder, and in what form can session 119 compose each variant?
**Method.** The bars of D10 as `breaks.py score` computes them on 0582's runs (quota 40 primary, version 1 beside); the ladder's case from its saved panel detections only (no spans are saved, so an upper bound), on this panel and on session 114's needle skips (`work/s114/panel/reports/`).

| Bar (D10) | Quota 40 | Version 1 |
|---|--:|--:|
| P1a midpoint needle skip, U+pool right on 60% or more | 95 of 100, holds | 91, holds |
| P1b the same, 10 points or more above the ladder | +70.0, holds | +66.0, holds |
| P2 skips back at 12 and 18 s, U+pool 20 points or more over U | +45.5, holds | +37.5, holds |
| P3 cue jump of 64 beats forward, 20 points or more | +94.0, holds | +88.0, holds |
| P4 loop of 8 beats twice, 20 points or more | +74.0, holds | +76.0, holds |
| P5 / G5 no query U answers lost | 0 / 0, hold | 0 / 0, hold |
| P6 U+pool, group (d) files new to their recording | 0, holds | 0, holds |
| P7 U+pool, group (c) new, at most 2 | 0, holds | 0, holds |
| G1 skips forward at 9 and 21 s, U+grid2 20 points or more over U | +76.5, holds | +80.0, holds |
| G6 U+grid2, group (d) files new to their recording | **1, fails** | **1, fails** |
| G7 U+grid2, group (c) new, at most 2 | 0, holds | 0, holds |
| P8 / G8 query-file pairs of group (c) or (d) U does not make (reported) | 37 / 66 | 41 / 69 |

- **Pooling** holds every bar at both quotas, as it held every bar measured on the pilot (0580, which had no ladder run for P1b). Every pair P8 counts is of a file U names on the same recording's control, on the relatives arm (other uploads, edits, remasters and mixes of the played track; 11 recording-file pairs at quota 40, 0582). The exemption through the control applies to additions only: U itself names 3 group (d) files on queries of recordings whose control does not name them, at each quota. Under session 119's stricter count of every new query-file pair (common rules), those 37 count against it.
- **The second grid** holds its gain bar and fails G6 at both quotas on new recordings, as it did on the pilot (D12): a moved grid gives a relative of an intact play a third window ("Music Club", vinyl version against an album rip, at quota 40; "Astral Vibes", a mix against its instrumental, at version 1). It ends here as registered; its gains are large (+61 to +92 per break away from the midpoint) and its cost is a second search (3.56 s against 3.68 s per query at quota 40).
- **Brief plays** (step 3, seen, 0580): the moved grid recovers 12-15% of missed plays of 12 and 20 s; plays this short rarely reach three windows on either grid.
- **The ladder** (step 6). Of this panel's present-arm queries the ladder misses, those with two detections of one file of the played cluster, of two windows each, summing to its 240 hits number 55 of 75 midpoint skips, 52 of 65 long cue jumps, 39 and 43 of 53 and 60 backward skips, 14, 26 and 12 on the short cue jumps and the loop; on session 114's needle skips 104 of 128 misses (72 answered of 200). Pooling could at most lift the ladder's midpoint skips from 25 to 80 here; whether its pairs meet the jump and slope tests needs positions the panel does not save, and the saved detections cannot bound a search that pools lines before chaining. Nothing in the ladder changed.

**Conclusion.** Pooling across one break passes its registration on new recordings at NAS scale: at quota 40 it answers 95 of 100 midpoint needle skips (U 0, the ladder 25), 94 of 100 long cue jumps and 77 of 100 loops, with no answer lost and no wrong file that U does not already name on the same recording's intact play. For session 119 the candidate is U+pool, as `breaks.py`'s rule over `--break-lines` (or that rule moved into the harness), on the dense query at quota 40 under the union; its gain does not rest on another change of tonight. Session 119's rule counts every new query-file pair: U+pool makes 37 such pairs of group (d), all on the relatives arm and all of files the base names on the same recording's control, so under that count it is not admitted unless those pairs are judged inherited; that is session 119's decision, and the pairs are listed for listening. Do not admit the second grid: it failed G6 on seen and new recordings. Limits: one seed, one speed, 30 s excerpts, YouTube uploads of one genre; skips forward away from the midpoint stay unanswered by pooling (the ladder answers them).

**After session 124** (added 2026-12-16; nothing above changed): with the same pooling for both engines and cuts placed at random, the ladder leads: 364 of 400 breaks against 245 for the invariant engine (0662-0663), so the lead over the ladder on the midpoint breaks is the pooling's.
