# 0403: UnmixDB's open half with the 262-track collection as distractors

**Not reproducible by others**: the distractors are our private collection.
**Question** (brief 97, step 5, if time allows). Does a library that also holds 265 drum & bass files (the 262-track collection's store records) add wrong entries or lose plays on the open half, and how close do the strongest detections of files not played come to the rules?
**Method.** S1 (`ladder`) and S3 (`v0`) again, build `s97-b`, over the same 1,212 mixes (3,573 whole plays, 117 recordings), with a library of the 141 excerpts and a reflinked copy of the collection's 265 audio files (406 files), stores of their own (`work/s97/stores-d/`), one cluster per file. Scored by `unmixdb_tables.py` (`work/s97/tables-distractors.md`). The strongest unmatched detections come from each report's `false_candidates` (up to 5 per mix, at any level).

| | ladder | ladder + 265 | v0 | v0 + 265 |
|---|--:|--:|--:|--:|
| Whole plays found (possible) | 2,368 (800) | 2,370 (805) | 2,796 (134) | 2,796 (134) |
| Wrong entries, confident | 0 | 0 | 0 | 0 |
| Unmatched possible detections | 9 | 35 | 0 | 0 |
| Of them, a collection file | | 0 | | 0 |
| Strongest unmatched detection, hits (windows) | 163 (2) | 143 (2) | 20 (2) | 20 (2) |
| Strongest unmatched detection of a collection file | | 9 | | 20 |

- **No wrong entry.** The invariant engine's plays and wrong entries are identical with the distractors (its detections differ in 16 mixes, by detections of collection files). The ladder's change by small amounts in both directions (9 plays gained and 7 lost, net 2; 26 more unmatched possible detections, all of UnmixDB excerpts): the set-aside of the fullest 1% of posting lists is taken over the whole index (ADR 0014), so adding files moves which lists each query skips. No collection file reaches 10 hits on the ladder or 21 on the invariant engine (where 20 ties the strongest UnmixDB file).
- **The ladder's strongest unmatched detections are between UnmixDB's own files.** The strongest (163 hits in 2 windows, a detection of the second pass, whose rule is 240 hits in 3 windows: 68%) is Brandon Plank - The Architect during the first 20 s of mixes `set281mix3-*-compressor-09`, where Brandon Plank - Sie Tanzen plays; Sie Tanzen reaches 98 hits in 3 windows during mix `-01`. These two files are by one artist and may share material; this was not listened to and is not judged here. The Architect is also one file of a pair the clustering joined (D2), with Nico Grubert - Stereogarden.
- **Margins.** On this dataset the ladder's strongest unmatched detection (163) sits at 0.68 of its rule (240 for the second pass); the invariant engine's (20) at 0.50 of its rule (40) and 0.40 of `query-dense`'s (50; its strongest unmatched is also 20).

**Conclusion.** Adding 265 drum & bass files adds no wrong entry and moves the ladder's plays by 16 in both directions (net 2). Rests on 117 played recordings and 406 indexed files; one dataset, one genre pair. The ladder's closest call on UnmixDB comes from two excerpts by one artist, not from the larger library; the invariant engine stays at half its rule.
