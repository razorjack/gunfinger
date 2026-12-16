# 0572: refined event points on new recordings, the primary comparison under the union

**Question** (brief 115, step 2; registered in 0571). On 500 recordings no panel had used, does `refined+query-dense+quota-40` beat the base `query-dense+quota-40` under the union "A58 or T3-44" by the registered bars?
**Method.** `work/s115/panel.sh`, build `work/bin/s115-b/` (the code of `3c66ca3`): renders 03:03-03:43, then the base (03:43-05:03) and the candidate (03:43-04:35) side by side, each once, `--chain-windows`, `--invariant-rule 128,123`, every log `exit 0`; both index audits equal (344 files left out). S1: `work/s115/shared.sh` (03:03-03:55). Scored by `scripts/analysis/refined_panel.py score --registered` (`work/s115/score-primary.json`, `.txt`) and `shared` (`work/s115/s1.json`). Rests on **200 present and 300 absent recordings in 500 clusters**; S1 on the shared panels' 22 recordings in nine families (seen).

| Bar (under U) | Value | Bar | Holds |
|---|--:|---|:-:|
| P1, present damaged: net; clusters up/down; sign test | +97 (2,270 against 2,173 of 3,600; 123 gains, 26 losses); 84/14; p = 1e-13 (nominal) | net >= 36, p <= 0.05 | yes |
| P2, present clean | 400 against 400 | candidate >= base | yes |
| A1, new confident group (d) query-file pairs, both arms | **8** (1 present, 7 absent); the base makes 10 the candidate does not | 0 | **no** |
| A2, group (c) pairs, candidate less base | 0 (0 and 0) | <= 2 | yes |
| S1, shared halves, related version named, played file left out | 117 of 419 (94 + 23; base 124) | <= 129 | yes |

| Present, under U: base; candidate (gains, losses) | -3.31% (half-bin) | +3% (whole) |
|---|---|---|
| clipping | 104; 118 (+15, -1) | 132; 135 (+6, -3) |
| high-pass 1 kHz | 46; 77 (+32, -1) | 96; 100 (+7, -3) |
| broadcast | 97; 115 (+21, -3) | 129; 123 (+2, -8) |
| blend 0 dB | 59; 70 (+12, -1) | 76; 79 (+4, -1) |
| blend -6 dB | 160; 169 (+9, 0) | 177; 177 (+1, -1) |
| pink noise 6 dB | 144; 152 (+9, -1) | 154; 155 (+4, -3) |
| control, pitch ride, needle skip | 200, 200, 0 both | 200, 200, 0 both |
| all 9 conditions | 1,010; 1,101 (+98, -7; clusters 79/6) | 1,164; 1,169 (+24, -19; 23/17) |

Key lock: 199 and 200 of 200 at -5%, 200 and 200 at +5%. Under A58 the damaged net is +122 (92/16 clusters), under the rule of 128 +118 (91/12); A1 counts 11 and 12 new pairs. Without the blends (reported only): +74 under U (74/13 clusters, of 2,800).

- **The gain is at the half-bin speed.** Of the +97: +91 at -3.31%, +5 at +3% (broadcast -6 there) and +1 on key lock at -5%. At -3.31% the candidate gains on six of the eight damaged conditions; the needle skip stays at 0 and the pitch ride at 200. This is 0442's screening (+28% true hits at half-bin speeds) carried over to answers on new recordings.
- **A1's 8 pairs** add no relation (distinct file pair) the base lacks: B-Key & DJ E - Archive (absent) on the dfect-dnb and i-witness-dnb uploads of its Archive VIP (6 pairs; the same file pairs make 22 detections under the candidate and 19 under the base); Subnation - Scottie (Ray Keith remix) (absent) blended over Dead Limit (Ownglow VIP), on Dead Limit (Kursiva x Paradox Halftime Edit) (1 pair; 4 detections against 3); Darkman - I Changed The World (present) blended over The Two G's - Energy, on Goldie & A Guy Called Gerald - Energy (Extended Mix) (1 pair; 3 detections against 2). Distinct unresolved file pairs: base 10 (66 detections), candidate 8 (64); the candidate drops Raiden - Pinball on its 2024 remaster and Future - Mind Control VIP on Mind Control. Every one has no verdict: questions for the user (0574).
- **Cost** (indicative, shared machine): search per query 2.43 s present and 2.93 s absent for the candidate against 3.31 s and 3.88 s for the base; index built in 227 s against 195 s; the index of the NAS collection is the same size under both profiles (0492's measurement).
- **Ratio, reported only:** weakest right detection 12 hits (candidate) and 11 (base), strongest other 417 and 398 (Bug Kann's New Class A Remix on the New Class A Edit's query at +3%), so about 0.03 for both.

**Conclusion.** The candidate wins the damaged queries clearly (+97 under the union, 84 clusters up against 14), +91 of it at the half-bin speed, with no clean loss, no new related version and S1 inside its bar. It fails A1: 8 confident unresolved query-file pairs that the base does not make, though all on relations the base also reports and with fewer unresolved pairs in total. By the registration the variant ends (0574).
