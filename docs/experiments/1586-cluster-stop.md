# 1586. Stop before aligning another file after refusal

[Protocol](1580-search-buffer-budget.md), [review and repeat](../session-236-checklist.md#final-review).
Revised crate diff SHA-256
`35307dd0a5ccdf078a01ff041d41ff886566a77d9cece0c7ce0539b5bd199ec0`.

After candidate-range refusal the previous version returned an empty
selection. It could align and sort another file before the next stop
check. Stop immediately after selecting clusters, before sorting ranges
and periodically while extending and selecting candidates. The new
test gave the first file four hits and the second three. After refusal
the alignment buffer still held the first four.

Repeated the release checks, including all 376 core unit tests. All
six tight calls failed, all retries matched and cancellation still
stopped both calls. On wide with three workers the 1 MiB refusal came
at grouped hits after 12 callbacks. The first run stopped at collected
hits after 16. The schedule can change where the budget runs out.

The fixed parent and revised candidate passed all 19 direct pairs and
15 checks per CLI again. All 17 client cases and both runs of the five
dense cases reproduced the parent captures. The independent pre-group
checks and weak clock rejection also repeated. Same generated material
and exclusions as [1584](1584-buffer-parity.md).

Repeated [1585](1585-buffer-regression.md) with the revised release
build. Both candidate sweeps matched the parent exactly on the same
720 questions per scale. Inspected every speed and error before audit
and scans. NAS failed on the same seven errors. Used decision 5.
Both fresh strict comparisons exited 0. Both frozen comparisons exited
1 with exactly the five small and six NAS differences. All twelve
reports matched the three corrected references except scan wall_seconds.
Calibration and all 207 confident scan detections repeated. Indicative
scan times in protocol order were 9.19, 9.11, 8.86, 6.78 and 9.67 s
on small and 46.51, 46.75, 46.45, 37.04 and 58.06 s on NAS.
