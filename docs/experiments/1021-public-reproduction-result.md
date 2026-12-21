# 1021. The 702 queries and all 40 checks reproduce

[1020](1020-public-reproduction.md), registered at `0d218936`.
[Audit, commands, digests, counts and intervals](../research/2026-12-21-public-reproduction.md).

Run the [recipe](../publication/unmixdb-window-test.md) through scoring
from Zenodo 1422385, development archives 044, 222 and 281. Fresh
`cargo build --release --locked --workspace`, FFmpeg 9.0.3. All 843 audio
digests and the design match. Six searches of generated plays only,
117 target recordings, 24 surrounding excerpts, 702 queries per arm.
No first-grid report or replay differences. Both overlap scores agree.

Of 702 plays, L 240 found 463 and L+S 240 found 559, a gain of
13.68 points [11.11, 16.24]. V3 200 found 647. L+S minus V3 was
−12.54 points [−14.39, −10.54]. Of 239 misses, 165 passed elsewhere
on fixed hits, 0.690 [0.589, 0.796]. No false events or names on
omitted folds. The registered results match at the printed precision.

Run the [kit](../publication/README.md#the-public-half-as-a-kit) with
`export-public` and a new key. The checkout and isolated checker both
passed 40 of 40. The guides now distinguish the script from the four
bundle files. No command failed and no scoring changes were needed.
This confirms repeatability on one decoder build with the same recordings,
speed and seed. It cannot assess real mixes or related-version risk.
