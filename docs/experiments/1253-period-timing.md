# 1253. Two ways the frame grid matters

[1250](1250-period-translation.md), [commands](../session-202-checklist.md).
In [lines](../../crates/gunfinger-core/src/search/lines.rs) the ladder
starts at sample zero. It changes the STFT hop to round(128/speed).
Of 82 rungs per partial pair, both unit rungs and six others divide
80,000 samples exactly. Per command and index all 1,152 such comparisons
matched on normalized points, pair and window fingerprints across
144 pairs in 24 reused synthetic families. All 10,656 others differed
on all three. Line counts differed on 2,163 with A and 1,864 without.
Both ladder predictions held. Different input to a rung need not affect
the selected chain. The trace cannot separate posting, offset and
competition effects on [changed chains](1252-period-copies.md).

[Refinement](../../crates/gunfinger-core/src/search/refine.rs) starts
its STFT at the clipped margin, even at unit speed. To reproduce
[the source effect](1251-period-results.md), compare A on the two
registered onsets with a 128-sample hop. For a first hit at sample t
in the early query with 0 < t < 80,000, the early start is zero and
the later start is t, subject to integer truncation. Unless
128 divides the latter, corresponding frames cover different samples.
A's cue begins at 7,936 or 87,936. Both spans retain silence beyond
the 1,024-sample frames and 12-frame neighbourhoods on both ends.
Realignment changes only the later start for A. This isolates a
timing sensitivity on these fits. No confidence decision changed.
A separate test could check recovery near the floor with shorter
margins and non-unit hops before considering any product change.

The trace also flagged a possible first-pass assignment defect.
Six of 288 unit-rung comparisons per arm and rule saw an anchor
whose calculated window preceded the running window. Peaks within
one STFT frame follow bin order. At unit speed take two anchors at
625.125 and 624.875 in bins 100 and 130 with a target at 647 in bin
115. Both emit pairs. The first advances to window 1 and the second
stays there although its own floor is 0. Check this separately against
direct per-anchor bucketing. The unit-rung assignments translated
unchanged here. No demonstrated contribution to A's losses or basis
for changing the product, D1, D7 or the earlier results.
