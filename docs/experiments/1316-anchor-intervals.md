# 1316. Event times can move by more than a second

[1310](1310-anchor-windows.md), [checks](../session-209-checklist.md).
The predictions held on [1080](1080-mixing-conditions.md). Across
5,616 plays from 117 targets, shifted credited 3,062 and default
2,402 under either assignment. Each reached 115 targets. Every credit
was clean. Exact-file IoU ≥ .30 and positive overlap agreed. Zero
correct or clean gains or losses, wrong pairs, extra events, co-reports
or substitutions. Every matched omission stayed blank. The same
5 s delay changed names on 128 of 2,808 pairs under shifted (71 targets,
62 gains and 66 losses) and 690 under default (110 targets, 296 gains
and 394 losses). Direct assignment neither created nor resolved a
disagreement in file sets or source credit between placements. We
did not compare how the delay affected event endpoints.

**Descriptive audit.** Compare exact credited event endpoints. Rebuild
passing spans independently from the raw deviations. Take the larger
absolute endpoint change. Of 59 shifted changes (18 targets) and 51
default (16 targets), the median in each was below 1e-12 s. Six and
three exceeded 1 ms, four and three exceeded 100 ms. Maximum 1.8615 s
under each command. These are grouped grid spans under the study's
event definition. No event was added or lost.

All three large default changes were on one target. In each, two pairs
at speed 1.028 moved three postings for that file from window 2 to 1.
The winning raw line in window 2 at 1.028 fell from 213 to 211 hits.
The 1.032 line kept 212 or 213 hits and overtook the 1.028 line,
which had won on count or stable order. The surrounding winners
stayed at 1.028. The fitted
speed rose from 1.028 to between 1.0298 and 1.0306. Within each
comparison the refinement slice stayed fixed. All three kept at
least 337 first-grid hits in three windows. A first-pass assignment
change can alter a near tie, the fit and the recount without changing
the name. No inference about the more accurate interval.
