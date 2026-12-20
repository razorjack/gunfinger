# 0811: One first pass for both grids changes no report

**Question** (brief 139, step 2; registered before the runs, I1-I4). With the shifted windows' two grids sharing one first pass (each block and rung analysed once, each pair hash looked up once, each grid's hits kept apart), are the outputs of `identify` byte-identical to the base's, with `--shifted-windows` (where the base ran two separate searches) and without it?

**Builds.** `s139-start` (`ce14e84`, `base-2026-12-19`) and `s139-a` (`38a7a7f`). Every comparison runs both builds on the same input with the same settings and compares standard output or each saved report byte for byte, with no tolerance; the one exception is `--jobs` in I3 (below), which the search's results do not depend on. Diagnostics on standard error (the progress line) are not compared. Scripts `work/s139/checks.sh`, `i3.sh`, `regress.sh`; comparisons `work/s139/compare.sh`; logs `work/s139/logs/`.

**Material and result.**

| Check | Material | Files compared | Identical |
|---|---|--:|--:|
| I1 | `stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23` at 262 tracks; JSON, tracklist and table; off and on | 18 | 18 |
| I2 and T2 repeats | the same three mixes at NAS scale (`--store-only`, 40,666 records), JSON, off and on: razorjack and Nocny Trans across builds (4), Stakka's T2 runs against the first start run of each setting (6: 4 across builds, 2 start against start) | 10 comparisons | 10 |
| I3 | brief plays at NAS scale: 625 queries of session 129's registered panel (seed 2291, rendered again as session 136 rendered it), JSON reports via `--save-dir`, on | 625 | 625 |
| I3 | the same 625, off | 625 | 625 |
| I4 | `regress listening-2026-12-15-linux --strict` and `listening-2026-12-15-linux-nas --strict` with `s139-a` (one grid; the harness): every report equal to its baseline's apart from timing | 2 runs | 2 |

I3's queries are every excerpt whose number is a multiple of 4 in all 7 conditions (control; a play of 15, 20 or 25 s cut or faded into another recording; 525 queries) and the 146 queries in which session 136's run of the panel (0781) found a second-grid addition (100 more). With the option on, the start build ran 4 jobs throughout and `s139-a` 8 jobs on the three faded conditions (271 queries; the clock raised the session's threads at 00:15); off, both ran 8. The panel's absent arm is not left out of the index here (the product indexes the whole store); that is irrelevant to an identity check. With the option, 196 of the 625 start-build reports differ from the same build's without it beyond the setting line (224 more confident plays, net), so the merge of the two grids acts on about a third of the queries checked.

**Conclusion.** On the inputs checked, sharing the first pass between the grids leaves the reports, tracklists and tables unchanged, with the option and without it; the shared pass computes the same lines on each grid as that grid's separate search (the unit tests `both_grids_searched_together_*` check this on synthetic audio at several block sizes). Limits: 3 seen development mixes and 625 seen generated queries; identity on these does not prove identity on every input, which rests on the argument in the code review (brief 139) and the tests.
