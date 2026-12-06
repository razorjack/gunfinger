# 0434: the search over 0.80-1.30 on UnmixDB's open half (seen data), beside the ladder, version 0 and Panako

**Question** (brief 100, registration R5; 0431). On public generated mixes, how many of the 208 whole plays past 8% of native speed does the wider search find, does it lose any play within 8%, and does it make a wrong entry? **Seen data**: both engines and Panako have searched this half (0401, 0421); nothing was tuned on it here.
**Method.** Build `s100-b`, `external-mixes` over sets 044, 222 and 281 (1,212 mixes, 3,573 whole plays of **117 distinct recordings**; the 208 past 8% are of 22 recordings, 0402), session 97's stores and library, read only (`work/s100/qunmix.sh`, `unmix-g.sh`; reports `work/s100/unmix/`). Version 1 with `--invariant-speeds 0.80..1.30` (rule 50) beside 0401's version 1 run (`work/s97/runs/dense`, the same engine code); quota 40 (rule 100, its 262-track rule) without and with the option. Scored by `scripts/analysis/unmixdb_tables.py`'s functions (`work/s100/scripts/unmix_compare.py`): a whole play is found when a confident detection of its file overlaps it. The ladder's, version 0's and Panako's columns are 0401's and 0421's.

| Whole plays found, by labelled speed | plays | ladder | v0 | v1 | v1, 0.80-1.30 | q40 | q40, 0.80-1.30 | Panako D | Panako T' |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| native | 2,020 | 1,491 | 1,718 | 1,722 | 1,722 | 1,641 | 1,641 | 1,574 | 1,600 |
| within 8%, not native | 1,345 | 867 | 1,064 | 1,053 | 1,053 | 990 | 990 | 891 | 901 |
| 8-20% (Panako's 0.8-1.2) | 78 | 10 | 14 | 14 | 52 | 13 | 50 | 36 | 38 |
| 20-30% | 24 | 0 | 0 | 0 | 5 | 0 | 4 | 4 | 4 |
| past 30% | 106 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all whole plays, of 3,573** | | **2,368** | **2,796** | **2,789** | **2,832** | **2,644** | **2,685** | **2,505** | **2,543** |
| confident wrong entries | | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- **U1 and U2 hold for both profiles**: within 8% (native included) every play found without the option is found with it, and none is gained (version 1 2,775 and 2,775; quota 40 2,631 and 2,631); no confident wrong entry in 1,212 mixes.
- **Past 8%.** 86 of the 208 plays lie within 0.80-1.30 (94 are slower than 0.92, 114 faster than 1.08; the rest play at 0.45-0.79 or 1.32-2.10, every play under 30 s among them). The option finds 57 of the 86 for version 1 (resampled 27 of 42, stretched 30 of 44) and 54 for quota 40; nothing outside the range. In Panako's band of 0.8-1.2 version 1 finds 52 of 78 against Panako's 36-38. By effect, version 1 finds 21 of 22 plays in range without one, 18 of 22 with the bass cut, 15 of 20 compressed, 3 of 22 distorted; of the 29 missed, 17 have a weak matching detection, 3 a possible one, 9 none.
- **Overall** version 1 with the option finds 2,832 whole plays (79.3%), the most of any system so far (v0 2,796, Panako T' 2,543, ladder 2,368).
- **Quota 40 under its 262-track rule** finds fewer plays than version 1 here, with or without the option (2,644 against 2,789 without): its rule of 100 hits was set on drum & bass at 262 tracks, and UnmixDB's 40 s excerpts hold fewer event points per second (0402), but this run does not isolate the cause. This was not registered as a question; it is the first run of quota 40 on UnmixDB.

**Conclusion.** On UnmixDB's open half the wider search adds 43 whole plays past 8% for version 1 (14 to 57 of 208, 52 of the 78 in Panako's range against Panako's 36-38) and 41 for quota 40, loses none within 8%, and makes no wrong entry. The plays left are outside 0.80-1.30 (122 of 208, among them every play under 30 s) or missed within it (29: 19 distorted, 5 compressed, 4 with the bass cut, 1 without an effect). Limits: seen data; one dataset of 117 recordings in paired variants; the 86 plays in range come from fewer recordings than that.
