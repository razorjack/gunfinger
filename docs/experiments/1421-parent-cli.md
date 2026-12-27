# 1421. The unchanged CLI agrees with itself

[1420](1420-shared-identification.md), registered at `5a61b7ff`.
Ran the [1410 recipe](../research/cli-parity/README.md) with the
Linux parent as both executables in two fresh directories. Both runs
passed all 19 command pairs and 15 saved report checks on each side.
Both replays and all 13 checker tests passed. Four generated queries,
four library sources in six files and one unrelated source.

This checks the harness and the unchanged command under the current
build. The observer still calls the parent core. Compare the candidate
with the same executable and generator, and check its actual gap search
and pre-grouping order separately. [Commands](../session-220-checklist.md).
