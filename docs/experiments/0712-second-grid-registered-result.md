# 0712: a second grid of windows for both engines, on new recordings: the registered result

**Question** (brief 129, steps 3-4; registered in 0711 before any scored search). Does a second grid of 10 s windows moved 5 s earlier, each engine under its own rule, gain brief plays without new errors, for the ladder and for R, and which part of R's deficit or lead on short plays is the grid's?
**Method.** As registered: panel seed 2291 (150 present and 120 absent **new** recordings; 30 **seen** recordings in the relatives arm, D7), control and plays of 15, 20 and 25 s between two passages of a left-out recording, cut or with 3 s crossfades, at -3%; 2,100 queries per engine on identical renders. Build `s129-a` (`77797c4`), `work/s129/panel.sh`; scored by `short_plays.py panel` (`work/s129/score.sh`, output `panel-score.json`; the trial verdict files in `panel-score-trial.json`). Times on a shared machine, one NAS slot, 8 jobs, indicative: R 21:13 (4.05 s of search per query, both grids), the ladder 54:42 (12.10 s).

| Present arm, right of 150 (150 recordings) | L | L+2 | R | R+2 | B(15) |
|---|--:|--:|--:|--:|--:|
| 15 s cut / faded | 67 / 27 | 131 / 47 | 62 / 7 | 113 / 12 | 5 / 2 |
| 20 s cut / faded | 143 / 101 | 150 / 149 | 136 / 78 | 150 / 141 | 150 / 142 |
| 25 s cut / faded | 150 / 148 | 150 / 150 | 150 / 147 | 150 / 150 | 150 / 150 |
| all brief plays (900) | 636 | 777 | 580 | 716 | 599 |
| control (intact 30 s) | 150 | 150 | 150 | 150 | 150 |

| Bar (0711) | L+2 against L | R+2 against R |
|---|---|---|
| B1 brief plays gained (registered), none lost | 141 (65), 0 lost: **holds** | 136 (71), 0 lost: **holds** |
| B2 group (d) pairs added on the absent arm | 0 (0 in all): **holds** | 0 (0 in all): **holds** |
| B3 group (d) recording-file pairs, added - dropped | 1 - 0 = +1: **holds** | 1 - 0 = +1: **holds** |
| B4 group (c) recording-file pairs, added - dropped | 0: **holds** | 0: **holds** |

- **Both engines pass every bar.** The gains rest on 95 recordings (ladder) and 97 (R); every present recording is found at least once by each system. The trial verdict files change no count.
- **The two added (d) recording-file pairs** are both on the seen relatives arm, unresolved pairs with measured shared material (that each is a copy of one recording is an inference): the ladder's second grid names "Science Funktion (Vocal Mix)" (the indexed release) during the lead before three faded plays of "Rancid", where the surroundings are an upload of the same mix (3 queries; the pilot showed the same mechanism with "Space Horn", 0710); R's names another upload of "Mad-E - Liquid Sky" on the intact play of that upload (1 query, 3 windows, 210 raw hits). Over all arms the second grids add 6 (ladder) and 9 (R) query-file pairs of group (d), drop none. No (d) pair is added on new recordings (the ladder already names "Xenovictus - Dynamic Intervention" on two new "Dark Shadows" queries, on both grids); no documented relative is named by any system.
- **The null on two grids.** Absent arm, strongest detection of another file: the ladder 115 hits (first grid) and 123 (second; 2 windows), R 38.5 and 47.5 scaled hits (2 windows); none confident on either grid. The second chance raises the absent arm's maxima by 7-23% but leaves them under each rule's window count. The relatives arm's strongest are files of the played title ("The Monkees (Extended Mix)" for the ladder, 950 / 951 hits; "Science Funktion (Vocal Mix)" for R, 275.5 / 276.5), on both grids alike.
- **Ladder against R, paired** (900 brief plays): without the grid only the ladder 60 (49 recordings), only R 4 (2); with it on both, only L+2 63 (56), only R+2 2 (2). R's deficit is in faded plays (15 s: 27 against 7; 20 s: 101 against 78) and short cut plays. R+2 against the ladder without a grid: only R+2 113 (88 recordings), only L 33 (30), a lead of 80, the direction of 0704's one-sided comparison; here the ladder leads by 56 with one grid each and by 61 with two each.
- **B(15) beside L+2.** At 20 and 25 s B(15) accepts what L+2 accepts but 7 faded 20 s plays (142 against 149); at 15 s it accepts 7 of 300 (few 15 s plays leave hits over 15 s of query time; these 7 span 15.3-19.3 s, edges included), L+2 178.

**Conclusion.** The second grid passes its registration for both engines on new recordings: it adds 141 of 900 brief plays to the ladder and 136 to R with no play lost, no confident group (d) detection on the absent arm, and one unresolved pair with measured shared material per engine on seen recordings. R's lead over the ladder on short plays comes with the grid: here R+2 leads the ladder without one by 80, but given the same grid the ladder finds 61 more brief plays than R (63 against 2), most of them with faded edges (0704's mixes were not searched with both engines on two grids). Limits: one seed, one speed, one partner per play, 270 new and 30 seen recordings, crossfades of 3 s only; the shared-material panels were not searched.
