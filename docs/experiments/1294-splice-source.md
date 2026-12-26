# 1294. Two correct names fall below 240 at phase zero

[1290](1290-splice-evidence.md), [commands](../session-207-checklist.md).
A plays continuously at the mapped boundary. Each row covers 576
partial placements of 288 cues in the same 24 synthetic families.
Count A once per report. Clean gains are a subset of gains. Frame
counts cover the whole passing grid on gains, grouped by the number
of distinct crossing frames supplying winning anchors.

| Rule | Phase | Gains | Clean | Frames 0 / 1 / more | Gains lost | Prior A | Prior lost |
|---|---:|---:|---:|---|---:|---:|---:|
| Shifted | 0 | 59 | 45 | 5 / 20 / 34 | 1 | 452 | 1 |
| Default | 0 | 6 | 6 | 0 / 2 / 4 | 1 | 251 | 1 |
| Shifted | 64 | 63 | 63 | 17 / 35 / 11 | 0 | 455 | 2 |
| Default | 64 | 7 | 7 | 1 / 1 / 5 | 0 | 257 | 1 |

**Both zero-loss predictions failed.** At zero shifted gains span
44 cue pairs in 23 families, clean gains 35 in 19. All A calls kept
three windows. A clean gain fell from 24/214/3 hits to 20/214/3,
241 → 237. An earlier success fell from 62/161/18 to 60/161/18,
241 → 239. Both also failed on default. On the seven reports gaining
a wrong name, five gained A and one already had A. All six kept it
with 280–346 hits. The seventh still lacked a confident A.

At +64 the gains span 51 pairs in 21 families. The two prior losses
fell from 242 to 239 on the original grid and 240 to 238 on the
additional grid. The original loss recurred on default. All eight
A calls alongside new errors remained confident. Four gains and one
prior A on shifted at +64 counted replacement entries after exclusion.
No other grid or segment rescued a loss at either phase.

Stop this candidate. The same diagnostic loses correct answers and
[leaves wrong ones](1293-splice-survivors.md) even with known boundaries.
It tests necessity on fixed alignments, without changing audio,
discovery, fitting or suppression. No inference to music or new rule.
