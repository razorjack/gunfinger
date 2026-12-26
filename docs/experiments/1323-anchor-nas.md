# 1323. The same seven wrong answers stop both NAS runs

[1321](1321-anchor-correction.md), registration `ca9ee931`,
[commands](../session-210-checklist.md). Both builds loaded the
saved index and searched the same 720 queries from 80 files in
79 clusters with 40,563 files indexed. Both recalled 60/60 at each
speed. The candidate kept all 1,356 confident cluster matches and
seven wrong answers, no same-title credits, no new or lost confident
file, detection or recall. Compare with both 1320 and the frozen sweep.

The errors were on one held-out source and file pair, one detection
in three windows at each speed from −8 through +3% in [1324](1324-anchor-speeds.md).
Hits in that order were 257, 282, 278, 276, 280, 268 and 280.
Only the +1% error changed, in estimated speed from +5.505771%
to +5.505905%. Both sweeps fail. No NAS scans, calibration or strict
comparison. The two-scale comparison is incomplete under decision 5.

Evidence changed on 44 queries (35 source clusters), seven held out.
Of 51 changed confident detections on 31 queries and 40 files, 44
changed only estimated speed and seven also changed hits (five down
one, two up by at most three). The largest absolute speed change was
0.001031 percentage points. No confident window count changed.
Only mean error changed in the speed summaries.

Below confidence, 27 detections appeared on 12 queries (27 files,
six to eight hits) and 33 disappeared on 13 queries (33 files,
six to 15 hits). Nine additions and ten losses were on omissions.
Another 20 detections on eight queries (20 files) changed, seven
on omissions. None exceeded nine hits. Nineteen changed estimated
speed (up to 1.029 percentage points), 12 changed hits (−3 to +2).
Two switched fit status and window count. Six hits in two windows
became six in one after fitting. Seven fitted hits in two became
nine unfitted in three. No changed weak detection matched its source.
Retained detections changed order on seven queries. Total detections
fell from 32,879 to 32,873. See the ordered difference ledger in S.

Retain only the tested patch outside Git. Resolve decision 5 before
seeking a complete comparison. The evidence cannot establish safety
on the missing scans or justify a threshold change.
