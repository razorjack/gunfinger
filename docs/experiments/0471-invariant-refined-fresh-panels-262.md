# 0471: refined event points on fresh panels at 262 tracks, under the base's fixed rule

**Question** (brief 104, step 4; bars B1-B5 registered in 0470, `7fe7013`, before any fresh run). Under the base's rule fixed at 100 hits in 3 windows, does `refined+query-dense+quota-40` answer more damaged queries than the base `query-dense+quota-40` on panels no session had used, without losing plays, sweep answers or precision?
**Method.** Build `work/bin/s104-b/` (`f994921`), FFmpeg 9.0.2, stores `work/invariant/peaks-262` and `work/invariant/peaks-262-refined`. `work/s104/q262.sh` in `work/s104/w262` (02:48-04:26, 12 jobs at `nice 12` beside the NAS store and session 105: times indicative only): the ladder's 262-track sweeps of seeds 2063, 2064, 2067 and 2068 (drawing the panels into `work/s104/panels/`; the classes' witness) and of 2063 and 2064 at the half-bin speeds; then for the base and the candidate, both `--invariant-rule 100,95`: `sweep --seed 2063` and `2064`, each also `--speeds half-bin`, `robust --seed 2066`, `mixes --seed 2065 --count 16`. Every log ends `exit 0`; each run once. Bars by `work/s104/score262.py` (session 96's classes, `work/s96/classes.py`, unchanged; output `work/s104/score262.txt`); its counts equal the harness's for `robust` and the mixes. Rests on **135 sweep files** over seeds 2063 and 2064 (80 per seed, 60 indexed), `robust`'s **50 files** of seed 2066's panel (40 indexed, 10 held out) and the mixes' **130 files** (127 recordings by the duplicate clusters; 102 files and 99 recordings indexed; 151 indexed plays and 41 held out).

| Fresh panels, rule 100 | Base | `refined` | Lost; gained | Bar |
|---|--:|--:|--:|---|
| Sweeps 2063 / 2064, of 540 each | 540 / 538 | 540 / 539 | 0; 1 | |
| Half-bin 2063 / 2064, of 360 each | 360 / 360 | 360 / 360 | 0; 0 | |
| **B3** sweeps pooled (1,800) | 1,798 | 1,799 | | **+1, holds** (at least 0) |
| **B1** `robust` 2066 (2,600 indexed) | 1,750 | 1,793 | 14; 57 | **+43, holds** (at least +15) |
| **B2** mixes 2065 plays (151 indexed) | 135 | 137 | 1; 3 | **+2, holds** (at least -2) |
| **B4** lost, pooled | | | 15 | **holds** (at most 15) |
| **B5** confident wrong; held-out confident; sweeps' class (iii) | 0; 0; 0 | 0; 0; 0 | | **holds** |
| A58 (116 hits), a count: sweeps; `robust`; mixes | 1,798; 1,689; 135 | 1,799; 1,734; 137 | | |

- **Where `robust` gains** (by condition, of 80 indexed queries each, 40 for the two key-lock conditions): echo +8, speech insert +5, broadcast +5, clipping 12 dB +4, the beatmatched blend at 0 dB +4, high-pass 1 kHz +2, telephone +2, AAC +2, Opus +2, and 1 in each of twelve more; it loses one each in the control, the blend at -6 dB and key lock at -2%. On seen data at the same rule of 100 the largest gains were high-pass +6, the beatmatched blend at 0 dB +5 and broadcast +4 (echo +2; sessions 98's and 101's reports), so the conditions that gain most overlap only in part.
- **No confident detection of another recording** in any sweep of either profile at rule 100 (classes ii and iii both empty), and no wrong or held-out confident answer in `robust` or the mixes.
- **The seen reading carried over.** On seen data at rule 100 the candidate gained 28 `robust` queries net and lost 2 mix plays net (brief 104, the state at the start); on fresh panels it gains 43 `robust` queries and 2 mix plays net. B4 holds at its limit: 14 of the 15 lost answers are `robust` queries.
- Times (indicative only, shared machine): `robust` 5:19 and 3:50, the mixes 27 s and 19 s, for the base and the candidate.

**Conclusion.** Every bar at 262 tracks holds: the candidate answers 43 more damaged queries, 2 more mix plays and 1 more sweep query than the base under the same fixed rule, loses 15 of the base's answers (the limit), and makes no confident wrong answer and no confident detection of a recording with no known relation. Limits: one library of 262 tracks; one fresh seed per kind of panel apart from the sweeps; the shared panels' check is 0472 and the NAS-scale bars wait for the refined NAS store (0473).
