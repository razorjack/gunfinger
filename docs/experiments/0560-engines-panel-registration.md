# 0560: where each engine wins on new recordings, registered: the panel, the systems and the predictions

**Question** (brief 114, step 1). On recordings of the NAS collection that no panel has used as a query, do the conditions the record says favour the invariant engine (a pitch ride, loud noise, blends, key lock beyond 8%) still favour it against a ladder of the same range of speeds, and at what cost?
**Method, fixed before any query of the panel was searched** (brief 114, "The registration", committed in `9ef80e6`; the drawn panel in `4b716d6`). Clusters and eligibility as session 109's (brief 109, D1 and D3); the ledger rerun at 07:10 lists 1,084 exposed clusters, session 109's 540 panel clusters among them (D1). `nas_panel.py draw --design s114 --seed 2140 --present 100 --absent 0 --relatives 0 --exposed work/s114/ledger-start/ledger.json`, run once: `work/s114/panels/s114-panel-seed-2140.json`, SHA-256 `a8b0886f1694...`. One 30 s excerpt per cluster; 22 queries per excerpt, each `robust`'s recipe under its name (D2): at 0.95 and 1.03, `control`, `pitch-ride-2pct`, `pink-noise-snr-0db`, `beatmatched-0db`, `beatmatched--6db`, `needle-skip-2s`; key lock at -5% and +5%; beyond 8%, turntable and key lock at -15, -10, +10 and +15%. The sizes came from a pilot on 4 seen recordings (D6).

| System (D3) | Range searched | Conditions |
|---|---|---|
| `inv`: version 1, rules R50, A58, U ("A58 or T3-44"), `--chain-windows` | 0.92..1.08 | the 14 inside queries |
| `wide`: version 1, the same rules | 0.80..1.30 | all 22 |
| `ladder`: default matcher, both ladders | 0.92..1.08, 82 rungs | all 22 |
| `x55`: `--extra-rungs 55`, both ladders, symmetric | 0.70..1.30, 302 rungs | the 8 beyond 8% (first cut, D7) |

**The predictions** (U against the ladder of the same range; a directional prediction is confirmed by at least 2 points of the family's queries in its direction and reversed by 2 points the other way; "level" is confirmed under 2 points either way):

| Family | Predicted | From |
|---|---|---|
| control | level | 0307: 80 and 80 of 80 |
| pitch ride of 2% | invariant | 0307: 80 against 24 |
| pink noise at 0 dB SNR | invariant | 0307: 12 against 0 |
| beatmatched blend, 0 dB | ladder | 0307: 20 against 28 (0503, blends at 0 dB: the invariant engine alone 28 against the joint rule's 22: split record) |
| beatmatched blend, -6 dB | invariant | 0307: 72 against 69; 0512 (plain blend, NAS): 147 against 138 of 160 |
| key lock at -5%, +5% | level | 0307: 80 and 80 |
| needle skip of 2 s | ladder | 0307: 0 against 31 |
| turntable at +-10, +-15% | `x55` ahead | 0432: 240 against 235 of 240 |
| key lock at +-10, +-15% | level with `x55` | 0432: 223 against 224 of 240 |
| both beyond families, against `ladder` | invariant | 0503 (turntable, -20..+30%): 20 against 460 of 480; key lock by extension |

Inside the range the comparison is `inv:U` against `ladder`; `wide:U` against `x55` is judged there only if the secondary run of D7 searches those conditions. Each judged pair also gets its gains, losses and ceiling (right under either), which say what the invariant engine adds whatever the verdict (D9). Errors by session 109's groups (a)-(d) for every system; each confident (c) and (d) detection named for the user, no verdict written. Scoring: `scripts/analysis/engines_panel.py`.

**Conclusion.** Registered: 100 new recordings in 100 clusters, 2,200 queries, four systems on the same renders. Rests on 100 distinct recordings and clusters, none of which has served as a query (D1).
