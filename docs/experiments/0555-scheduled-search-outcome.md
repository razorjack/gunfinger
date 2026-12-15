# 0555: a second search limited to the ladder's unsure stretches, the outcome

**Question** (brief 113, step 5). What does a second search by the invariant engine, limited to stretches chosen from the ladder's own report, find and cost beside the full search, and what does that mean for the engine as a second stage behind the ladder?
**Method.** The registered bars read off 0552; the measurements of 0551 (UnmixDB's open half, seen, 117 recordings), 0553 (edge speeds, fresh seed 2131, 181 recordings, no bar) and 0554 (the three development mixes at NAS scale, seen, 40 tracks) beside. The definitions and the harness are in 0550.

| Registered bar (fresh seed 2130, 64 mixes, 183 recordings) | Result | Holds |
|---|---|---|
| F1: S1 keeps >= 85% of the full search's gains over the ladder | 1 of 1 | yes, on one gain |
| F2: S1 searches <= 35% of the audio | 4.6% | yes |
| F3: neither schedule accepts a new file of group (c) or (d) | none | yes |

| Set | Full search's gains over the ladder | S1 keeps; postings read | S2 keeps; postings read |
|---|--:|--:|--:|
| UnmixDB open half (0551) | 539 | 485 (90%); 25.4% | 539; 77.0% |
| Fresh mixes, seed 2130 (0552) | 1 | 1; 4.6% | 1; 64.5% |
| Edge speeds, seed 2131 (0553) | 140 | 49 (35%); 17.2% | 140; 86.0% |
| Development mixes, NAS scale (0554) | 0 plays (4 more files of one named play) | nothing to keep; 0.4% | nothing to keep; 3.4% |

**What it shows.**
- **Every gain lies where the ladder is not confident.** No gain of the full search, on any set, lay under a confident ladder play, so S2 (everything the confident detections leave, padded 10 s) kept every gain measured: 680 of 680 plays. Its cost is the share of the mix the ladder does not answer, from 3.4% of the postings on the development mixes to 86% where half the plays pass the ladder's speed edge.
- **S1 keeps what the ladder half-found.** Every gain where the ladder held a detection of 60 hits or more was kept (all 478 of 0522's on UnmixDB, the 49 the ladder held as possible at edge speeds, the single fresh gain): the padding, the window grid and the chains cut at stretch edges cost nothing there. S1 loses the plays the ladder did not detect: 54 on UnmixDB, 91 at edge speeds (the ladder weak or silent past 8%).
- **Neither schedule adds an error or removes one.** Every file a scheduled search accepted, the full search accepted too, and none was of group (c) or (d); the sets measured index no related version (UnmixDB, generated mixes) or name none (the development mixes), so a scheduled stage's exposure to related versions is the full search's, untested here (0521).
- **One thing the schedule gives up**: further files of a play the ladder already names. On `razorjack-2003-03-29` the full search lists four more uploads and copies of Future Cut - The Specialist under the ladder's confident play; neither schedule searches there.

**Outcome.** The bars of step 1 hold, F1 on a single gain, which says little about the share kept on drum and bass inside the ladder's speeds, where the ladder leaves version 1 almost nothing to add. Across the sets measured, a second stage restricted to what the ladder does not answer confidently (S2) found every play the full search found, at the full search's cost scaled by the unanswered share of the mix; restricting further to the ladder's unsure detections (S1) is cheaper and holds inside the ladder's speeds but loses most of the gain past them. At NAS scale, where the search itself costs seconds per 30 s, S2 on the development mixes read 3.4% of the full search's postings (25 s of search against 532 s). The analysis of the whole mix ran in every arm; a product stage would analyse only the stretches, which is estimated, not measured. Nothing enters the product: a second stage behind the ladder is a joint decision of two engines, the user's, with an ADR; this changes no default, rule or behaviour.
