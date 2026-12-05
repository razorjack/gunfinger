# 0344: the recommendation for version 1 of the invariant engine's fingerprint

**Question** (brief 93, step 5; criterion R2 registered in `8ac97fa` before any protocol run). Which profile should become version 1: of those with more confident right answers than version 0 on the panels with exact truth, no confident wrong answer, and no more shared-panel queries naming a related version with the played file left out, the one with the most right answers?
**Method.** No new run: the protocol tables of 0341 (version 0) and 0343 (six profiles), each under its own derived rule. Rests on at least 224 distinct recordings and the shared panels' 22 recordings in 9 families (0321, 0343).

| Profile | right (> 4,950) | wrong (0) | related (≤ 149 of 419) | R2 |
|---|--:|--:|--:|---|
| version 0 (40 hits) | 4,950 | 0 | 149 | the reference |
| `query-dense` (50) | 5,000 | 0 | 147 | **meets; recommended** |
| `neighbours-band` (50) | 4,981 | 0 | 141 | meets |
| `neighbours-intervals` (50) | 4,950 | 0 | 139 | fails (1) |
| `magnitude-only-12` (50) | 4,995 | 0 | 163 | fails (3) |
| `magnitude-none` (50) | 5,027 | 0 | 166 | fails (3) |
| `magnitude-none+neighbours-band+query-dense` (85) | 5,034 | 0 | 153 | fails (3) |
| ladder (240), for scale | 5,170 | 0 | 105 | |

- **The recommendation: `query-dense`** as version 1, with the rule its calibration set derives, confident at 50 hits in 3 windows (possible 45, set mechanically). It answers 50 more queries than version 0 (+1.0%; `robust` +46, mixes +2, sweeps and half-bin +3, key lock -1), names no unrelated recording, and names a related version on 2 fewer shared-panel queries.
- **It changes no event point and no posting.** The query hashes every triplet it forms instead of its quota's 20 a second; the reference's triplets, the store's records and the index are version 0's. Session 92's NAS store and any index built from it stay valid as they are. What changes is the search's reading: 2.5 times the lookups per second of query (0340), each reading 44 postings against 56 at 262 tracks, about twice the postings per second of query; and the rule, derived at 262 tracks, must be derived again at NAS scale like version 0's.
- **The margin is narrow.** The gain is a hundredth of version 0's answers and a fifth of the gap to the ladder; under a common rule of 40 it would be 127. `neighbours-band` meets the criterion too (+31, 8 fewer related versions) and stays in the tree as an opt-in value; its pair with `query-dense` was not registered (0345 checks it, outside the criterion).
- **What lost and leaves the tree** (results in 0340 and 0343): `magnitude-none` and `magnitude-only-12` (more related versions), `neighbours-intervals` (no gain under its rule), `quota-octave`, `rank-octave` and `partners-3` (failed the screening).

**Conclusion.** By the registered criterion, version 1 is version 0 with an unlimited query side (`query-dense`), confident at 50 hits in 3 windows; it needs no new store. The default and `Profile::VERSION_0` do not change in this session: adoption is a later step, after session 92's branch is merged and the rule is measured at NAS scale. Limits: one library; a gain of 50 answers on panels of 5,841 (5,660 indexed excerpt queries, 154 indexed mix plays, 27 scan tracks); the rule's calibration set holds 84 recordings.
