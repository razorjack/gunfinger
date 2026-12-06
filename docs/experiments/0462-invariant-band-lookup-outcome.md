# 0462: the band field's lookup, the outcome by the registration, with UnmixDB

**Question** (brief 103, step 5; registration in `5123664`). Do `band-reach-28-24` (C2) and `band-any` (C3) meet their registered bars, what stays in the tree, and what does the best candidate do on UnmixDB's open half?
**Method.** The bars of the brief, read off 0460 (screening) and 0461 (sweeps); nothing was adjusted after a run. UnmixDB (step 4, seen data): build `s103-b`, `external-mixes` over sets 044, 222 and 281 (1,212 mixes, 3,573 whole plays of **117 distinct recordings**; the 208 past 8% are of 22), session 97's stores and library, read only (`work/s103/qunmix.sh`), C2 with `--invariant-speeds 0.80..1.30` and rule 50, against 0434's version 1 with the same range (`work/s100/unmix/v1-on`); scored by `work/s103/scripts/unmix_compare.py`. Counts rest on 139 distinct source files for the sweeps of seeds 2060 and 2061 (180 with seed 2062's; 0461), 24 recordings for the screening, 117 on UnmixDB.

| Bar | C2 `band-reach-28-24` | holds | C3 `band-any` | holds |
|---|---|:-:|---|:-:|
| S screening: turntable past 8% at least 1.20 times; key lock at least 0.98 | 1.50; 1.00 | yes | 1.50; 1.00 | yes |
| B1 262: right of 480 at least base + 10 (459) | 476 | yes | 476 | yes |
| B1 NAS (463) | 478 | yes | 478 | yes |
| B2 262; NAS: key-locked answers lost | 1; 1 | **no** | 1; cut | **no** |
| B3 262; NAS: answers inside 0.92-1.08 lost | 1; 2 | **no** | 1; cut | **no** |
| B4: wrong answers (262); confident class (iii) (NAS), runs completed | 0; 0 | yes | 0; 0 (NAS turntable run only) | yes, as far as run |
| B5 NAS, three runs pooled: strongest class (iii) at most 1.10 times; per query median at most 1, 99th percentile at most 10 | 54 against 54; 0, 9 | yes | not shown (cut) | not shown |
| B6 262: search at most 1.5 times the base's | 1.94 | **no** | 7.39 | **no** |
| W1 (wider range, informative): 0.75..1.35, at least base + 10 of 240 (152), no wrong answer | 234 (`band-reach-32-30`), 0 wrong | yes | not run | |

| UnmixDB open half, whole plays found | plays | v1, 0.80-1.30 (0434) | C2, 0.80-1.30 |
|---|--:|--:|--:|
| native | 2,020 | 1,722 | 1,723 |
| within 8%, not native | 1,345 | 1,053 | 1,058 |
| past 8%, within 0.80-1.30 | 86 | 57 | 60 |
| past 8%, outside 0.80-1.30 | 122 | 0 | 4 |
| all whole plays | 3,573 | 2,832 | 2,845 |
| confident wrong entries | | 0 | 0 |

- **Both candidates fail their registration** (B2, B3 and B6; C3's NAS runs past the turntable sweep were cut, D8, and do not change the outcome). By the standing rule the code left the tree, reviewed (`272c17a`; the code is in `971b29e`). `neighbours-band` stays as it is.
- **UnmixDB agrees with the sweeps.** C2 finds 3 more of the 86 plays in range and 4 outside it (four effect variants of one recording labelled at 0.79268, just below the range), with no wrong entry; within 8% it loses 2 plays version 1 found and gains 8 (version 1 with the range lost none in 0434). Both lost plays keep more than 50 hits (67 to 63, 207 to 202), as the sweeps' lost answers do.
- **What it rules out.** Reading the band field across its edges, as a change to the query's lookup alone under version 1's rule, did not extend the reach without losing answers in any run here: the true hits it adds came with hits that move a window's line (an inference from the lost answers' 3 windows falling to 2), and with 1.8-5.5 times the postings per lookup. It does not rule out the reach itself: past 8% the gain is large (+17 and +15 of 480; over 0.75-1.35 +82 of 240).
- **What it would need.** An acceptance rule that does not drop an answer whose chain moves from 3 windows to 2 with as many hits (session 102's subject), registered together with the lookup, and a cheaper lookup than every band's.

**Conclusion.** Neither lookup meets its registration: both find more plays past 8% (C2: 476 and 478 of 480 against 459 and 463; 60 of 86 UnmixDB plays against 57), but both lose answers the base gives inside the old range and under key lock, and both cost more search than the bar allows. The code is removed; the reach past 0.80-1.30 waits on the rule. Limits: one fresh seed per bar; seen data on UnmixDB; times on a shared machine.
