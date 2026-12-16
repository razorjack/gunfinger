# 0650: refined places with pooled steps, and where a refined place comes from

**Question** (brief 123, step 1). How is an event point refined below a step and a bin when each step's energy is the largest of three analyses 21 samples apart (`pooled-3`, 0632), and can one store of refined places serve a profile with whole steps and bins?
**Change.** Session 115's refinement (`3c66ca3`: `Refinement::Parabola`, the parabola through the logarithms of the 3 x 3 sums at the point and its neighbours, offsets within 31/64 kept to 1/64; the refined hash fields) on session 121's branch beside `Upper::PooledSteps` (brief D1). Under pooled steps the picker, the 3 x 3 move, the level and both parabolas read one array, the pooled energies, so no offset comes from another analysis than the stored level (confirmed by review 1, brief D5). The pair's identifier: `events-v0 ... q=brown/36 upper=pooled-3 tile=11x12 floor=-60 blur=3x3 refine=parabola`. New and opt-in: `--invariant-refined-records` (`front_end::records_id`).

**The time question** (a probe, not committed: `work/s123/probe/time-probe.diff` and `.txt`). Hann bursts at 20 places across a step and five bins, 300, 60 and 30 ms long, on the test profile of `events.rs`; error of the strongest point's time in steps:

| Burst | whole places | parabola, one analysis | parabola, pooled-3 |
|---|--:|--:|--:|
| 300 ms: RMS (worst) | 0.289 (0.500) | 0.013 (0.019) | 0.013 (0.019) |
| 60 ms | 0.289 (0.500) | 0.014 (0.022) | 0.014 (0.022) |
| 30 ms | 0.289 (0.500) | 0.021 (0.050) | 0.014 (0.025) |

The plain parabola on pooled values places a burst as well as on one analysis, and better for the shortest. The winner's offset (which of the three analyses gave the maximum) can only say -1/3, 0 or +1/3 of a step: about 0.096 step RMS for an evenly spread place, seven times the parabola's error. It was not coded. The bins' mean error: 0.016, 0.022 and 0.070 bin with one analysis, 0.016, 0.022 and 0.082 under pooled-3.

**The format, by construction.** A refined point is the whole point of the same profile (the same tile maximum and 3 x 3 move, the same level, the same order by whole place, `events::by_whole_place`) moved by at most 31/64 of a step and a bin, and the engine reads each stored place as its rounded step and bin (`hash::EventPoint::from`); only a refined profile's hash reads the offsets. So a profile with whole places forms the same triplets, postings and fingerprints from its refined twin's records as from its own. The records' identifier was the only thing between them. Core test `a_profile_with_whole_places_hashes_its_refined_twins_points_as_its_own` (40 s synthetic track, the tests' `SMALL` profile, version 0 with 216 bins from 440 Hz, Q 72 and a tile of 9 steps, with one analysis and pooled-3): rounded refined points equal the whole points in place, level and order; reference triplets and query fingerprints equal; more than half the refined points lie off the grid in both coordinates. On the 262-track library: 0653.

**Conclusion.** The pair is the refinement applied unchanged to pooled energies; its time placement needs no knowledge of the winning analysis. A store of refined places carries the whole store inside it, so one store of the NAS collection can serve the pair and pooled-3 alone (`--invariant-refined-records`). Limits: the probe uses isolated synthetic bursts, not music.
