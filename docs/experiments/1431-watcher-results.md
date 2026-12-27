# 1431. Gaps omit twelve discoveries

[1430](1430-id-watcher.md), [commands](../research/id-watcher/README.md).
Two new noise families, 18 mixes, 22 updates. The old search identified
30 of 32 planted old files. Rebuilding and searching whole mixes kept
all 30, added 26 of 30 planted additions and named an unplayed version
in eight updates on six mixes. Both loop cases in both families failed
to identify the repeated source. No timing errors or unrelated names.

Changing the index alone lost and gained no confident added file at
any extent. Restricting either index to the old gaps lost 12 correct
additions on 12 mixes and added no correct or wrong file. Padding
recovered none. Six misses had no qualifying gap at all. The other
six were copies of previously identified files. All eight wrong
names remained. All eight checks on actual coverage, short duration
and edge placement passed.

The first capture and verifier exited 0. Both normal paths agreed on
all 138 calls, including copy order. The independent recount expanded
the groups to recover every possible and confident segment. With
one worker the 298 searches took 452.26 s including construction,
observations and JSON output. Peak RSS 99,188 KiB. No speed claim.
Check repeatability and the skip control separately.

For the registered design, occurrence credit requires alignment to
both clocks. Of 34 planted added-file occurrences, the whole search
found 30, of which 22 had all four endpoints within 1 s. Unpadded
gaps found 18, with 14 complete. Padded gaps found 18, with 16
complete on additions alone. All 12 lost file discoveries were also
lost occurrences. The second plant in each split mix and its copy
count separately for occurrences and once per file for discovery.
