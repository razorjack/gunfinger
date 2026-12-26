# 1293. A frame inside the copy can supply the earlier window

[1290](1290-splice-evidence.md), [commands](../session-207-checklist.md).
Previously confident B/C calls per 576 partial placements, 288 cue
pairs and 24 reused families. Counts agree across selections. All
had the copy last. Count query-file pairs separately from affected
reports. Each lost call had one crossing anchor frame contributing
to the first line. No call lost only the hit minimum.

| Rule | Phase | A | Files | Reports | Cue pairs | Families | Windows lost only | Both | Still pass |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted | 0 | Either | 43 | 39 | 22 | 6 | 40 | 1 | 2 |
| Default | 0 | Either | 25 | 23 | 13 | 5 | 25 | 0 | 0 |
| Shifted | 64 | In | 39 | 33 | 21 | 6 | 33 | 0 | 6 |
| Shifted | 64 | Out | 42 | 36 | 24 | 6 | 36 | 0 | 6 |
| Default | 64 | In | 26 | 20 | 11 | 5 | 20 | 0 | 6 |
| Default | 64 | Out | 29 | 23 | 14 | 6 | 23 | 0 | 6 |

In each catalogue, 24 shifted and 17 default query-file pairs were
already confident at both phases. None survived at both. Neither
older errors nor A calls reproduced the exact 1221 pattern.

The call missing both went from 240 to 236 hits. The survivors
matched by query and file across arms. All were early. Their fits
had no crossing anchors at all. The first line's anchor and target
frames lay wholly inside the shared interval. Two anchor peaks from
one frame sufficed. Interpolation placed them in the earlier window.

- At zero two B calls on two cues in one family passed the additional
  grid with 3, 223–224 and 32–44 hits (258–271 total). The frame
  started five samples inside the copy at 5 s. Timestamps led the
  splice by about 13–29 samples. Each line used three targets.
- At +64 six C calls on six cues in two families passed the original
  grid with 3–4, 331–440 and 3–69 hits (337–513 total). The frame
  began at the splice at 10 s. Timestamps led it by 14–40 samples.
  Three lines used two targets and three used four.

This describes refinement. Peak selection uses neighbouring frames
and a posting does not identify a reference pair. Frame support alone
cannot identify the samples responsible for a peak.
