# 0493: refined event points under a fixed rule, the outcome over both sizes

**Question** (brief 106, step 4; the registration 0470). With every registered bar run, does `refined+query-dense+quota-40` become the recommended candidate for the invariant engine's next version, or does the variant end?
**Method.** No new run: 0471 and 0472 (262 tracks, session 104), 0490 and 0491 (NAS scale, this session), 0492 (counts). The rule of 0470: the candidate is recommended only if B1-B5, S1 and N1-N3 all hold; any failed bar ends the variant and its code leaves the tree, reviewed, with the stores kept as data. Rests on 0471's 135 sweep files (129 recordings), 50 `robust` files (50 recordings) and 127 mix recordings, 0472's 22 recordings in 9 families, and at NAS scale 203 seen and 189 fresh distinct recordings.

| Bar | Result | |
|---|---|---|
| B1 `robust` 2066: at least base + 15 | 1,793 against 1,750 (+43) | holds |
| B2 mixes 2065: at least base - 2 | 137 against 135 (+2) | holds |
| B3 sweeps 2063, 2064 with half-bin speeds: at least base | 1,799 against 1,798 (+1) | holds |
| B4 lost: at most 15 | 15 | holds, at its limit |
| B5 wrong; held-out confident; class (iii) | 0; 0; 0 | holds |
| S1 related, played file left out: at most 92 | 92 | holds, at its limit |
| **N1** NAS margin over class (iii), seen seeds: at least 2.31, at most 1 miss | **1.68** (seed 2031; base 2.10); 0 misses | **fails** |
| N2 NAS fresh class (iii): 0 per seed | 0 on 2067, 2068, 2080, 2081 | holds |
| N3 NAS fresh right: at least base per seed | 540/540, 539/536, 539/538, 539/539 | holds |
| N4 NAS fresh related detections, listed | China Cup's other upload (8), Cool Rock Shook Ones (5), The Nine's Evol Intent VIP (6) | listed (0491) |

- **The variant ends.** Of the nine bars with a threshold, eight hold, B4 and S1 at their limits, and N4 is a listing; N1 fails by the registration's own test of failure ("the smallest margin at or below the base's 2.10"). `refined` left the tree again in `dbd3e1f` (the reverse of `f994921`, reviewed by Codex `gpt-6.2-sol`; brief D6, D7); its code stays in `f994921` and `21e4a7a`. The guard against reading a collection store of another front end stays. No default changes; quota 40's recommendation (decisions queue item 12) is unchanged.
- **What it shows about true hits and the margin.** Finer places do add true aligned hits where 0392 said they were needed: the strongest right detection rises on 1,955 of 2,700 seen and 1,563 of 2,160 fresh indexed queries, the weakest right answers 1.35-1.38 times (0492), the smallest fresh margin rises from 2.92 to 4.81, and on four of the five seen seeds the weakest right answer rises. On seen seed 2031 two things happened together: the seed's weakest right answer fell (221 to 210 hits) and its strongest detection with no known relation, Bad Company - Bullet Time (Maldini VIP) [CUT] on a rip of The Nine at +3%, rose from 105 hits in 2 windows to 125 in 3, 3 below the rule of 128. Whether the two recordings share material is a listening question (session 98).
- **Limits.** N1's failure rests on one seen seed, where one detection of class (iii) and one right answer set the margin; the margins of all four fresh seeds widen. A bar that a single pair decides is fragile in both directions; under the two profiles measured, this pair comes within 3 hits of the NAS rule of 128.

**Conclusion.** `refined+query-dense+quota-40` fails its registration on N1 and is not recommended; the code has left the tree and the refined stores (`work/invariant/peaks-nas-refined/`, 3.8 GB; `work/invariant/peaks-262-refined/`, 27 MB; `work/s101/invariant-other-refined/`, 11 MB) stay until the user decides. Next for the margin: a decision on the Bullet Time pair by ear, since it set the NAS margin on seed 2031 under every invariant profile measured so far.

**After the listening of 2026-12-15** (added later; nothing above changed, and the registration stays failed). The user judged by ear that The Nine and Bullet Time (Maldini VIP) [CUT] share audio, and so do Karma Sutra and Hazey Bass; both pairs are now `different` verdicts, so both are related recordings (class ii). Scored again on the same reports (`work/s106/scripts/score_nas.py n1`), the smallest seen margin is 3.16 for the candidate and 2.50 for the base, both on seed 2034, and N1's condition (at least 2.31) would be met, as would 1.10 times the base's new margin (2.75). This is a reading after the fact on seen data: it is a reason to register refined event points again on new recordings, and to keep their stores until then, not a pass.
