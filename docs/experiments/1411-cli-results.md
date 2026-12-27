# 1411. A key-locked recovery that turntable misses

[1410](1410-cli-parity.md), registered at `8d7c2571`. Ran the
[recipe](../research/cli-parity/README.md) twice on Linux, using
the same release CLI on both sides. Four queries, four generated
library sources in six files, one unrelated source. All 19 command
pairs and 15 report checks per side passed in each run. Within pairs,
complete saved reports and stdout were byte-identical. Exit codes,
replacement decisions and stderr apart from wall durations matched.

| Middle passage | Cover included | Cover excluded |
|---|---|---|
| Gaps | Cover only, 0 stretches | Source only, 1 stretch of 72.4 s |
| Combined | Both files | Source only, 1,597 hits |
| Turntable | Untested | Neither |
| Key lock | Untested | Source only, 1,597 hits |

Gap recovery had 1,598 hits in five windows at 1.051967, recording
45.978–87.800 s, file 7.980–51.974 s. The CLI reports only search
count and total. On direct PCM the core returned 27.588953125 to
100.027046875 s relative to the 3 s excerpt, matching turntable
boundaries with 10 s padding. The callback saw samples `220712..800216`.
With coverage both were empty. The constructed core join retained 317
confident hits over 426 possible and returned 510, 317, 317 in stable
hit order. Hits alone retained 426 instead. Only code inspection
establishes which join the CLI invokes.

Both copies and conflicting titles survived grouping of the repeat.
Single pass changed combined middle hits from 1,597 to 1,607.
Shifted changed possible to confident at 653 hits in three windows
instead of two. Masking found 1,097 confident hits under the loud
source, up from 91 possible. The negative returned no plays.
Cold, warm, skip, stale stamp, invalidations and both failures passed.
The [replay](../session-219-checklist.md#comparison) rejected three
altered captures. This tests the parent alone. Compare the candidate
directly, test its ranges and join before grouping and run full
regression before adopting the extraction under [ADR 0031](../adr/0031-embedding-gunfinger.md).
