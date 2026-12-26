# 1340. Assign each first-pass pair by its anchor time

The author approved [1321](1321-anchor-correction.md) after the
[registered comparison](1330-development-regression.md). Adopt its
exact Rust diff, SHA-256
`bcd604604a06daec858366d10a486b9ef4cdcee443172396bf4c3caf6d110456`.
[Checks and commands](../session-212-checklist.md).

[Interpolation](1311-anchor-order.md) can put two peaks from one
frame on opposite sides of a window edge in reverse time order.
The old loop put both in the later window. Visit occupied windows
in order and keep the original point order within each. Rechecking
anchor times needs no extra hit buffer. Target selection, index and
confidence stay fixed. Report matching changes to `lines-chains-v3`.

Replay of the 211 evidence used the same 720 queries per scale
(80 files in 79 clusters) and five development scans per build
and scale. Both original strict comparisons exited 0. Both corrected
comparisons per scale exited 1, with the [small](1332-development-small.md)
and [NAS](1333-development-nas.md) changes already measured.
[Scan differences](1334-development-scans.md) left all 207 confident
detections intact. Only speed changed in 19. No play span changed.

The corrected sweep digests are now valid for a development parent
alongside the original digests. The original reports still determine
credits and errors. The same seven wrong answers on one pair still
fail the NAS sweep. No new searches or evidence of improved accuracy.
