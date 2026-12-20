# 0873: the two public mixes with the private collection indexed around their source tracks

**Question.** Registered in 0870 (step 5): when the index holds the private NAS collection as well as the 37 public files, do the public tracks stay found, does any collection recording get named confidently, and would such a name be a copy or a related version the collection holds?

**Material.** B1 and T10 (0871). Index: the 37 public files plus the collection's 40,666 indexed records, in each engine's store of the collection (ladder `nas-dnb-peaks`; R `work/invariant/peaks-nas`; P2 `work/invariant/peaks-nas-pooled-3-refined`), all only read. `map-library` found no collection record identical to any of the 37 public files. By name, no collection path holds a kept track's artist and title (brief 145, D6), so the kept mixes' tracks are not knowingly in the index; a rip under another name cannot be excluded without reading the kept files, which is barred.

**Method.** Build `s145-a`. The ladder by the harness's `scan --other-peaks-dir` with the index built in memory (`--saved-index off`); R and P2 by `invariant-nas scan` with the rule A40 or T3-36. One NAS slot per run, 6 jobs; no store or saved index written (`work/s145/scripts/nas.sh`, logs `work/s145/logs/nas-*.log`). Scored as registered (`public_mixes.py score`, then `compare`, which pairs the ladder with L-scan, the harness's ladder at the public index, and R and P2 with themselves). Scores and every collection name stay in `work/s145/score/` and `work/s145/private/`.

**Result.**

| | B1 found (public index) | T10 found (public index) | positions lost, gained | collection files named confidently |
|---|---|---|---|---|
| ladder | 14 (14) | 17 (17) | none, none | 0 |
| R | 14 (14) | 17 (17) | none, none | 0 |
| P2 | 14 (14) | 17 (17) | none, none | 0 |

- Every engine names the same positions as at the public index, in the same order, with no out-of-order play and no wrong name. B1 #7 and T10 #16 stay missed. In the stretches where the tracklists put them, every collection detection is weak: 4 ladder detections in B1 (at most 7 hits) and in T10 155 ladder, 2 R and 5 P2 detections (at most 9, 6 and 9 hits).
- No collection recording is named confidently, so there is no copy or related version to list. The strongest collection detection anywhere in the two mixes holds 79 hits in 4 windows for the ladder (T10, 53:44-54:15, against 240), 16 hits in 2 windows for R and 13 in 2 for P2 (against 80 hits in 3 windows, or 72 in 3 windows of at least 10: two windows meet neither). The collection is a drum and bass collection, and by name it holds none of the public tracks' artists (names of five letters or more; brief 145, D6) and no file with a public track's artist and title. So the result says that the engines do not name strangers here; it does not test related versions.
- The public plays keep their evidence: R's and P2's hits and starts are identical to the public-index runs. The ladder's hits change by -15% to +1% per position (median 0) and its first starts by up to 9.4 s, because the hashes it sets aside depend on the index it searches.
- Cost (indicative, shared machine; B1 and T10): the ladder 452 and 444 s of wall time at 4.8 to 4.9 GiB peak memory, of which its reports give 148 and 214 s to the scan; the remaining 304 and 230 s include building the index in memory, not timed separately (session 131's ladder scans of the private development mixes loaded a saved index and took 1.2 to 1.4 min in all); R 4.6 and 5.1 min at 9.7 GiB; P2 4.4 and 4.9 min at 9.4 to 9.5 GiB.

**Limits.** Two mixes of styles the collection does not hold. A result on whether the engines name related versions needs mixes whose tracks have relatives in the collection, as the private development mixes do. The collection's contents are private: the tracked record gives counts only.
