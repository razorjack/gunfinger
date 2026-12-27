# 1432. The rebuilt skip list restores new evidence only

Same [1430](1430-id-watcher.md) runs and [commands](../research/id-watcher/README.md)
as [1431](1431-watcher-results.md). Two families, 22 updates.
All 66 normally prepared indexes retained ties crossing the nominal
1% cut. Against the full rebuild, 265–598 skip decisions changed per
old index, 265–454 on hashes present there. For additions alone the
ranges were 64–334 and 38–306. This counts symmetric differences.

For the first family's new loop, 279 of 328 nonempty lists tied at
20 postings. Dropping strictly above that length skipped none. The
full cutoff was three, skipping 334 lists including 306 present on
the addition. The small index gave a possible detection at 373 hits
in two windows, the second family 454 in two. Neither matched the
planted clock. The full and controlled searches returned nothing.

Of 50 added file checks, 36 differed in raw detections between normal
whole searches. Giving the additions the full skip list matched all
50 checks exactly, including all 40 detections, all confident. No
direct test of control parity with weaker detections present. Of 44
old checks, 30 changed in 18 updates, all in speed and source end.
Only one changed hits. Combining those stale results with the
controlled additions preserved confident files but split six of 12
copy groups. Only the four empty loop results agreed exactly.

The fresh second capture and score matched byte for byte. One worker,
478.63 s and 98,964 KiB peak RSS for the probe. No performance claim.
Both captures have SHA-256
`776494bf776a9b13ed63bc31b2a1b31acd35c4fe8e7fb1ef954f252774347a26`.
Both scores have SHA-256
`f326181fbbe0541070ecc2102c8c06ea95b8e2ddfee092feaaee4708318d7c41`.
Keep the rebuild as reference. No claim of incremental equivalence.
