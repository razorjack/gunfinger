# 0473: refined event points under a fixed rule, the outcome so far

**Question** (brief 104, step 4; the registration 0470). Which of the registered bars has `refined+query-dense+quota-40` met against the base `query-dense+quota-40`, what is left, and what happens to the code?
**Method.** No new run: 0471 (fresh panels at 262 tracks) and 0472 (the shared panels' development halves), both under the base's rule fixed at 100 hits in 3 windows. The NAS-scale bars N1-N4 need the refined store of the NAS collection (`work/invariant/peaks-nas-refined`), which was being built when this was written (brief D5-D7). Rests on 0471's **135 sweep files, 50 `robust` files and 127 mix recordings** and 0472's **22 recordings in 9 families**.

| Bar | Result | |
|---|---|---|
| B1 `robust` 2066: at least base + 15 | 1,793 against 1,750 (+43) | holds |
| B2 mixes 2065: at least base - 2 | 137 against 135 (+2) | holds |
| B3 sweeps 2063, 2064, with half-bin speeds: at least base | 1,799 against 1,798 (+1) | holds |
| B4 lost: at most 15 | 15 | holds, at its limit |
| B5 wrong; held-out confident; class (iii) | 0; 0; 0 | holds |
| S1 related, played file left out: at most 92 | 92 | holds, at its limit |
| N1 NAS margin on seen seeds: at least 2.31 | not run (no store yet) | open |
| N2 NAS fresh class (iii): 0 | not run | open |
| N3 NAS fresh right: at least base | not run | open |
| N4 NAS fresh class (ii) beside the ladder | not run | open |

- **At 262 tracks the fixed rule settles session 101's failure.** With the rule fixed in advance the candidate gains damaged answers on fresh data (+43, about 1.5 times the seen gain of 28) at no cost in precision, and the shared panels' bar holds with the detections of session 101's own run (0472). Under the rule 0304's procedure derived for it (85, 0443) it failed one bar; under the base's rule fixed in advance, on these fresh panels and these development halves, every bar registered for this size holds. The fresh runs used rule 100 only. Two bars hold at their limits (B4, S1), so the margin of that verdict is thin.
- **What is not known** is the question the store was built for: whether the extra true hits (0442) widen the NAS-scale margin of the weakest right answer over the strongest detection with no known relation (N1; the base 2.10, 0412). 0471 says nothing about it: at 262 tracks the base already answered 1,798 of the 1,800 sweep queries.
- **The code stays in the tree** (`f994921`), opt-in, until N1-N4 have been run. Session 106 runs them first, with the bars and commands of 0470 and brief 104 unchanged: if all hold, `refined` stays opt-in and is recommended as the base's successor (decisions queue); if any fails, the variant ends and the code is removed, reviewed, with the stores kept as data.

**Conclusion.** Six of the ten registered bars are met (B1-B5 and S1), two at their limits; the four NAS-scale bars are open until the refined NAS store is complete. No default changes; `refined` is not yet recommended.
