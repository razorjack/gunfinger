# 0672: how often one break costs the ladder a whole play, by the play's length

**Question** (brief 125, step 6; registered in 0670). When one needle skip or cue jump falls inside a play of a mix, how often does the ladder (without pooling) lose the play, for plays of 20-60 s and of 2-6 minutes?
**Method.** As registered. Generated mixes at 262 tracks rendered by `mixes` (build `s125-a`): seed 2250, 24 short mixes; seeds 2251 and 2252, 16 long mixes. `cut_plays.py cut --seed 2253` made 1,234 extracts (16 kHz WAV) of the 412 indexed plays (219 short in 126 clusters, 193 long in 136; 188 clusters in all), each from a multiple of 10 s at least 30 s before the play to 30 s after it: intact, a needle skip of 2 s, a cue jump of 4-64 beats, each forward or back at random in the play's longest solo stretch (one play of 44 had no room). `work/s125/cutsearch.sh` searched every extract once with the ladder's default matcher (`second-records`, 39 min on a shared machine, indicative), log ending `exit 0`; scored by `cut_plays.py score` (`work/s125/score-cuts.json`, `.txt`). The cut is made in the audio because `mixes` cannot cut a play (D5). The whole-mix runs indexed 212-214 files (held-out tracks left out), the extract search 265; the extracts' context was clipped at a mix's start for 40 plays and at its end for 39. The intact extracts reproduce the whole mixes' results: 35 of 44 plays of 20-30 s found, and every longer play, as `mixes` reports for the same renders.

| Play length | Plays found intact | Lost by a needle skip of 2 s | Lost by a cue jump of 4-64 beats |
|---|--:|--:|--:|
| 20-30 s | 35 of 44 | 17 (49%) | 20 (57%) |
| 30-45 s | 95 of 95 | 9 (9%) | 27 (28%) |
| 45-60 s | 80 of 80 | 0 | 5 (6%) |
| 60-120 s | no mix makes them | | |
| 120-200 s | 64 of 64 | 0 | 0 |
| 200-280 s | 62 of 62 | 0 | 0 |
| 280-400 s | 67 of 67 | 0 | 0 |

- **Both sides short.** Every lost play (78 cuts, 58 clusters) had both sides at most 23.6 s as rendered. Among the plays of 2 minutes or more, 26 breaks left one side under 30 s (1 to 9 per length band and kind) and none lost the play: the other side alone holds three windows of evidence.
- **Gains by a cut.** In 3 cuts of plays of 20-30 s the cut extract was found where the intact one was not (a jump back lengthens the play).
- A cue jump forward also shortens the play by up to 22 s, which accounts for part of its higher loss on short plays.

**Conclusion.** A single break never cost the ladder a play of 2 minutes or more (0 of 386 breaks in 193 plays); every observed loss was in a play of 20.6-53.8 s; it costs plays of 20-45 s often (26 of 130 skips, 47 of 130 cue jumps) and plays of 45-60 s rarely. So the only plays pooling could add in real mixes are short ones, or plays cut more than once. Plays in the three development mixes last about 4-5 minutes on average. Limits: generated mixes of the 262-track corpus, breaks only where one play sounds alone, no plays of 60-120 s and no play with two breaks, one draw; whether pooling recovers these losses was not measured here (on 30 s excerpts it recovered 57 of 93, 0662).
