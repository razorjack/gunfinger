# 0552: the scheduled second search on fresh generated mixes, by the registered bars

**Question** (brief 113, step 4; bars F1-F3 registered in `ad8ba0a` before the mixes were drawn). On fresh drum and bass mixes, does S1 keep at least 85% of the full search's gains over the ladder (F1) while searching at most 35% of the audio (F2), and do S1 and S2 accept no file of group (c) or (d) that the full search's joint answer does not (F3)?
**Method.** Build `s113-b` (`d825b93`), `mixes --seed 2130 --count 64` at 262 tracks (seed 2077's recipe, session 108: short mixes, version 1 under `--invariant-rule 50,45`, its default speeds; 64 mixes in place of 16, brief D3), the ladder, version 1's full search, then S1 and S2 from the ladder's report, each with `--search-work` (`work/s113/fresh.sh`, 07:07-07:13, once each). 615 plays of indexed tracks (**183 distinct recordings** by duplicate cluster; 102 in the first 16 mixes) and 153 of held-out ones. Scored by `schedule.py score` (`work/s113/score-fresh.sh`; outputs `work/s113/fresh-score.txt` and, for the recipe's first 16 mixes, `fresh-score-16.txt`).

| 64 mixes, 615 plays of indexed tracks | Full search | S1 | S2 |
|---|--:|--:|--:|
| Found jointly with the ladder (ladder alone 585) | 586 | 586 | 586 |
| Gains over the ladder kept, of 1 | 1 | 1 | 1 |
| Accepted entries (a); (b); (c); (d) | 1,297; 0; 0; 0 | 670; 0; 0; 0 | 895; 0; 0; 0 |
| Audio searched, s (of 26,362) | 26,362 | 1,218 (4.6%) | 17,222 (65.3%) |
| Windows searched (of 2,665) | 2,665 | 122 (4.6%) | 1,751 (65.7%) |
| Fingerprints looked up (of 1,312,581) | 1,312,581 | 60,882 (4.6%) | 858,316 (65.4%) |
| Postings read | 44,201,122 | 2,019,984 (4.6%) | 28,498,815 (64.5%) |
| Search, s summed over mixes (one run each) | 51.6 | 2.9 | 32.4 |

| Bar | Result | Holds |
|---|---|---|
| F1: S1 keeps >= 85% of the full search's gains | 1 of 1 (100%) | **yes, on a single gain** |
| F2: S1 searches <= 35% of the audio | 4.6% | **yes** |
| F3: no new file of group (c) or (d) under S1 or S2 | none under either (none under the full search either) | **yes** |

- **One gain.** On these mixes the ladder alone finds 585 of 615 plays and version 1 alone 546; the only play version 1 adds is Kemal, Rob F & Impulse - Creature in mix 51 (22.5 s at 0.957), which the ladder holds with 457 hits in 2 windows (the window condition) and version 1 with 98 hits in 3. S1 searches it because the ladder's detection is unsure, and keeps it. F1 therefore holds on one play: as registered it holds, but it says little about the share kept. The recipe's first 16 mixes (152 plays) have no gain at all, so there F1 is not tested.
- **Where the audio goes.** The ladder is confident over most of these mixes, so its unsure stretches are small (1,015 s of spans, 3.9%) and S1 reads 4.6% of the postings; S2, which also searches the gaps between and around confident plays (fades, held-out tracks), reads 64.5%.
- **No error anywhere.** Every accepted entry of every arm is the played recording's cluster; the ladder's 4 possible wrong entries stay below confidence.

**Conclusion.** All three bars hold, F1 on a single gain. On fresh drum and bass mixes inside the ladder's speeds, the ladder leaves version 1 almost nothing to add (1 play of 615), and the scheduled search finds that play for 4.6% of the full search's lookups. Rests on 615 plays of 183 distinct recordings in 64 mixes of one fresh seed, a single run.
