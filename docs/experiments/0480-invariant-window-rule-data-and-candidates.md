# 0480: the invariant engine's hits per window, and rules stated on them

**Question** (brief 105, steps 1-2). Can the harness write each invariant detection's hits per window without changing any report, and do the seen panels' reruns give the same detections? Which rules on the windows are scored, and what is each meant to gain?
**Method.** `--chain-windows PATH` (`1bdd51e`, reviewed, brief D3): every invariant search writes one JSON line with its label (the audio searched) and each detection in report order with its chain's lines (window, hits, first and last hit). The core's `invariant::search_traced` returns each detection with its lines; `search_with` drops them, so detections are the same values in the same order with or without the flag. Build `work/bin/s105-a/`. Reruns with the flag (brief D5), each with the panels and rule of its saved report: the 262-track protocol of 0390 and 0411 for version 1 (50) and quota 40 (100) (`work/s105/proto.sh`), and the NAS sweeps of seeds 2026 and 2031-2036 for both profiles with version 1's NAS scans of `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23` (`nas.sh`, `nas-b.sh`). Each rerun report compared with the saved one apart from timings (`work/s96/same.py`, output `work/s105/rerun-identity.txt`). Rests on the protocol's **at least 224 distinct recordings** (the shared panels' 22 in 9 families), the NAS sweeps' 167 distinct recordings over seeds 2026 and 2031-2032, 129 over 2033-2034, 80 and 76 for 2035 and 2036, and the scans' 40 referenced tracks.

| Reruns with the flag | Reports | Equal to the saved ones apart from timings |
|---|--:|--:|
| 262-track protocol, version 1 and quota 40 (sweeps 2026-2029, half-bin, key lock, `robust`, mixes, three scans, Stakka's leave-outs, both shared panels) | 30 | 30 (version 1's mixes after removing a top-level `invariant` field that `5339230` added after session 96's build wrote that report) |
| NAS sweeps 2026, 2031-2036, both profiles; version 1's three NAS scans | 17 | 17 |
| Before the reruns: version 1's sweep 2026 and Stakka scan, without and with the flag, against session 98's identity reports | 4 | 4 |

**The candidates** (brief, "The candidates", committed in `4cb6370` before any was scored). Scaled hits a_i = h_i x 20 / quota per window of the chain, A their sum, P the span from the first to the last aligned hit.

| Candidate | Confident when | Setting | Meant to gain | Could go wrong |
|---|---|---|---|---|
| A58 (baseline) | A >= 58, 3 windows | 58, registered (0451) | | |
| W3 | the third-strongest window's a_i >= w | derived | a lower total at NAS scale, if chance detections in 3 windows have a scrap third window | a right answer with one quiet window is lost |
| T3 | at least 3 windows with a_i >= 5, their sum >= T | derived (floor 5 fixed) | the same, keeping a total | the floor is not derived |
| W2 | the second-strongest window's a_i >= w and P >= 15 s | derived | brief plays, answers on 2 strong windows | NAS chance detections in 2 strong windows (77 hits) set it high |
| U | T3 or W2 | each its own | both | both |

Derivation: 0304's idea on each statistic, pooled over the four configurations' calibration sets (session 102's): twice the strongest class (iii) detection with a statistic above 0, rounded up (a whole scaled hit; 5 for T3); on reaching the weakest identifying value, their geometric mean.

- **Every detection is the saved one**, so stage one (0481) reads the saved runs' evidence with each chain's windows added. The scorer (`scripts/analysis/window_rule.py`, reviewed, brief D4) joins sweeps by the render's label, `robust` by condition, number and speed, mixes, scans and shared panels by their detections, and refuses a line that does not hold the reported hits, windows and speeds; its own-rule counts reproduce session 102's (0450): 5,000 and 5,018 at 262 tracks, 3,803 (3,809 at 50) and 3,778 at NAS scale, 147 and 87 shared-panel queries naming a related version, 59 and 61 confident class (ii).
- `robust`'s wrong detections now have their windows (session 102 counted them as a bound); none is confident under any rule here.

**Conclusion.** The harness writes each invariant detection's hits per window beside the reports with no change to any detection (reports equal apart from timings, and the saved version 1 mixes report apart from its later `invariant` field), and the seen panels of both profiles at both sizes hold the windows now. Four candidates on the windows were fixed before any was scored, each derived by 0304's idea on its own statistic. Limits: the timings in reports made with the flag include writing the lines; the reruns ran on a shared machine.
