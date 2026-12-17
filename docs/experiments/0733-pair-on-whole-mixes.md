# 0733: the pair on whole mixes: every track of the real mixes, a few more short plays than R, still fewer than the ladder

**Question** (0730, step 3; no bar). On whole mixes, real and generated, what does P2 find beside R and the ladder, and does it make a wrong entry?
**Method.** Development mixes (seen data, 40 referenced tracks in 2.82 hours): `invariant-nas scan` at the NAS collection's size, build `s127-reg`, each system once (`work/s131/nas.sh`, 06:24-06:43; P2 and R under A40 or T3-36 directly, the ladder's default matcher on the saved index), read by each report's own score (`pair_everywhere.py scans`, `work/s131/score/scans.txt`). Generated mixes at 262 tracks on the renders of sessions 127 and 128 (reflink copies, every file compared byte for byte): P2 under A58 or T3-44 with chains, read as A40 or T3-36 (`composed.mix_rows`, `03870d1`), beside session 127's R and ladder (seeds 2272-2274) and session 128's (2283, read from its first grid); `pair_everywhere.py mixes` (`work/s131/score/mixes-*.txt`), R's and the ladder's counts equal sessions 127's and 128's scores (0692; `work/s128/mixes-2283.txt`). **The generated mixes hold 3, 1, 1 and 5 indexed plays of recordings that the shared development panels query, on which P2's rule was derived (brief D7)**; the rest are new renders of recordings other systems have seen tonight.

| Whole mixes | Plays | P2 | R | Ladder | P2 not R / R not P2 | P2 not L / L not P2 | Wrong P2 / R / L |
|---|--:|--:|--:|--:|--:|--:|--:|
| development mixes, referenced tracks | 40 | 40 | 40 | 40 | 0 / 0 | 0 / 0 | 1 / 0 / 0 |
| rides 2272 (8 mixes) | 93 | 93 | 93 | 93 | 0 / 0 | 0 / 0 | 0 |
| rides 2273 (8 mixes) | 97 | 97 | 97 | 97 | 0 / 0 | 0 / 0 | 0 |
| short 2274 (32 mixes), under 31 s | 94 | 67 | 62 | 73 | 7 / 2 | 1 / 7 | 0 |
| short 2274, 31 s or more | 208 | 207 | 207 | 208 | 0 / 0 | 0 / 1 | 0 |
| 2283 (32 mixes), under 31 s | 82 | 60 | 60 | 68 | 2 / 2 | 0 / 8 | 0 |
| 2283, 31 s or more | 235 | 234 | 234 | 235 | 0 / 0 | 0 / 1 | 0 |

- **Development mixes:** all three identify all 40 tracks (11, 12, 17). P2's one wrong entry in the Stakka mix is **Kemal & Rob Data - Star Trails (Synergy Remix)** at 628-650 s (3 windows, 78 hits) over the transition into the Star Trails track it remixes (which starts at 649 s): a documented relation, group (c), the same file P2 names on three pieces there (0732). R and the ladder make none.
- **Seconds covered** (P2 / R / ladder): 2272 19,045 / 18,991 / 19,665; 2273 19,677 / 19,587 / 20,262; 2274 9,731 / 9,613 / 10,209; 2283 10,565 / 10,531 / 11,144. P2 covers a little more than R and less than the ladder everywhere.
- **Short plays.** P2 finds 127 of 176 plays under 31 s, R 122, the ladder 141. P2's only play the ladder misses is the one R also finds alone (Tribal Warfare, 26 s, 2274); the ladder finds 17 plays P2 misses, all of 20-33 s, among them Ed Rush & Optical - Funktion (32 s) and Compound (24 s), Pyro - Tension (33 s) and Konflict - Pendulum (23 s). P2's 9 gains over R are all 22-30 s plays, its 4 losses 24-27 s.
- **Cost** (CPU s, indicative, shared machine): the three scans P2 2,840, R 2,273, the ladder 1,604 (with index loading; 8 jobs). Generated mixes 2272-2274: P2 2,011 at 4 jobs, R 989 at 6 jobs, the ladder 4,817 (which also renders). The pair's analysis is the dearer part where whole mixes are analysed as queries (0654).

**Conclusion.** On whole mixes the pair changes nothing that matters: every real track found by all three, no generated play of 31 s or more missed by more than one play, and short plays found a little more often than R and less often than the ladder (127, 122 and 141 of 176). Its one confident detection of another file on the real mixes is a documented remix of the track coming in. Limits: three seen real mixes; generated mixes at 262 tracks, partly of seen recordings.
