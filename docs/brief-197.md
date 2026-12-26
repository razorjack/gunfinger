# Session 197. Shared length on fixed queries

Branch `s197-shared-length`, local master
`089a6d80e4fc37769d8fb45cced668997378c290`. How often do the same
two unplayed files appear when we restore some of their own samples?
Compare 12 with 18 copied seconds in the same 288 partial 24 s queries
of [1150](experiments/1150-shared-signals.md). Include 15 and 9 copied
seconds to examine window boundaries. Keep both shipping rules fixed.

Use only generated calibration families 192000 through 192023,
the original calibration design, digests, reports and scores, tracked
methods, offline builds and public fixtures. No other draws or data,
product changes, tuning, title decisions, validation or publication.
See [checks](session-197-checklist.md). Can report evidence distinguish
a missing third window from a shortage of hits?

[1200](experiments/1200-shared-length.md) fixes the comparison after
method review. Check files that change under both rules on the same
cue. Distinguish two passing counts on one segment from counts on
different segments.

[1201](experiments/1201-shared-length-results.md) found fewer
co-reports at 12 s with no source losses. Most dropped pairs still had
enough hits on a grid with too few windows. The same duration gave
different results at the two ends of the cue.
