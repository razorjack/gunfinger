# 0692: whole mixes with rides and short scenarios: the ladder finds every play R finds but one

**Question** (brief 127, step 4; registered in 0690 as a measurement without a bar). On fresh generated mixes at 262 tracks, which plays does each engine find alone?
**Method.** `work/s127/mixes.sh`, build `s127-reg`: `mixes --kind rides` at seeds 2272 and 2273 (8 mixes each; plays of minutes, each riding 1-3% once over 5-15 s) and short scenarios at seed 2274 (32 mixes; plays of 20-60 s), 02:59-03:30, all exit 0. The ladder's default matcher rendered them; R ran under the union with `--chain-windows`, read as A40 or T3-36 from the chains. Scored by `longer_plays.py mixes` (`work/s127/score-mixes-*.json`) and, for wrong entries, `composed.py mixes` (`work/s127/wrong-mixes-*.json`). Both scripts failed on the rides first: `composed.mix_label` did not accept a render folder named `rides-seed-<seed>`; the pattern now does and keeps the kind in the key (short mixes unchanged: 0614's seed 2191 scores as before, 289 and 284), and the scores were run again.

| Mixes | Indexed plays | Found by L | Found by R | L only | R only | Seconds, L | Seconds, R | Wrong entries |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| rides 2272 | 93 | 93 | 93 | 0 | 0 | 19,665.4 | 18,991.2 | 0, 0 |
| rides 2273 | 97 | 97 | 97 | 0 | 0 | 20,262.1 | 19,587.0 | 0, 0 |
| short 2274 | 302 | 281 | 269 | 13 | 1 | 10,209.0 | 9,613.3 | 0, 0 |

- R alone: mix-15 Tribal Warfare (26.3 s, 14.6 s covered). The ladder alone: 13 plays of 20.1-32.2 s, among them Ed Rush & Optical - Funktion and Compound, Technical Itch and Decoder - Abduction, Kemal - Mechanizm.
- On the rides the ladder covers 1,349 s more of the plays than R (3.5% more than R's seconds).

**Conclusion.** On mixes whose plays ride, both engines find every indexed play (the two seeds also hold 160 held-out plays); the ladder covers more seconds. On short plays the ladder finds 13 that R misses and R finds 1, as on seed 2191 (0614: 5 and 0). No wrong entry by either. Limits: generated mixes of the 262-track library, no added clipping or noise (D7).
