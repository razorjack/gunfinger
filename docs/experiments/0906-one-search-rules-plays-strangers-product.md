# 0906: three one-search rules on the seen plays and the strangers, and the product's count against the replay

**Question** (0904, part B and the readings it cites). What L2r at 240, W2 at 240 and V3 at 242 (or today's rule) find on 0712's 900 plays and name on session 135's 3,000 absent recordings, read from session 137's saved evidence; and does the product's own code path give the same counts?

**Readings of saved evidence** (cited in 0904 before its runs; `window_vote.py replay-at`, `strangers-replay`; no search). Queries: 0712's panel, 137's evidence of its 2,100 queries (`work/s137/seen/`); the strangers, 137's evidence of session 135's six control chunks (3,000 queries, one per recording, `work/s137/s135/lines/`; 1 clamped detection).

| Rule | 0712's plays (900) | 15 s cut / faded | Relatives' arm: (d) recording-file pairs | 135's 3,000: recordings with a (c), (d1) or (d2) file named beyond L | Strongest d2 file named beyond L |
|---|--:|--:|--:|--:|---|
| L 240 | 636 | 67 / 27 | 12 | - | - |
| L+S 240 (0781) | 776 | 131 / 46 | 13 | 1 (d1: Smith Inc. - Jungle, another upload, 243) | none |
| L2r 240 | 778 | 133 / 46 | 13 | 0 | none |
| W2 240 | 891 | 150 / 141 | 15 | 0 | none |
| V3 242, or L | 891 | 150 / 141 | 15 | 0 | none |
| V3 200 (0903) | 897 | 150 / 147 | 18 | 6 (3 with d2) | Blackman Harris - Prophecy VIP, 241 |

The strongest d2 file on the 3,000 is the misspelled Kileidoscope VIP (311 hits), which every rule and L name. V3 at 242's zero is not a test: 242 is the strongest stranger of 0903 plus one. Paired with L+S on the 900 plays: L2r finds 3 plays L+S misses and misses 1; W2 and V3 at 242 find 115 (98 recordings) and miss none.

**The product's count** (registered bar, 0904 part B). The 316 strangers' queries of 0900 searched again with build `s148-b` (`strangers-b.sh`, `--window-rule shifted-240`, 04:52-05:03, logs `exit 0`): every reported level is the run rule's, and on the 242 control queries the first grid equals session 137's report query by query. By the scorer committed with 0904 (`product-check`), the product's L, L2r, W2 and V3 strengths equal the replay's for every file wherever either is 40 hits or more (0 files differ), and each rule's confident files agree (L, L2r, W2 and V3 at 242: 4 each; V3 at 200: 11). Below 40 hits, where 137's evidence keeps no candidate's hits, 13,642 query-file pairs differ and are not compared; 0904's text asks for every file, so **the bar holds over the range the committed scorer compares**, which holds every confident decision. The 74 blend queries have no replay and are not compared. Beside it, 0902: on 0712's 2,100 queries the product's V3 count at 200 gave the replay's 897 plays with no play differing.

**Reading.** On these readings the three rules are safe on the strangers (none names a file beyond L on 3,000 absent recordings, against 6 recordings for V3 at 200), and the product computes what the replay computes. On the 900 seen plays L2r matches the second grid (778 against 776), and W2 and V3 at 242 find 891. The shared panels (0905) separate them.

**Limits.** Seen plays; one intact excerpt per absent recording; the product check covers 242 control queries, chosen in 0900 (15 by their strangers, 227 at random; the sixteenth selected query is a blend).
