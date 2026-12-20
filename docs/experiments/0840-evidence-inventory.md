# 0840: where the evidence behind the two publishable findings is saved, and what can be regenerated

**Question** (brief 143, step 1). For the experiments behind the two findings (short plays lost to window placement: 0703-0705, 0710-0713, 0760-0763; engines compared at an equal rate of related versions named: 0740-0743, 0800-0805), which saved files under `work/` hold the per-query evidence, in which shape, which published numbers each can regenerate, and where the evidence is gone or was never saved? Nothing was searched; the files were listed and read by `scripts/analysis/evidence_bundle.py export`, which reuses the checked loaders of `grid_cost.py` and `risk_curves.py`.

| Experiments | Saved per-query evidence (`work/`) | Shape | In the bundle (0841) |
|---|---|---|---|
| 0711-0712, 0761-0762 on 0712's arms | `s129/panel/reports/` (ladder, R), `s129/panel/lines/ladder-grid.jsonl` (both ladder grids with spans), `chains/r.jsonl`, `lines/r.jsonl` (R's second grid), panel file | report JSON per run; one JSON line per render | yes: 2,100 queries, 4 configurations; 0712's table, 0761's table and rules, 0762's error pairs checked |
| 0740, 0760 (the cost on 419 shared queries) | `s91/w/reports/library-other/`, `s105/` reports and chains, `s134/w/reports/`, `s134/lines/` | report per panel; lines per query | yes: both engines, both grids, roles; 0760's matched rules checked |
| 0742, 0762 (session 132's stranger arms) | the panel reports of s109, s119, s124, s127 (90 s) and s109's chains | report per run | yes (as risk material); 0742's table checked |
| 0800-0803 | the six NAS panels of 0800 (s109, s119, s124, s127, s129, s135), s109 and s135 chains | report per run | yes: 22,330 queries; 0802's table, own rules and 0803's curve rows checked |
| 0790 (session 137, seen) | `s137/seen/evidence.jsonl`: both ladder grids, timed hits of every candidate with 40 hits or more | one JSON line per render | yes: 2,100 queries, 4,525 timed candidates; used by 0842 |
| 0792 (session 137, the cost) | `s137/lines/evidence-shared-material{,-2}-seed-2026-development.jsonl`: the 419 shared queries at 262 tracks, both grids, timed hits | one JSON line per query | yes, as run `s137-shared`; used by 0842 |
| 0703 | `s128/grid/reports/grid-seed-228{0,1,2}.json`, `grid/chains`, `grid/lines` | grid report per seed (10 offsets per play) | saved, not exported tonight |
| 0704 | `s128/mixes/reports/mixes-seed-2283.json`, chains, lines, `mixes/seed-2283/*.truth.json` | generated mixes with truth | saved, not exported (fits version 1 as `mix` and `play` rows) |
| 0705 | session 97's UnmixDB reports, `s128/unmixdb-r.json` and chains | public mixes | saved, not exported (public names allowed; fits version 1) |
| 0710 | `s129/pilot/` | as 0712 | saved, not exported (a seen pilot) |
| 0713, 0762's pieces, 0741's pieces | `s129/dev/`, `s134/pieces/`, `s130/` | real development mixes, tracklists | saved, not exported: tracklists name the tracks, so a release needs their lines mapped to opaque identifiers first |
| 0741's answer tables | s119 (rescored from counted windows), s127, pieces, `robust/seed-2026` | as above | s119 and s127 present arms are in the bundle; 0741's table is not checked tonight |

**Gone or never saved** (the bundle says so in `floors` and in null fields; a number resting on these cannot be regenerated from it):
- The ladder's hits per window were never saved before session 137 (0740, D2): a per-window rule for the ladder can be scored only on session 137's evidence.
- The ladder's detections in the NAS panel reports hold no span (first and last hit); only session 129's grid lines and session 137's evidence do, so B(15) and other span rules can be scored only on 0712's panel.
- Each brief play's onset in its query (the phase drawn under one window) is not in any report; the harness can regenerate it from the seed, the bundle cannot (`play_onset_seconds` is null). A request to the harness: write it per render.
- Candidates below each search's own floor (the ladder 3 hits, R 6 raw hits, R's second grid 40 raw hits) were never saved; the ladder's NAS candidates of 3-19 hits are saved but left out of the bundle (export floor 20 hits, below every published rule; `check` refuses a rule under it).
- The renders and audio were deleted after each session, and the private audio, peaks and hashes are never released; a reader cannot re-search, so missed candidates, the extraction and the labels by ear cannot be verified from the bundle.
- 0802's bootstrap intervals resample families in the sorted order of their private keys; opaque identifiers sort otherwise, so the same seed gives other draws. Point values are regenerated at the precision the experiment files print; intervals are recomputable by the same method, not draw for draw.
- The classes (a)-(d2) were computed at export from the frozen snapshot and the private names; the bundle carries them but a reader cannot re-derive them, and the name rule of (d1) cannot be audited without names.

**Limits.** Inventory of files on the Linux machine on 2026-12-20. Session 137's timed evidence of the 419 shared queries (`s137/lines/evidence-shared-*.jsonl`, 0792) is in the bundle as run `s137-shared`; its fresh panel was not searched yet at export and is not.
