# 1317. No selected chain changes on the heavy blends

[1310](1310-anchor-windows.md), [checks](../session-209-checklist.md).
Each catalogue reuses 240 heavy blends of 60 targets from 1173.
42 queries (18 targets) moved 1,093/12,270,174 emitting anchors,
2,158/24,305,282 pairs. Counts as in [1312](1312-anchor-cues.md).
The last column counts changed queries at raw lines, distinct winners
and legal links. Proposed chains changed on the same counts as links.

| Source | Copy s | Posted anchors | Posted pairs | Entries | Raw/distinct/links |
|---|---:|---:|---:|---:|---:|
| In | None | 521/5589350 | 635/7109069 | 1472/16643807 | 4/3/0 |
| Out | None | 517/5519930 | 625/6925466 | 1638/15466583 | 2/2/0 |
| In | 8 | 500/5412267 | 592/6825920 | 1371/16826180 | 4/3/0 |
| Out | 8 | 531/5782596 | 640/7377075 | 1766/16594062 | 4/3/0 |
| In | 10 | 494/5371324 | 579/6769616 | 1362/17116458 | 6/5/0 |
| Out | 10 | 524/5807996 | 631/7419897 | 1758/16766505 | 6/4/2 |
| In | 12 | 494/5315228 | 578/6685481 | 1376/17128896 | 5/3/0 |
| Out | 12 | 528/5813855 | 635/7437959 | 1729/16886023 | 5/3/1 |
| In | 15 | 492/5252865 | 583/6585789 | 1393/17093816 | 5/3/2 |
| Out | 15 | 540/5838283 | 662/7477379 | 1747/17007715 | 4/3/1 |

In each row moves with postings spanned 15 targets. Each nonzero link
change count spans one target. All proposal differences disappeared
at first suppression. No changed refinement, interval, confident file,
credit, clean answer, wrong pair or event under either command.

With the source, shifted credited four and default two (two targets
each). Clean except with full copies. No partial or unrelated errors.
Full copies reproduce the entire cue. Scoring exact origin counts
four shifted and two default co-reports as errors, and the same numbers
of substitutions on omission. Each wrong pair had one wrong event.
All other omissions stayed blank. The null prediction held. Few true
calls and no errors on partial copies limit the test.
