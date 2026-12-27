# 1401. Identical grouped plays on a generated signal

[1400](1400-library-client.md), registered at `0a3ed749` before search.
Ran the [recipe](../research/libgunfinger-probe/README.md) on Linux.
One source twice, one planted excerpt and one unrelated query. Four
direct sample arrays matched the decoder bit for bit (two files and
two queries). Zero failures in ten client vs CLI pairs. All five
positive pairs gave one confident play, one segment and both paths.
All five negative pairs gave no plays. The largest absolute difference
between interfaces was zero on both clocks and speed. All hits, windows,
confidence values and playback labels agreed.

| Search | Playback found | Mix seconds | File seconds | Hits |
|---|---|---|---|---:|
| Fitted both, turntable or gaps | turntable | 18.029625–65.788125 | 0.030043–47.788283 | 3,449 |
| Fitted key lock | key locked | 17.996625–65.788125 | 0–47.788291 | 3,464 |
| Single pass both | turntable | 18.029500–65.851500 | 0.029480–47.851515 | 4,452 |

Times rounded to six places. Each play had six windows and speed
1.0000010112371513. Single pass ended 0.063375 s later than fitted
both and counted 1,003 more hits. Index skipping, links, recount and
grading change together. This does not isolate a cause. Each combined
ladder made 82 progress calls and each other option 41 per query.
The gap search reports only turntable progress.
The fresh repeat also passed all ten pairs. Client rows matched byte
for byte. This repeats the same inputs.

The dispatch wording in 1400 is too strong. Only five pairs contain
plays. Among the client observations, callback count alone separates
both from turntable. Neither plays nor counts distinguish gaps from
turntable. The CLI settings identify gap mode and the code calls the
gap function, but a client substituting turntable could pass both gap
pairs. No evidence here of a key-locked recovery in a gap.
No comparison of hidden weak detections, gap intervals, annotations,
tag or tracklist policy, changed libraries, cancellation or accuracy on
music. Both clients use the same matcher. These checks cover wiring.
