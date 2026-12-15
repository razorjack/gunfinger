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
- **Every gain lies mostly where the ladder is not confident.** On no set did a gain's strongest I span lie mostly under confident ladder plays (151 lay partly there; padding and whole windows reach them), so S2 (everything the confident detections leave, padded 10 s) kept every gain measured: 680 of 680 plays. Its cost rises with the share of the mix the ladder does not answer: from 3.4% of the postings on the development mixes to 86.0% where half the plays pass the ladder's speed edge.
- **S1 keeps what the ladder half-found.** It kept all 478 gains of 0522's unsure class on UnmixDB (the strongest I span mostly in unsure stretches), the 49 the ladder held as possible at edge speeds and the single fresh gain: the padding, the window grid and the chains cut at stretch edges cost nothing there. By speed it kept 479 of 492 UnmixDB gains within 0.92-1.08 and 6 of 47 outside. S1 loses plays the ladder did not detect, or detected weakly or away from version 1's span: 54 on UnmixDB (33 no ladder detection of the file, 18 weak, 3 possible), 91 at edge speeds (51 weak, 40 none).
- **Neither schedule adds an error or removes one.** Every file a scheduled search accepted, the full search accepted too, and none was of group (c) or (d); UnmixDB indexes no related version, the generated mixes play a few documented relations of the 262-track library (Clockwork and its Stakka remix) and no arm accepted a related file there, and the development mixes name none, so a scheduled stage's exposure to related versions is the full search's, hardly tested here (0521).
- **One thing the schedule gives up**: further files of a play the ladder already names. On `razorjack-2003-03-29` the full search lists four more uploads and copies of Future Cut - The Specialist under the ladder's confident play; the schedules reach only its first 19 s, where version 1 holds them in 2 windows.

**Outcome.** The bars of step 1 hold, F1 on a single gain, which says little about the share kept on drum and bass inside the ladder's speeds, where the ladder leaves version 1 almost nothing to add. Across the sets measured, a second stage restricted to what the ladder does not answer confidently (S2) found every play the full search found, at a cost that rises with the share of the mix the ladder leaves (64.5-86.0% of the postings on the generated mixes and UnmixDB, 3.4% on the development mixes); restricting further to the ladder's unsure detections (S1) is cheaper and holds inside the ladder's speeds but loses most of the gain past them. At NAS scale, where the search itself costs seconds per 30 s, S2 on the development mixes read 3.4% of the full search's postings (25 s of search against 532 s). The analysis of the whole mix ran in every arm; a product stage would analyse only the stretches, which is estimated, not measured. Nothing enters the product: a second stage behind the ladder is a joint decision of two engines, the user's, with an ADR; this changes no default, rule or behaviour.
