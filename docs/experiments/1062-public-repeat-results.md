# 1062. One command reproduces the public window results

[1060](1060-public-repeat.md) with [1061](1061-public-zip-names.md).
At `1ac54319`, with the three local ZIPs, cached host dependencies
and `CARGO_NET_OFFLINE=true`, run from the root

```sh
python3 -I scripts/analysis/reproduce_public.py --archives-dir "$S/input" --out "$S/repeat" --jobs 4
```

Exit 0. Fresh locked release build on x86-64 Linux, Rust 1.99.1,
Python 3.15.3 and FFmpeg 9.0.3. All three archives, 843 audio digests
and design matched. 117 targets, six renders each, 24 surroundings.
The six indexes held 117, 93, 93, 94, 94 and 94 files. Present 702,
omitted 144 + 144 + 138 + 138 + 138. No first-grid report differences
or discrepancies on 1,390 native replays. No false events, other names
or omitted names. Omitted maxima 27 and 32. The score file matches
[1021's digest](../research/2026-12-21-public-reproduction.md).

Both scores gave 463 L, 559 L+S, 563 L2r and 647 V3 out of 702.
Over 117 targets L+S minus L was +13.68 points [11.11, 16.24],
L+S minus V3 −12.54 [−14.39, −10.54]. Of 239 misses, 165 passed
somewhere on in-label hits, 0.690 [0.589, 0.796] over the 97 targets
with misses. Both methods recovered 94, second only 2, recount only 6,
neither 137. Of 96 second-search rescues, 94 survived the recount
[94.7%, 100%] resampling those 97 targets. On the same fit, 94 passed
in-label [94.7%, 100%] and 48 under strict retention [39.6%, 60.2%]
resampling all 117. These are 95% intervals. Strict majority unresolved.

Repeatability on one decoder, speed and seed. No new sample, real
mixes, transfer on original mixes or public kit export.
