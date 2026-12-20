# When does moving the windows help?

Gunfinger usually requires 240 matching hits spread over at least three 10-second windows. A short play can supply the hits yet fall almost entirely inside two windows. The optional shifted decision checks the same hits again with the boundaries moved by 5 seconds. Either grid can pass on its own.

On generated plays, that second decision recovered 469 of the 476 default misses recovered by searching again. That explains much of the gain for this identifier. Deciding when to use it depends on what happens to other recordings, especially versions that share passages.

<!-- src: 0790, 0794, adr-0028 -->

## How many opportunities are there in real mixes?

A gain on 15-second plays matters little in a set where every record plays for minutes. Conversely, a long blend may leave only a few seconds of one track clear enough to identify. On two real public mixes the pair-hash engine found 31 of 33 tracklist positions and reported no span shorter than 30 seconds. A missed play has no reported span, and detected boundaries can differ from audible ones.

Mark both decks by ear before searching, including quiet entries, exits and uncertain boundaries. Sample ordinary stretches as well as suspected short plays. Compare the default and shifted decisions on the same passages, reporting added correct names and added wrong names per hour. If few short plays are audible, that frequency is itself an important result.

<!-- src: 0870, 0871, 0872, 0874 -->

## Does a shared passage make the wrong version easier to name?

A short passage may be identical in an original and a remix. On previously used material, two relaxed rules named related versions on two 10-second cuts that neither the default nor a second search got wrong at any tested offset. The shifted decision also added wrong names at some offsets, on passages where the default already made mistakes at other offsets.

We tried random passages from 1,400 new recordings with relatives identified by name. A rule named a version on only 6 recordings. Each planned comparison required additions on at least 5 recordings by the two rules together. None qualified. A matching title gives little assurance that a randomly chosen passage contains shared audio.

A stronger test would locate shared passages independently of the identifier, then vary where each falls within a window. Keep the thresholds fixed and test both with and without the played recording in the index. Count a substitute separately from an extra version named alongside the right one. Report the number of families responsible so that repeated offsets of one cut cannot look like independent examples.

<!-- src: 0905, 0940, 0941, 0942 -->

## Would a higher hit count make two windows enough?

Adding a two-window alternative at 380 hits to the shifted decision found 3,124 of 4,000 generated plays, up from 2,897. We tried those thresholds on material we already knew. The strongest wrong file on the problematic cuts had 360 hits, and 380 was the next threshold sampled. A later check showed that the combined rule met the error criteria on both development panels even at 361 hits.

The cost is clearest on the shortest plays. Out of 1,400 plays of 10 seconds, two windows at 240 hits found 1,134. The combined rule at 380 found only 252. A new test needs both unseen shared passages and new short plays, with a threshold chosen before either search. Gunfinger offers only the shifted decision as an option for short plays.

<!-- src: 0961, 0962, adr-0028 -->

## Which apparent mistakes are different recordings?

A file with an unfamiliar name may contain a second copy of the right recording. A title shared by two files may conceal different edits. The reported counts use frozen labels that include earlier listening judgements. Subsequent listening decisions have not been applied to those scores. The remaining uncertainty is how often the unresolved pairs are copies, related versions, tracks sharing only a sample or unrelated recordings.

For each query and identifier we took the strongest candidate classed as wrong, even if it fell below the acceptance threshold. We grouped unresolved pairs across both identifiers, keeping each pair's highest strength relative to its identifier's threshold. Only pairs reaching at least a quarter of that threshold were eligible for random selection.

The 58 blind listening questions include deliberately chosen cases too. To estimate proportions among eligible pairs, separate the deliberate cases, account for sampling probabilities and report pairs that could not be aligned or judged. Then rescore both identifiers with the same labels. Estimating proportions across all unresolved matches would require a wider sample.

<!-- src: 0801, 0804 -->

## Would the rules still compare the same way in another collection?

Two rules named a related version on 108 of 419 calibration queries each. Two families supplied 199 queries. On 3,000 new recordings left out of the index, the overlapping rule added a file on 3 recordings and the second search on 2. That difference rests on three discordant cases. The shifted decision added none, with a one-sided 95% upper bound of 0.10% for this test.

A prospective comparison would set separate limits on related and other errors, choose thresholds on development families and measure the actual rates on new families. Vary the balance of speed changes, blends, skips and loops. In a retrospective engine comparison, removing the break conditions changed which engine led on 30-second excerpts. Real mixes and generated plays should be reported separately. Mixotic and UnmixDB share recordings, so the split must keep related material together across datasets.

<!-- src: 0761, 0792, 0921, 0801, 0802, 0803, lit -->

## How much of the evidence can readers check?

The [public recipe](/material/unmixdb-window-test/) rebuilds 702 plays from UnmixDB. The [manifest and digests](/material/#bundle) let readers compare their local files. The site withholds the three evidence files. The public test can demonstrate the placement effect, but it contains few opportunities for related-version errors.

Replaying the private decisions needs hit times. Even without file names, repeated renders of the same recording produce similar timing patterns. Whether someone with a recording could recognise it from those patterns remains untested. Before releasing private evidence, compare how much timing detail replay needs with how much could identify a recording. Coarsening the times can move hits across the very boundaries being studied. Private release remains undecided.

<!-- src: 0851, 0854, 0931, 0933, 0934 -->
