# 1320. The starting comparison for first-pass assignment

[Scope](../brief-210.md), [commands](../session-210-checklist.md).
Before editing, build the assigned parent on Linux with Cargo locked
and offline. The harness SHA-256 is
`1efb9d6b1b51525b1b1bb7e047898b4b96ad4515b24a8a0945ddb50960f0fbdf`.
Compare with the two frozen Linux baselines of 0971. The harness that
saved them has digest `f23ac571…`. Verified the small and NAS stores,
265 records at `526a3b978eb3e411` and 40,666 at `0bd3f0c23fabc698`.

Both seed 2026 sweeps matched the frozen JSON exactly. Each indexed
60 of 80 source files in the draw, omitted 48 clusters and searched
720 queries across nine speeds. All 60 recalled at every speed,
no same-title credit. Index sizes 212 and 40,563 files. Small passed.
NAS failed with seven wrong answers on one held-out source and file
pair. Stop there under decision 5. No NAS scans or strict comparison.

Small, in protocol order. Times in seconds are indicative.
The two leave-outs excluded four and 18 files. No omitted slot earned
credit. No cluster or same-title credits and no wrong identifications.

| Scan | Identified | Confident detections | All detections | Wall s |
|---|---:|---:|---:|---:|
| First | 11/11 | 19 | 92 | 8.33 |
| Omit three | 8/11 | 15 | 100 | 8.42 |
| Omit all | 0/11 | 0 | 83 | 8.11 |
| Second | 7/7 | 10 | 77 | 6.27 |
| Third | 9/9 | 9 | 64 | 8.98 |

Calibration found 690 hits at the weakest identification and 100 at
the strongest false candidate. None of 406 false candidates passed.
`regress listening-2026-12-15-linux --no-rerun --strict` exited 0.
All six reports equal apart from wall time. Compare the candidate
with both this start and the frozen reports, subject to each sweep.
