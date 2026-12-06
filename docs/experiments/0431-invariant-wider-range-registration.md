# 0431: a search over 0.80-1.30 for the invariant engine, registered

**Question** (brief 100, steps 2 and 3). The invariant engine looks each hash up once whatever the speed, but fits lines only at the ladder's 41 speeds (0.92-1.08). If its search fits lines over a wider range, does it find plays past 8% without losing anything inside, without raising the null, and at what cost beside the ladder's?
**The option** (commit of step 2; brief D3, D4, D6). `invariant::SpeedRange::Wider(SpeedGrid)`, off by default: the ladder's grid of speeds, 0.4 percentage points apart, over a range (its speeds within 0.92-1.08 the ladder's bit for bit); per asset and window, only the slopes that 3 hits or more admit through their own time factor (the triplet's span in the reference over that in the query, Six & Leman 2014 §2.6) are tried, which gives exactly the lines of trying every slope of the grid. Acceptance, tolerances and chains unchanged. In the harness, `--invariant-speeds SLOWEST..FASTEST`; `sweep --speeds wide|wide-key-lock`. The papers state no search range (2014 evaluates ±16% and reports a severe drop past 8%; 2021's figure 2 spans 84-116%).
**Registered** (full text: `docs/brief-100.md`, "The registration", committed before any scored run). One range, **0.80..1.30** (126 speeds), from 0430's reach (0.18 or more of the native hits at both ends). Version 1 under 50 hits in 3 windows; quota 40 under 100 at 262 tracks and on UnmixDB, 128 at NAS scale.

| Bar | Data | Holds when |
|---|---|---|
| R1a, R1b inside | 262: seeds 2026-2029, 2026 half-bin and key lock; NAS: 2031, 2035 | every right answer kept; no new confident detection of another recording |
| R2 N1-N3 null | NAS 2031, 2035, session 96's classes | no confident class (iii); strongest class (iii) at most 1.10 times; per-query difference median at most 1, 99th percentile at most 10 hits |
| R3 O1 outside | fresh seed 2037, -20 to +30% (8 speeds), turntable and key lock, 262 and NAS | no wrong answer (NAS: no confident class iii, every other confident detection named) |
| R3 O2, O3 | the same | at least 240 of 480 indexed right per playback; at 0.90 and 1.10 at least 54 of 60 |
| R4 C1 cost | NAS `invariant-nas cost`, A B B A | search time per query at most 1.5 times without; the ladder measured at 262 (`--extra-rungs 55`) and computed for 0.80-1.30 |
| R5 U1, U2 | UnmixDB's open half (seen) | within 8% no play lost; no confident wrong entry |

The option meets its registration for a profile when every bar holds; it then stays opt-in. If it fails for both profiles it leaves the tree.
**Rests on** 0430's 24 recordings for the choice of range; the runs rest on the panels' recordings (each experiment states its count).
