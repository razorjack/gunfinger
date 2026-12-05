# 0341: one command for the invariant engine's protocol, checked on version 0

**Question** (brief 93, step 1). Does `scripts/invariant-protocol.sh` run session 91's whole 262-track protocol for a named profile in one scratch directory, derive the rule from the calibration set by experiment 0304's procedure without judgment, and reproduce session 91's numbers for version 0?
**Method.** Build `work/bin/s93-a` (commit `d6db928`), FFmpeg 9.0.2. `scripts/invariant-protocol.sh v0 work/s93/p-v0 work/bin/s93-a 12`, then `scripts/analysis/invariant_protocol.py work/s93/p-v0`. The script: the calibration set under the registered rule in `p-v0/cal` (Stakka's leave-outs 3 and 11 at seed 2026, the Stakka scan, sweep seed 2026) and `calibrate --engine invariant`; the rule (twice the strongest false candidate rounded up to a multiple of 5, or the geometric mean if that reaches the weakest identifying detection; the possible tier 5 hits below, brief 93 D5); then under that rule (`--invariant-rule`) the calibration runs again, sweep seeds 2027-2029, the half-bin speeds, key lock, `robust`, generated mixes of seed 2026 and their seconds, the scans of `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, and both shared panels' development halves (each indexes the played file and leaves it out). It records the profile, the build's digest and the rule, refuses another in the same directory, and skips steps whose log ends in "exit 0". The ladder's column reads session 91's reports (`work/s91/w`, and the regress directory for its sweep of seed 2026 and scans). The panels rest on **at least 224 distinct recordings** (0321) and the shared panels' 22 recordings in 9 families.

| | Session 91 (0304-0309, 0320) | `p-v0`, this command | Ladder |
|---|--:|--:|--:|
| Rule derived from the calibration set | 40 hits in 3 windows (possible 35) | 40, 35 (weakest identifying 47, strongest false 20) | 240 |
| Confident right answers, panels with exact truth | 4,950 | 4,950 | 5,170 |
| Confident wrong answers on them | 0 | 0 | 0 |
| Shared-panel queries naming a related version, played file left out | 149 of 419 | 149 of 419 | 105 of 419 |
| `robust`: high-pass 1 kHz; broadcast | 21; 31 | 21; 31 | 80; 66 |
| Mixes: plays confident; seconds labelled right | 133; 87.4% | 133; 87.4% | 146; 95.4% |

- **Identical reports.** Every report of the panels (sweeps 2027-2029, half-bin, key lock, `robust`, mixes, the two scans, both shared panels) equals session 91's apart from timings (`work/s93/same_reports.py`). The calibration reports differ from session 91's only in the rule's text and the flags it sets, because session 91 ran them under the provisional rule (12 hits) before registering 40.
- **Time** on a machine shared with session 92 and six other protocol runs, 12 threads: 74 minutes; the shared panels 32 minutes of it (panel 1 23:31), `robust` 16:05, each sweep seed 3-3.5 minutes. Not a measurement.
- **The table** names the profile, the rule and the build, and puts version 0's protocol (`work/s93/p-v0`) and the ladder beside it. Its three headline figures are the step 4 measures of brief 93.
- **A slip.** The script was edited while `sh` read it (brief 93, D8): the run stopped after its fourth step and was started again; the finished steps were skipped and nothing was measured twice.

**Conclusion.** One command now runs the protocol for a profile, derives its rule by 0304's procedure and writes the table; on version 0 it reproduces session 91's numbers exactly (4,950 confident right, none wrong, 149 of 419 related versions). Limits: the possible tier is set mechanically, not by 0304's judgment of documented relations; the ladder's column is session 91's reports, valid while the ladder does not change; `shared-mixes` is not in the protocol (as in session 91).
