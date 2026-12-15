# 0551: the scheduled second search on UnmixDB's open half (seen, no bar)

**Question** (brief 113, step 3). Run version 1's search only on S1's or S2's stretches (0550): which of the full search's gains over the ladder does each keep, what does it lose and why, does it accept anything new, and what does it read and cost?
**Method.** Build `s113-b` (`d825b93`), `external-mixes` over sets 044, 222 and 281 (1,212 mixes, 3,573 whole plays of **117 distinct recordings**), version 1 over 0.80..1.30 as in 0504, session 97's stores read only, 12 jobs, `--search-work` on every arm; arms in the order full, S1, S2, S2, S1, full (`work/s113/unmix.sh`, 06:49-07:06). The spans come from 0401's ladder report only (`schedule.py spans`). Scored by `scripts/analysis/schedule.py score` (`work/s113/score-unmix.sh`, output `work/s113/unmix-score.txt`) against 0401's ladder report. The full search's detections equal 0504's in every mix, and each arm's two runs wrote byte-identical reports.

| Whole plays (3,573) | Full search | S1 | S2 |
|---|--:|--:|--:|
| Found jointly with the ladder (ladder alone 2,368) | 2,907 | 2,853 | 2,907 |
| Gains over the ladder kept, of the full search's 539 | 539 | **485 (90.0%)** | 539 (100%) |
| Lost at an edge; under a confident play; in a gap; inside | | 18; 0; 36; 0 | 0; 0; 0; 0 |
| Plays found that the full search misses | | 0 | 0 |
| Accepted entries (a); (b); (c); (d) | 5,200; 0; 0; 0 | 2,867; 0; 0; 0 | 3,899; 0; 0; 0 |
| Audio searched, s (of 126,386) | 126,386 | 34,906 (27.6%) | 98,976 (78.3%) |
| Windows searched (of 13,033) | 13,033 | 3,607 (27.7%) | 10,292 (79.0%) |
| Fingerprints looked up (of 4,952,774) | 4,952,774 | 1,423,023 (28.7%) | 3,786,678 (76.5%) |
| Postings read | 23,975,200 | 6,101,116 (25.4%) | 18,465,996 (77.0%) |
| Search, s summed over mixes, first and second run | 63.4, 54.6 | 18.4, 6.0 | 38.0, 21.4 |
| Analysis, s summed, first and second run (whole mixes) | 1,323, 978 | 1,716, 633 | 1,053, 673 |
| Wall time of the run, first and second | 3:42, 2:35 | 4:50, 1:19 | 2:56, 1:25 |

- **Against 0522's 478.** Crossing each gain with 0522's class (the stretch covering most of its strongest I span; `work/s113/scripts/against-0522.py`): all 478 gains of the unsure class are kept, so the padding, the window grid and the cut chains cost nothing there. S1 keeps 7 of the 61 gains of the gap class as well (3 lie wholly inside padded S1 spans, 4 reach past them into whole windows). The 54 gains S1 loses are all of the gap class: 18 whose span S1's windows reach in part (in 16 the restricted search keeps a detection of 2 windows, which I does not accept; in 2 nothing) and 36 wholly in unsearched windows. For 33 of the 54 the ladder has no detection of the play's file, for 18 a weak one, and for 3 a possible one (553-569 hits in 2 windows) that covers little of version 1's span. No gain's strongest I span lies mostly under confident ladder plays (82 lie partly there), so S2 keeps everything. By speed, S1 keeps 479 of the 492 gains within 0.92-1.08 and 6 of the 47 outside it.
- **Errors.** UnmixDB indexes no related version: every accepted file of every arm is group (a); no arm accepts a file the full search does not.
- **Cost.** The counted work falls with the audio: S1 reads 25.4% of the full search's postings and looks up 28.7% of its fingerprints; S2 77.0% and 76.5%. The measured search time follows (mean of the two runs: full 59.0 s, S1 12.2 s or 21%, S2 29.7 s or 50%), but the machine's load fell from about 110 to 40 during the six runs, so each second run is faster and the times are indicative only. With 141 references the search is a small part of each run: the analysis of the whole mix (about 1,000-1,700 s summed) and the decoding dominate the wall time, and this harness analyses the whole mix in every arm (0550); in proportion to the audio searched, S1's analysis would be about 28% of the full search's.
- **Why S2 is most of the audio.** The ladder's confident stretches cover 64.3% of the mixes (unsure stretches 20.1%, before padding), so 35.7% is left; on mixes of about 104 s with three plays, 10 s of padding on each side and whole windows take S2 to 60.4% in spans and 78.3% in windows.

**Conclusion.** On UnmixDB's open half a second search limited to the ladder's unsure stretches (S1) keeps 485 of the invariant engine's 539 gains (90%) while reading a quarter of the postings and searching 28% of the audio; every gain where the ladder already held a detection of 60 hits or more is kept, and the losses are plays the ladder did not detect at all. Searching everything the ladder is not confident about (S2) keeps every gain for 77% of the postings. No arm accepts a wrong file. Rests on 117 recordings in 1,212 short generated mixes (paired variants); seen data, no bar.
